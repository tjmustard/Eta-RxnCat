"""A failed TS's last frame reaches the export (v0.10.4 slice 05, R20b).

When every template of a TS node failed there is no chosen unit, so the run has no ensemble; the
export takes only ``last_frame_identity`` from the first-ranked attempt.
"""

import sys
from pathlib import Path
from typing import Any

ORCHESTRATOR = Path(__file__).parents[1] / "orchestrator"
sys.path.insert(0, str(ORCHESTRATOR))

from test_scheduler import (  # noqa: E402
    run,
    stubs,  # noqa: F401  (an autouse fixture)
    toy_plan,
)

import eta_rxncat.review.export as export_module  # noqa: E402
from eta_rxncat.core import LastFrameIdentity, RunPlan, SchedulerRun  # noqa: E402
from eta_rxncat.review import RunData, canonical_run_data_json, export_scheduler_run  # noqa: E402
from eta_rxncat.store import ArtifactStore  # noqa: E402

FRAME = LastFrameIdentity(reason="h_not_single_parent", h_moved=[(7, 2, 3)])
OTHER = LastFrameIdentity(reason="heavy_bonds_differ")


def export(path: Path, record: SchedulerRun, plan: RunPlan) -> RunData:
    """Export ``record`` from the store at ``path``."""
    with ArtifactStore(path) as store:
        return export_scheduler_run(record, plan, store)


def with_frame(
    record: SchedulerRun,
    node_id: str,
    first: LastFrameIdentity | None,
    later: LastFrameIdentity | None,
) -> SchedulerRun:
    """``record`` with ``first`` on the node's first-ranked unit, ``later`` on all others."""
    units = [u for u in record.ts_units if u.node_id == node_id]
    top = min(units, key=lambda u: u.template_id).template_id  # TSn1 ranks before TSn2
    changed = [
        u.model_copy(
            update={
                "ensemble": u.ensemble.model_copy(
                    update={"last_frame_identity": first if u.template_id == top else later}
                )
            }
        )
        if u.node_id == node_id and u.ensemble is not None
        else u
        for u in record.ts_units
    ]
    return record.model_copy(update={"ts_units": changed})


def failed(path: Path) -> tuple[SchedulerRun, RunPlan]:
    """A run whose node ``TSn`` has two templates, neither of which works."""
    plan = toy_plan(endo=("two_imag", "two_imag"))
    return run(plan, path), plan


def candidates_of(data: RunData, node_id: str) -> list[Any]:
    """The node's exported candidates."""
    return [c for c in data.candidates if c.node_id == node_id]


def test_a_failed_node_exports_its_first_ranked_last_frame(tmp_path: Path) -> None:
    """Test 1: the frame is the first-ranked unit's, not a later one's.

    Mutations: dropping the fallback omits the field; taking the last-ranked unit (``reversed``)
    exports ``heavy_bonds_differ``.
    """
    record, plan = failed(tmp_path / "s.sqlite")
    data = export(tmp_path / "s.sqlite", with_frame(record, "TSn", FRAME, OTHER), plan)
    found = candidates_of(data, "TSn")
    assert found
    for candidate in found:
        identity = candidate.last_frame_identity
        assert identity is not None and identity.reason_code == FRAME.reason
        assert len(identity.h_moved) == 1 and len(identity.h_moved[0]) == 3
        assert identity.h_moved[0][0].endswith("7")  # the H's label ends with its index


def test_without_a_recorded_frame_the_export_is_byte_equal(tmp_path: Path) -> None:
    """Test 2: no ``last_frame_identity`` on the unit, no key, the document unchanged."""
    record, plan = failed(tmp_path / "s.sqlite")
    data = export(tmp_path / "s.sqlite", record, plan)
    assert all(c.last_frame_identity is None for c in data.candidates)
    assert b"last_frame_identity" not in canonical_run_data_json(data)


def test_a_chosen_template_changes_nothing(tmp_path: Path) -> None:
    """Test 3: with a chosen template the fallback is not taken (the old path is unchanged)."""
    plan = toy_plan()
    record = run(plan, tmp_path / "s.sqlite")
    data = export(tmp_path / "s.sqlite", record, plan)
    assert all(c.last_frame_identity is None for c in data.candidates)
    assert b"last_frame_identity" not in canonical_run_data_json(data)
    units = [u for u in record.ts_units if u.node_id == "TSn"]
    assert export_module._failed_last_frame(units[0], units, units[0].template_id) is None
