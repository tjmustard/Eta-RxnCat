"""The 17 run plans with eta's own structures, their runs and the proton check (v0.10.7, slice 05).

Usage, from the repository root. Every step that runs an engine goes through the host line (SR-2);
the others are CPU only::

    python3 tests/e2e/own_plans.py plans   --run DIR --out DIR     # render, compare, bind: CPU
    python3 tests/e2e/own_plans.py link    --run DIR --store COPY --out DIR     # O_Anti_10: CPU
    python3 tests/e2e/own_plans.py tier    --plans DIR --tier t3 --engine uma --out DIR   # engine
    python3 tests/e2e/own_plans.py crest   --plans DIR --out DIR                          # engine
    python3 tests/e2e/own_plans.py rows    --out DIR                                      # CPU

``--run`` is slice 04's run folder. The plans are the committed ones of ``tests/e2e/data/e2e8`` and
``e2e9`` read as data: each geometry is replaced by the structure of slice 04's records with the
same sha256, and nothing else changes except

* the three proline TSs declare ``allowed_h_moves`` (``own_structures.PROLINE_PROTON``);
* ``TS_dma_O`` is removed from the three Tier 5 plans (O_13 was dropped: TJ, 2026-12-21).

No committed plan is written to and no old geometry is opened. A species or TS that no record of
slice 04 holds stays as it is (propanal and the product have no geometry of a paper), and the
private scans say whether any structure of a paper remains. Free energies in the rows of the
runs: quasi-RRHO, Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497. The structures
and windows are those of Liu, Paton, Kim, Liang and Houk, J. Am. Chem. Soc. 2013, 135, 15642, DOI
10.1021/ja408437u (Tiers 1 to 4), and Cheong and Houk, J. Am. Chem. Soc. 2004, 126, 13912, DOI
10.1021/ja0464746 (Tier 5).
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import sys
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import own_structures as OS
import yaml

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
E2E5 = DATA / "e2e5"
COMMITTED_DIRS = ("e2e8", "e2e9")
MAPPED_YAML = E2E5 / "t4_mapped_selectivity_pruned.yaml"

Coords = OS.Coords

NOT_RUN = ("e2e8/t3_ts1a_n_dft", "e2e8/hf13_ts1b_x_graft.uma")
"""Rendered and bound, never run (SPEC 1): the DFT ladder and the TS1b_x graft ensemble unit."""
DROPPED_NODE = "TS_dma_O"
"""The only node of O_13, which TJ dropped (2026-12-21): removed from the three Tier 5 plans."""
TIER5_STEMS = ("e2e9/t5.gfn2", "e2e9/t5.uma", "e2e9/t5.crest.uma")
UNSEEDED_NODES = ("propanal", "product")
"""SMILES-bound species of the Tier 5 plans: no seed, and a graph state cut from a paper before."""
NODE_MOLECULE = {"downstream_exo_minor": "P1b_x"}
"""Species node id -> the molecule of slice 04 when the two names differ."""
MOLECULES = (
    "cyclopentadiene",
    "dimethoxybutadiene",
    "cyclopropene",
    "cyclobutene",
    "P1a_n",
    "P1b_x",
    "proline_enamine",
    "dimethylamine_enamine",
    "nitrosobenzene",
)
TS_PLAIN = ("TS1a_n", "TS1a_x", "N_Anti_12", "O_Anti_10", "O_Syn_11", "N_14_prime", "N_14")
"""Templates that take slice 04's chosen result unchanged (TS1b_n and TS1b_x are grafts)."""
EXPECTED_KINDS = ("structure", "own_embed", "proton_move", "removed_node")
"""The only differences from today's plans that the comparison allows."""


EMBED_SEED = 42
"""Seed of the RDKit ETKDG embed of a SMILES-bound species that no record of slice 04 holds."""


class RunMismatch(ValueError):
    """A file of slice 04's run folder is not the one its record names (by sha256)."""


# --- the plans -----------------------------------------------------------------------------------


def stems() -> list[str]:
    """The 17 committed plans as ``<dir>/<name>``, e2e8 first."""
    out = []
    for folder in COMMITTED_DIRS:
        out += [
            f"{folder}/{p.name.removesuffix('.plan.yaml')}"
            for p in sorted((DATA / folder).glob("*.plan.yaml"))
        ]
    return out


def committed_path(stem: str) -> Path:
    """The committed file of ``stem``."""
    return DATA / f"{stem}.plan.yaml"


def engine_of(stem: str) -> str:
    """``gfn2`` or ``uma``: the engine the plan runs on (the DFT ladder starts on UMA)."""
    name = stem.split("/", 1)[1]
    if "gfn2" in name.split("."):
        return "gfn2"
    if "uma" in name.split(".") or name == "t3_ts1a_n_dft":
        return "uma"
    raise ValueError(f"{stem}: no engine in the name")


def run_stems() -> list[str]:
    """The 15 plans that run."""
    return [s for s in stems() if s not in NOT_RUN]


def tier_of(stem: str) -> str | None:
    """The tier of a plan that runs (``t1`` to ``t5``), else ``None``."""
    name = stem.split("/", 1)[1]
    if stem in NOT_RUN:
        return None
    if name.startswith("t4_"):
        return "t4"
    return name.split(".", 1)[0]


# --- slice 04's structures, matched by sha256 -----------------------------------------------------


def _record(records: Path, name: str) -> dict[str, Any]:
    loaded = json.loads((records / f"{name}.json").read_text())
    assert isinstance(loaded, dict)
    return loaded


def _checked(path: Path, expected: str, what: str) -> tuple[list[str], Coords]:
    actual = OS.sha256_file(path)
    if actual != expected:
        raise RunMismatch(f"{what}: {path.name} is {actual[:12]}, its record says {expected[:12]}")
    symbols, coords = OS.seeds.read_xyz(path)
    return list(symbols), OS._as_coords(coords)


