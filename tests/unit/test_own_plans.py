"""Tests for the new run plans and the proton check (v0.10.7, slice 05).

``tests/e2e/own_plans.py`` renders today's 17 plans with eta's own structures. These tests run it
offline, with no engine, no run folder and no structure of any paper. They show that

* the proton check counts a proton 2.1 A from its other atom, refuses one at 2.3 A, and names a
  proton that has moved;
* the 17 plans are the 17 of the SPEC, 15 of them run, and each one has an engine and a tier;
* the comparison with today's plans names a structure, an own embed, a proton move and the removed
  node as their own kinds, and calls anything else ``other``;
* a species with no seed takes an own embed from its SMILES, and that state feeds nothing but
  symbols, charge and the atom-order check: two different embeds bind to equal species specs;
* a file of the run folder that is not the one its record names is refused.
"""

import sys
from collections import Counter
from pathlib import Path
from typing import Any

import pytest
import yaml
from our_structures import our_xyz

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "e2e"))
import own_plans as op  # noqa: E402
import own_structures as os_  # noqa: E402

from eta_rxncat.core import RunPlan  # noqa: E402
from eta_rxncat.orchestrator.run_plan import bind_plan, load_run_plan  # noqa: E402


def _coords(n: int, h: int, here: int, there: int, d_here: float, d_there: float) -> Any:
    """Atoms far apart, with H at the origin and its two partners at the given distances."""
    out = [(50.0 + 5.0 * i, 0.0, 0.0) for i in range(n)]
    out[h] = (0.0, 0.0, 0.0)
    out[here] = (d_here, 0.0, 0.0)
    out[there] = (0.0, d_there, 0.0)
    return out


@pytest.mark.parametrize("name", sorted(os_.PROLINE_PROTON))
def test_proton_at_2_1_counts_and_at_2_3_is_refused(name: str) -> None:
    """The limit is 2.2 A on the atom the proton is not on."""
    h, here, there = os_.PROLINE_PROTON[name]
    near = op.proton_status(name, _coords(40, h, here, there, 1.0, 2.1))
    assert near["counts"] and near["reason"] is None and not near["moved"]
    assert near["held_by"] == here and near["other"] == there
    far = op.proton_status(name, _coords(40, h, here, there, 1.0, 2.3))
    assert not far["counts"] and far["reason"] == "proton_over_2.2"
    assert far["distance_to_other_angstrom"] == pytest.approx(2.3)


@pytest.mark.parametrize("name", sorted(os_.PROLINE_PROTON))
def test_a_moved_proton_counts_and_is_named(name: str) -> None:
    """The proton sits on the atom it may move to: it counts, and the row says it moved."""
    h, here, there = os_.PROLINE_PROTON[name]
    moved = op.proton_status(name, _coords(40, h, here, there, 1.9, 1.0))
    assert moved["counts"] and moved["moved"]
    assert moved["held_by"] == there and moved["other"] == here
    assert moved["named"] == f"H{h} moved from atom {here} to atom {there}"


def test_the_17_plans_are_the_spec_s_and_15_run() -> None:
    """Six plans in e2e8, eleven in e2e9; the DFT ladder and the graft unit are not run."""
    stems = op.stems()
    assert len(stems) == 17 and len(set(stems)) == 17
    assert sum(s.startswith("e2e8/") for s in stems) == 6
    run = op.run_stems()
    assert len(run) == 15 and not set(run) & set(op.NOT_RUN)
    tiers = Counter(op.tier_of(s) for s in run)
    assert tiers == {"t1": 2, "t2": 4, "t3": 2, "t4": 4, "t5": 3}
    assert {op.engine_of(s) for s in stems} == {"gfn2", "uma"}
    assert op.engine_of("e2e9/t5.crest.uma") == "uma"
    assert op.engine_of("e2e9/t2.gfn2.gas") == "gfn2"


