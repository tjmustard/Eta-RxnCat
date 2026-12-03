"""The openconf adapter: deterministic conformer search and the metal-molecule builder (v0.10.0).

Mission R1a-R1c and T7. openconf (MIT, Rowan; pinned 0.0.21) is called through its public names
only. The adapter

* refuses an input that is not all-atom with ``NoImplicit`` on every atom (L-5),
* refuses any openconf version but the pinned one (``openconf_version_mismatch``),
* saves and restores the global ``random`` and ``numpy.random`` states, because openconf seeds
  both,
* runs one thread with a seed of at least 1, and
* turns every failure into an :class:`OpenconfError` with a closed ``code``.

openconf's force-field energies are provenance only; eta never reports or uses them.

**The diene torsion supplement** ``diene_v1`` (v0.10.0, R5a). openconf's CrystalFF rule
``crystalff_205`` gives the single bond of a terminal diene one angle, 180°, so no s-cis conformer
is ever sampled. ``diene_v1`` is openconf's default library with that one rule's angles widened to
180°, +40° and -40° (equal weights), passed through openconf's public ``torsion_library=``.

**Not thread-safe: one call at a time per process** (the global random states are swapped).

Pure: no engine, no geomeTRIC, no torch, no PySCF.
"""

import dataclasses
import hashlib
import importlib.metadata
import json
import math
import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.typing import NDArray
from openconf import (
    ConformerConfig,
    ConformerEnsemble,
    ConformerPreset,
    TorsionLibrary,
    TorsionRule,
    generate_conformers,
    generate_conformers_from_pose,
    preset_config,
)
from rdkit import Chem, rdBase
from rdkit.Chem import rdDetermineBonds
from rdkit.Geometry import Point3D

from eta_rxncat.conformers.errors import ConformerError, ConformerInputError
from eta_rxncat.core import ATOMIC_NUMBERS, MolecularState

FloatArray = NDArray[np.float64]

OPENCONF_VERSION = "0.0.21"
"""The one openconf version the adapter accepts (mission R1)."""

_METAL_Z = frozenset((*range(21, 31), *range(39, 49), *range(57, 81), *range(89, 113)))
"""The metal predicate of the mission (T7)."""

_LIGAND_CHARGES = (0, 1, -1)
"""Charges tried for each ligand of a metal fragment, in this order (C-1)."""


_FALLBACK_CODES = frozenset(
    (
        "openconf_sanitize_failed",
        "openconf_no_conformers",
        "openconf_atom_order_changed",
        "openconf_ligand_bond_orders_failed",
    )
)
"""With every ``openconf_error:<Class>``, the closed list that triggers a fallback (T7)."""

TorsionSupplement = Literal["diene_v1", "none"]
"""``diene_v1`` or openconf's default library."""

_DIENE_RULE_NAME = "crystalff_205"
_DIENE_RULE_SMARTS = "[CX3H2:1]=[CX3:2]!@;-[CX3:3]=[C:4]"
_DIENE_ANGLES_DEG = (180.0, 40.0, -40.0)
_DIENE_WEIGHTS = (1.0, 1.0, 1.0)

