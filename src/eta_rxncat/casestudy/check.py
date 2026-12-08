"""``case check``: every offline claim of a case manifest, as closed codes (v0.10.1, R3, R8, A1)."""

import hashlib
import json
import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from pydantic import ValidationError

from eta_rxncat.casestudy import derive
from eta_rxncat.casestudy.models import (
    CaseComparison,
    CaseError,
    CasePlan,
    CaseSIError,
    CaseSpec,
    CycleColumn,
    LiteratureValue,
    NodeDifference,
    Transcription,
    XyzFile,
    load_case,
    parse_formula,
    read_case_xyz,
)
from eta_rxncat.casestudy.si import SIDataError
from eta_rxncat.core import MolecularState, RunPlan
from eta_rxncat.core.elements import ATOMIC_NUMBERS

CODES: tuple[str, ...] = (
    "sha256_mismatch",
    "formula_mismatch",
    "graph_key_mismatch",
    "parity_invalid",
    "transcription_unequal",
    "transcription_missing",
    "derivation_mismatch",
    "check_mismatch",
    "known_mismatch_unconfirmed",
    "implausible_energy",
    "gate_without_basis",
    "gate_on_experimental",
    "gate_on_gfn2",
    "gate_on_figure",
    "gate_on_known_mismatch",
    "margin_below_1",
    "basis_outside_window",
    "doi_not_in_readme",
    "manifest_invalid",
    "unconfirmed_not_gated",
    "quantity_missing",
    "plan_run_missing",
    "plan_bonds_differ",
    "mirrored_gate_differs",
)
"""The closed codes; ``unconfirmed_not_gated``, ``quantity_missing`` and ``plan_run_missing`` are
given by ``case compare`` only."""

_NUMBER = re.compile(r"-?\d+(?:\.\d+)?")
_PRINTED_RATIO = re.compile(r"(\d+(?:\.\d+)?)\s*:\s*(\d+(?:\.\d+)?)")
_DOI = re.compile(r"""10\.\d{4,9}/[^\s)\]>"'`]+""")
_REFERENCES_START = re.compile(r"^### References[ \t]*$", re.MULTILINE)
_SECTION_END = re.compile(r"^#{1,3} ", re.MULTILINE)


@dataclass(frozen=True, order=True)
class Finding:
    """One failed claim: a closed ``code`` and what it is about."""

    code: str
    subject: str


def load_plan(case_dir: Path, plan: CasePlan) -> RunPlan:
    """The bound-checked run plan of a case plan.

    Raises:
        CaseError: A plan file that cannot be loaded.
    """
    from eta_rxncat.orchestrator.run_plan import PlanBindingError, load_run_plan

    try:
        return load_run_plan(case_dir / plan.path)
    except SIDataError as exc:
        raise CaseSIError(f"plan '{plan.id}': {exc}", exc.code) from exc
    except (OSError, ValueError, ValidationError, PlanBindingError) as exc:
        raise CaseError(f"plan '{plan.id}': {exc}") from exc


def quote_tokens(quote: str) -> list[str]:
    """The numbers printed in a quote (NFC, U+2212 read as ``-``)."""
    return _NUMBER.findall(unicodedata.normalize("NFC", quote).replace("−", "-"))


def quote_ratios(quote: str) -> list[str]:
    """The ratios printed in a quote (``97 : 3`` read as ``97:3``)."""
    return [f"{major}:{minor}" for major, minor in _PRINTED_RATIO.findall(quote)]


def half_last_digit(value: str) -> float:
    """Half a unit of the last digit printed in ``value``."""
    _, _, decimals = value.partition(".")
    return 0.5 * 10.0 ** -len(decimals)


def _agrees(computed: float, value: str) -> bool:
    return abs(computed - float(value)) <= half_last_digit(value)


def perceived_graph_key(xyz: XyzFile) -> str:
    """The ``graph_key`` of the bonds perceived from an XYZ file (G-A)."""
    from eta_rxncat.conformers.species_graph import graph_key
    from eta_rxncat.mapping import perceive_bonds

    electrons = sum(ATOMIC_NUMBERS[s] for s in xyz.symbols)
    # perception reads symbols and coordinates only: neutral, lowest spin, never the declared one
    state = MolecularState(
        symbols=list(xyz.symbols),
        coordinates=xyz.coordinates(),
        charge=0,
        spin_multiplicity=1 + electrons % 2,
    )
    return graph_key(xyz.symbols, perceive_bonds(state))