@dataclass
class Ours:
    """Slice 04's structures, each read from the run folder and equal by sha256 to its record.

    Attributes:
        molecules: Molecule name -> (symbols, coordinates).
        ts: TS name -> its chosen result.
        grafts: Engine -> our relaxed TS1b_n graft.
        pure_x: Our pure TS1b_x graft (state as a dict, with the graft's metadata).
        shas: What was matched: a label -> sha256.
    """

    molecules: dict[str, tuple[list[str], Coords]] = field(default_factory=dict)
    ts: dict[str, tuple[list[str], Coords]] = field(default_factory=dict)
    grafts: dict[str, tuple[list[str], Coords]] = field(default_factory=dict)
    pure_x: dict[str, Any] = field(default_factory=dict)
    shas: dict[str, str] = field(default_factory=dict)


def load_ours(run: Path, records: Path = OS.RECORDS) -> Ours:
    """Read every structure the plans take and match it to its record by sha256.

    Raises:
        RunMismatch: A file of the run folder is not the one its record names.
    """
    ours = Ours()
    for name in MOLECULES:
        record = _record(records, name)
        path = run / "molecules" / f"{name}.relaxed.xyz"
        ours.molecules[name] = _checked(path, record["relaxed_sha256"], name)
        ours.shas[f"molecules/{name}"] = record["relaxed_sha256"]
    for name in TS_PLAIN:
        record = _record(records, name)
        chosen = record["chosen"]
        expected = chosen["files"]["result.xyz"]
        path = run / "ts" / name / chosen["label"] / "result.xyz"
        ours.ts[name] = _checked(path, expected, name)
        ours.shas[f"ts/{name}"] = expected
    for engine in ("gfn2", "uma"):
        record = _record(records, f"graft_ts1b_n.{engine}")
        path = run / "graft" / engine / "relaxed.xyz"
        ours.grafts[engine] = _checked(path, record["relaxed_sha256"], f"graft.{engine}")
        ours.shas[f"graft/{engine}"] = record["relaxed_sha256"]
    ours.pure_x = pure_graft_x(ours)
    return ours


def exo_lists() -> tuple[dict[str, Any], dict[str, Any]]:
    """The keep, delete, pair and core lists of the exo graft, and its pre-relaxation settings.

    Read from the committed mapped YAML as data; the file names in it are not followed.
    """
    data = yaml.safe_load(MAPPED_YAML.read_text(encoding="utf-8"))
    exo = next(p for p in data["pathways"] if str(p["pathway"]) == "exo")
    block = exo["start_grafts"]
    (lists,) = block["grafts"]
    return dict(lists), dict(block["pre_relax"])


