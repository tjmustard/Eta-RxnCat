"""``SchedulerRun.topology_audits`` from the scheduler (v0.9.0 R3-R5, R7) on the toy graph.

The runs are ``test_refine_scheduler``'s: water species and the TS1a_n stub surface on a fake
engine. Nothing there changes topology, so every species audit is intact and kept.
"""

from pathlib import Path

from test_refine_scheduler import (
    reference_stubs,  # noqa: F401  (an autouse fixture)
    refine_plan,
    run,
)
from test_scheduler import (
    stubs,  # noqa: F401  (an autouse fixture)
    toy_plan,
)

from eta_rxncat.core import topology_audit_order
from eta_rxncat.orchestrator.scheduler import canonical_json, result_projection


def test_species_and_ts_samples_are_recorded_in_canonical_order(tmp_path: Path) -> None:
    """Each water component has an audit; TS samples are recorded, sorted by the contract key."""
    # the default exo pathway is "costly" and its product is pruned; "seed" runs every node
    record = run(toy_plan(exo=("seed",)), tmp_path / "s.sqlite")
    audits = record.topology_audits
    assert audits == sorted(audits, key=topology_audit_order)
    species = [a for a in audits if a.role == "species_member"]
    assert {(a.node_id, a.template_id, a.component_index, a.level_id) for a in species} == {
        (node_id, "t1", 0, "low") for node_id in ("Dn", "Dx", "R")
    }
    assert all(a.stage_kind == "geometry_opt" and a.check == "after_optimize" for a in species)
    assert all(a.disposition == "kept" and a.reason_code is None for a in species)
    assert all(a.audit.intact_bool and a.start_matches_declared_bool for a in species)
    samples = [a for a in audits if a.role == "ts_sample"]
    assert samples and {a.node_id for a in samples} <= {"TSn", "TSx"}
    assert all(a.check == "ts_sample" and a.stage_kind == "ts_opt" for a in samples)
    assert all(a.component_index is None and a.start_matches_declared_bool is None for a in samples)
    assert all(a.disposition == "recorded" and a.reason_code is None for a in samples)
    assert all(a.audit.allowed_changes == [(1, 2), (3, 5)] for a in samples)


def test_report_policy_changes_no_projected_byte(tmp_path: Path) -> None:
    """Where nothing changes, ``gate`` and ``report`` run the same."""
    gate = run(toy_plan(), tmp_path / "gate.sqlite")
    report = run(toy_plan(topology_policy="report"), tmp_path / "report.sqlite")
    assert canonical_json(result_projection(gate)) == canonical_json(result_projection(report))
    assert [a.disposition for a in report.topology_audits] == [
        a.disposition for a in gate.topology_audits
    ]


def test_reoptimize_audits_its_own_level_and_ts_refine_records_its_members(tmp_path: Path) -> None:
    """R4: a reoptimize level audits the species again; ts_refine records each refined TS."""
    record = run(refine_plan("reoptimize", "ts_refine"), tmp_path / "s.sqlite")
    high = [a for a in record.topology_audits if a.level_id == "high"]
    assert {a.node_id for a in high if a.role == "species_member"} == {"R", "Dn", "Dx"}
    refined = [a for a in high if a.role == "refined_member"]
    assert {a.node_id for a in refined} == {"TSn", "TSx"}
    assert all(a.check == "refined_ts" and a.disposition == "recorded" for a in refined)
    assert all(a.audit.allowed_changes == [(1, 2), (3, 5)] for a in refined)
    assert all(a.template_id in ("TSn1", "TSx1") for a in refined)


def test_a_single_point_level_does_not_repeat_the_species_audits(tmp_path: Path) -> None:
    """A single point re-reads its start geometry's optimizations: no second record at its level."""
    record = run(refine_plan("single_point"), tmp_path / "s.sqlite")
    assert not [a for a in record.topology_audits if a.level_id == "high"]
    assert {a.level_id for a in record.topology_audits} == {"low"}