def _structure_findings(case_dir: Path, spec: CaseSpec) -> list[Finding]:
    """Hash, formula, parity, graph key and plausibility of every structure.

    The plausibility pass compares absolute hartree energies only: a kcal/mol SI energy is a
    relative number with no reference here, so it is skipped (a stated limit, G-B).
    """
    found: list[Finding] = []
    for structure in spec.structures:
        xyz = read_case_xyz(case_dir / structure.file)
        if hashlib.sha256(xyz.data).hexdigest() != structure.sha256:
            found.append(Finding("sha256_mismatch", structure.id))
        if Counter(xyz.symbols) != parse_formula(structure.formula):
            found.append(Finding("formula_mismatch", structure.id))
        if structure.graph_key is not None and structure.graph_key != perceived_graph_key(xyz):
            found.append(Finding("graph_key_mismatch", structure.id))
        electrons = sum(ATOMIC_NUMBERS[s] for s in xyz.symbols) - structure.charge
        unpaired = structure.multiplicity - 1
        if electrons < 0 or unpaired > electrons or (electrons - unpaired) % 2:
            found.append(Finding("parity_invalid", structure.id))
        values: dict[str, list[float]] = {}
        for energy in structure.si_energies:
            if energy.value_hartree is not None:
                values.setdefault(energy.quantity, []).append(float(energy.value_hartree))
        e_opts = values.get("e_opt", [])
        for e_opt in e_opts:
            bad_sp = any(abs(e_sp - e_opt) >= 0.005 * abs(e_opt) for e_sp in values.get("e_sp", []))
            bad_g = any(not 0.0 < g - e_opt < 2.0 for g in values.get("g_opt", []))
            if bad_sp or bad_g:
                found.append(Finding("implausible_energy", structure.id))
    return found


def _transcription_findings(spec: CaseSpec) -> list[Finding]:
    found: list[Finding] = []
    printed: list[tuple[str, str, str | None, Transcription | None]] = [
        (e.id, e.printed[1], e.quote, e.transcription)
        for s in spec.structures
        for e in s.si_energies
    ]
    printed += [
        (row.id, row.value, row.source.quote, row.transcription)
        for row in spec.literature
        if row.value_class != "derived"
    ]
    for value_id, value, quote, transcription in printed:
        if quote is None or transcription is None:
            found.append(Finding("transcription_missing", value_id))
        if transcription is not None and transcription.sha256_a != transcription.sha256_b:
            found.append(Finding("transcription_unequal", value_id))
        if quote is not None and value not in (
            quote_ratios(quote) if ":" in value else quote_tokens(quote)
        ):
            found.append(Finding("transcription_unequal", value_id))
    return found


def _derivation_findings(spec: CaseSpec) -> list[Finding]:
    found: list[Finding] = []
    operands = spec.operands()
    checks: dict[str, list[tuple[LiteratureValue, float]]] = {}
    for row in spec.literature:
        if row.derivation is None:
            continue
        try:
            computed = derive.evaluate(row.derivation, row, operands)
        except (ArithmeticError, ValueError) as exc:
            raise CaseError(f"'{row.id}': {exc}") from exc
        if not math.isfinite(computed):
            raise CaseError(f"'{row.id}': the derivation is not finite")
        if not _agrees(computed, row.value):
            found.append(Finding("derivation_mismatch", row.id))
        if row.checks_id is not None:
            checks.setdefault(row.checks_id, []).append((row, computed))
    for row in spec.literature:
        if row.check_only_bool or row.value_class == "derived":
            continue
        named = checks.get(row.id, [])
        disagreements = [c for c, computed in named if not _agrees(computed, row.value)]
        if row.check_status == "match":
            if disagreements:
                found.append(Finding("check_mismatch", row.id))
            continue
        if named and not disagreements:
            found.append(Finding("check_mismatch", row.id))  # a stale known_mismatch
        confirmed = (
            len(named) == 1
            and row.recomputed_value == named[0][0].value
            and row.confirmation.status == "confirmed"
        )
        if not confirmed:
            found.append(Finding("known_mismatch_unconfirmed", row.id))
    for row in spec.literature:
        if row.value_class == "derived" and row.check_status == "known_mismatch":
            found.append(Finding("known_mismatch_unconfirmed", row.id))
    return found