def _graft_spec(lists: Mapping[str, Any]) -> Any:
    from eta_rxncat.core import AtomMappingSpec, GraftSpec

    return GraftSpec(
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


def pure_graft_x(ours: Ours) -> dict[str, Any]:
    """Cyclobutene grafted onto our TS1a_x with the exo lists, before any relaxation (CPU).

    Returns:
        The graft's product state as a JSON-ready dict (its metadata names the alignment).
    """
    from eta_rxncat.mapping import graft

    lists, _ = exo_lists()
    t_symbols, t_coords = ours.ts["TS1a_x"]
    f_symbols, f_coords = ours.molecules["cyclobutene"]
    template = OS._state(t_symbols, t_coords, lists["constrained_core"])
    fragment = OS._state(f_symbols, f_coords)
    result = graft(template, fragment, _graft_spec(lists))
    state: dict[str, Any] = result.product.model_dump(mode="json")
    return state


# --- rendering ------------------------------------------------------------------------------------


def _order_for_smiles(smiles: str, name: str, coords: Coords) -> tuple[list[str], Coords]:
    """Our molecule in the ``AddHs(smiles)`` order the plan's binding names (stereo kept)."""
    from rdkit import Chem

    ours = OS.seeds.parse(OS.RECIPE["starts"][name]["smiles"])
    ref = Chem.AddHs(Chem.MolFromSmiles(smiles))
    match = ours.GetSubstructMatch(ref, useChirality=True)
    if len(match) != ref.GetNumAtoms():
        raise ValueError(f"{name}: no match onto AddHs({smiles}) with the stereo kept")
    symbols = [ref.GetAtomWithIdx(i).GetSymbol() for i in range(ref.GetNumAtoms())]
    return symbols, [coords[match[i]] for i in range(len(match))]


def own_embed(smiles: str, seed: int = EMBED_SEED) -> tuple[list[str], Coords]:
    """Our own state of a SMILES-bound species: RDKit ETKDG, fixed seed, ``AddHs(smiles)`` order.

    No file of any paper is read. The graph state of such a species only gives eta its symbols,
    its charge and the bonds the atom-order check perceives; the conformers come from the SMILES.
    """
    from rdkit import Chem
    from rdkit.Chem import AllChem

    mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
    params = AllChem.ETKDGv3()
    params.randomSeed = seed
    if AllChem.EmbedMolecule(mol, params) != 0:
        raise ValueError(f"{smiles}: ETKDG could not embed")
    conf = mol.GetConformer()
    symbols = [a.GetSymbol() for a in mol.GetAtoms()]
    coords = [tuple(float(v) for v in conf.GetAtomPosition(i)) for i in range(mol.GetNumAtoms())]
    return symbols, [(x, y, z) for x, y, z in coords]


def _state_dict(symbols: Sequence[str], coords: Coords, old: Mapping[str, Any]) -> dict[str, Any]:
    """``old`` with its symbols checked and its coordinates replaced."""
    if list(old["symbols"]) != list(symbols):
        raise ValueError("the symbols (or their order) differ from the committed state")
    new = copy.deepcopy(dict(old))
    new["coordinates"] = [[float(x), float(y), float(z)] for x, y, z in coords]
    return new


def _ts_structure(name: str, engine: str, ours: Ours) -> tuple[list[str], Coords] | dict[str, Any]:
    if name == "TS1b_n":
        return ours.grafts[engine]
    if name == "TS1b_x":
        return ours.pure_x
    return ours.ts[name]


def render_data(stem: str, ours: Ours, embed_seed: int = EMBED_SEED) -> dict[str, Any]:
    """The plan of ``stem`` as data: today's plan with our structures, the proton moves, no O_13.

    Raises:
        ValueError: A committed state has other symbols than ours (nothing is guessed).
    """
    data = yaml.safe_load(committed_path(stem).read_text(encoding="utf-8"))
    if stem in TIER5_STEMS:
        data["graph"]["nodes"] = [n for n in data["graph"]["nodes"] if n["id"] != DROPPED_NODE]
        data["ts"] = [t for t in data["ts"] if t["node_id"] != DROPPED_NODE]
    engine = engine_of(stem)
    smiles = {b["node_id"]: b["smiles"] for b in data["species"]}
    seeded = {b["node_id"] for b in data["species"] if "seed_xyz" in b}
    states: dict[str, dict[str, Any]] = {}
    for node in data["graph"]["nodes"]:
        for template in node["templates"]:
            for comp in template["components"]:
                state = comp["state"]
                if node["kind"] == "transition_state":
                    found = _ts_structure(template["id"], engine, ours)
                    if isinstance(found, dict):
                        if list(found["symbols"]) != list(state["symbols"]):
                            raise ValueError(f"{template['id']}: the graft has other symbols")
                        new = copy.deepcopy(state)
                        new["coordinates"] = found["coordinates"]
                        new["metadata"] = found.get("metadata", {})
                    else:
                        new = _state_dict(found[0], found[1], state)
                    comp["state"] = new
                elif node["kind"] != "transition_state" and node["id"] not in seeded:
                    symbols, coords = own_embed(smiles[node["id"]], embed_seed)
                    comp["state"] = _state_dict(symbols, coords, state)
                elif node["id"] in seeded:
                    name = NODE_MOLECULE.get(node["id"], node["id"])
                    symbols, coords = _order_for_smiles(
                        smiles[node["id"]], name, ours.molecules[name][1]
                    )
                    comp["state"] = _state_dict(symbols, coords, state)
                    states[node["id"]] = comp["state"]
    species = []
    for binding in data["species"]:
        if "seed_xyz" not in binding:
            species.append(binding)
            continue
        entry = {k: v for k, v in binding.items() if k != "seed_xyz"}
        entry["seed_geometries"] = [copy.deepcopy(states[binding["node_id"]])]
        species.append(entry)
    data["species"] = species
    for ts in data["ts"]:
        for template in ts["templates"]:
            triple = OS.PROLINE_PROTON.get(template["template_id"])
            if triple is not None:
                template["allowed_h_moves"] = [list(triple)]
    return dict(data)


def plan_text(stem: str, data: Mapping[str, Any]) -> str:
    """The bytes of one rendered plan file."""
    header = (
        f"# {stem}: generated by tests/e2e/own_plans.py from the committed plan of the same name"
        " with eta's own structures; do not edit.\n"
        "# Structures: slice 04's records (v0.10.7), matched by sha256.\n"
    )
    return header + yaml.safe_dump(dict(data), sort_keys=False, width=100, default_flow_style=None)


def write_plans(run: Path, out: Path, records: Path = OS.RECORDS) -> dict[str, Path]:
    """Render the 17 plans into ``out/plans/<dir>/<name>.plan.yaml``; return stem -> file."""
    ours = load_ours(run, records)
    paths = {}
    for stem in stems():
        path = out / "plans" / f"{stem}.plan.yaml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(plan_text(stem, render_data(stem, ours)), encoding="utf-8", newline="\n")
        paths[stem] = path
    return paths


# --- comparing with today's plans -----------------------------------------------------------------

_ID_KEYS = ("id", "node_id", "template_id")


def _flatten(value: Any, path: str, out: dict[str, Any]) -> None:
    """Leaves keyed by path; a list of mappings that all carry an id is keyed by the ids."""
    if isinstance(value, Mapping):
        if "symbols" in value and "coordinates" in value:
            rest = {k: v for k, v in value.items() if k != "coordinates"}
            out[f"{path}.#coordinates"] = json.dumps(value["coordinates"])
            for key, item in rest.items():
                _flatten(item, f"{path}.{key}", out)
            return
        for key, item in value.items():
            _flatten(item, f"{path}.{key}" if path else str(key), out)
    elif isinstance(value, list):
        if value and all(isinstance(v, Mapping) for v in value):
            for index, item in enumerate(value):
                ident = next((item[k] for k in _ID_KEYS if k in item), index)
                _flatten(item, f"{path}[{ident}]", out)
        else:
            out[path] = json.dumps(value)
    else:
        out[path] = value


def compare(old: Mapping[str, Any], new: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Every field that differs, one row each, with its kind.

    A coordinate array is compared as a whole. The seeds (``seed_xyz`` before, ``seed_geometries``
    now) count as one structure per species. Kinds: ``structure`` (coordinates, or the metadata
    that goes with a structure), ``proton_move`` (``allowed_h_moves`` added), ``removed_node`` (a
    node, its TS binding, or a field of them is gone) and ``other``, which must stay empty.
    """
    a: dict[str, Any] = {}
    b: dict[str, Any] = {}
    _flatten(_drop_seeds(old), "", a)
    _flatten(_drop_seeds(new), "", b)
    rows = []
    for key in sorted(set(a) | set(b)):
        if key in a and key in b and a[key] == b[key]:
            continue
        rows.append(
            {
                "path": key,
                "kind": _kind(key, key in a, key in b, a.get(key), b.get(key)),
                "old": _short(a.get(key)) if key in a else None,
                "new": _short(b.get(key)) if key in b else None,
            }
        )
    return rows


def _drop_seeds(data: Mapping[str, Any]) -> dict[str, Any]:
    """The plan without its seed lists (a seed is the species state, compared there)."""
    out = copy.deepcopy(dict(data))
    for binding in out["species"]:
        binding.pop("seed_xyz", None)
        binding.pop("seed_geometries", None)
    return out


def _short(value: Any) -> Any:
    text = json.dumps(value) if not isinstance(value, str) else value
    return text if len(text) < 60 and "." not in text.replace("0.", "") else "<…>"


def _kind(path: str, in_old: bool, in_new: bool, old: Any, new: Any) -> str:
    if f"[{DROPPED_NODE}]" in path or _mentions_dropped(old, new):
        return "removed_node"
    if path.endswith(".#coordinates") and _unseeded(path):
        return "own_embed"
    if path.endswith(".#coordinates"):
        return "structure"
    if ".metadata" in path and ".state" in path:
        return "structure"
    if "allowed_h_moves" in path and in_new and not in_old:
        return "proton_move"
    return "other"


def _unseeded(path: str) -> bool:
    return any(f"graph.nodes[{n}]." in path for n in UNSEEDED_NODES)


def _mentions_dropped(*values: Any) -> bool:
    return any(isinstance(v, str) and DROPPED_NODE in v for v in values)


def counts_by_kind(rows: Sequence[Mapping[str, Any]]) -> dict[str, int]:
    """How many differences of each kind."""
    out: dict[str, int] = {}
    for row in rows:
        out[row["kind"]] = out.get(row["kind"], 0) + 1
    return out


# --- binding and the rest of the plan record ------------------------------------------------------


def frozen_lists(plan: Any) -> dict[str, list[int]]:
    """Per ``<node>/<template>``, the frozen atoms the binder computes."""
    from eta_rxncat.orchestrator.run_plan import bind_plan

    bound = bind_plan(plan)
    return {
        f"{node}/{template.template_id}": list(template.frozen_indices)
        for node, ts in bound.ts.items()
        for template in ts.templates
    }


def plan_record(stem: str, new_path: Path) -> dict[str, Any]:
    """Digests old and new, the field comparison and the frozen lists of one plan (no geometry)."""
    from eta_rxncat.orchestrator.run_plan import load_run_plan

    old_plan = load_run_plan(committed_path(stem))
    new_plan = load_run_plan(new_path)
    old_data = yaml.safe_load(committed_path(stem).read_text(encoding="utf-8"))
    new_data = yaml.safe_load(new_path.read_text(encoding="utf-8"))
    diff = compare(old_data, new_data)
    old_frozen, new_frozen = frozen_lists(old_plan), frozen_lists(new_plan)
    dropped = f"{DROPPED_NODE}/O_13"
    equal = {k: v for k, v in old_frozen.items() if k != dropped} == new_frozen
    return {
        "stem": stem,
        "runs": stem not in NOT_RUN,
        "engine": engine_of(stem),
        "plan_digest_old": OS.plan_digest(old_plan),
        "plan_digest_new": OS.plan_digest(new_plan),
        "plan_file_sha256_new": OS.sha256_file(new_path),
        "binds_old": True,
        "binds_new": True,
        "differences": counts_by_kind(diff),
        "unexpected": [r for r in diff if r["kind"] not in EXPECTED_KINDS],
        "frozen_lists_equal": equal,
        "frozen_lists_dropped": [dropped] if dropped in old_frozen and stem in TIER5_STEMS else [],
    }


# --- the proton check (SPEC 2) -------------------------------------------------------------------


def proton_status(name: str, coords: Coords) -> dict[str, Any]:
    """Which atom holds the acid proton of a proline TS, how far the other is, if it counts.

    The proton may move from ``starts_on`` to ``may_move_to`` (``allowed_h_moves``). It sits on the
    nearer of the two; the other must be at most ``PROTON_LIMIT_ANGSTROM`` away, whatever eta's
    gate says. A moved proton counts and is named.
    """
    h, here, there = OS.PROLINE_PROTON[name]
    d_here = float(OS.seeds.dist(coords[h], coords[here]))
    d_there = float(OS.seeds.dist(coords[h], coords[there]))
    holder, other = (here, there) if d_here <= d_there else (there, here)
    near, far = min(d_here, d_there), max(d_here, d_there)
    counts = far <= OS.PROTON_LIMIT_ANGSTROM
    moved = holder != here
    return {
        "ts": name,
        "h": h,
        "starts_on": here,
        "may_move_to": there,
        "held_by": holder,
        "other": other,
        "distance_to_holder_angstrom": near,
        "distance_to_other_angstrom": far,
        "limit_angstrom": OS.PROTON_LIMIT_ANGSTROM,
        "counts": counts,
        "moved": moved,
        "named": f"H{h} moved from atom {here} to atom {there}" if moved else None,
        "reason": None if counts else "proton_over_2.2",
    }


def proline_members(tier_dir: Path, *, flat: bool = False) -> list[dict[str, Any]]:
    """The proton status of every gated member of the proline TSs in one Tier 5 run folder.

    Reads each ``runs/<node>/ts_review.json`` and the member's ``.mode.json`` (its labelled
    geometry). A member whose geometry is missing is listed, never skipped.
    """
    rows: list[dict[str, Any]] = []
    reviews = (
        [tier_dir / "ts_review.json"]
        if flat
        else sorted((tier_dir / "runs").glob("*/ts_review.json"))
    )
    for review in reviews:
        for entry in json.loads(review.read_text()):
            name = entry["template_id"]
            if name not in OS.PROLINE_PROTON:
                continue
            row: dict[str, Any] = {
                "node_id": entry["node_id"],
                "template_id": name,
                "member_index": entry["member_index"],
                "ts_id": entry["ts_id"],
            }
            mode = review.parent / f"{entry['ts_id']}.mode.json"
            if entry.get("status") == "ok" and mode.exists():
                coords = OS._as_coords(json.loads(mode.read_text())["coordinates_angstrom"])
                row.update(proton_status(name, coords))
            else:
                row.update({"counts": False, "reason": "no_geometry", "moved": False})
            rows.append(row)
    return rows


# --- O_Anti_10's second try, linked (SPEC 6) -----------------------------------------------------


def link_o_anti_10(run: Path, store: Path) -> dict[str, Any]:
    """The link from the relaxed start of try 2 to its chosen saddle, from the stored rows (CPU).

    ``store`` is a copy of the try's ``store.sqlite`` with its ``-wal`` file beside it (never the
    original: opening a store checkpoints it). The plan is re-rendered offline; its two hashes are
    recorded. The rows that lead to the saddle are the constrained pre-optimisation whose output is
    the TS optimisation's input, that TS optimisation, and the frequency row of its final state.
    Each is checked by hashing the geometry; nothing is inferred from order.

    Raises:
        ValueError: A row of the chain is missing or the hashes do not link.
    """
    import hashlib
    import sqlite3

    from eta_rxncat.core import MolecularState
    from eta_rxncat.orchestrator.scheduler import canonical_json
    from eta_rxncat.store.keys import geometry_payload, h

    name = "O_Anti_10"
    folder = run / "ts" / name / "start2"
    judge = json.loads((folder / "judge.json").read_text())
    chosen_index = int(judge["chosen_member"])
    cfg = OS.load_settings()
    symbols, coords = OS.seeds.read_xyz(folder / "relaxed_start.xyz")
    molecules = OS._read_molecules(run, OS.REACTANTS[name])
    plan = OS.render_plan(name, (symbols, OS._as_coords(coords)), molecules, cfg)
    core = OS.held_atoms(name)

    def digest(state: Mapping[str, Any]) -> str:
        return str(h(geometry_payload(MolecularState.model_validate(state))))

    db = sqlite3.connect(store)
    rows: list[dict[str, Any]] = []
    for kind, key, geo, payload_json, sha in db.execute(
        "select stage_kind,key,geometry_hash,payload_json,payload_sha256 from stage_artifacts "
        "where status='completed' order by created_at_utc"
    ):
        rows.append(
            {
                "kind": kind,
                "key": key,
                "geo": geo,
                "payload": json.loads(payload_json),
                "sha": sha,
            }
        )
    n_atoms = len(symbols)
    frequency = [
        r
        for r in rows
        if r["kind"] == "frequency" and len(r["payload"]["geometry"]["symbols"]) == n_atoms
    ]
    ts_opt = [r for r in rows if r["kind"] == "ts_opt" and "final_state" in r["payload"]]
    preopt = [r for r in rows if r["kind"] == "constrained_preopt" and "final_xyz" in r["payload"]]
    if len(ts_opt) != len(frequency) or chosen_index >= len(ts_opt):
        raise ValueError("the store does not hold one frequency row per TS optimisation")
    by_order = ts_opt[chosen_index]
    freq = next(
        (f for f in frequency if f["geo"] == digest(by_order["payload"]["final_state"])), None
    )
    if freq is None:
        raise ValueError("no frequency row has the geometry the TS optimisation ended on")
    feeders = []
    for pre in preopt:
        state = MolecularState(
            symbols=list(by_order["payload"]["final_state"]["symbols"]),
            coordinates=[list(map(float, r[-3:])) for r in pre["payload"]["final_xyz"]],
            charge=0,
            spin_multiplicity=1,
            active_atom_indices=core,
        )
        if h(geometry_payload(state)) == by_order["geo"]:
            feeders.append(pre)
    if len(feeders) != 1:
        raise ValueError(
            f"{len(feeders)} constrained pre-optimisation rows feed the TS optimisation"
        )
    start_state = MolecularState(
        symbols=list(symbols),
        coordinates=[list(c) for c in OS._as_coords(coords)],
        charge=0,
        spin_multiplicity=1,
        active_atom_indices=core,
    )
    chain = [feeders[0], by_order, freq]
    result_xyz = OS._as_coords(OS.seeds.read_xyz(folder / "result.xyz")[1])
    gap = max(
        abs(a - b)
        for ra, rb in zip(
            result_xyz,
            [[float(x) for x in r] for r in freq["payload"]["geometry"]["coordinates"]],
            strict=True,
        )
        for a, b in zip(ra, rb, strict=True)
    )
    return {
        "name": name,
        "try": "start2",
        "chosen_member": chosen_index,
        "plan": {
            "rendered_by": "own_structures.render_plan, offline, from the try's relaxed start",
            "plan_sha256": hashlib.sha256(canonical_json(plan.model_dump(mode="json"))).hexdigest(),
            "plan_digest": OS.plan_digest(plan),
            "relaxed_start_sha256": OS.sha256_file(folder / "relaxed_start.xyz"),
        },
        "rows": [
            {"stage_kind": r["kind"], "key": r["key"], "payload_sha256": r["sha"]} for r in chain
        ],
        "checks": {
            "preopt_output_hashes_to_the_ts_opt_input": True,
            "ts_opt_final_state_hashes_to_the_frequency_geometry": True,
            "result_equals_the_frequency_geometry_within_1e-5_angstrom": bool(gap < 1e-5),
            "max_difference_angstrom": float(gap),
        },
        "info": {
            "relaxed_start_hashes_to_the_preopt_input": digest(start_state.model_dump())
            == feeders[0]["geo"],
            "note": "the ensemble seed is placed before its pre-optimisation: not equal",
        },
        "store": {
            "main_sha256": OS.sha256_file(store),
            "wal_sha256": OS.sha256_file(Path(f"{store}-wal"))
            if Path(f"{store}-wal").exists()
            else None,
            "rows_in_store": len(rows),
        },
        "result_sha256": OS.sha256_file(folder / "result.xyz"),
        "recovered": True,
    }


# --- the runs (engine) ----------------------------------------------------------------------------

T5_NODES = ("TS_proline_N", "TS_dma_N", "TS_dma_N14", "TS_proline_O")
"""The Tier 5 commands that run: today's five without ``TS_dma_O``, one command per node."""