DIENE_V1_SHA256 = hashlib.sha256(
    json.dumps(
        {
            "angles_deg": list(_DIENE_ANGLES_DEG),
            "name": _DIENE_RULE_NAME,
            "smarts": _DIENE_RULE_SMARTS,
            "weights": list(_DIENE_WEIGHTS),
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("ascii")
).hexdigest()
"""sha256 of the canonical JSON of ``diene_v1``'s replacement rule."""


def is_fallback_code(code: str) -> bool:
    """Whether an :class:`OpenconfError` code may trigger the ETKDG fallback (T7).

    ``openconf_version_mismatch``, ``openconf_torsion_supplement_mismatch`` and the option codes
    are faults of the install or the plan and never do.
    """
    return code in _FALLBACK_CODES or code.startswith("openconf_error:")


def contains_metal(symbols: Sequence[str]) -> bool:
    """Whether any atom is a metal (T7: Z in 21-30, 39-48, 57-80 or 89-112)."""
    return any(ATOMIC_NUMBERS[s] in _METAL_Z for s in symbols)


def torsion_library(
    supplement: TorsionSupplement, base: TorsionLibrary | None = None
) -> TorsionLibrary | None:
    """Return the ``torsion_library=`` argument of ``supplement``.

    Args:
        supplement: ``diene_v1`` or ``none``.
        base: The library to supplement; openconf's default if ``None``.

    Returns:
        ``None`` (openconf's default) for ``none``. For ``diene_v1``, ``base`` with the one rule
        named ``crystalff_205`` of the same SMARTS replaced, every other rule unchanged and in
        order.

    Raises:
        OpenconfError: ``openconf_torsion_supplement_mismatch`` if ``base`` does not hold exactly
            one rule of that name and SMARTS.
    """
    if supplement == "none":
        return None
    rules = list((TorsionLibrary() if base is None else base).rules)
    found = [
        i
        for i, rule in enumerate(rules)
        if rule.name == _DIENE_RULE_NAME and rule.smarts == _DIENE_RULE_SMARTS
    ]
    if len(found) != 1:
        raise OpenconfError(
            "openconf_torsion_supplement_mismatch",
            f"{len(found)} rules named {_DIENE_RULE_NAME} with SMARTS {_DIENE_RULE_SMARTS}",
        )
    rules[found[0]] = TorsionRule(
        smarts=_DIENE_RULE_SMARTS,
        angles_deg=list(_DIENE_ANGLES_DEG),
        weights=list(_DIENE_WEIGHTS),
        name=_DIENE_RULE_NAME,
    )
    return TorsionLibrary(rules=rules)


class OpenconfError(ConformerError):
    """A refusal or failure of the openconf path, with a closed code.

    Attributes:
        code: ``openconf_sanitize_failed``, ``openconf_no_conformers``,
            ``openconf_atom_order_changed``, ``openconf_ligand_bond_orders_failed``,
            ``openconf_error:<Class>``, ``openconf_version_mismatch``,
            ``openconf_torsion_supplement_mismatch``, ``openconf_seed_not_positive`` or
            ``openconf_max_out_exceeds_pool``.
    """

    def __init__(self, code: str, detail: str) -> None:
        """Record the code and put it first in the message."""
        self.code = code
        super().__init__(f"{code}: {detail}")


@dataclass(frozen=True)
class OpenconfSettings:
    """The settings of one search; ``None`` means the preset's value.

    Attributes:
        preset: One of openconf's named presets.
        random_seed: At least 1 (openconf treats 0 as unseeded).
        max_out: Most conformers returned.
        pool_max: Largest pool during generation; ``max(preset's, max_out)`` if ``None``.
        n_steps: Exploration steps.
        energy_window_kcal_mol: openconf's force-field energy window.
        torsion_supplement: ``diene_v1`` or ``none`` (openconf's default torsion library).

    Raises:
        OpenconfError: ``openconf_seed_not_positive`` or ``openconf_max_out_exceeds_pool``.
    """

    preset: ConformerPreset
    random_seed: int
    max_out: int | None = None
    pool_max: int | None = None
    n_steps: int | None = None
    energy_window_kcal_mol: float | None = None
    torsion_supplement: TorsionSupplement = "none"

    def __post_init__(self) -> None:
        """Refuse an unseeded search and an output larger than the pool."""
        if self.random_seed < 1:
            raise OpenconfError("openconf_seed_not_positive", f"random_seed={self.random_seed}")
        base = preset_config(self.preset)
        max_out = self._max_out(base)
        if self.pool_max is not None and max_out > self.pool_max:
            raise OpenconfError(
                "openconf_max_out_exceeds_pool", f"max_out={max_out} pool_max={self.pool_max}"
            )

    def _max_out(self, base: ConformerConfig) -> int:
        return base.max_out if self.max_out is None else self.max_out

    def config(self) -> ConformerConfig:
        """Return the openconf configuration of these settings (one thread)."""
        base = preset_config(self.preset)
        max_out = self._max_out(base)
        assert base.pool_max is not None  # set by ConformerConfig.__post_init__
        return dataclasses.replace(
            base,
            max_out=max_out,
            pool_max=max(base.pool_max, max_out) if self.pool_max is None else self.pool_max,
            n_steps=base.n_steps if self.n_steps is None else self.n_steps,
            energy_window_kcal=(
                base.energy_window_kcal
                if self.energy_window_kcal_mol is None
                else self.energy_window_kcal_mol
            ),
            random_seed=self.random_seed,
            num_threads=1,
        )


@dataclass(frozen=True, eq=False)
class OpenconfConformer:
    """One returned conformer.

    Attributes:
        coordinates: ``(n_atoms, 3)`` in the input's atom order, Angstrom.
        ff_energy_kcal_mol: openconf's force-field energy, provenance only; ``None`` if not finite.
    """

    coordinates: FloatArray
    ff_energy_kcal_mol: float | None


@dataclass(frozen=True)
class OpenconfSearch:
    """The result of one search.

    Attributes:
        conformers: In openconf's order.
        generated_before_truncation: Conformers openconf's deduplicated pool held before the
            ``max_out`` cut.
    """

    conformers: tuple[OpenconfConformer, ...]
    generated_before_truncation: int


def _check_version() -> None:
    found = importlib.metadata.version("openconf")
    if found != OPENCONF_VERSION:
        raise OpenconfError("openconf_version_mismatch", f"{found} != {OPENCONF_VERSION}")


def _check_input(mol: Chem.Mol) -> None:
    """Refuse a mol that is not all-atom with ``NoImplicit`` everywhere."""
    for atom in mol.GetAtoms():
        if not atom.GetNoImplicit() or atom.GetNumExplicitHs() or atom.GetNumImplicitHs() > 0:
            raise ConformerInputError(
                f"atom {atom.GetIdx()} ({atom.GetSymbol()}): openconf needs every hydrogen as an "
                "atom and NoImplicit set on every atom"
            )


def _check_sanitizes(mol: Chem.Mol) -> None:
    probe = Chem.Mol(mol)
    try:
        with rdBase.BlockLogs():
            Chem.SanitizeMol(probe)
    except (RuntimeError, ValueError) as exc:
        raise OpenconfError("openconf_sanitize_failed", str(exc)) from exc


def _graph(mol: Chem.Mol) -> tuple[list[int], set[frozenset[int]]]:
    return (
        [a.GetAtomicNum() for a in mol.GetAtoms()],
        {frozenset((b.GetBeginAtomIdx(), b.GetEndAtomIdx())) for b in mol.GetBonds()},
    )


def _generate(
    call: Callable[[ConformerConfig], ConformerEnsemble], config: ConformerConfig
) -> ConformerEnsemble:
    """Run one openconf call with the global random states saved and restored."""
    python_state = random.getstate()
    numpy_state = np.random.get_state()
    try:
        with rdBase.BlockLogs():
            return call(config)
    except Exception as exc:
        raise OpenconfError(f"openconf_error:{type(exc).__name__}", str(exc)) from exc
    finally:
        random.setstate(python_state)
        np.random.set_state(numpy_state)


def _search(
    mol: Chem.Mol,
    settings: OpenconfSettings,
    call: Callable[[ConformerConfig], ConformerEnsemble],
) -> OpenconfSearch:
    config = settings.config()
    ensemble = _generate(call, config)
    if ensemble.n_conformers == 0:
        raise OpenconfError("openconf_no_conformers", f"preset {settings.preset}")
    if _graph(ensemble.mol) != _graph(mol):
        raise OpenconfError("openconf_atom_order_changed", "atoms or bonds differ from the input")
    conformers = []
    for record in ensemble.records:
        energy = record.energy_kcal
        conformers.append(
            OpenconfConformer(
                np.array(ensemble.mol.GetConformer(record.conf_id).GetPositions(), np.float64),
                float(energy) if energy is not None and math.isfinite(energy) else None,
            )
        )
    assert config.pool_max is not None  # set by OpenconfSettings.config
    generated = len(conformers)
    truncation_possible = config.do_final_refine or generated == config.max_out
    if config.max_out < config.pool_max and truncation_possible:
        # openconf does not report its pool size. ``max_out`` only cuts the final selection, so
        # the same seeded search with the cut at the pool size returns the whole pool.
        whole = dataclasses.replace(config, max_out=config.pool_max, do_final_refine=False)
        generated = _generate(call, whole).n_conformers
    return OpenconfSearch(tuple(conformers), generated)


def search_minimum(mol: Chem.Mol, settings: OpenconfSettings) -> OpenconfSearch:
    """Search the conformers of a minimum.

    Not thread-safe: one call at a time per process.

    Args:
        mol: All-atom molecule with ``NoImplicit`` on every atom, in eta's atom order. Its first
            conformer, if any, is openconf's input geometry. It is not modified.
        settings: Preset, seed and limits.

    Returns:
        The conformers in ``mol``'s atom order.

    Raises:
        ConformerInputError: ``mol`` breaks the input contract.
        OpenconfError: With a closed code.
    """
    _check_version()
    _check_input(mol)
    _check_sanitizes(mol)
    library = torsion_library(settings.torsion_supplement)
    return _search(
        mol,
        settings,
        lambda config: generate_conformers(
            mol, config=config, add_hs=False, torsion_library=library
        ),
    )


def search_from_pose(
    mol: Chem.Mol, frozen: Sequence[int], settings: OpenconfSettings
) -> OpenconfSearch:
    """Search around a pose while the ``frozen`` atoms keep their input coordinates exactly.

    Not thread-safe: one call at a time per process.

    Args:
        mol: As for :func:`search_minimum`, with the pose as its first conformer.
        frozen: Indices of the atoms that must not move.
        settings: Preset, seed and limits.

    Returns:
        The conformers in ``mol``'s atom order.

    Raises:
        ConformerInputError: ``mol`` breaks the input contract, has no conformer, or ``frozen``
            holds an index outside the molecule.
        OpenconfError: With a closed code.
    """
    _check_version()
    _check_input(mol)
    if mol.GetNumConformers() == 0:
        raise ConformerInputError("a pose search needs a conformer")
    outside = [i for i in frozen if not 0 <= i < mol.GetNumAtoms()]
    if outside:
        raise ConformerInputError(f"frozen atom indices outside the molecule: {outside}")
    _check_sanitizes(mol)
    atoms = sorted(set(frozen))
    library = torsion_library(settings.torsion_supplement)
    return _search(
        mol,
        settings,
        lambda config: generate_conformers_from_pose(
            mol, atoms, config=config, torsion_library=library
        ),
    )


def _new_atom(symbol: str) -> Chem.Atom:
    atom = Chem.Atom(symbol)
    atom.SetNoImplicit(True)
    return atom


def _determine(
    atoms: Sequence[int],
    state: MolecularState,
    wanted: set[frozenset[int]],
    charges: Sequence[int],
) -> "Chem.Mol | None":
    """Determine the bond orders of ``atoms`` as one molecule (local atom order ``atoms``).

    Returns the first charge's result whose connectivity equals ``wanted`` (local pairs), or
    ``None``. The result is Kekulised.
    """
    for charge in charges:
        mol = Chem.RWMol()
        conformer = Chem.Conformer(len(atoms))
        for local, atom in enumerate(atoms):
            mol.AddAtom(_new_atom(state.symbols[atom]))
            x, y, z = state.coordinates[atom]
            conformer.SetAtomPosition(local, Point3D(x, y, z))
        mol.AddConformer(conformer, assignId=True)
        try:
            with rdBase.BlockLogs():
                rdDetermineBonds.DetermineBonds(mol, charge=charge)
                _, found = _graph(mol)
                if found != wanted:
                    continue
                Chem.Kekulize(mol, clearAromaticFlags=True)
        except (RuntimeError, ValueError):
            continue
        return mol.GetMol()
    return None


def _closed_shell(ligand: Chem.Mol) -> list[int]:
    """Return the atoms of a determined ligand that sanitize without a radical electron."""
    probe = Chem.Mol(ligand)
    try:
        with rdBase.BlockLogs():
            Chem.SanitizeMol(probe)
    except (RuntimeError, ValueError):
        return []
    return [a.GetIdx() for a in probe.GetAtoms() if a.GetNumRadicalElectrons() == 0]


def _components(atoms: Sequence[int], bonds: set[frozenset[int]]) -> list[list[int]]:
    """Return the connected components of ``atoms`` under ``bonds``, each sorted."""
    left = set(atoms)
    neighbours: dict[int, set[int]] = {a: set() for a in atoms}
    for pair in bonds:
        i, j = sorted(pair)
        if i in left and j in left:
            neighbours[i].add(j)
            neighbours[j].add(i)
    components = []
    while left:
        stack = [min(left)]
        left.remove(stack[0])
        component = []
        while stack:
            atom = stack.pop()
            component.append(atom)
            for other in neighbours[atom] & left:
                left.remove(other)
                stack.append(other)
        components.append(sorted(component))
    return components


def build_openconf_mol(state: MolecularState, bonds: Sequence[tuple[int, int]]) -> Chem.Mol:
    """Build the all-atom RDKit molecule openconf searches, with ``state``'s geometry (C-1).

    The connectivity is exactly ``bonds``; nothing here perceives or changes it. A fragment
    without a metal gets its bond orders from ``DetermineBonds`` at charge 0. In a fragment with a
    metal, the metals are removed, each remaining ligand is determined on its own at charge 0,
    then +1, then -1 (the first whose connectivity equals ``bonds``). A bond from a ligand atom
    that is closed-shell in that ligand-only determination (sanitized on its own: no radical
    electron) to a metal is dative, ligand to metal; every other bond to a metal is single
    (v0.10.0, R10c), so a donor such as a phosphine gets no phantom radical. Every atom is
    ``NoImplicit``; the molecule is sanitized, and the bonded pairs are always ``bonds``.

    Args:
        state: The geometry, in eta's atom order.
        bonds: The perceived bonds as atom pairs.

    Returns:
        The sanitized molecule with one conformer.

    Raises:
        OpenconfError: ``openconf_ligand_bond_orders_failed`` if a fragment or ligand gets no
            bond orders with this connectivity; ``openconf_sanitize_failed`` if the result does
            not sanitize.
    """
    wanted = {frozenset(pair) for pair in bonds}
    metals = {i for i, s in enumerate(state.symbols) if ATOMIC_NUMBERS[s] in _METAL_Z}
    mol = Chem.RWMol()
    for symbol in state.symbols:
        mol.AddAtom(_new_atom(symbol))
    donors: set[int] = set()  # ligand atoms that are closed-shell in their ligand

    for fragment in _components(range(len(state.symbols)), wanted):
        has_metal = any(a in metals for a in fragment)
        if has_metal:
            parts = _components([a for a in fragment if a not in metals], wanted)
            charges: Sequence[int] = _LIGAND_CHARGES
        else:
            parts = [fragment]
            charges = (0,)
        for part in parts:
            local = {atom: k for k, atom in enumerate(part)}
            inside = {frozenset(local[a] for a in pair) for pair in wanted if pair <= local.keys()}
            determined = _determine(part, state, inside, charges)
            if determined is None:
                raise OpenconfError(
                    "openconf_ligand_bond_orders_failed",
                    f"atoms {part}: no bond orders at charge {list(charges)}",
                )
            if has_metal:
                donors.update(part[k] for k in _closed_shell(determined))
            # Formal charges are copied; radicals are not, because sanitizing assigns them from
            # the final valences (a ligand's open valence is filled by its bond to the metal).
            for k, atom in enumerate(part):
                charge = determined.GetAtomWithIdx(k).GetFormalCharge()
                mol.GetAtomWithIdx(atom).SetFormalCharge(charge)
            for bond in determined.GetBonds():
                mol.AddBond(
                    part[bond.GetBeginAtomIdx()],
                    part[bond.GetEndAtomIdx()],
                    bond.GetBondType(),
                )

    for pair in sorted(sorted(p) for p in wanted):
        metal_ends = [a for a in pair if a in metals]
        if not metal_ends:
            continue
        ligand_ends = [a for a in pair if a not in metals]
        if ligand_ends and ligand_ends[0] in donors:
            mol.AddBond(ligand_ends[0], metal_ends[0], Chem.BondType.DATIVE)  # donor -> metal
        else:
            mol.AddBond(pair[0], pair[1], Chem.BondType.SINGLE)

    conformer = Chem.Conformer(len(state.symbols))
    for atom, (x, y, z) in enumerate(state.coordinates):
        conformer.SetAtomPosition(atom, Point3D(x, y, z))
    mol.AddConformer(conformer, assignId=True)
    result = mol.GetMol()
    try:
        with rdBase.BlockLogs():
            Chem.SanitizeMol(result)
    except (RuntimeError, ValueError) as exc:
        raise OpenconfError("openconf_sanitize_failed", str(exc)) from exc
    return result
