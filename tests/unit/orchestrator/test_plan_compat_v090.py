"""C-1 and R7, R29: v0.9.0's plan fields and audit list leave a v0.8.0 run and plan as they were.

The fake-engine runs are ``test_scheduler``'s toy plans. Their ``result_projection`` digests were
computed at the base (``4fcc4c7``, v0.8.0 ``35175bb``) before any audit existed; the audit records
sit beside the projection, never in it (M-3).
"""

import hashlib
import json
import re
from pathlib import Path
from typing import Any

import pytest
from json_close import assert_json_close, first_string_key, scale_first_float, snapshot_bytes
from test_scheduler import (
    etkdg_plan,
    freeze_core_only,
    run,
    stubs,  # noqa: F401  (an autouse fixture)
    toy_plan,
)

from eta_rxncat.core import RunPlan, SchedulerRun
from eta_rxncat.orchestrator.run_plan import bind_plan, load_run_plan
from eta_rxncat.orchestrator.scheduler import canonical_json, result_projection
from eta_rxncat.review import export_scheduler_run
from eta_rxncat.store import ArtifactStore

PROJECTION_SHA256 = {
    "default": "fc147e9dfd217e4eaf9e613f57136ae466eb76fb8c0b0497eb9bca71bdf599bb",
    "fall_through": "a4ea645174f02082473d0a187a85ae302aa62e1fdf86ad725b2346668138492a",
    "two_levels": "c3bf89c30f4c7203dc42296d7b02d5d6f9e4d87aa2d5b74b377321c489bea7f0",
}
"""The pins' bytes are the snapshots ``data/plan_compat_v090_<name>.json``, taken in the no-extras
numpy fork (2.5.5), where these digests hold. The extras fork (numpy 2.4.6) differs in the last bits
of a float (about 4e-15 relative), so the test compares the live projection to the snapshot at
``rel_tol=1e-12`` after checking that the snapshot's sha256 is the unchanged pin."""

DATA = Path(__file__).parent / "data"


def variants() -> dict[str, RunPlan]:
    """The toy plans whose projections are pinned."""
    return {
        "default": toy_plan(),
        "fall_through": toy_plan(endo=("two_imag", "seed")),
        "two_levels": toy_plan(opt_level_ids=["low", "mid"]),
    }


def pop_node_energies(nodes: dict[str, Any]) -> None:
    """Check each live node holds E on exactly the levels that have G, then drop it.

    The pins predate the node electronic energy (ADR-0093); the snapshots are compared without
    it (lead ruling A on OPR.0.10.3.1).
    """
    for node in nodes.values():
        levels = set(node["g_hartree_by_level"])
        assert ("e_hartree_by_level" in node) == bool(levels)
        assert set(node.pop("e_hartree_by_level", {})) == levels


def projection_sha256(record: SchedulerRun) -> str:
    """The digest of the canonical projection."""
    return hashlib.sha256(canonical_json(result_projection(record))).hexdigest()