def load_plan(plans: Path, stem: str) -> Any:
    """One rendered plan, loaded as a user would."""
    from eta_rxncat.orchestrator.run_plan import load_run_plan

    return load_run_plan(plans / "plans" / f"{stem}.plan.yaml")


def node_plan(plan: Any, ts_node: str) -> Any:
    """The per-node Tier 5 plan: one TS node and its reactants (the primary also the cycle).

    The same rule as ``five_tier.t5_node_plan``, on a plan that is passed in.
    """
    from eta_rxncat.core import ReactionGraph, RunPlan

    binding = next(b for b in plan.ts if b.node_id == ts_node)
    keep = {ts_node, *binding.reactant_node_ids}
    cycles = []
    if ts_node == "TS_proline_O":
        cycles = list(plan.cycles)
        for cycle in cycles:
            keep |= {s.node_id for s in cycle.states}
            keep |= {f.node_id for s in cycle.states for f in s.free_species}
            keep |= {f.node_id for f in (*cycle.overall_reactants, *cycle.overall_products)}
    graph = ReactionGraph.model_validate(
        {
            "schema_version": plan.graph.schema_version,
            "name": f"{plan.graph.name}__{ts_node}",
            "nodes": [n for n in plan.graph.nodes if n.id in keep],
            "thermo": plan.graph.thermo,
        }
    )
    return RunPlan.model_validate(
        {
            **dict(plan),
            "graph": graph,
            "species": [b for b in plan.species if b.node_id in keep],
            "ts": [b for b in plan.ts if b.node_id in keep],
            "cycles": cycles,
            "selectivity_kind": None,
        }
    )


