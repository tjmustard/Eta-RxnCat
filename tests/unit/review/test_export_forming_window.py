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
FIXTURES = TESTS / "fixtures" / "v0.10.7"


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
    "t1.gfn2": "8f687e8542ee2784b7470f301aaa9ec2623000d0f5d9236db562290625c2cc4e",
    "t1.uma": "34ba667d88ec3a69d12348807c037438a4bfad578f7097ca45caede50563ebfd",
    "t2.gfn2": "f7b7f985c12ace33ea745bbed9cde1f6ebe72271ad8f82181d66cc915942ed27",
    "t2.uma": "d7d2b6f29c1eca413dfa589e9a8629f47d6c5638af27f9a21fb4ea6d472f5bd6",
    "t3.gfn2": "619f46aefae12cbc8cfdb0264befb12b0b8cf341897050e2b22f1b6a7705e116",
    "t3.uma": "c62056ed4017db68345e38a6b86e3b5ce20b25ea9e1eccca2bc500e5637446a0",
    "t4.gfn2": "36170ed3aad108c0eb844752fe3292da5a3c128115d4806698ad626704c4927b",
    "t4.uma": "bee754cfc65ad41dee437706fde5565e14b74106c8824f57ebefb1a5a210cfd3",
}
"""sha256 of each v0.10.7 fixture run (the same eight names as v0.9.0 had) exported over an
empty ``s.sqlite`` with ``__version__`` set to 0.9.0, by the code of v0.10.7 slice 06.

The v0.9.0 runs held geometry from the papers and left in that slice. Their pins came from released
v0.10.0 (``fbf1462``, no window) and are no longer recomputed; these keep the export stable."""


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