@pytest.mark.parametrize("name", sorted(PROJECTION_SHA256))
def test_the_projection_is_byte_equal_to_the_base(
    name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R29: no audit changes any node, task, pruning, cycle or selectivity of a run.

    The pins predate v0.10.0, so every sampler is ``etkdg`` and only the core is frozen.
    """
    freeze_core_only(monkeypatch)
    snapshot = snapshot_bytes(DATA / f"plan_compat_v090_{name}.json", PROJECTION_SHA256[name])
    record = run(etkdg_plan(variants()[name]), tmp_path / "s.sqlite")
    projection = result_projection(record)
    pop_node_energies(projection["nodes"])
    assert_json_close(projection, json.loads(snapshot))


def test_the_projection_pin_still_catches_a_real_change() -> None:
    """A float moved by 1e-9 relative, or a changed status string, fails the comparison."""
    snapshot = json.loads(
        snapshot_bytes(DATA / "plan_compat_v090_default.json", PROJECTION_SHA256["default"])
    )
    assert_json_close(snapshot, snapshot)
    with pytest.raises(AssertionError, match="beyond tolerance"):
        assert_json_close(scale_first_float(snapshot, 1 + 1e-9), snapshot)
    changed, path = first_string_key(snapshot)
    with pytest.raises(AssertionError, match=re.escape(path)):
        assert_json_close(changed, snapshot)


def test_the_audit_list_is_outside_the_projection(tmp_path: Path) -> None:
    """M-3: dropping the audits changes no projected byte."""
    record = run(toy_plan(), tmp_path / "s.sqlite")
    bare = record.model_copy(update={"topology_audits": []})
    assert canonical_json(result_projection(bare)) == canonical_json(result_projection(record))
    assert "topology_audits" not in result_projection(record)


def test_a_run_without_audits_serialises_without_the_key(tmp_path: Path) -> None:
    """R7: the list is omitted when empty, so a v0.8.0 record reads back unchanged."""
    record = run(toy_plan(), tmp_path / "s.sqlite")
    bare = record.model_copy(update={"topology_audits": []})
    dumped = bare.model_dump(mode="json")
    assert "topology_audits" not in dumped
    assert SchedulerRun.model_validate_json(bare.model_dump_json()) == bare


def test_a_plan_at_the_defaults_dumps_without_the_new_fields() -> None:
    """C-1: ``topology_policy`` and ``spectator_rings`` are absent from a default plan's dump."""
    dumped = toy_plan().model_dump(mode="json")
    assert "topology_policy" not in dumped
    assert all("spectator_rings" not in b for b in dumped["species"])
    assert all("spectator_rings" not in t for b in dumped["ts"] for t in b["templates"])


def test_v080_run_and_plan_pair_exports_unchanged(tmp_path: Path) -> None:
    """C-1: a run and plan in v0.8.0's shape (no audits, no new plan keys) is accepted as is."""
    plan = toy_plan()
    path = tmp_path / "s.sqlite"
    record = run(plan, path)
    run_json: dict[str, Any] = json.loads(record.model_dump_json())
    run_json.pop("topology_audits", None)
    old_run = SchedulerRun.model_validate(run_json)
    plan_json = json.loads(plan.model_dump_json())
    assert "topology_policy" not in plan_json
    old_plan = RunPlan.model_validate(plan_json)
    assert old_run.topology_audits == []
    with ArtifactStore(path) as store:
        old = export_scheduler_run(old_run, old_plan, store)
        new = export_scheduler_run(record, plan, store)
    # slice 04 adds the optional ``topology`` section from the audits; nothing else differs
    assert old.topology is None and new.topology
    assert old == new.model_copy(update={"topology": None})


def test_a_non_default_plan_round_trips_and_changes_the_digest() -> None:
    """C-1: a ``report`` policy and a ring round-trip, show in the dump and move the digest."""
    base = toy_plan()
    base_digest = hashlib.sha256(canonical_json(base.model_dump(mode="json"))).hexdigest()

    report = toy_plan(topology_policy="report")
    assert report.model_dump(mode="json")["topology_policy"] == "report"
    assert RunPlan.model_validate(json.loads(report.model_dump_json())) == report

    data = base.model_dump(mode="json")
    data["species"][0]["spectator_rings"] = [[0, 1, 2]]
    data["ts"][0]["templates"][0]["spectator_rings"] = [[0, 1, 2]]
    ringed = RunPlan.model_validate(data)
    dumped = ringed.model_dump(mode="json")
    assert dumped["species"][0]["spectator_rings"] == [[0, 1, 2]]
    assert dumped["ts"][0]["templates"][0]["spectator_rings"] == [[0, 1, 2]]
    assert RunPlan.model_validate(json.loads(ringed.model_dump_json())) == ringed

    digests = {
        hashlib.sha256(canonical_json(p.model_dump(mode="json"))).hexdigest()
        for p in (report, ringed)
    }
    assert base_digest not in digests and len(digests) == 2


def test_a_plan_file_with_the_new_fields_loads_and_binds(tmp_path: Path) -> None:
    """The file loader and the binder accept ``topology_policy`` and ``spectator_rings``."""
    data = toy_plan().model_dump(mode="json")
    data["topology_policy"] = "report"
    data["species"][0]["spectator_rings"] = [[0, 1, 2]]
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    plan = load_run_plan(path)
    assert plan.topology_policy == "report"
    assert plan.species[0].spectator_rings == [[0, 1, 2]]
    assert bind_plan(plan).plan == plan


def test_a_bad_ring_is_refused() -> None:
    """A ring needs 3 or more distinct atoms inside the component."""
    base = toy_plan().model_dump(mode="json")
    for ring in ([0, 1], [0, 0, 1], [0, 1, 99]):
        data = json.loads(json.dumps(base))
        data["species"][0]["spectator_rings"] = [ring]
        with pytest.raises(ValueError):
            RunPlan.model_validate(data)
    with pytest.raises(ValueError):
        toy_plan(topology_policy="sometimes")