def relax_exo(plan: Any, engine: str, out: Path) -> Any:
    """Relax our pure TS1b_x graft once on ``engine`` at run time and write ``exo_start.json``.

    Held atoms and ``maxiter`` are the exo graft's own (``exo_lists``); the start in the written
    pruned plan is the relaxed state with the template's active atoms.
    """
    import time

    import five_tier as ft
    from e2e_env import recipe_for

    from eta_rxncat.core import MolecularState
    from eta_rxncat.mapping import relax_constrained_core
    from eta_rxncat.optimize import GeometricOptimizer
    from eta_rxncat.orchestrator import build_engine

    node = next(n for n in plan.graph.nodes if n.id == "TS1b_x")
    start = node.templates[0].components[0].state
    _, pre = exo_lists()
    recipe = recipe_for(ft.ENGINE_NAMES[engine])
    started = time.monotonic()
    with ft.scratch_cwd(f"t4.{engine}.exo_start"):
        relaxed = relax_constrained_core(
            start,
            build_engine(recipe.engine_stage, recipe.engine_runtime),
            GeometricOptimizer(),
            list(pre["core"]),
            options={"maxiter": int(pre["maxiter"])},
        )
    state = MolecularState.model_validate(
        {
            **relaxed.final_state.model_dump(),
            "active_atom_indices": list(start.active_atom_indices),
        }
    )
    summary = {
        "pre_relax": {
            "core": list(pre["core"]),
            "maxiter": int(pre["maxiter"]),
            "n_steps": relaxed.n_steps,
            "n_engine_calls": relaxed.n_engine_calls,
            "final_energy_hartree": relaxed.final_energy_hartree,
        },
        "graft": "our TS1a_x and our cyclobutene (own_plans.pure_graft_x)",
    }
    out.mkdir(parents=True, exist_ok=True)
    record = {
        "state": state.model_dump(mode="json"),
        "summary": summary,
        "wall_time_s": time.monotonic() - started,
    }
    (out / "exo_start.json").write_text(
        json.dumps(record, sort_keys=True, indent=1, default=str) + "\n", encoding="utf-8"
    )
    return state


