"""The strict ``case.yaml`` schema 1 models and their loader (v0.10.1, mission §Contracts, A1).

A case is data: citations, structures with their SI energies, literature values, comparisons and
the plans they are compared on. :func:`load_case` reads one manifest; every defect it can see
(unknown or repeated keys, bad types, broken references, input cycles, unit mismatches,
unreadable XYZ files) is a :class:`CaseError`, the closed code ``manifest_invalid``. Nothing a
manifest names is embedded in the model.
"""

import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Annotated, Any, Literal, Self

import yaml
from pydantic import (
    Field,
    SerializerFunctionWrapHandler,
    StrictBool,
    StrictInt,
    ValidationError,
    model_serializer,
    model_validator,
)

from eta_rxncat.casestudy import derive
from eta_rxncat.casestudy.si import SIDataError, resolve_case_file
from eta_rxncat.core.elements import ATOMIC_NUMBERS
from eta_rxncat.core.io import GraphValidationError, _parse_yaml
from eta_rxncat.core.models import CoreModel

_DECIMAL = r"^-?\d+(\.\d+)?$"
_RATIO = r"^\d+(\.\d+)?:\d+(\.\d+)?$"
_SLUG = r"^[A-Za-z0-9][A-Za-z0-9_.-]*$"
_SHA256 = r"^[0-9a-f]{64}$"
_FORMULA = re.compile(r"([A-Z][a-z]?)(\d*)")

DecimalString = Annotated[str, Field(strict=True, pattern=_DECIMAL)]
"""A printed number kept as its string; a YAML number is refused (A1 c)."""

Sha256 = Annotated[str, Field(pattern=_SHA256)]
Slug = Annotated[str, Field(pattern=_SLUG)]
Text = Annotated[str, Field(min_length=1)]
Energy = Literal["e_opt", "g_opt", "e_sp", "g_corr"]
Quantity = Literal["dG_dagger", "ddG_dagger", "dG_r", "dE_dagger", "ddE_dagger", "er", "ee", "dr"]
Unit = Literal["kcal_mol", "kj_mol", "ratio", "percent"]
ValueClass = Literal["reported", "derived", "experimental"]
StandardState = Literal["1 atm", "1 M", "n/a"]
FormulaName = Literal[
    "difference",
    "g_sp_plus_corr",
    "e_opt_from_g",
    "hartree_to_kcal_mol",
    "kj_mol_to_kcal_mol",
    "standard_state_shift",
    "er_to_ddg",
]
Index = Annotated[StrictInt, Field(ge=0)]
Pair = tuple[Index, Index]


class CaseError(ValueError):
    """A manifest, or a file it names, that cannot be loaded.

    Attributes:
        code: Always ``manifest_invalid``.
    """

    code = "manifest_invalid"


class CaseSIError(CaseError):
    """A case's external SI file that is not supplied, missing or not the pinned bytes (v0.10.4).

    Attributes:
        code: ``si_not_supplied``, ``si_file_missing``, ``si_sha256_mismatch`` or
            ``si_manifest_invalid``.
    """

    def __init__(self, message: str, code: str = "si_not_supplied") -> None:
        """Keep the message and the closed ``code``."""
        super().__init__(message)
        self.code = code


class Citation(CoreModel):
    """A paper of the case: ``key``, its full ``text`` and its ``doi``."""

    key: Slug
    text: Text
    doi: Text


class LicenceNote(CoreModel):
    """The licence facts of the case's sources and what is committed from them."""

    article: Text
    article_locator: Text
    si: Text
    verified_on: date
    committed: list[str]


class Transcription(CoreModel):
    """The two independent transcriptions of one printed value."""

    method: Literal["text", "figure"]
    sha256_a: Sha256
    sha256_b: Sha256