def selector_level_id(comparison: CaseComparison, plan: RunPlan) -> str:
    """The level the selector reads, with the scheduler's fallbacks for an unset level."""
    selector = comparison.selector
    if isinstance(selector, NodeDifference):
        return selector.level_id
    if isinstance(selector, CycleColumn):
        if plan.energy_level_id:
            return plan.energy_level_id
        return plan.refine_levels[-1].level_id if plan.refine_levels else plan.opt_level_ids[-1]
    return plan.gate_level_id or plan.opt_level_ids[-1]


def _reads_gfn2(comparison: CaseComparison, case_plan: CasePlan, plan: RunPlan) -> bool:
    if case_plan.engine == "gfn2":
        return True
    level_id = selector_level_id(comparison, plan)
    return any(
        level.id == level_id and level.engine_stage.engine.startswith("xtb")
        for level in plan.levels
    )


def basis_values(case_dir: Path, comparison: CaseComparison) -> tuple[list[float] | None, bool]:
    """The basis numbers of a gated comparison, and whether the file's sha256 matches.

    Returns:
        ``(values, sha_ok)``; ``values`` is ``None`` when the gate has no usable basis: none
        named, an unreadable file or no non-empty list of finite numbers for this comparison.
    """
    gate = comparison.gate
    if gate is None or gate.basis is None:
        return None, True
    try:
        data = (case_dir / gate.basis.path).read_bytes()
    except OSError:
        return None, True
    sha_ok = hashlib.sha256(data).hexdigest() == gate.basis.sha256
    try:
        table = json.loads(data)["values_kcal_mol"]
        # a mirrored ensemble row (``K1e``, v0.10.4 R20) has the basis of the row it mirrors
        name = comparison.id if comparison.id in table else comparison.id.removesuffix("e")
        listed = table[name]
        values = [float(v) for v in listed if isinstance(v, int | float)]
        if not values or len(values) != len(listed) or not all(map(math.isfinite, values)):
            return None, sha_ok
    except (ValueError, KeyError, TypeError):
        return None, sha_ok
    return values, sha_ok


def _gate_findings(case_dir: Path, spec: CaseSpec, plans: dict[str, RunPlan]) -> list[Finding]:
    found: list[Finding] = []
    for comparison in spec.comparisons:
        gate = comparison.gate
        if gate is None:
            continue
        row = spec.literature_row(comparison.literature_id)
        codes: list[str] = []
        if row.value_class == "experimental":
            codes.append("gate_on_experimental")
        if row.transcription is not None and row.transcription.method == "figure":
            codes.append("gate_on_figure")
        if row.check_status == "known_mismatch":
            codes.append("gate_on_known_mismatch")
        if _reads_gfn2(comparison, spec.plan(comparison.plan), plans[comparison.plan]):
            codes.append("gate_on_gfn2")
        if gate.margin_kcal_mol is not None and gate.margin_kcal_mol < 1.0:
            codes.append("margin_below_1")
        values, sha_ok = basis_values(case_dir, comparison)
        if not sha_ok:
            codes.append("sha256_mismatch")
        if values is None:
            codes.append("gate_without_basis")
        elif gate.kind == "sign":
            literature = float(row.value)
            if any(value * literature <= 0 for value in values):
                codes.append("basis_outside_window")
        else:
            assert gate.window_kcal_mol is not None and gate.margin_kcal_mol is not None
            low, high = gate.window_kcal_mol
            margin = gate.margin_kcal_mol
            if any(not low + margin <= value <= high - margin for value in values):
                codes.append("basis_outside_window")
        found += [Finding(code, comparison.id) for code in codes]
    return found


_SHIPPED_PLAN_NAMES = frozenset({"uma.plan.yaml", "gfn2.plan.yaml"})
"""The seeds-only plan files shipped before v0.10.4: exempt from ``plan_bonds_differ`` by name."""


def _sorted_pairs(pairs: list[tuple[int, int]] | None) -> list[tuple[int, int]]:
    return sorted((min(i, j), max(i, j)) for i, j in pairs or [])