def with_exo_start(plan: Any, state: Any) -> Any:
    """The pruned plan with TS1b_x's template state replaced by the relaxed start."""
    from eta_rxncat.core import RunPlan

    data = plan.model_dump(mode="json")
    for node in data["graph"]["nodes"]:
        if node["id"] == "TS1b_x":
            node["templates"][0]["components"][0]["state"] = state.model_dump(mode="json")
    return RunPlan.model_validate(data)


def run_own_tier(plans: Path, tier: str, engine: str, out: Path, nodes: Sequence[str] = ()) -> Any:
    """Run one tier on one engine from the rendered plans; write the files and the rows.

    The caller has checked the host (SR-2) and set ``ETA_RXNCAT_V090_STATE`` outside the
    repository. A row that fails is written, never raised: a gated row's change is for the table.
    """
    import five_tier as ft
    import v080

    environment = v080.check_environment()
    stem = {"t1": "e2e9/t1.{e}", "t3": "e2e9/t3.{e}"}
    if tier in stem:
        commands = [("main", load_plan(plans, stem[tier].format(e=engine)))]
        evidence = ft.run_tier(tier, engine, out=out, commands=commands)
    elif tier == "t2":
        commands = [
            ("gas", load_plan(plans, f"e2e9/t2.{engine}.gas")),
            ("main", load_plan(plans, f"e2e9/t2.{engine}")),
        ]
        evidence = ft.run_tier(tier, engine, out=out, commands=commands)
    elif tier == "t4":
        unmapped = load_plan(plans, f"e2e8/t4_endo_exo_unmapped.{engine}")
        pruned = load_plan(plans, f"e2e8/t4_mapped_selectivity_pruned.{engine}")
        started = relax_exo(pruned, engine, out)
        commands = [("unmapped", unmapped), ("pruned", with_exo_start(pruned, started))]
        evidence = ft.run_tier(tier, engine, out=out, commands=commands)
    elif tier == "t5":
        whole = load_plan(plans, f"e2e9/t5.{engine}")
        for node in nodes or T5_NODES:
            order = ft.T5_TS_NODES.index(node)
            evidence = ft.run_tier(
                tier, engine, out=out, commands=[(node, node_plan(whole, node))], start_order=order
            )
    else:
        raise ValueError(f"unknown tier {tier!r}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "environment.json").write_text(
        json.dumps(environment, sort_keys=True, indent=1, default=str).replace(
            str(Path.home()), "<home>"
        )
        + "\n",
        encoding="utf-8",
    )
    results = ft.evaluate(ft.case_for(tier), evidence)
    ft.write_assertions(out, results)
    if tier == "t5":
        rows = proline_members(out)
        (out / "proline_members.json").write_text(json.dumps(rows, sort_keys=True, indent=1) + "\n")
    counts = Counter(r.status for r in results)
    print(f"{tier}.{engine}: rows {dict(counts)}")
    return evidence


