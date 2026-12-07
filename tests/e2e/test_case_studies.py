"""One end-to-end test per catalyst-family case: its tutorial, run verbatim (v0.10.1, R15, H-5).

Every ``tests/e2e/data/cases/<case>/case.yaml`` gives one test id, marked with the engines of the
case's tutorial plan (ADR-0019). The test runs the tutorial's ```` ```sh eta-run ```` blocks in a
scratch directory and then reads ``comparison/case_comparison.json``: every comparison has a row,
and every gated row passes. ``ETA_RXNCAT_ACCEPTANCE=1`` turns a skip into a failure.

The citations of a case are in its manifest, its ``SOURCES.md`` and its tutorial; the case of
v0.10.1 is Falcone and Grayson, Org. Biomol. Chem. 2021, 19, 3656, DOI 10.1039/d0ob02458a. Every
free energy compared is quasi-RRHO: Grimme, Chem. Eur. J. 2012, 18, 9955, DOI
10.1002/chem.201200497.
"""

import json
import os
import sys
from pathlib import Path

import pytest
import tutorial_runner

from eta_rxncat.casestudy import CaseSpec, load_case
from eta_rxncat.casestudy.check import load_plan
from eta_rxncat.engines import EngineUnavailableError
from eta_rxncat.orchestrator import build_engine

pytestmark = [pytest.mark.e2e, pytest.mark.slow]

CASES = Path(__file__).resolve().parent / "data" / "cases"
ENGINE_MARKERS = {"uma_direct": "mlip_uma", "xtb_subprocess": "xtb"}
"""The marker of each engine a case plan may name."""


def _tutorial_plan(case_dir: Path, spec: CaseSpec):  # type: ignore[no-untyped-def]
    (plan,) = [plan for plan in spec.plans if plan.role == "tutorial"]
    return load_plan(case_dir, plan)


def _case(path: Path):  # type: ignore[no-untyped-def]
    spec = load_case(path)
    engines = {level.engine_stage.engine for level in _tutorial_plan(path.parent, spec).levels}
    marks = [getattr(pytest.mark, ENGINE_MARKERS[engine]) for engine in sorted(engines)]
    return pytest.param(path, id=path.parent.name, marks=marks)


@pytest.mark.parametrize("case_path", [_case(path) for path in sorted(CASES.glob("*/case.yaml"))])
def test_the_case_tutorial(case_path: Path, tmp_path: Path) -> None:
    """The tutorial's blocks exit 0 and its comparison holds every row, each gated one passing."""
    spec = load_case(case_path)
    try:
        for level in _tutorial_plan(case_path.parent, spec).levels:
            build_engine(level.engine_stage, dict(level.engine_runtime))
    except EngineUnavailableError as exc:
        pytest.skip(f"an engine of the tutorial plan is unavailable: {exc}")
    tutorial = (case_path.parent / spec.tutorial).resolve()
    blocks = tutorial_runner.extract_blocks(tutorial.read_text(encoding="utf-8"))
    assert blocks, f"{tutorial.name} has no runnable block"
    environment = {
        **os.environ,
        "ETA_CASES": str(CASES),
        # the tutorial's setup block activates the checkout's environment; here it is this one
        "PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}",
    }

    results = tutorial_runner.run_blocks(blocks, tmp_path, environment)
    (tmp_path / "tutorial_blocks.json").write_text(
        tutorial_runner.walls_text(results), encoding="utf-8"
    )

    assert not tutorial_runner.failure_text(results), tutorial_runner.failure_text(results)
    report = json.loads((tmp_path / "comparison" / "case_comparison.json").read_bytes())
    # v0.10.4: a superseded or ensemble plan's rows are not this tutorial's (no E2E runs them)
    unrun = {p.id for p in spec.plans if p.role in ("superseded", "ensemble", "gate_rerun")}
    gated = {c.id: c.gate is not None for c in spec.comparisons if c.plan not in unrun}
    assert tutorial_runner.comparison_problems(report, gated) == []
