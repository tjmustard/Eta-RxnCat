"""The scheduler export judges each TS with the forming window its run used (v0.10.1, slice 05).

The ``short`` saddle of ``test_seeds_only_window`` has both forming bonds at 1.75 Angstrom: below
the validator's default 1.90 minimum, inside [1.55, 2.55]. A grafted candidate's windows are those
of the plan that produced the record, bound by the same lookup (the slice 03 audit's ruling).
"""

import hashlib
import sys
from pathlib import Path
from typing import Any

import pytest

TESTS = Path(__file__).parents[2]
sys.path.insert(0, str(TESTS / "unit" / "orchestrator"))
sys.path.insert(0, str(TESTS / "unit" / "mapping"))

import test_scheduler as sch  # noqa: E402
import test_ts_ensemble as surface  # noqa: E402
from test_scheduler import stubs  # noqa: E402, F401  (an autouse fixture)
from test_scheduler_wiring import candidate_plan  # noqa: E402
from test_seeds_only_window import (  # noqa: E402
    WINDOW,
    identity,
    short_saddle,  # noqa: F401  (a fixture)
    windowed_toy,
)

import eta_rxncat  # noqa: E402
import eta_rxncat.orchestrator.scheduler as scheduler  # noqa: E402
from eta_rxncat.core import RunPlan, SchedulerRun, TSUnitRecord, TSValidationOptions  # noqa: E402
from eta_rxncat.orchestrator.run_plan import bind_plan  # noqa: E402
from eta_rxncat.orchestrator.scheduler import canonical_json  # noqa: E402
from eta_rxncat.orchestrator.ts import with_forming_window  # noqa: E402
from eta_rxncat.review import canonical_run_data_json, export_scheduler_run  # noqa: E402
from eta_rxncat.review.export import (  # noqa: E402
    _plan_species,
    _shared_run,
    _window_options,
)
from eta_rxncat.store import ArtifactStore  # noqa: E402

OUT_OF_WINDOW = "forming_distance_out_of_window"
FIXTURES = TESTS / "fixtures" / "v0.9.0"


def digest(plan: RunPlan) -> str:
    """The plan digest the scheduler records."""
    return hashlib.sha256(canonical_json(plan.model_dump(mode="json"))).hexdigest()


def identities(record: SchedulerRun, plan: RunPlan, path: Path, node_id: str) -> dict[str, Any]:
    """``template id -> TS identities`` of one node's exported samples."""
    with ArtifactStore(path) as store:
        data = export_scheduler_run(record, plan, store)
    (unit,) = [c for c in data.candidates if c.node_id == node_id]
    found: dict[str, list[Any]] = {}
    for sample in unit.sample_dispositions:
        if sample.identity is not None:
            found.setdefault(sample.template_id, []).append(sample.identity)
    return found


def with_windows(plan: RunPlan, windows: dict[str, tuple[float, float] | None]) -> RunPlan:
    """``plan`` with the forming window of the named TS templates replaced."""
    ts = [
        binding.model_copy(
            update={
                "templates": [
                    t.model_copy(update={"forming_window_angstrom": windows[t.template_id]})
                    if t.template_id in windows
                    else t
                    for t in binding.templates
                ]
            }
        )
        for binding in plan.ts
    ]
    return plan.model_copy(update={"ts": ts})


@pytest.fixture
def gated_identity(monkeypatch: pytest.MonkeyPatch) -> None:
    """The toy level is GFN2-tagged, which gates no distance (ADR-0047): gate the full identity."""
    monkeypatch.setattr(scheduler, "member_gates_for", lambda level, **kw: identity)


@pytest.mark.usefixtures("short_saddle", "gated_identity")
def test_a_ts_accepted_under_its_window_exports_as_in_window(tmp_path: Path) -> None:
    """Requirement 7: in window with the run's window, out of it once the window is removed."""
    path = tmp_path / "s.sqlite"
    plan = windowed_toy(WINDOW)
    record = sch.run(plan, path)
    assert record.nodes["TSn"].status == "computed"

    samples = identities(record, plan, path, "TSn")["TSn1"]
    assert samples
    for found in samples:
        assert found.passed_bool is True
        assert OUT_OF_WINDOW not in found.reason_codes
        assert all(1.55 <= d.distance_angstrom < 1.90 for d in found.forming_distances)

    # the same record and rows, read with a plan that has no window
    bare = windowed_toy(None)
    unwindowed = record.model_copy(update={"plan_sha256": digest(bare)})
    for found in identities(unwindowed, bare, path, "TSn")["TSn1"]:
        assert found.passed_bool is False
        assert OUT_OF_WINDOW in found.reason_codes