def run_own_crest(plans: Path, out: Path) -> None:
    """Run the Tier 5 CREST plan once (``eta-rxncat run``), then ``ts_review`` and the proton check.

    The caller sets ``ETA_RXNCAT_CREST`` and ``ETA_RXNCAT_CREST_MEMORY_MAX_MB`` and has checked the
    host. The plan is the rendered ``t5.crest.uma``, whole, as v0.10.0 ran it.
    """
    import os
    import time

    import five_tier as ft

    from eta_rxncat.cli import main as cli_main
    from eta_rxncat.core import SchedulerRun

    plan = load_plan(plans, "e2e9/t5.crest.uma")
    state = ft.state_dir() / "stores" / "t5.crest.uma"
    state.mkdir(parents=True, exist_ok=True)
    store = state / "store.sqlite"
    out.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    with ft.scratch_cwd("t5.crest.uma"):
        code = cli_main(
            ["run", str(plans / "plans" / "e2e9" / "t5.crest.uma.plan.yaml"), "--store", str(store)]
            + ["--out", str(out)]
        )
    wall = time.monotonic() - started
    (out / "command.json").write_text(
        json.dumps({"label": "crest_t5.uma", "order": 0, "wall_time_s": wall, "exit": code})
    )
    if code != 0:
        raise SystemExit(code)
    record = SchedulerRun.model_validate_json((out / "scheduler_run.json").read_bytes())
    ft.ts_review(out, plan, record, store)
    rows = proline_members(out, flat=True)
    (out / "proline_members.json").write_text(json.dumps(rows, sort_keys=True, indent=1) + "\n")
    print(
        f"crest_t5.uma: exit {code}, wall {wall:.0f} s, binary {os.environ.get('ETA_RXNCAT_CREST')}"
    )


# --- the CREST mechanism inputs (R20) -------------------------------------------------------------

CREST_FROZEN = {
    "proline_N": (3, 4, 6, 7, 8, 9, 10, 11, 12),
    "proline_N_loose": (7, 8, 9, 10, 11, 12),
}
"""The two frozen lists of ``tests/data/crest/SOURCES.md`` (0-based): the N_Anti_12 TS blocks."""


def block_text(
    coordinates: Sequence[Any], energies: Sequence[float], symbols: Sequence[str]
) -> str:
    """A ``crest_conformers.xyz`` text (count line, energy line, one row per atom)."""
    out: list[str] = []
    for xyz, energy in zip(coordinates, energies, strict=True):
        out += [str(len(symbols)), f"{energy:18.8f}"]
        out += [f"{s:<2}{x:20.10f}{y:20.10f}{z:20.10f}" for s, (x, y, z) in zip(symbols, xyz)]
    return "\n".join(out) + "\n"


def run_crest_blocks(run: Path, records: Path, out: Path, names: Sequence[str]) -> dict[str, Any]:
    """Run CREST (GFN-FF, ``--cinp``) on our N_Anti_12 TS for each named frozen list.

    The seed is our chosen TS (matched by sha256 to its structure record); each block is written
    as ``<name>.gfnff.crest_conformers.xyz`` beside the seed, and a record with the command, the
    wall time and the file sha256s. The caller set ``ETA_RXNCAT_CREST`` and the memory cap.
    """
    from eta_rxncat.conformers.crest_sampler import CrestRuntime, check_crest, run_crest, write_cinp
    from eta_rxncat.core import MolecularState

    ours = load_ours(run, records)
    symbols, coordinates = ours.ts["N_Anti_12"]
    seed = MolecularState(symbols=symbols, coordinates=coordinates, charge=0, spin_multiplicity=1)
    binary = check_crest(os.environ["ETA_RXNCAT_CREST"])
    runtime = CrestRuntime.from_env()
    out.mkdir(parents=True, exist_ok=True)
    seed_file = out / "TS_proline_N.N_Anti_12.m1.xyz"
    rows = [
        f"{a} {x:.10f} {y:.10f} {z:.10f}" for a, (x, y, z) in zip(seed.symbols, seed.coordinates)
    ]
    seed_file.write_text("\n".join([str(len(rows)), "N_Anti_12 chosen TS", *rows]) + "\n")
    record: dict[str, Any] = {"seed_sha256": _sha(seed_file), "blocks": {}}
    for name in names:
        cinp = write_cinp(CREST_FROZEN[name], len(seed.symbols))
        found = run_crest(binary, seed, cinp, "gfnff", runtime)
        path = out / f"{name}.gfnff.crest_conformers.xyz"
        path.write_text(block_text(found.coordinates, found.energies_hartree, seed.symbols))
        record["blocks"][name] = {
            "frozen_0_based": list(CREST_FROZEN[name]),
            "n_conformers": len(found.coordinates),
            "argv": found.argv,
            "wall_time_s": found.wall_time_s,
            "sha256": _sha(path),
        }
    (out / "crest_blocks.json").write_text(json.dumps(record, sort_keys=True, indent=1) + "\n")
    return record


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# --- the table of changed rows (SPEC 4) ---------------------------------------------------------

