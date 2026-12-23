"""eta's own structures: the searches, the judge and the records (v0.10.7, slice 04).

Usage, from the repository root, always through the host line (SR-2)::

    python3 tests/e2e/own_structures.py molecules --run DIR            # step 1, UMA
    python3 tests/e2e/own_structures.py relax --run DIR --ts NAME --try 1   # step 2, GFN2
    python3 tests/e2e/own_structures.py search --run DIR --ts NAME --try 1  # step 3, UMA, judged
    python3 tests/e2e/own_structures.py graft --run DIR --engine gfn2       # step 4
    python3 tests/e2e/own_structures.py records --run DIR              # step 6, CPU

The start structures are those of ``tests/e2e/data/structures/`` (slice 03). This script reads
them, ``RECIPE.md`` (the prose authority) and ``recipe.json``; it opens no structure of any paper
and no old fixture. Three parts, none of which looks at an old geometry or an old energy before a
structure is chosen:

* **the judge** (``RESULT_RULES``, ``judge_member``): whether one member of a TS ensemble counts
  (R15) and which one is the structure. The result rules live here once; RECIPE.md section 3
  holds the same rules as prose and a test matches them one to one;
* **the plans** (``render_plan``): one run plan per TS, one TS node and its reactants, with the
  ``levels`` block and the ensemble options of today's ``t5.uma`` and ``t3.uma`` plans;
* **the chain** (``write_record``): numbers and sha256s, no coordinate (R17).

Nothing here imports an engine until a driver step runs one.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import itertools
import json
import math
import os
import re
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
STRUCTURES = HERE / "data" / "structures"
RECIPE_MD = STRUCTURES / "RECIPE.md"
PLANS = HERE / "data" / "e2e9"
RECORDS = REPO / "docs" / "prd" / "v0.10.7" / "structures"
CANDIDATES = REPO / "tests" / "candidate_outputs" / "v0.10.7" / "structures"
M1_LISTS = HERE / "data" / "e2e5" / "m1_ts1a_n_to_ts1b_n.yaml"
"""The keep, delete and pair lists of the graft; its file names are not followed (slice 07)."""


def _load_seeds() -> Any:
    """``seeds.py`` of slice 03 (plain-float geometry helpers and the table), loaded by path."""
    cached = sys.modules.get("own_structure_seeds")
    if cached is not None:
        return cached
    spec = importlib.util.spec_from_file_location("own_structure_seeds", STRUCTURES / "seeds.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


seeds = _load_seeds()
RECIPE: dict[str, Any] = json.loads((STRUCTURES / "recipe.json").read_text())

Coords = list[tuple[float, float, float]]

TS_NAMES = (
    "TS1a_n",
    "TS1a_x",
    "TS1b_n",
    "TS1b_x",
    "TS3a",
    "TS4a",
    "O_13",
    "N_14_prime",
    "N_14",
    "N_Anti_12",
    "O_Anti_10",
    "O_Syn_11",
)
MOLECULE_NAMES = (
    "cyclopentadiene",
    "dimethoxybutadiene",
    "dimethyltetrazine",
    "bis_cf3_tetrazine",
    "cyclopropene",
    "cyclobutene",
    "proline_enamine",
    "dimethylamine_enamine",
    "nitrosobenzene",
    "P1a_n",
    "P1b_x",
)
REACTANTS: dict[str, tuple[str, str]] = {
    "TS1a_n": ("cyclopentadiene", "cyclopropene"),
    "TS1a_x": ("cyclopentadiene", "cyclopropene"),
    "TS1b_n": ("cyclopentadiene", "cyclobutene"),
    "TS1b_x": ("cyclopentadiene", "cyclobutene"),
    "TS3a": ("dimethyltetrazine", "cyclopropene"),
    "TS4a": ("bis_cf3_tetrazine", "cyclopropene"),
    "O_13": ("dimethylamine_enamine", "nitrosobenzene"),
    "N_14_prime": ("dimethylamine_enamine", "nitrosobenzene"),
    "N_14": ("dimethylamine_enamine", "nitrosobenzene"),
    "N_Anti_12": ("proline_enamine", "nitrosobenzene"),
    "O_Anti_10": ("proline_enamine", "nitrosobenzene"),
    "O_Syn_11": ("proline_enamine", "nitrosobenzene"),
}
"""The two molecules each TS is measured against (the plan's reactants, from step 1)."""

PROLINE_PROTON: dict[str, tuple[int, int, int]] = {
    "N_Anti_12": (4, 3, 11),
    "O_Anti_10": (18, 20, 17),
    "O_Syn_11": (20, 19, 17),
}
"""``allowed_h_moves`` of the three proline TSs: ``[H, starts on, may move to]`` (RECIPE.md 3)."""
PROTON_LIMIT_ANGSTROM = 2.2
"""The acid proton may be at most this far from its other atom (R15, fixed before any search)."""
MIRRORED = ("O_13", "N_14_prime", "N_14")
"""A result on the other face is the same TS: reflected through the xy plane, then judged."""

MUST_STOP = (
    "TS1a_n",
    "TS1a_x",
    "TS1b_n",
    "TS1b_x",
    "TS3a",
    "TS4a",
    "O_13",
    "N_14_prime",
    "N_Anti_12",
)
EXPECTED_MISS = ("O_Anti_10", "O_Syn_11")
DROPPED_ON_MISS = ("N_14",)
"""What two misses mean (R16): the lead is asked; "no TS found"; the row is dropped."""

GRAFT_CORE = (1, 2, 3, 5)
GRAFT_MAXITER = 200
GFN2_UMA_RESERVATION_MB = {"gfn2": 4096, "uma": 14336}

# --- the result rules of the recipe ("What a search result must meet") ---------------------------


def _closer(c: Coords, atoms: list[int], near: list[int], far: list[int]) -> bool:
    here = seeds.centroid(c, atoms)
    return bool(
        seeds.dist(here, seeds.centroid(c, near)) < seeds.dist(here, seeds.centroid(c, far))
    )


def _t(c: Coords, *atoms: int) -> float:
    return float(seeds.torsion(c, *atoms))


RESULT_RULES: dict[str, Callable[[Coords], bool]] = {
    "TS1a_n": lambda c: _closer(c, [7], [0, 4], [6]),
    "TS1a_x": lambda c: _closer(c, [7], [6], [0, 4]),
    "TS1b_n": lambda c: _closer(c, [7, 8], [0, 4], [6]),
    "TS1b_x": lambda c: _closer(c, [7, 8], [6], [0, 4]),
    "TS3a": lambda c: _closer(c, [8], [4, 5], [1, 2]),
    "TS4a": lambda c: _closer(c, [8], [4, 5], [1, 2]),
    "O_13": lambda c: _t(c, 0, 9, 11, 13) > 0,
    "N_14_prime": lambda c: (
        _t(c, 0, 1, 2, 4) > 0 and abs(_t(c, 1, 2, 4, 5)) < abs(_t(c, 1, 2, 4, 11))
    ),
    "N_14": lambda c: _t(c, 0, 1, 2, 4) > 0 and abs(_t(c, 1, 2, 4, 5)) > abs(_t(c, 1, 2, 4, 11)),
    "N_Anti_12": lambda c: abs(_t(c, 0, 6, 7, 8)) > 90 and _t(c, 6, 7, 8, 10) < 0,
    "O_Anti_10": lambda c: abs(_t(c, 4, 3, 2, 1)) > 90 and _t(c, 3, 2, 1, 19) < 0,
    "O_Syn_11": lambda c: abs(_t(c, 7, 3, 2, 1)) < 90 and _t(c, 3, 2, 1, 18) > 0,
}
"""One rule per TS, written once. RECIPE.md section 3 is the prose of the same rules."""


def recipe_md_rule_names(text: str | None = None) -> list[str]:
    """The TS names of the table "What a search result must meet" in RECIPE.md, in order.

    A row that names two TSs (``TS3a``, ``TS4a``) gives both. A name that appears in two rows
    appears twice, so a test sees the duplicate.
    """
    body = RECIPE_MD.read_text() if text is None else text
    start = body.index("### What a search result must meet")
    section = body[start:].split("\n- ", 1)[0]
    names: list[str] = []
    for line in section.splitlines():
        if not line.startswith("| `"):
            continue
        first = line.split("|")[1]
        names += re.findall(r"`([A-Za-z0-9_]+)`", first)
    return names


# --- small helpers -------------------------------------------------------------------------------


def sha256_bytes(data: bytes) -> str:
    """The sha256 of ``data``."""
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    """The sha256 of a file's bytes."""
    return sha256_bytes(path.read_bytes())


def canonical(value: Any) -> bytes:
    """Sorted-key compact JSON, the form a plan digest is taken of."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str).encode()


def reflect(coords: Sequence[Sequence[float]]) -> Coords:
    """Reflect through the xy plane (``z`` becomes ``-z``)."""
    return [(float(x), float(y), -float(z)) for x, y, z in coords]


def _as_coords(rows: Any) -> Coords:
    return [(float(x), float(y), float(z)) for x, y, z in rows]


def forming_pairs(name: str) -> list[tuple[int, int]]:
    """The forming bonds of a TS: the distance rows of the recipe that don't hold the acid H.

    Liu's six hold two forming pairs, Cheong's one; the proline TSs' hydrogen bond (1.6 A) is
    a row of the table too, and is not a forming bond.
    """
    entry = RECIPE["starts"][name]
    acid = PROLINE_PROTON.get(name, (None,))[0]
    return [(int(r[0]), int(r[1])) for r in entry["distances"] if acid not in (r[0], r[1])]


def held_atoms(name: str) -> list[int]:
    """The atoms held in the GFN2 step and the constrained core of the plan."""
    return [int(i) for i in RECIPE["starts"][name]["held"]]


def start_path(name: str, label: str) -> Path:
    """The committed start file of ``name`` (``start1``, ``start2`` or ``start``)."""
    return STRUCTURES / "starts" / seeds.file_of(name, label)


def read_start(name: str, label: str) -> tuple[list[str], Coords]:
    """Symbols and coordinates of one committed start."""
    symbols, coords = seeds.read_xyz(start_path(name, label))
    return symbols, _as_coords(coords)


def write_xyz(path: Path, symbols: Sequence[str], coords: Coords, comment: str) -> str:
    """Write an XYZ file in the format of the starts and return its sha256."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = seeds.xyz_text(list(symbols), coords, comment)
    path.write_text(text)
    return sha256_bytes(text.encode())


# --- the judge (R15) ----------------------------------------------------------------------------


@dataclass
class Member:
    """One member of a TS ensemble, as the judge sees it.

    Attributes:
        index: Member index in its ensemble.
        source: ``seed``, ``fragment_embed:<k>`` or ``perturb:<k>``.
        g_hartree: Free energy (Eh).
        symbols: Element symbols, in the template's labels.
        coords: Coordinates (A), in the template's labels.
        mode: The lowest imaginary mode (N x 3), or ``None`` when the row has none.
        frequency_cm1: Its frequency.
        n_imaginary: How many imaginary modes the row has.
        gates_passed: eta's own gates passed (the member is in the ensemble and validated).
        forming_stretch_overlap: Overlap of the mode with the forming stretch, if recorded.
    """

    index: int
    source: str
    g_hartree: float
    symbols: list[str]
    coords: Coords
    mode: list[list[float]] | None
    frequency_cm1: float | None
    n_imaginary: int
    gates_passed: bool
    forming_stretch_overlap: float | None = None


@dataclass
class Verdict:
    """What the judge says of one member (the row of the record; no coordinate)."""

    index: int
    source: str
    g_hartree: float
    counts: bool
    reasons: list[str]
    frequency_cm1: float | None
    n_imaginary: int
    forming_stretch_overlap: float | None
    forming_distances: list[float]
    proton: dict[str, Any] | None
    reflected: bool
    renamed: list[list[int]]
    coords: Coords = field(default_factory=list, repr=False)
    mode: list[list[float]] | None = field(default=None, repr=False)

    def row(self) -> dict[str, Any]:
        """The record row: numbers and reasons only."""
        return {
            "index": self.index,
            "source": self.source,
            "G_hartree": self.g_hartree,
            "counts": self.counts,
            "failed": self.reasons,
            "frequency_cm1": self.frequency_cm1,
            "n_imaginary": self.n_imaginary,
            "forming_stretch_overlap": self.forming_stretch_overlap,
            "forming_distances_angstrom": self.forming_distances,
            "proton": self.proton,
            "reflected_through_xy": self.reflected,
            "renamed_h_pairs": self.renamed,
        }


def _perceived(symbols: Sequence[str], coords: Coords) -> list[tuple[int, int]]:
    from eta_rxncat.core import MolecularState
    from eta_rxncat.mapping import perceive_bonds

    state = MolecularState(
        symbols=list(symbols),
        coordinates=[list(c) for c in coords],
        charge=0,
        spin_multiplicity=1,
    )
    return [(int(i), int(j)) for i, j in perceive_bonds(state)]


def _smiles_bonds(name: str) -> list[tuple[int, int]]:
    mol = seeds.parse(RECIPE["starts"][name]["smiles"])
    return [(b.GetBeginAtomIdx(), b.GetEndAtomIdx()) for b in mol.GetBonds()]


def rename_to_rules(name: str, coords: Coords) -> tuple[Coords, list[list[int]]] | None:
    """Liu's TSs: the names of the CH2 hydrogens that make every rule of the table hold.

    The ``sign`` and ``nearer`` rules are checked again on the result; when only one of them fails
    the numbering is wrong and not the chemistry. The first combination of swaps (none first) that
    meets every ``sign`` and ``nearer`` rule of the table is returned with the swapped pairs, or
    ``None``. The ``closer`` rule is the result rule and is judged before this.
    """
    entry = RECIPE["starts"][name]
    rules = [r for r in entry["rules"] if r[0] in ("sign", "nearer")]
    groups = [tuple(p) for p in entry["ch2"]]
    for flags in itertools.product((False, True), repeat=len(groups)):
        named = list(coords)
        pairs: list[list[int]] = []
        for (a, b), swapped in zip(groups, flags, strict=True):
            if swapped:
                named[a], named[b] = named[b], named[a]
                pairs.append([a, b])
        if all(seeds.rule_holds(r, named) for r in rules):
            return named, pairs
    return None


def _swap_mode(mode: list[list[float]] | None, pairs: list[list[int]]) -> list[list[float]] | None:
    if mode is None:
        return None
    swapped = [list(row) for row in mode]
    for a, b in pairs:
        swapped[a], swapped[b] = swapped[b], swapped[a]
    return swapped


def judge_member(name: str, member: Member) -> Verdict:
    """Whether one member counts (R15) and why not.

    1. eta's own gates passed: the member is validated with one imaginary mode.
    2. The bonds are those of the SMILES, by eta's identity check, forming bonds left out (and,
       for a proline TS, its declared proton move).
    3. The recipe's rule for this TS holds. ``O_13``, ``N_14_prime`` and ``N_14`` may be
       reflected through the xy plane first, the mode with them; the verdict says so. For Liu's
       TSs the ``sign`` and ``nearer`` rules are re-checked and, if only they fail, the two
       H names are swapped (and recorded).
    4. Proline TSs: the acid proton is bonded to one of its two atoms and at most 2.2 A from the
       other.
    """
    from eta_rxncat.orchestrator.topology_audit import identity_check

    coords: Coords = _as_coords(member.coords)
    mode = member.mode
    reasons: list[str] = []
    reflected = False
    renamed: list[list[int]] = []
    if not member.gates_passed:
        reasons.append("eta_gates")
    if member.n_imaginary != 1 or mode is None:
        reasons.append("imaginary_modes")
    if not member.symbols or not member.coords:
        return Verdict(
            index=member.index,
            source=member.source,
            g_hartree=member.g_hartree,
            counts=False,
            reasons=[*reasons, "no_structure"],
            frequency_cm1=member.frequency_cm1,
            n_imaginary=member.n_imaginary,
            forming_stretch_overlap=member.forming_stretch_overlap,
            forming_distances=[],
            proton=None,
            reflected=False,
            renamed=[],
        )

    rule = RESULT_RULES[name]
    if not rule(coords) and name in MIRRORED:
        mirrored = reflect(coords)
        if rule(mirrored):
            coords, reflected = mirrored, True
            mode = None if mode is None else [[x, y, -z] for x, y, z in mode]
    if not rule(coords):
        reasons.append("result_rule")
    elif RECIPE["starts"][name]["paper"] == "Liu2013":
        fixed = rename_to_rules(name, coords)
        if fixed is None:
            reasons.append("sign_or_nearer_rule")
        else:
            coords, renamed = fixed
            mode = _swap_mode(mode, renamed)

    pairs = forming_pairs(name)
    triple = PROLINE_PROTON.get(name)
    proton: dict[str, Any] | None = None
    verdict = identity_check(
        member.symbols,
        _smiles_bonds(name),
        _perceived(member.symbols, coords),
        found_xyz=coords,
        forming=pairs,
        allowed_h_moves=[triple] if triple else (),
    )
    if not verdict.passed:
        reasons.append(f"identity:{verdict.reason}")
    if triple is not None:
        h, here, there = triple
        d_here = seeds.dist(coords[h], coords[here])
        d_there = seeds.dist(coords[h], coords[there])
        holder, other = (here, there) if d_here <= d_there else (there, here)
        d_other = max(d_here, d_there)
        proton = {
            "h": h,
            "starts_on": here,
            "may_move_to": there,
            "bonded_to": holder,
            "distance_to_other_angstrom": d_other,
            "other": other,
            "limit_angstrom": PROTON_LIMIT_ANGSTROM,
        }
        if d_other > PROTON_LIMIT_ANGSTROM:
            reasons.append("proton_over_2.2")
    return Verdict(
        index=member.index,
        source=member.source,
        g_hartree=member.g_hartree,
        counts=not reasons,
        reasons=reasons,
        frequency_cm1=member.frequency_cm1,
        n_imaginary=member.n_imaginary,
        forming_stretch_overlap=member.forming_stretch_overlap,
        forming_distances=[float(seeds.dist(coords[i], coords[j])) for i, j in pairs],
        proton=proton,
        reflected=reflected,
        renamed=renamed,
        coords=coords,
        mode=mode,
    )


def judge_try(name: str, members: Sequence[Member]) -> tuple[list[Verdict], Verdict | None]:
    """Judge every member of one try; the structure is the lowest free energy that counts (F4)."""
    verdicts = [judge_member(name, m) for m in members]
    counting = [v for v in verdicts if v.counts]
    chosen = min(counting, key=lambda v: (v.g_hartree, v.index)) if counting else None
    return verdicts, chosen


def next_step(name: str, tries: Sequence[str]) -> str:
    """What follows the tries so far; ``tries`` holds ``found``, ``miss`` or ``engine_failure``.

    A miss is a run in which no member counts. An engine failure is not a miss (SR-2, SR-8):
    the same try is run again. After two misses (R16): ``stop`` for the nine, ``no_ts_found`` for
    ``O_Anti_10`` and ``O_Syn_11``, ``dropped`` for ``N_14``.
    """
    if "found" in tries:
        return "done"
    if tries and tries[-1] == "engine_failure":
        return "rerun_same_try"
    misses = sum(1 for t in tries if t == "miss")
    if misses == 0:
        return "first_try"
    if misses == 1:
        return "second_try"
    if name in EXPECTED_MISS:
        return "no_ts_found"
    if name in DROPPED_ON_MISS:
        return "dropped"
    return "stop"


# --- the molecules (step 1) ----------------------------------------------------------------------


def molecule_problems(
    name: str, coords: Coords, frequencies_cm1: Sequence[float], imag_tol_cm1: float = 0.0
) -> list[str]:
    """The four conditions of a molecule (F10); an empty list means it counts.

    1. no imaginary mode; 2. the bonds and the stereochemistry of the SMILES; 3. P1a_n and P1b_x
    still meet their ``closer`` rule; 4. the named torsions have not moved to another conformer:
    a target of 90 degrees or more in size stays above 90, the others below.
    """
    entry = RECIPE["starts"][name]
    mol = seeds.parse(entry["smiles"])
    problems: list[str] = []
    if any(f < -abs(imag_tol_cm1) for f in frequencies_cm1):
        problems.append("imaginary_mode")
    problems += list(seeds.perceived_bond_problems(mol, coords, []))
    problems += list(seeds.stereo_problems(mol, coords))
    for rule in entry["rules"]:
        if rule[0] == "closer" and not seeds.rule_holds(rule, coords):
            problems.append("closer_rule")
        if rule[0] == "torsion":
            value = abs(seeds.torsion(coords, *rule[1]))
            far = abs(rule[2]) >= 90
            if (far and value <= 90) or (not far and value >= 90):
                problems.append(f"torsion_{'-'.join(str(a) for a in rule[1])}")
    return problems


def rotate_group(
    name: str, coords: Coords, mode: Sequence[Sequence[float]], degrees: float = 60.0
) -> Coords:
    """Turn the methyl, CF3 or methoxy group that moves most in ``mode`` by ``degrees``.

    Each single bond whose far side is CH3, CF3 or OCH3 is a candidate; the one whose atoms move
    most in the imaginary mode is turned about that bond. The rest does not move.
    """
    mol = seeds.parse(RECIPE["starts"][name]["smiles"])
    best: tuple[float, int, int, list[int]] | None = None
    for bond in mol.GetBonds():
        if bond.GetBondTypeAsDouble() != 1.0 or bond.IsInRing():
            continue
        for a, b in ((bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()),) + (
            (bond.GetEndAtomIdx(), bond.GetBeginAtomIdx()),
        ):
            far = _far_side(mol, a, b)
            if far is None:
                continue
            motion = float(sum(sum(v * v for v in mode[i]) for i in far))
            if best is None or motion > best[0]:
                best = (motion, a, b, far)
    if best is None:
        raise ValueError(f"{name}: no methyl, CF3 or methoxy group to turn")
    _, a, b, far = best
    axis = seeds.unit(seeds.sub(coords[b], coords[a]))
    out = list(coords)
    for i in far:
        out[i] = seeds.rotate(coords[i], coords[b], axis, math.radians(degrees))
    return out


def _far_side(mol: Any, a: int, b: int) -> list[int] | None:
    """The atoms beyond bond a-b when they are CH3, CF3 or OCH3 (rooted at ``b``), else None."""
    seen = {a, b}
    stack = [b]
    while stack:
        here = stack.pop()
        for nb in mol.GetAtomWithIdx(here).GetNeighbors():
            if nb.GetIdx() not in seen:
                seen.add(nb.GetIdx())
                stack.append(nb.GetIdx())
    side = sorted(seen - {a})
    symbols = sorted(mol.GetAtomWithIdx(i).GetSymbol() for i in side)
    if symbols in (["C", "H", "H", "H"], ["C", "F", "F", "F"], ["C", "H", "H", "H", "O"]):
        return side
    return None


# --- the plans (step 3) --------------------------------------------------------------------------


@dataclass(frozen=True)
class Settings:
    """What today's ``t5.uma`` and ``t3.uma`` plans share, read as data (no structure is built)."""

    levels: list[dict[str, Any]]
    opt_level_ids: list[str]
    ensemble_options: dict[str, Any]
    ts_fallback_bool: bool
    thermo: dict[str, Any]
    conformer_options: dict[str, dict[str, Any]]
    gfn2_level: dict[str, Any]


def _plan_yaml(stem: str) -> dict[str, Any]:
    loaded = yaml.safe_load((PLANS / f"{stem}.plan.yaml").read_text())
    assert isinstance(loaded, dict)
    return loaded


def load_settings() -> Settings:
    """The ``levels`` block and the ensemble options of ``t5.uma``, equal to those of ``t3.uma``.

    Raises:
        ValueError: The two plans differ in a setting this run takes from them.
    """
    t5, t3 = _plan_yaml("t5.uma"), _plan_yaml("t3.uma")
    for key in ("levels", "opt_level_ids", "ensemble_options", "ts_fallback_bool"):
        if t5[key] != t3[key]:
            raise ValueError(f"t5.uma and t3.uma differ in {key}")
    conformer: dict[str, dict[str, Any]] = {}
    for plan in (t3, t5):
        for binding in plan["species"]:
            conformer.setdefault(binding["node_id"], dict(binding["conformer_options"]))
    gfn2 = _plan_yaml("t5.gfn2")["levels"][0]
    return Settings(
        levels=t5["levels"],
        opt_level_ids=t5["opt_level_ids"],
        ensemble_options=t5["ensemble_options"],
        ts_fallback_bool=t5["ts_fallback_bool"],
        thermo=t5["graph"]["thermo"],
        conformer_options=conformer,
        gfn2_level=gfn2,
    )


def plain_smiles(name: str) -> str:
    """The plain SMILES of a molecule (no H, no labels), whose ``AddHs`` order a plan needs."""
    from rdkit import Chem

    mol = seeds.parse(RECIPE["starts"][name]["smiles"])
    return str(Chem.MolToSmiles(Chem.RemoveHs(mol)))


def addhs_order(name: str, coords: Coords) -> tuple[list[str], Coords]:
    """The molecule's atoms in the ``AddHs(plain SMILES)`` order a SMILES species binding needs.

    Names the same atoms by another order; the geometry is the one given.
    """
    from rdkit import Chem

    ours = seeds.parse(RECIPE["starts"][name]["smiles"])
    ref = Chem.AddHs(Chem.MolFromSmiles(plain_smiles(name)))
    match = ours.GetSubstructMatch(ref)
    if len(match) != ref.GetNumAtoms():
        raise ValueError(f"{name}: no match onto AddHs(plain SMILES)")
    symbols = [ref.GetAtomWithIdx(i).GetSymbol() for i in range(ref.GetNumAtoms())]
    return symbols, [coords[match[i]] for i in range(len(match))]


def _state(symbols: Sequence[str], coords: Coords, active: Sequence[int] = ()) -> Any:
    from eta_rxncat.core import MolecularState

    return MolecularState(
        symbols=list(symbols),
        coordinates=[list(c) for c in coords],
        charge=0,
        spin_multiplicity=1,
        active_atom_indices=list(active),
    )


def render_plan(
    name: str,
    ts_start: tuple[Sequence[str], Coords],
    molecules: Mapping[str, tuple[Sequence[str], Coords]],
    settings: Settings | None = None,
) -> Any:
    """The run plan of one TS (step 3): one TS node, its two reactants, today's settings.

    ``ts_start`` is step 2's result and ``molecules`` step 1's, each in the recipe's atom order.
    The template carries the forming bonds and the held atoms of the recipe as ``constrained_core``;
    ``expected_face`` stays empty (the recipe's rule judges the face). The three proline TSs also
    declare ``allowed_h_moves`` and the plan has no candidate, so ``seed_checks`` stays off. No
    limit, window or threshold is set.
    """
    from eta_rxncat.core import (
        Component,
        ReactionGraph,
        ReactionNode,
        RunPlan,
        TemplateGeometry,
        TSBinding,
        TSEnsembleOptions,
        TSTemplateBinding,
    )
    from eta_rxncat.core.run_plan_models import SpeciesBinding

    cfg = settings or load_settings()
    nodes = []
    species = []
    for reactant in REACTANTS[name]:
        symbols, coords = addhs_order(reactant, _as_coords(molecules[reactant][1]))
        state = _state(symbols, coords)
        nodes.append(
            ReactionNode(
                id=reactant,
                label=reactant,
                kind="reactant",
                priority=1,
                templates=[
                    TemplateGeometry(id="t1", rank=1, components=[Component(state=state, count=1)])
                ],
            )
        )
        species.append(
            SpeciesBinding(
                node_id=reactant,
                template_id="t1",
                component_index=0,
                smiles=plain_smiles(reactant),
                seed_geometries=[state],
                conformer_options=cfg.conformer_options.get(reactant, {"n_embed": 10, "seed": 42}),
            )
        )
    ts_state = _state(ts_start[0], _as_coords(ts_start[1]))
    nodes.append(
        ReactionNode(
            id=name,
            label=name,
            kind="transition_state",
            priority=1,
            templates=[
                TemplateGeometry(id=name, rank=1, components=[Component(state=ts_state, count=1)])
            ],
        )
    )
    triple = PROLINE_PROTON.get(name)
    binding = TSTemplateBinding(
        template_id=name,
        forming_bonds=[(i, j) for i, j in forming_pairs(name)],
        constrained_core=held_atoms(name),
        expected_face=None,
        orientation_centers=[],
        allowed_h_moves=[triple] if triple else [],
    )
    return RunPlan(
        schema_version=1,
        graph=ReactionGraph(
            schema_version=1, name=f"own_structures__{name}", nodes=nodes, thermo=cfg.thermo
        ),
        levels=cfg.levels,
        opt_level_ids=cfg.opt_level_ids,
        species=species,
        ts=[TSBinding(node_id=name, templates=[binding], reactant_node_ids=list(REACTANTS[name]))],
        ensemble_options=TSEnsembleOptions(**cfg.ensemble_options),
        ts_fallback_bool=cfg.ts_fallback_bool,
        selectivity_kind=None,
    )


def plan_digest(plan: Any) -> str:
    """The digest the run record names as ``plan_sha256``."""
    return sha256_bytes(canonical(plan.model_dump(mode="json")))


# --- reading a search back (step 3) ---------------------------------------------------------------


def members_from_review(
    record: Any, review: Sequence[Mapping[str, Any]], run_dir: Path
) -> list[Member]:
    """The members of the TS ensemble in ``record``, with their review files read back.

    ``review`` is the list ``five_tier.ts_review`` returns (and writes as ``ts_review.json``): a
    member without a mode file is listed with ``mode=None``, never skipped.
    """
    by_index = {e["member_index"]: e for e in review}
    members: list[Member] = []
    for unit in record.ts_units:
        if unit.ensemble is None:
            continue
        for m in unit.ensemble.members:
            entry = by_index.get(m.index, {})
            symbols: list[str] = []
            coords: Coords = []
            mode: list[list[float]] | None = None
            if entry.get("status") == "ok":
                data = json.loads((run_dir / entry["mode_file"]).read_text())
                symbols = list(data["symbols"])
                coords = _as_coords(data["coordinates_angstrom"])
                mode = [list(map(float, r)) for r in data["imaginary_mode_max_atom_normalised"]]
            members.append(
                Member(
                    index=m.index,
                    source=m.source,
                    g_hartree=float(m.G_hartree),
                    symbols=symbols,
                    coords=coords,
                    mode=mode,
                    frequency_cm1=entry.get("imaginary_frequency_cm1"),
                    n_imaginary=int(entry.get("n_imaginary", 0)),
                    gates_passed=bool(m.validation_passed_bool),
                    forming_stretch_overlap=(
                        None
                        if m.forming_stretch_overlap is None
                        else float(m.forming_stretch_overlap)
                    ),
                )
            )
    return members


# --- the records (R17): numbers and sha256s, no geometry -----------------------------------------


def assert_no_geometry(value: Any, path: str = "record") -> None:
    """Refuse a record that holds a coordinate: a ``coordinates`` key or a list of xyz triples."""
    if isinstance(value, Mapping):
        for key, item in value.items():
            if "coordinate" in str(key).lower() or str(key).lower() in {"xyz", "geometry"}:
                raise ValueError(f"{path}.{key}: a record holds no coordinate")
            assert_no_geometry(item, f"{path}.{key}")
    elif isinstance(value, list | tuple):
        triples = [
            isinstance(v, list | tuple) and len(v) == 3 and all(isinstance(x, float) for x in v)
            for v in value
        ]
        if len(value) >= 3 and all(triples):
            raise ValueError(f"{path}: a list of xyz triples")
        for k, item in enumerate(value):
            assert_no_geometry(item, f"{path}[{k}]")


def write_record(directory: Path, name: str, record: Mapping[str, Any]) -> Path:
    """Write ``<directory>/<name>.json`` (sorted, indented); no coordinate may be in it."""
    assert_no_geometry(record)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{name}.json"
    path.write_text(json.dumps(record, sort_keys=True, indent=1) + "\n", encoding="utf-8")
    return path


def sums_text(files: Mapping[str, Path]) -> str:
    """A ``SHA256SUMS`` listing (``sha256sum`` format) of named files."""
    return "".join(f"{sha256_file(p)}  {n}\n" for n, p in sorted(files.items()))


# --- drivers: the engine steps (run only through the host line) ----------------------------------


def _engine(level: Mapping[str, Any]) -> Any:
    from eta_rxncat.core import StageConfig
    from eta_rxncat.orchestrator.species import build_engine

    return build_engine(
        StageConfig.model_validate(level["engine_stage"]), dict(level.get("engine_runtime", {}))
    )


def _uma_level(cfg: Settings) -> Mapping[str, Any]:
    return cfg.levels[0]


def versions() -> dict[str, str]:
    """The versions of eta and its main libraries, for the record."""
    import importlib.metadata as md

    out = {"python": sys.version.split()[0]}
    for package in ("eta-rxncat", "geometric", "fairchem-core", "torch", "rdkit", "numpy"):
        try:
            out[package] = md.version(package)
        except md.PackageNotFoundError:
            out[package] = "unknown"
    return out


def _check_cuda() -> None:
    """Exit 3 when CUDA is not usable: a long UMA run must not start on a broken device."""
    import torch

    if not torch.cuda.is_available():
        print("cuda: not available", file=sys.stderr)
        raise SystemExit(3)
    torch.zeros(1, device="cuda")


def relax_molecule(name: str, run: Path, cfg: Settings) -> dict[str, Any]:
    """Step 1 for one molecule: optimise on UMA, frequencies, the four conditions.

    With an imaginary mode, the group that moves is turned by 60 degrees and the molecule is
    relaxed once more; if that fails the record says so and the step stops (exit by the caller).
    """
    from eta_rxncat.core import ThermoAnalysisOptions
    from eta_rxncat.optimize import GeometricOptimizer
    from eta_rxncat.thermo.modes import normal_modes

    engine = _engine(_uma_level(cfg))
    optimizer = GeometricOptimizer()
    symbols, coords = read_start(name, "start")
    analysis = ThermoAnalysisOptions()
    attempts: list[dict[str, Any]] = []
    current = coords
    for attempt in (1, 2):
        started = time.monotonic()
        result = optimizer.minimize(_state(symbols, current), engine)
        final = _as_coords(result.final_state.coordinates)
        hessian = engine.evaluate(result.final_state, forces=False, hessian=True)
        modes = normal_modes(
            symbols,
            final,
            hessian.hessian_hartree_per_bohr2,
            analysis=analysis,
        )
        freqs = [float(f) for f in modes.frequencies_cm1]
        problems = molecule_problems(name, final, freqs, analysis.imag_tol_cm1)
        attempts.append(
            {
                "attempt": attempt,
                "n_steps": result.n_steps,
                "energy_hartree": float(result.final_energy_hartree),
                "lowest_frequency_cm1": min(freqs),
                "n_imaginary": sum(1 for f in freqs if f < -analysis.imag_tol_cm1),
                "problems": problems,
                "wall_s": time.monotonic() - started,
            }
        )
        current = final
        if not problems:
            break
        if attempt == 1 and problems == ["imaginary_mode"]:
            imaginary = min(range(len(freqs)), key=lambda k: freqs[k])
            vector = np.asarray(modes.modes_cartesian[:, imaginary], dtype=float).reshape(-1, 3)
            current = rotate_group(name, final, vector.tolist())
            attempts[-1]["turned_group_60_degrees"] = True
            continue
        break
    ok = not attempts[-1]["problems"]
    out = run / "molecules" / f"{name}.relaxed.xyz"
    comment = f"{name} relaxed on UMA by own_structures.py"
    digest = write_xyz(out, symbols, current, comment)
    return {
        "name": name,
        "kind": "molecule",
        "counts": ok,
        "start_sha256": sha256_file(start_path(name, "start")),
        "relaxed_sha256": digest,
        "attempts": attempts,
        "engine": {"level": _uma_level(cfg)["id"], "versions": versions()},
    }


def turn_other_methyl(
    name: str, start: Coords, current: Coords, degrees: float = 60.0
) -> tuple[Coords, int, list[float]]:
    """Turn the methyl that the first remedy did not turn (lead ruling 12-21 07:16Z, option B).

    The first remedy turned the methyl that moves in the mode; the other one is found by how far
    each methyl's first H has moved about its C-ring bond from ``start`` to ``current``: the group
    that moved less is turned by ``degrees``. Returns the new coordinates, the methyl carbon that
    was turned and the two measured turns (degrees, in the order of the groups found).
    """
    mol = seeds.parse(RECIPE["starts"][name]["smiles"])
    groups: list[tuple[int, int, int, list[int]]] = []
    for bond in mol.GetBonds():
        if bond.GetBondTypeAsDouble() != 1.0 or bond.IsInRing():
            continue
        for a, b in (
            (bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()),
            (bond.GetEndAtomIdx(), bond.GetBeginAtomIdx()),
        ):
            far = _far_side(mol, a, b)
            if far is not None and mol.GetAtomWithIdx(b).GetSymbol() == "C" and len(far) == 4:
                q = next(
                    n.GetIdx() for n in mol.GetAtomWithIdx(a).GetNeighbors() if n.GetIdx() != b
                )
                groups.append((a, b, q, far))
    if len(groups) != 2:
        raise ValueError(f"{name}: expected two methyl groups, found {len(groups)}")
    moved = []
    for a, b, q, far in groups:
        h = next(i for i in far if i != b)
        moved.append(
            abs(seeds.wrap(seeds.torsion(current, q, a, b, h) - seeds.torsion(start, q, a, b, h)))
        )
    a, b, _, far = groups[0] if moved[0] <= moved[1] else groups[1]
    axis = seeds.unit(seeds.sub(current[b], current[a]))
    out = list(current)
    for i in far:
        out[i] = seeds.rotate(current[i], current[b], axis, math.radians(degrees))
    return out, b, moved


def relax_other_methyl(name: str, run: Path, cfg: Settings) -> dict[str, Any]:
    """The lead's extra remedy for a molecule with an imaginary mode left: turn the other methyl.

    Runs after ``relax_molecule`` stopped (record and relaxed file exist). One more optimisation,
    frequencies and the four conditions, same settings; the attempt is appended to the record.
    """
    from eta_rxncat.core import ThermoAnalysisOptions
    from eta_rxncat.optimize import GeometricOptimizer
    from eta_rxncat.thermo.modes import normal_modes

    record = json.loads((run / "molecules" / f"{name}.json").read_text())
    symbols, start = read_start(name, "start")
    _, current_raw = seeds.read_xyz(run / "molecules" / f"{name}.relaxed.xyz")
    turned, root, moved = turn_other_methyl(name, start, _as_coords(current_raw))
    engine = _engine(_uma_level(cfg))
    analysis = ThermoAnalysisOptions()
    started = time.monotonic()
    result = GeometricOptimizer().minimize(_state(symbols, turned), engine)
    final = _as_coords(result.final_state.coordinates)
    hessian = engine.evaluate(result.final_state, forces=False, hessian=True)
    modes = normal_modes(symbols, final, hessian.hessian_hartree_per_bohr2, analysis=analysis)
    freqs = [float(f) for f in modes.frequencies_cm1]
    problems = molecule_problems(name, final, freqs, analysis.imag_tol_cm1)
    record["attempts"].append(
        {
            "attempt": len(record["attempts"]) + 1,
            "n_steps": result.n_steps,
            "energy_hartree": float(result.final_energy_hartree),
            "lowest_frequency_cm1": min(freqs),
            "n_imaginary": sum(1 for f in freqs if f < -analysis.imag_tol_cm1),
            "problems": problems,
            "turned_other_methyl_60_degrees": True,
            "methyl_carbon_turned": root,
            "first_h_turn_of_each_methyl_degrees": moved,
            "lead_ruling": "12-21 07:16Z, option B, after the failure",
            "wall_s": time.monotonic() - started,
        }
    )
    record["counts"] = not problems
    record["relaxed_sha256"] = write_xyz(
        run / "molecules" / f"{name}.relaxed.xyz",
        symbols,
        final,
        f"{name} relaxed on UMA by own_structures.py",
    )
    return record


def relax_start(name: str, label: str, run: Path, cfg: Settings) -> dict[str, Any]:
    """Step 2: relax one TS start on GFN2 with the held atoms frozen."""
    from eta_rxncat.mapping import relax_constrained_core
    from eta_rxncat.optimize import GeometricOptimizer

    symbols, coords = read_start(name, label)
    engine = _engine(cfg.gfn2_level)
    started = time.monotonic()
    result = relax_constrained_core(
        _state(symbols, coords), engine, GeometricOptimizer(), held_atoms(name)
    )
    final = _as_coords(result.final_state.coordinates)
    folder = run / "ts" / name / label
    digest = write_xyz(
        folder / "relaxed_start.xyz", symbols, final, f"{name} {label} relaxed (GFN2)"
    )
    return {
        "name": name,
        "label": label,
        "start_sha256": sha256_file(start_path(name, label)),
        "relaxed_start_sha256": digest,
        "held_atoms": held_atoms(name),
        "n_steps": result.n_steps,
        "energy_hartree": float(result.final_energy_hartree),
        "wall_s": time.monotonic() - started,
        "engine": {"level": cfg.gfn2_level["id"], "versions": versions()},
    }


def _read_molecules(run: Path, names: Sequence[str]) -> dict[str, tuple[list[str], Coords]]:
    out = {}
    for n in names:
        symbols, coords = seeds.read_xyz(run / "molecules" / f"{n}.relaxed.xyz")
        out[n] = (list(symbols), _as_coords(coords))
    return out


def node_energies(name: str, record: Any, level_id: str) -> dict[str, Any]:
    """The TS node's free energy, its reactants' and the barrier at 1 M, from the run record.

    Reported only (the energy of the old result decides nothing); ``None`` when a node has none.
    """
    from five_tier import one_atm_to_one_molar

    def g(node: str) -> float | None:
        result = record.nodes.get(node)
        value = None if result is None else result.g_hartree_by_level.get(level_id)
        return None if value is None else float(value)

    ts_g = g(name)
    reactants = {r: g(r) for r in REACTANTS[name]}
    barrier = None
    if ts_g is not None and all(v is not None for v in reactants.values()):
        atm = (ts_g - sum(v for v in reactants.values() if v is not None)) * KCAL_PER_HARTREE
        barrier = one_atm_to_one_molar(atm, -1)
    return {
        "ts_node_g_hartree": ts_g,
        "reactant_g_hartree": reactants,
        "dG_dagger_1M_kcal_mol": barrier,
    }


def search_start(name: str, label: str, run: Path, cfg: Settings) -> dict[str, Any]:
    """Step 3: one run plan, one TS node, seeded with step 2's result, on UMA; then the judge."""
    from five_tier import ts_review

    from eta_rxncat.orchestrator.scheduler import run_plan

    folder = run / "ts" / name / label
    symbols, coords = seeds.read_xyz(folder / "relaxed_start.xyz")
    molecules = _read_molecules(run, REACTANTS[name])
    plan = render_plan(name, (symbols, _as_coords(coords)), molecules, cfg)
    store = folder / "store" / "store.sqlite"
    store.parent.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    cwd = Path.cwd()
    scratch = folder / "cwd"
    scratch.mkdir(parents=True, exist_ok=True)
    os.chdir(scratch)
    try:
        record = run_plan(plan, store)
    finally:
        os.chdir(cwd)
    wall = time.monotonic() - started
    review_dir = folder / "review"
    review = ts_review(review_dir, plan, record, store)
    members = members_from_review(record, review, review_dir)
    verdicts, chosen = judge_try(name, members)
    result_files: dict[str, str] = {}
    if chosen is not None:
        symbols_c = members[[m.index for m in members].index(chosen.index)].symbols
        result_files["result.xyz"] = write_xyz(
            folder / "result.xyz", symbols_c, chosen.coords, f"{name} {label} result (UMA)"
        )
        (folder / "result.mode.json").write_text(
            json.dumps({"mode_max_atom_normalised": chosen.mode}, sort_keys=True) + "\n"
        )
        result_files["result.mode.json"] = sha256_file(folder / "result.mode.json")
    energies = node_energies(name, record, cfg.levels[0]["id"])
    report = {
        "name": name,
        "label": label,
        "outcome": "found" if chosen else "miss",
        **energies,
        "relaxed_start_sha256": sha256_file(folder / "relaxed_start.xyz"),
        "plan_sha256": record.plan_sha256,
        "plan_digest": plan_digest(plan),
        "stage_keys": [s.model_dump(mode="json") for u in record.ts_units for s in u.samples],
        "result_files": result_files,
        "chosen_member": None if chosen is None else chosen.index,
        "members": [v.row() for v in verdicts],
        "wall_s": wall,
        "engine": {
            "level": cfg.levels[0]["id"],
            "eta_version": record.eta_version,
            "versions": versions(),
        },
        "settings": {
            "ensemble_options": cfg.ensemble_options,
            "ts_fallback_bool": cfg.ts_fallback_bool,
        },
    }
    (folder / "judge.json").write_text(json.dumps(report, sort_keys=True, indent=1) + "\n")
    return report


def graft_ts1b_n(engine_name: str, run: Path, cfg: Settings) -> dict[str, Any]:
    """Step 4: graft our cyclobutene onto our TS1a_n, then relax it once on ``engine_name``.

    The keep, delete and pair lists are read from ``m1_ts1a_n_to_ts1b_n.yaml``; its file names are
    not followed. ``relax_constrained_core`` with geomeTRIC, atoms 1, 2, 3 and 5 held, at most 200
    steps. A relaxation that does not converge raises: nothing is continued from a geometry the
    optimizer does not return, so the caller stops and tells the lead. Nothing is read from
    ``m1_relaxed``.
    """
    from eta_rxncat.core import AtomMappingSpec, GraftSpec
    from eta_rxncat.mapping import graft, relax_constrained_core
    from eta_rxncat.optimize import GeometricOptimizer

    lists = yaml.safe_load(M1_LISTS.read_text())
    ts_folder = run / "ts" / "TS1a_n"
    chosen = _chosen_folder(ts_folder)
    t_symbols, t_coords = seeds.read_xyz(chosen / "result.xyz")
    f_symbols, f_coords = seeds.read_xyz(run / "molecules" / "cyclobutene.relaxed.xyz")
    template = _state(t_symbols, _as_coords(t_coords), lists["active_atom_indices"])
    fragment = _state(f_symbols, _as_coords(f_coords))
    spec = GraftSpec(
        template=AtomMappingSpec(
            keep=list(lists["keep"]),
            delete=list(lists["delete"]),
            alignment=[t for t, _ in lists["alignment_pairs"]],
        ),
        fragment_alignment=[f for _, f in lists["alignment_pairs"]],
        fragment_delete=list(lists["fragment_delete"]),
        constrained_core=list(lists["constrained_core"]),
        product_charge=0,
        product_multiplicity=1,
    )
    assert tuple(lists["constrained_core"]) == GRAFT_CORE
    result = graft(template, fragment, spec)
    level = cfg.gfn2_level if engine_name == "gfn2" else _uma_level(cfg)
    engine = _engine(level)
    folder = run / "graft" / engine_name
    pure = write_xyz(
        folder / "pure_graft.xyz",
        result.product.symbols,
        _as_coords(result.product.coordinates),
        "graft of our cyclobutene onto our TS1a_n (before relaxation)",
    )
    started = time.monotonic()
    steps = 0
    try:
        relaxed = relax_constrained_core(
            result.product,
            engine,
            GeometricOptimizer(),
            list(GRAFT_CORE),
            options={"maxiter": GRAFT_MAXITER},
        )
        converged, steps = True, int(relaxed.n_steps)
        energy = float(relaxed.final_energy_hartree)
        final = _as_coords(relaxed.final_state.coordinates)
    except Exception as exc:  # the optimizer's refusal is the record: the caller stops
        converged, energy, final = False, math.nan, _as_coords(result.product.coordinates)
        reason = type(exc).__name__
    digest = write_xyz(
        folder / "relaxed.xyz",
        result.product.symbols,
        final,
        f"TS1b_n graft relaxed on {engine_name} by own_structures.py",
    )
    template_ref = _state(*read_start("TS1b_n", "start1"))
    mapping = _graft_map(result, template_ref)
    report: dict[str, Any] = {
        "name": f"graft_ts1b_n.{engine_name}",
        "kind": "graft",
        "converged": converged,
        "n_steps": steps,
        "max_steps": GRAFT_MAXITER,
        "held_atoms": list(GRAFT_CORE),
        "energy_hartree": energy if converged else None,
        "template": {"name": "TS1a_n", "sha256": sha256_file(chosen / "result.xyz")},
        "fragment": {
            "name": "cyclobutene",
            "sha256": sha256_file(run / "molecules" / "cyclobutene.relaxed.xyz"),
        },
        "lists_sha256": sha256_file(M1_LISTS),
        "settings_sha256": sha256_bytes(
            canonical({"core": list(GRAFT_CORE), "maxiter": GRAFT_MAXITER, "engine": engine_name})
        ),
        "pure_graft_sha256": pure,
        "relaxed_sha256": digest,
        "graft_to_ts1b_n_map": mapping,
        "wall_s": time.monotonic() - started,
        "engine": {"level": level["id"], "versions": versions()},
    }
    if not converged:
        report["failure"] = reason
    return report


def _graft_map(result: Any, reference: Any) -> list[int] | None:
    """The atom map from the graft's product to our TS1b_n start (names only, no coordinate)."""
    from m1 import derive_map

    try:
        return [int(i) for i in derive_map(result, reference).graft_to_ts1b_n_map]
    except Exception:
        return None


def _chosen_folder(ts_folder: Path) -> Path:
    """The try folder of a TS whose search found a structure (the first one that did)."""
    for label in ("start1", "start2"):
        judge = ts_folder / label / "judge.json"
        if judge.exists() and json.loads(judge.read_text())["outcome"] == "found":
            return ts_folder / label
    raise FileNotFoundError(f"{ts_folder}: no try found a structure")


KCAL_PER_HARTREE = 627.5094740631
MARK_KCAL_MOL = 0.1
"""A difference to the old energy of more than this either way is marked for TJ's page."""
OLD_SUMMARIES = {
    "TS1a_n": "t3.uma",
    "TS1b_n": "t3.uma",
    "TS1a_x": "t4.uma",
    "TS1b_x": "t4.uma",
    "O_13": "t5.uma",
    "N_14_prime": "t5.uma",
    "N_Anti_12": "t5.uma",
}
OLD_NODE = {"O_13": "TS_dma_O", "N_14_prime": "TS_dma_N", "N_Anti_12": "TS_proline_N"}
OLD_V050 = {"TS3a": "t3_ts3a.uma.json", "TS4a": "t3_ts4a.uma.json"}


def old_energy(name: str) -> dict[str, Any]:
    """The old result's energy, read from the stored summaries, only after the structure is chosen.

    ``G`` (Eh) of the TS node in v0.10.0's ``nodes.csv`` (a node with a stored G only); for TS3a
    and TS4a, v0.5.0's dG-dagger at 1 M. Our ``N_14`` is not compared: we do not claim it is the
    same rotamer. Numbers only; no geometry is read.
    """
    import csv

    if name == "N_14":
        return {"compared": False, "reason": "our own rotamer, not claimed to be the same"}
    if name in OLD_V050:
        # The old file's geometry left in v0.10.7 slice 06; its numbers stay in the
        # ``.numbers.json`` beside it (compare, not recompute), and this is read from there.
        numbers = OLD_V050[name].removesuffix(".json") + ".numbers.json"
        data = json.loads((REPO / "tests" / "fixtures" / "v0.5.0" / numbers).read_text())
        return {
            "compared": True,
            "quantity": "dG_dagger_1M_kcal_mol",
            "old": float(data["barrier"]["dG_dagger_1M_kcal_mol"]),
            "source": f"v0.5.0 {OLD_V050[name]}",
        }
    if name not in OLD_SUMMARIES:
        return {"compared": False, "reason": "no stored node energy for this TS (failed node)"}
    path = REPO / "tests" / "fixtures" / "v0.10.0" / OLD_SUMMARIES[name] / "summary" / "nodes.csv"
    node = OLD_NODE.get(name, name)
    for row in csv.DictReader(path.read_text().splitlines()):
        if row["node_id"] == node and row["status"] == "computed" and row["g_hartree"]:
            return {
                "compared": True,
                "quantity": "G_hartree",
                "old": float(row["g_hartree"]),
                "source": f"v0.10.0 {OLD_SUMMARIES[name]}",
            }
    return {"compared": False, "reason": "no stored node energy for this TS"}


def energy_difference(name: str, judge: Mapping[str, Any]) -> dict[str, Any]:
    """Ours minus old, in kcal/mol, and whether it is marked for TJ (more than 0.1 either way)."""
    old = old_energy(name)
    if not old["compared"]:
        return old
    if old["quantity"] == "G_hartree":
        ours = judge.get("ts_node_g_hartree")
        if ours is None:
            return {"compared": False, "reason": "no node free energy in our run"}
        diff = (float(ours) - old["old"]) * KCAL_PER_HARTREE
    else:
        ours = judge.get("dG_dagger_1M_kcal_mol")
        if ours is None:
            return {"compared": False, "reason": "no barrier in our run"}
        diff = float(ours) - old["old"]
    return {**old, "ours": ours, "difference_kcal_mol": diff, "marked": abs(diff) > MARK_KCAL_MOL}


def build_records(run: Path, out: Path) -> list[Path]:
    """Step 6: one record per structure and per graft, from the run folder (numbers and sha256s).

    Each TS record lists every try and every member with the reason it did or didn't count, the
    chosen structure and its files, and (after the choice) the energy difference to the old result.
    """
    written: list[Path] = []
    for name in MOLECULE_NAMES:
        mol = json.loads((run / "molecules" / f"{name}.json").read_text())
        written.append(
            write_record(out, name, {**mol, "outcome": "found" if mol["counts"] else "stop"})
        )
    for name in TS_NAMES:
        tries = []
        statuses: list[str] = []
        for label in ("start1", "start2"):
            folder = run / "ts" / name / label
            if not (folder / "judge.json").exists():
                unjudged = folder / "not_judged.json"
                if unjudged.exists() and (folder / "relax.json").exists():
                    tries.append(
                        {
                            "label": label,
                            "relax": json.loads((folder / "relax.json").read_text()),
                            "search": None,
                            "not_judged": json.loads(unjudged.read_text()),
                        }
                    )
                continue
            judge = json.loads((folder / "judge.json").read_text())
            relax = json.loads((folder / "relax.json").read_text())
            tries.append({"label": label, "relax": relax, "search": judge})
            statuses.append(judge["outcome"])
        outcome = {
            "done": "found",
            "no_ts_found": "no TS found",
            "dropped": "dropped",
            "stop": "stop",
        }.get(next_step(name, statuses), "incomplete")
        reasons = [t["not_judged"]["kind"] for t in tries if t.get("not_judged")]
        if outcome == "incomplete" and reasons:
            outcome = {"engine_failure": "engine failure, no verdict", "held": "held for TJ"}.get(
                reasons[-1], "incomplete"
            )
        record: dict[str, Any] = {"name": name, "kind": "ts", "outcome": outcome, "tries": tries}
        if outcome == "found":
            found = next(t for t in tries if t["search"] and t["search"]["outcome"] == "found")
            record["chosen"] = {
                "label": found["label"],
                "member": found["search"]["chosen_member"],
                "files": found["search"]["result_files"],
            }
            record["energy_vs_old_result"] = energy_difference(name, found["search"])
        written.append(write_record(out, name, record))
    for engine in ("gfn2", "uma"):
        report = run / "graft" / engine / "graft.json"
        if report.exists():
            data = json.loads(report.read_text())
            written.append(write_record(out, data["name"], data))
    return written


def copy_candidates(run: Path, out: Path) -> list[Path]:
    """The chosen geometries, modes and relaxed starts, copied to the candidates folder (R18).

    Written, never read back: no seat reads the folder (SR-3). Slice 05 reads the same files in
    the run folder, matched by sha256; ``SHA256SUMS`` lists them there.
    """
    files: dict[str, Path] = {}
    for name in MOLECULE_NAMES:
        files[f"{name}.relaxed.xyz"] = run / "molecules" / f"{name}.relaxed.xyz"
    for name in TS_NAMES:
        for label in ("start1", "start2"):
            folder = run / "ts" / name / label
            judge = folder / "judge.json"
            if not judge.exists():
                continue
            if (folder / "relaxed_start.xyz").exists() and (
                json.loads(judge.read_text())["outcome"] == "found" or label == "start1"
            ):
                files[f"{name}.{label}.relaxed_start.xyz"] = folder / "relaxed_start.xyz"
            if (folder / "result.xyz").exists():
                files[f"{name}.result.xyz"] = folder / "result.xyz"
                files[f"{name}.result.mode.json"] = folder / "result.mode.json"
    for engine in ("gfn2", "uma"):
        if (run / "graft" / engine / "relaxed.xyz").exists():
            files[f"graft_ts1b_n.{engine}.xyz"] = run / "graft" / engine / "relaxed.xyz"
    (run / "SHA256SUMS").write_text(sums_text(files))
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for target, source in sorted(files.items()):
        (out / target).write_bytes(source.read_bytes())
        written.append(out / target)
    return written


def main(argv: Sequence[str] | None = None) -> int:
    """Run one step; the step writes its own numbers file beside its structures."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0] if __doc__ else "")
    parser.add_argument(
        "step", choices=["molecules", "relax", "search", "graft", "records", "candidates"]
    )
    parser.add_argument("--run", required=True, type=Path)
    parser.add_argument("--ts")
    parser.add_argument("--try", dest="try_", type=int, choices=[1, 2], default=1)
    parser.add_argument("--only")
    parser.add_argument(
        "--other-methyl",
        action="store_true",
        help="molecules: the lead's extra remedy, turn the methyl the first remedy did not turn",
    )
    parser.add_argument("--engine", choices=["gfn2", "uma"])
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    run: Path = args.run.resolve()
    assert REPO not in (run, *run.parents), "the run folder must be outside the repository"
    if args.step == "records":
        for path in build_records(run, args.out or RECORDS):
            print(path.relative_to(REPO) if REPO in path.parents else path)
        return 0
    if args.step == "candidates":
        for path in copy_candidates(run, args.out or CANDIDATES):
            print(path.name)
        return 0
    cfg = load_settings()
    if args.step == "graft":
        assert args.engine, "--engine gfn2|uma"
        if args.engine == "uma":
            _check_cuda()
        report = graft_ts1b_n(args.engine, run, cfg)
        folder = run / "graft" / args.engine
        (folder / "graft.json").write_text(json.dumps(report, sort_keys=True, indent=1) + "\n")
        print(report["name"], "converged" if report["converged"] else "NOT converged")
        return 0 if report["converged"] else 4
    if args.step == "molecules":
        _check_cuda()
        (run / "molecules").mkdir(parents=True, exist_ok=True)
        for n in MOLECULE_NAMES:
            if args.only and n != args.only:
                continue
            report = (
                relax_other_methyl(n, run, cfg)
                if args.other_methyl
                else relax_molecule(n, run, cfg)
            )
            (run / "molecules" / f"{n}.json").write_text(
                json.dumps(report, sort_keys=True, indent=1) + "\n"
            )
            problems = report["attempts"][-1]["problems"]
            print(n, "counts" if report["counts"] else f"FAILED {problems}")
            if not report["counts"]:
                return 4
        return 0
    label = f"start{args.try_}"
    assert args.ts in TS_NAMES, args.ts
    folder = run / "ts" / args.ts / label
    folder.mkdir(parents=True, exist_ok=True)
    if args.step == "relax":
        relax = relax_start(args.ts, label, run, cfg)
        (folder / "relax.json").write_text(json.dumps(relax, sort_keys=True, indent=1) + "\n")
        print(args.ts, label, "relaxed", relax["n_steps"], "steps")
        return 0
    _check_cuda()
    report = search_start(args.ts, label, run, cfg)
    print(args.ts, label, report["outcome"], f"{len(report['members'])} members")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    raise SystemExit(main())