@pytest.mark.usefixtures("short_saddle", "gated_identity")
def test_each_fallback_template_is_judged_with_its_own_window(tmp_path: Path) -> None:
    """Rank 1's window refuses its TS and the walk falls through to rank 2 and its window."""
    path = tmp_path / "s.sqlite"
    plan = with_windows(
        sch.toy_plan(endo=("short", "short"), exo=("seed",)),
        {"TSn1": (2.0, 2.2), "TSn2": WINDOW},
    )
    record = sch.run(plan, path)
    assert record.nodes["TSn"].template_id_used == "TSn2"

    found = identities(record, plan, path, "TSn")
    assert found["TSn1"] and found["TSn2"]
    assert all(OUT_OF_WINDOW in i.reason_codes for i in found["TSn1"])
    assert all(i.passed_bool for i in found["TSn2"])


def shared(plan: RunPlan, node_id: str) -> Any:
    """The ``RecordRun`` the export builds for one rank-1 unit of ``node_id``."""
    ids, _ = _plan_species(plan)
    template_id = bind_plan(plan).ts[node_id].templates[0].template_id
    record = sch.SchedulerRun.model_validate_json(
        (FIXTURES / "t4.uma" / "scheduler_run.json").read_bytes()
    )
    unit = record.ts_units[0]
    unit = TSUnitRecord.model_validate(
        {
            **unit.model_dump(),
            "node_id": node_id,
            "template_id": template_id,
            "ensemble": None,
            "samples": [],
            "fallback": {
                "node_id": node_id,
                "attempts": [
                    {
                        "template_id": template_id,
                        "rank": 1,
                        "outcome": "chosen",
                        "reason": None,
                        "wall_time_s": 0.0,
                    }
                ],
                "chosen_template_id": template_id,
                "stop_reason": None,
            },
        }
    )
    windows = {
        t.template_id: t.forming_window_angstrom for t in bind_plan(plan).ts[node_id].templates
    }
    return _shared_run(
        plan,
        record.model_copy(update={"species_units": []}),
        node_id,
        unit.level_id,
        [unit],
        ids,
        "candidate",
        windows,
    )


def test_a_grafted_template_takes_the_window_of_the_plan_that_ran_it() -> None:
    """The candidate's own plan binds the window; without one the thresholds are the defaults."""
    _, plan = candidate_plan()
    node_id = plan.ts[0].node_id
    template_id = bind_plan(plan).ts[node_id].templates[0].template_id
    assert plan.candidate is not None

    assert shared(plan, node_id).validation is None
    windowed = with_windows(plan, {template_id: WINDOW})
    options = shared(windowed, node_id).validation
    assert options is not None
    assert (
        options.forming_distance_min_angstrom,
        options.forming_distance_max_angstrom,
    ) == WINDOW


def test_the_substitution_is_the_one_the_run_makes() -> None:
    """``_window_options`` gives what ``with_forming_window`` gives the scheduler's recipe."""
    recipe = surface.recipe()
    assert recipe.validation_options == TSValidationOptions()  # the scheduler's recipes
    assert _window_options(WINDOW) == with_forming_window(recipe, WINDOW).validation_options


V090_SHA256 = {
    "t1.gfn2": "b009bc21b58782e5d5a3713f8b17ca6c43ef9b65dfee37aa1c9af34a678a5de7",
    "t1.uma": "b247a28be2987c19d23658d556555f3b6cf40b6eecffcce552f8069716e90701",
    "t2.gfn2": "78552cfedc094855d70856fda804036c9d442baa535e50525ddc6257acdfcbe0",
    "t2.uma": "c2259dff3ba0dc79c0954962030b3c48db154e28a80a84b383a4c93b923bfa94",
    "t3.gfn2": "57183e37cbc965945a6e52188a03ae017294aed30cf631f256bda97504a281b3",
    "t3.uma": "70cb3e6d0cb4f4dbb1db3d44fe18ef4c35c2404ce9ac09700e51b439edc33751",
    "t4.gfn2": "2dc05f8ab28ebbcea18cc4b92f946b2ab7e9f1bb985f9f0486f10f8104e6277a",
    "t4.uma": "94fd8cbc88f1c6c617b2a488fffceaa1b596da93b114b48cf559a219d19fbfd0",
}
"""sha256 of each v0.9.0 fixture run exported over an empty ``s.sqlite`` by released v0.10.0
(``fbf1462``), which has no window."""


@pytest.mark.parametrize("name", sorted(V090_SHA256))
def test_a_v090_example_without_a_window_re_exports_byte_equal(
    name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Requirement 7: no window, so the bytes are those the export wrote before it."""
    monkeypatch.setattr(eta_rxncat, "__version__", "0.9.0")  # the version in the pinned bytes
    folder = FIXTURES / name
    run = SchedulerRun.model_validate_json((folder / "scheduler_run.json").read_bytes())
    plan = RunPlan.model_validate_json((folder / "plan.json").read_bytes())
    assert all(t.forming_window_angstrom is None for b in plan.ts for t in b.templates)
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        data = canonical_run_data_json(export_scheduler_run(run, plan, store))
    assert hashlib.sha256(data).hexdigest() == V090_SHA256[name]