OLD_FIXTURES = HERE.parents[0] / "fixtures" / "v0.10.0"
PRE_RULED_UMA_ROWS = ("t5.dma_O13_ts_gate", "t5.dma_gap_negative")
"""Fail on UMA because O_13 was dropped (TJ, 2026-12-21): on the page, never a stop (SPEC 1)."""
TIER_ENGINES = tuple(f"t{n}.{e}" for n in range(1, 6) for e in ("gfn2", "uma"))


def classify_row(old: Mapping[str, Any] | None, new: Mapping[str, Any] | None) -> str:
    """How one row changed: ``same``, ``stop`` (gated pass to fail), ``pre_ruled``, ``new_fail``...

    ``old`` and ``new`` are rows of the two ``assertions.json`` files, or ``None`` when a side has
    no such row. A gated row has status ``pass`` or ``fail``.
    """
    if old is None or new is None:
        return "row_missing"
    a, b = old["status"], new["status"]
    if a == "pass" and b == "fail":
        return (
            "pre_ruled" if (new["id"] in PRE_RULED_UMA_ROWS and new["engine"] == "uma") else "stop"
        )
    if a == "not_computable" and b == "fail":
        return "new_fail"
    if a != b:
        return "status_changed"
    return "same" if old["value"] == new["value"] else "value_changed"


def changed_rows(old_root: Path, new_root: Path) -> dict[str, Any]:
    """Every row of both ``assertions.json`` files, joined by id, with its class.

    Built from the files of all ten tier x engine runs; a row in only one of them is listed.
    """
    table = []
    for label in TIER_ENGINES:
        old_file, new_file = (
            old_root / label / "assertions.json",
            new_root / label / "assertions.json",
        )
        old = {r["id"]: r for r in json.loads(old_file.read_text())}
        new = {r["id"]: r for r in json.loads(new_file.read_text())} if new_file.exists() else {}
        for row_id in sorted(set(old) | set(new)):
            o, n = old.get(row_id), new.get(row_id)
            table.append(
                {
                    "run": label,
                    "id": row_id,
                    "class": classify_row(o, n),
                    "old": None if o is None else {"status": o["status"], "value": o["value"]},
                    "new": None if n is None else {"status": n["status"], "value": n["value"]},
                    "bound": (n or o or {}).get("bound"),
                    "unit": (n or o or {}).get("unit"),
                }
            )
    counts = Counter(r["class"] for r in table)
    return {
        "rows": table,
        "counts": dict(counts),
        "stop": [r for r in table if r["class"] == "stop"],
        "no_gated_row_went_from_pass_to_fail_except": list(PRE_RULED_UMA_ROWS),
    }


# --- the command line ---------------------------------------------------------------------------


def _plans_command(args: argparse.Namespace) -> int:
    run, out = Path(args.run), Path(args.out)
    paths = write_plans(run, out)
    records = [plan_record(stem, path) for stem, path in paths.items()]
    (out / "plans.json").write_text(json.dumps(records, sort_keys=True, indent=1) + "\n")
    bad = [r["stem"] for r in records if r["unexpected"] or not r["frozen_lists_equal"]]
    print(
        f"{len(records)} plans rendered, {len(run_stems())} run; unexpected differences in: {bad}"
    )
    return 1 if bad else 0


def _link_command(args: argparse.Namespace) -> int:
    record = link_o_anti_10(Path(args.run), Path(args.store))
    target = Path(args.out) / "O_Anti_10.try2_link.json"
    target.write_text(json.dumps(record, sort_keys=True, indent=1) + "\n")
    print(f"wrote {target.name}: {len(record['rows'])} rows, checks {record['checks']}")
    return 0 if all(v for k, v in record["checks"].items() if isinstance(v, bool)) else 1


def _crest_command(args: argparse.Namespace) -> int:
    run_own_crest(Path(args.plans), Path(args.out))
    return 0


def _blocks_command(args: argparse.Namespace) -> int:
    record = run_crest_blocks(Path(args.run), Path(args.records), Path(args.out), args.names)
    print({k: (v["n_conformers"], round(v["wall_time_s"])) for k, v in record["blocks"].items()})
    return 0


def _rows_command(args: argparse.Namespace) -> int:
    record = changed_rows(OLD_FIXTURES, Path(args.new))
    Path(args.out).write_text(json.dumps(record, sort_keys=True, indent=1) + "\n")
    print(f"rows {record['counts']}; stop rows: {[r['id'] for r in record['stop']]}")
    return 1 if record["stop"] else 0


def _tier_command(args: argparse.Namespace) -> int:
    run_own_tier(Path(args.plans), args.tier, args.engine, Path(args.out), args.nodes)
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Run one step; see the module docstring."""
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    plans = sub.add_parser("plans")
    plans.add_argument("--run", required=True)
    plans.add_argument("--out", required=True)
    link = sub.add_parser("link")
    link.add_argument("--run", required=True)
    link.add_argument("--store", required=True)
    link.add_argument("--out", required=True)
    tier = sub.add_parser("tier")
    tier.add_argument("--plans", required=True)
    tier.add_argument("--tier", required=True)
    tier.add_argument("--engine", required=True)
    tier.add_argument("--out", required=True)
    tier.add_argument("--nodes", nargs="*", default=[])
    crest = sub.add_parser("crest")
    crest.add_argument("--plans", required=True)
    crest.add_argument("--out", required=True)
    blocks = sub.add_parser("crest-blocks")
    blocks.add_argument("--run", required=True)
    blocks.add_argument("--records", required=True)
    blocks.add_argument("--out", required=True)
    blocks.add_argument("--names", nargs="+", required=True)
    rows = sub.add_parser("rows")
    rows.add_argument("--new", required=True)
    rows.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    if args.command == "crest-blocks":
        return _blocks_command(args)
    if args.command == "rows":
        return _rows_command(args)
    if args.command == "crest":
        return _crest_command(args)
    if args.command == "tier":
        return _tier_command(args)
    if args.command == "plans":
        return _plans_command(args)
    return _link_command(args)


if __name__ == "__main__":
    sys.exit(main())