def _plan_bonds_findings(spec: CaseSpec, plans: dict[str, RunPlan]) -> list[Finding]:
    """``plan_bonds_differ:<structure>``: a plan's TS bonds against the case's (v0.10.4, R8).

    The case's ``forming_bonds`` and ``breaking_bonds`` of a TS structure must equal those of
    every template of the plan's TS binding with the same node id. A plan is checked when it
    declares ``breaking_bonds`` on any template, or when it is not one of the shipped seeds-only
    plans (``uma.plan.yaml``, ``gfn2.plan.yaml``). ``allowed_h_moves`` is never compared: it
    never appears in case.yaml.
    """
    found: list[Finding] = []
    for case_plan in spec.plans:
        plan = plans[case_plan.id]
        declares = any(t.breaking_bonds for ts in plan.ts for t in ts.templates)
        if Path(case_plan.path).name in _SHIPPED_PLAN_NAMES and not declares:
            continue
        by_node = {ts.node_id: ts for ts in plan.ts}
        for structure in spec.structures:
            binding = by_node.get(structure.id)
            if structure.role != "ts" or binding is None:
                continue
            forming = _sorted_pairs(structure.forming_bonds)
            breaking = _sorted_pairs(structure.breaking_bonds)
            if any(
                _sorted_pairs(t.forming_bonds) != forming
                or _sorted_pairs(t.breaking_bonds) != breaking
                for t in binding.templates
            ):
                found.append(Finding("plan_bonds_differ", structure.id))
    return found


def _mirrored_gate_findings(spec: CaseSpec) -> list[Finding]:
    """``mirrored_gate_differs:<row>``: an ensemble row's gate against the row it mirrors (R20).

    A comparison of a plan with role ``ensemble`` mirrors the comparison whose id is its own
    without the ``e`` suffix (``K1e`` mirrors ``K1``). It must copy that row's literature id,
    selector and gate (kind, window, margin and basis) exactly, so an ensemble verdict is judged
    by the shipped row's rule. An ensemble row with no such row is a finding too.
    """
    ensemble_plans = {p.id for p in spec.plans if p.role == "ensemble"}
    rows = {c.id: c for c in spec.comparisons}
    found: list[Finding] = []
    for comparison in spec.comparisons:
        if comparison.plan not in ensemble_plans:
            continue
        mirrored = (
            rows.get(comparison.id.removesuffix("e")) if comparison.id.endswith("e") else None
        )
        if (
            mirrored is None
            or mirrored.plan in ensemble_plans
            or (mirrored.literature_id, mirrored.selector, mirrored.gate)
            != (comparison.literature_id, comparison.selector, comparison.gate)
        ):
            found.append(Finding("mirrored_gate_differs", comparison.id))
    return found


def default_readme(case_dir: Path) -> Path | None:
    """The nearest README with a ``### References`` section at or above ``case_dir``."""
    for directory in (case_dir.resolve(), *case_dir.resolve().parents):
        readme = directory / "README.md"
        if readme.is_file() and _REFERENCES_START.search(readme.read_text(encoding="utf-8")):
            return readme
    return None


def readme_dois(readme: Path | None) -> set[str]:
    """The DOIs of the ``### References`` section, lowercased."""
    if readme is None:
        return set()
    try:
        text = readme.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return set()
    start = _REFERENCES_START.search(text)
    if start is None:
        return set()
    body = text[start.end() :]
    end = _SECTION_END.search(body)
    section = body if end is None else body[: end.start()]
    return {doi.rstrip(".,;:!?*_").lower() for doi in _DOI.findall(section)}


def check_case(path: str | Path, *, readme: Path | None = None) -> list[Finding]:
    """Check one case manifest offline.

    Args:
        path: ``case.yaml``.
        readme: The README whose ``### References`` must list every case DOI; by default the
            nearest one at or above the case directory.

    Returns:
        The findings, sorted; empty when the case passes.

    Raises:
        CaseError: The manifest, a structure file or a plan cannot be loaded.
    """
    path = Path(path)
    case_dir = path.parent
    spec = load_case(path)
    plans = {plan.id: load_plan(case_dir, plan) for plan in spec.plans}
    found = _structure_findings(case_dir, spec)
    found += _transcription_findings(spec)
    found += _derivation_findings(spec)
    found += _gate_findings(case_dir, spec, plans)
    found += _plan_bonds_findings(spec, plans)
    found += _mirrored_gate_findings(spec)
    listed = readme_dois(readme or default_readme(case_dir))
    found += [
        Finding("doi_not_in_readme", citation.key)
        for citation in spec.citations
        if citation.doi.lower() not in listed
    ]
    return sorted(set(found))


__all__ = [
    "CODES",
    "Finding",
    "basis_values",
    "check_case",
    "default_readme",
    "half_last_digit",
    "load_plan",
    "quote_ratios",
    "quote_tokens",
    "readme_dois",
    "selector_level_id",
]