def test_the_comparison_names_each_kind_and_leaves_other_empty_for_a_clean_diff() -> None:
    """A coordinate, an embed, a proton move and a removed node each get their kind."""

    def state(x: float) -> dict[str, Any]:
        return {"symbols": ["C"], "coordinates": [[x, 0.0, 0.0]], "charge": 0}

    def plan(x: float, with_dropped: bool, moves: bool) -> dict[str, Any]:
        nodes = [
            {"id": "a", "templates": [{"id": "t", "components": [{"state": state(x)}]}]},
            {"id": "propanal", "templates": [{"id": "t1", "components": [{"state": state(x)}]}]},
        ]
        ts = [
            {
                "node_id": "a",
                "templates": [
                    {"template_id": "t", **({"allowed_h_moves": [[1, 2, 3]]} if moves else {})}
                ],
            }
        ]
        if with_dropped:
            nodes.append(
                {
                    "id": op.DROPPED_NODE,
                    "templates": [{"id": "O_13", "components": [{"state": state(0.5)}]}],
                }
            )
            ts.append({"node_id": op.DROPPED_NODE, "templates": [{"template_id": "O_13"}]})
        return {"graph": {"nodes": nodes}, "species": [], "ts": ts}

    rows = op.compare(plan(0.0, True, False), plan(1.0, False, True))
    kinds = Counter(r["kind"] for r in rows)
    assert kinds["structure"] == 1 and kinds["own_embed"] == 1 and kinds["proton_move"] == 1
    assert kinds["removed_node"] > 0 and "other" not in kinds
    assert op.compare(plan(0.0, False, False), plan(0.0, False, False)) == []
    changed = plan(0.0, False, False)
    changed["ts"][0]["templates"][0]["forming_bonds"] = [[1, 2]]
    assert {r["kind"] for r in op.compare(plan(0.0, False, False), changed)} == {"other"}


def _plan_with_our_seeds(folder: Path) -> Path:
    """A copy of the committed Tier 5 UMA plan whose ``seed_xyz`` name our structures.

    The committed plan still names the old Cheong files for its three seeded species (slice 09
    changes the plan itself); the copy lets this unit test read ours instead (v0.10.7, slice 07).
    """
    data = yaml.safe_load(op.committed_path("e2e9/t5.uma").read_text(encoding="utf-8"))
    for binding in data["species"]:
        if "seed_xyz" in binding:
            binding["seed_xyz"] = [str(our_xyz(name)) for name in binding["seed_xyz"]]
    path = folder / "t5.uma.plan.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


def _tier5_data(seed: int, folder: Path) -> dict[str, Any]:
    """The committed Tier 5 UMA plan as data, the two SMILES-bound states from an own embed."""
    data = load_run_plan(_plan_with_our_seeds(folder)).model_dump(mode="json")
    smiles = {b["node_id"]: b["smiles"] for b in data["species"]}
    for node in data["graph"]["nodes"]:
        if node["id"] in op.UNSEEDED_NODES:
            symbols, coords = op.own_embed(smiles[node["id"]], seed)
            state = node["templates"][0]["components"][0]["state"]
            assert state["symbols"] == symbols
            state["coordinates"] = [list(c) for c in coords]
    return dict(data)


def _unseeded_coords(data: dict[str, Any]) -> list[Any]:
    return [
        n["templates"][0]["components"][0]["state"]["coordinates"]
        for n in data["graph"]["nodes"]
        if n["id"] in op.UNSEEDED_NODES
    ]


def test_an_own_embed_feeds_only_symbols_charge_and_the_atom_order_check(tmp_path: Path) -> None:
    """Two different embeds of propanal and the product bind to equal species specs."""
    specs = []
    for seed in (1, 2):
        bound = bind_plan(RunPlan.model_validate(_tier5_data(seed, tmp_path)))
        specs.append({n: [b.spec for b in bound.species[n]] for n in op.UNSEEDED_NODES})
    assert specs[0] == specs[1]
    assert _unseeded_coords(_tier5_data(1, tmp_path)) != _unseeded_coords(
        _tier5_data(2, tmp_path)
    ), "same embeds"


def test_own_embed_is_in_addhs_order_and_deterministic() -> None:
    """Same SMILES and seed give the same state; the symbols are those of ``AddHs(smiles)``."""
    from rdkit import Chem

    a = op.own_embed("CCC=O")
    assert a == op.own_embed("CCC=O")
    assert a[0] == [x.GetSymbol() for x in Chem.AddHs(Chem.MolFromSmiles("CCC=O")).GetAtoms()]


def test_a_file_that_is_not_the_one_its_record_names_is_refused(tmp_path: Path) -> None:
    """The sha256 of a run-folder file must equal the record's."""
    path = tmp_path / "x.xyz"
    path.write_text("1\nx\nH 0.0 0.0 0.0\n")
    with pytest.raises(op.RunMismatch):
        op._checked(path, "0" * 64, "x")
    symbols, coords = op._checked(path, op.OS.sha256_file(path), "x")
    assert symbols == ["H"] and len(coords) == 1