class SIEnergy(CoreModel):
    """One energy printed in a structure's SI record.

    Exactly one of ``value_hartree`` and ``value_kcal_mol`` (v0.10.3, G-B) holds the printed
    number; the absent one is left out of a dump. ``transcription`` may be absent only so that
    ``case check`` can report ``transcription_missing``.
    """

    id: Slug
    quantity: Energy
    level: Text
    solvent: str | None
    value_hartree: DecimalString | None = None
    value_kcal_mol: DecimalString | None = None
    quote: Text
    locator: Text
    transcription: Transcription | None = None

    @model_validator(mode="after")
    def _check_one_value(self) -> Self:
        if (self.value_hartree is None) == (self.value_kcal_mol is None):
            raise ValueError(f"energy '{self.id}': exactly one of value_hartree and value_kcal_mol")
        return self

    @model_serializer(mode="wrap")
    def _omit_absent_value(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        for name in ("value_hartree", "value_kcal_mol"):
            if getattr(self, name) is None:
                data.pop(name, None)
        return data

    @property
    def printed(self) -> tuple[str, str]:
        """The unit and the printed value."""
        if self.value_hartree is not None:
            return "hartree", self.value_hartree
        assert self.value_kcal_mol is not None  # _check_one_value
        return "kcal_mol", self.value_kcal_mol


class CaseStructure(CoreModel):
    """One structure of the case and the file that holds its coordinates.

    A minimum is named by its SMILES, or (``identity: perceived_graph``, v0.10.3, G-A) by the
    ``graph_key`` of the bond graph perceived from its XYZ, which ``case check`` recomputes;
    ``identity`` and ``graph_key`` are left out of a dump at ``smiles``.
    """

    id: Slug
    file: Text
    sha256: Sha256
    role: Literal["minimum", "ts"]
    formula: Text
    charge: StrictInt
    multiplicity: Annotated[StrictInt, Field(ge=1)]
    si_locator: Text
    smiles: str | None = None
    identity: Literal["smiles", "perceived_graph"] = "smiles"
    graph_key: Annotated[str, Field(pattern=r"^graph:[0-9a-f]{12}$")] | None = None
    index_order: Literal["si", "smiles"]
    active_atoms: list[Index] | None = None
    forming_bonds: list[Pair] | None = None
    breaking_bonds: list[Pair] | None = None
    si_energies: list[SIEnergy]

    @model_validator(mode="after")
    def _check_role(self) -> Self:
        ts_fields = (self.active_atoms, self.forming_bonds, self.breaking_bonds)
        graph = self.identity == "perceived_graph"
        if graph:
            self._check_perceived_graph()
        elif self.graph_key is not None:
            raise ValueError(f"structure '{self.id}': graph_key needs identity perceived_graph")
        if self.role == "minimum":
            if not (graph or self.smiles) or any(item is not None for item in ts_fields):
                raise ValueError(f"structure '{self.id}': a minimum has smiles and no TS indices")
        elif self.smiles is not None or any(item is None for item in ts_fields):
            raise ValueError(
                f"structure '{self.id}': a ts has active_atoms, forming_bonds, breaking_bonds "
                "and no smiles"
            )
        if self.active_atoms is not None and not _strictly_increasing(self.active_atoms):
            raise ValueError(f"structure '{self.id}': active_atoms are not sorted and unique")
        for pairs in (self.forming_bonds, self.breaking_bonds):
            if pairs is None:
                continue
            if any(i >= j for i, j in pairs) or not _strictly_increasing(pairs):
                raise ValueError(f"structure '{self.id}': bond pairs are not sorted and unique")
        parse_formula(self.formula)
        return self

    def _check_perceived_graph(self) -> None:
        if self.role != "minimum":
            raise ValueError(f"structure '{self.id}': perceived_graph is for a minimum, not a ts")
        if self.smiles is not None:
            raise ValueError(f"structure '{self.id}': a perceived_graph minimum has no smiles")
        if self.graph_key is None or self.index_order != "si":
            raise ValueError(
                f"structure '{self.id}': a perceived_graph minimum has graph_key and index_order si"
            )

    @model_serializer(mode="wrap")
    def _omit_default_identity(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.identity == "smiles":
            data.pop("identity", None)
            data.pop("graph_key", None)
        return data


class Source(CoreModel):
    """Where a literature value is printed; ``quote`` is ``None`` exactly when derived."""

    citation_key: Slug
    locator: Text
    quote: Text | None


class Derivation(CoreModel):
    """One step of the closed formula set; an input is a stored id or a nested derivation."""

    formula: FormulaName
    inputs: list["str | Derivation"] = Field(min_length=1)
    constants_source: Text | None = None
    delta_n: StrictInt | None = None

    @model_validator(mode="after")
    def _check_fields(self) -> Self:
        if (self.constants_source is not None) != (self.formula in derive.NEEDS_CONSTANTS):
            raise ValueError(f"{self.formula}: constants_source is required exactly when used")
        if (self.delta_n is not None) != (self.formula == "standard_state_shift"):
            raise ValueError(f"{self.formula}: delta_n belongs to standard_state_shift only")
        return self

    def referenced_ids(self) -> Iterable[str]:
        """Every id the tree names, in input order."""
        for item in self.inputs:
            if isinstance(item, str):
                yield item
            else:
                yield from item.referenced_ids()


class Confirmation(CoreModel):
    """Whether the person confirmed a value, and the item that records it."""

    status: Literal["unconfirmed", "confirmed"]
    confirmed_on: date | None = None
    confirmation_ref: str | None = None

    @model_validator(mode="after")
    def _check_ref(self) -> Self:
        if self.confirmation_ref is not None and "qitem-" in self.confirmation_ref:
            raise ValueError("confirmation_ref names a review item, never a queue id")
        return self


class LiteratureValue(CoreModel):
    """One printed or derived number of the literature (mission R5, A1).

    ``transcription`` and ``source.quote`` may be absent on a printed row only so that
    ``case check`` can report ``transcription_missing``.
    """

    id: Slug
    quantity: Quantity
    value: Annotated[str, Field(strict=True)]
    unit: Unit
    value_class: ValueClass = Field(alias="class")
    level: Text
    solvent: str | None
    temperature_k: Annotated[float, Field(gt=0, allow_inf_nan=False)] | None
    standard_state: StandardState
    conformers: str | None
    source: Source
    derivation: Derivation | None = None
    check_only_bool: StrictBool = False
    checks_id: str | None = None
    check_status: Literal["match", "known_mismatch"] = "match"
    recomputed_value: DecimalString | None = None
    transcription: Transcription | None = None
    confirmation: Confirmation

    @model_validator(mode="after")
    def _check_shape(self) -> Self:
        pattern = _RATIO if self.unit == "ratio" else _DECIMAL
        if not re.fullmatch(pattern, self.value):
            raise ValueError(f"value '{self.value}' is not a printed {self.unit} value")
        if self.unit == "ratio" and min(derive.ratio_parts(self.value)) <= 0:
            raise ValueError(f"ratio '{self.value}' has a zero side")
        derived = self.value_class == "derived"
        if derived != (self.derivation is not None):
            raise ValueError("derivation is required exactly when the class is derived")
        if derived and (self.source.quote is not None or self.transcription is not None):
            raise ValueError("a derived row has no quote and no transcription")
        if self.check_only_bool != (self.checks_id is not None):
            raise ValueError("checks_id is required exactly when check_only_bool")
        if self.check_only_bool and (not derived or self.check_status != "match"):
            raise ValueError("a check row is derived and carries no check_status of its own")
        if (self.recomputed_value is not None) != (self.check_status == "known_mismatch"):
            raise ValueError("recomputed_value is required exactly when known_mismatch")
        return self


class NodeDifference(CoreModel):
    """ΔG or ΔE between two node lists at one level.

    ``energy`` ``g`` (the default, left out of a dump) reads the summary's ``nodes`` table;
    ``e`` reads ``node_energies``, each node's lowest-G member's electronic energy (ADR-0093).
    """

    kind: Literal["node_difference"]
    level_id: Text
    from_node_ids: list[Text] = Field(min_length=1)
    to_node_ids: list[Text] = Field(min_length=1)
    energy: Literal["g", "e"] = "g"

    @model_serializer(mode="wrap")
    def _omit_default_energy(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.energy == "g":
            data.pop("energy", None)
        return data


class SelectivityKey(CoreModel):
    """One signed ΔΔG‡ of the summary's selectivity row."""

    kind: Literal["selectivity"]
    column: Literal["signed_ddG_dagger_kcal_mol"]
    key: Text


class CycleColumn(CoreModel):
    """One column of a cycle row of the summary."""

    kind: Literal["cycle"]
    cycle_id: Text
    column: Literal["delta_g_rxn_kcal_mol", "energetic_span_kcal_mol"]


Selector = Annotated[NodeDifference | SelectivityKey | CycleColumn, Field(discriminator="kind")]


class GateBasis(CoreModel):
    """The committed record a gate rests on."""

    path: Text
    sha256: Sha256


class Gate(CoreModel):
    """A pass/fail rule on eta's value."""

    kind: Literal["sign", "window"]
    window_kcal_mol: tuple[float, float] | None = None
    margin_kcal_mol: Annotated[float, Field(allow_inf_nan=False)] | None = None
    basis: GateBasis | None = None

    @model_validator(mode="after")
    def _check_kind(self) -> Self:
        numbers = (self.window_kcal_mol, self.margin_kcal_mol)
        if self.kind == "sign" and any(item is not None for item in numbers):
            raise ValueError("a sign gate has no window and no margin")
        if self.kind == "window":
            if any(item is None for item in numbers):
                raise ValueError("a window gate needs window_kcal_mol and margin_kcal_mol")
            assert self.window_kcal_mol is not None
            low, high = self.window_kcal_mol
            if not low < high:
                raise ValueError("window_kcal_mol is not [low, high]")
        return self


class CaseComparison(CoreModel):
    """One literature value compared with one selector of one plan."""

    id: Slug
    literature_id: Text
    plan: Text
    selector: Selector
    gate: Gate | None = None


class CasePlan(CoreModel):
    """A run plan of the case.

    ``role``: ``tutorial`` is the plan the tutorial runs, one per case; ``harness`` a plan a test
    runs; ``superseded`` (v0.10.4) is kept so a released record ties to a plan in the tree, and
    no E2E runs it; ``gate_rerun`` is reserved for an evidence-only re-run plan (none is listed
    in v0.10.4); ``ensemble`` is a conformer-ensemble plan (listed from slice 05).
    """

    id: Slug
    engine: Literal["uma", "gfn2"]
    path: Text
    role: Literal["tutorial", "harness", "superseded", "gate_rerun", "ensemble"]


SCHEMA_1_FAMILIES = frozenset({"organocatalysis", "nhc", "ru", "pd", "rh_ir", "ni"})
"""Schema 1's closed six catalyst families (docs/case-studies/POLICY.md)."""


class CaseSpec(CoreModel):
    """A whole ``case.yaml``, schema 1 or 2.

    Schema 2 (v0.10.5) adds the family ``benchmark``, a non-family label for a benchmark E2E case
    such as the charged S_N2; schema 1 is unchanged and refuses it.
    """

    schema_version: Literal[1, 2]
    case_id: Annotated[str, Field(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")]
    family: Literal["organocatalysis", "nhc", "ru", "pd", "rh_ir", "ni", "benchmark"]
    title: Text
    citations: list[Citation] = Field(min_length=1)
    licence: LicenceNote
    structures: list[CaseStructure]
    literature: list[LiteratureValue]
    comparisons: list[CaseComparison]
    plans: list[CasePlan]
    tutorial: Text

    @model_validator(mode="after")
    def _check_references(self) -> Self:
        if self.schema_version == 1 and self.family not in SCHEMA_1_FAMILIES:
            raise ValueError(f"family '{self.family}' needs schema_version 2")
        energies = [energy for s in self.structures for energy in s.si_energies]
        _unique("citation key", [c.key for c in self.citations])
        _unique("structure id", [s.id for s in self.structures])
        _unique("value id", [e.id for e in energies] + [v.id for v in self.literature])
        _unique("comparison id", [c.id for c in self.comparisons])
        _unique("plan id", [p.id for p in self.plans])
        rows = {row.id: row for row in self.literature}
        keys = {c.key for c in self.citations}
        operands = self.operands()
        for row in self.literature:
            if row.source.citation_key not in keys:
                raise ValueError(f"'{row.id}': unknown citation key")
            if row.checks_id is not None:
                target = rows.get(row.checks_id)
                if target is None or target.check_only_bool or target.value_class == "derived":
                    raise ValueError(f"'{row.id}': checks_id names no checkable row")
        _refuse_input_cycles(rows)
        for row in self.literature:
            if row.derivation is None:
                continue
            unit = derive.result_unit(row.derivation, row, operands)
            expected = rows[row.checks_id].unit if row.checks_id else row.unit
            if unit != row.unit or unit != expected:
                raise ValueError(f"'{row.id}': the derivation gives {unit}, not {expected}")
        plans = {p.id for p in self.plans}
        for comparison in self.comparisons:
            row_ = rows.get(comparison.literature_id)
            if row_ is None or row_.check_only_bool:
                raise ValueError(f"'{comparison.id}': literature_id names no comparable row")
            if row_.unit not in ("kcal_mol", "kj_mol"):
                raise ValueError(f"'{comparison.id}': a {row_.unit} value cannot be compared")
            if comparison.plan not in plans:
                raise ValueError(f"'{comparison.id}': unknown plan id")
        return self

    def operands(self) -> dict[str, derive.Operand]:
        """The numbers a derivation may name: SI energies and non-check literature rows."""
        found = {
            energy.id: derive.Operand(*energy.printed)
            for structure in self.structures
            for energy in structure.si_energies
        }
        for row in self.literature:
            if not row.check_only_bool:
                found[row.id] = derive.Operand(
                    row.unit, row.value, row.standard_state, row.temperature_k
                )
        return found

    def literature_row(self, row_id: str) -> LiteratureValue:
        """The literature row with id ``row_id`` (it exists once the model validated)."""
        return next(row for row in self.literature if row.id == row_id)

    def plan(self, plan_id: str) -> CasePlan:
        """The case plan with id ``plan_id``."""
        return next(plan for plan in self.plans if plan.id == plan_id)


def _strictly_increasing(items: list[Any]) -> bool:
    return all(a < b for a, b in zip(items, items[1:], strict=False))


def _unique(name: str, ids: list[str]) -> None:
    repeated = sorted(i for i, count in Counter(ids).items() if count > 1)
    if repeated:
        raise ValueError(f"duplicate {name}: {repeated}")


def _refuse_input_cycles(rows: dict[str, LiteratureValue]) -> None:
    done: set[str] = set()

    def visit(row_id: str, path: tuple[str, ...]) -> None:
        if row_id in path:
            raise ValueError(f"derivation input cycle: {' -> '.join((*path, row_id))}")
        row = rows.get(row_id)
        if row is None or row.derivation is None or row_id in done:
            return
        for item in row.derivation.referenced_ids():
            visit(item, (*path, row_id))
        done.add(row_id)

    for row_id in rows:
        visit(row_id, ())


def parse_formula(formula: str) -> Counter[str]:
    """The element counts of a molecular formula such as ``C63H52Br2NO4P``.

    Raises:
        ValueError: Anything that is not a run of element symbols and counts.
    """
    if not re.fullmatch(f"({_FORMULA.pattern})+", formula):
        raise ValueError(f"'{formula}' is not a molecular formula")
    counts: Counter[str] = Counter()
    for symbol, number in _FORMULA.findall(formula):
        if symbol not in ATOMIC_NUMBERS:
            raise ValueError(f"'{formula}' has an unknown element '{symbol}'")
        counts[symbol] += int(number) if number else 1
    return counts


@dataclass(frozen=True)
class XyzFile:
    """The bytes and element symbols of an XYZ file."""

    data: bytes
    symbols: tuple[str, ...]

    def coordinates(self) -> list[list[float]]:
        """The ``[x, y, z]`` rows in Angstrom, parsed from the bytes ``read_xyz`` accepted."""
        lines = self.data.decode("utf-8").splitlines()[2:]
        return [[float(item) for item in line.split()[1:]] for line in lines]


def read_xyz(path: Path) -> XyzFile:
    """Read an XYZ file: atom count, comment line, then ``symbol x y z`` rows.

    Raises:
        CaseError: A file that cannot be read or is not that shape.
    """
    try:
        data = path.read_bytes()
        lines = data.decode("utf-8").splitlines()
        count = int(lines[0])
        rows = [line.split() for line in lines[2:]]
        if count < 1 or len(rows) != count or any(len(row) != 4 for row in rows):
            raise ValueError(f"expected {count} rows of 'symbol x y z'")
        for row in rows:
            if row[0] not in ATOMIC_NUMBERS:
                raise ValueError(f"unknown element '{row[0]}'")
            [float(item) for item in row[1:]]
    except (OSError, IndexError, ValueError) as exc:
        raise CaseError(f"{path}: not a readable XYZ file: {exc}") from exc
    return XyzFile(data, tuple(row[0] for row in rows))


def read_case_xyz(path: Path) -> XyzFile:
    """``read_xyz`` for a file named relative to a case, through the one SI resolver.

    Raises:
        CaseSIError: The case lists the file in ``si.sha256`` and it is not supplied or not pinned.
        CaseError: A file that cannot be read or is not an XYZ file.
    """
    try:
        resolved = resolve_case_file(path)
    except SIDataError as exc:
        raise CaseSIError(str(exc), exc.code) from exc
    return read_xyz(resolved)


def load_case(path: str | Path) -> CaseSpec:
    """Read and validate one case manifest; the files it names are resolved beside it.

    Args:
        path: ``case.yaml``.

    Returns:
        The manifest. Nothing it names is embedded.

    Raises:
        CaseError: Any load-time defect, including an unreadable structure file.
    """
    path = Path(path)
    try:
        data = _parse_yaml(path.read_text(encoding="utf-8"))
        spec = CaseSpec.model_validate(data)
    except ValidationError as exc:
        parts = [
            f"{'.'.join(str(p) for p in error['loc']) or '<root>'}: {error['msg']}"
            for error in exc.errors()
        ]
        raise CaseError(f"{path}: {'; '.join(parts)}") from exc
    except (OSError, ValueError, yaml.YAMLError, GraphValidationError, RecursionError) as exc:
        raise CaseError(f"{path}: {exc}") from exc
    for structure in spec.structures:
        read_case_xyz(path.parent / structure.file)
    return spec


__all__ = [
    "CaseComparison",
    "CaseError",
    "CasePlan",
    "CaseSIError",
    "CaseSpec",
    "CaseStructure",
    "Citation",
    "Confirmation",
    "CycleColumn",
    "Derivation",
    "Gate",
    "GateBasis",
    "LicenceNote",
    "LiteratureValue",
    "NodeDifference",
    "SIEnergy",
    "SelectivityKey",
    "Selector",
    "Source",
    "Transcription",
    "XyzFile",
    "load_case",
    "parse_formula",
    "read_case_xyz",
    "read_xyz",
]
