"""Suite-wide test policy: offline unit tests and the acceptance skip-to-fail switch (ADR-0019).

Under ``ETA_RXNCAT_ACCEPTANCE=1`` no test can pass by not running: setup, call and teardown skips,
xfail (either outcome) and collection-phase skips all fail the run (R8, R32).
"""

import os
from collections.abc import Generator
from pathlib import Path

import pytest

ACCEPTANCE_ENV = "ETA_RXNCAT_ACCEPTANCE"
OFFLINE_ENV = ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE")


@pytest.fixture(autouse=True, scope="session")
def _offline_hubs() -> Generator[None]:
    """Keep Hugging Face downloads off for the whole session, restoring the old values after."""
    saved = {name: os.environ.get(name) for name in OFFLINE_ENV}
    for name in OFFLINE_ENV:
        os.environ[name] = "1"
    yield
    for name, value in saved.items():
        if value is None:
            os.environ.pop(name, None)
        else:
            os.environ[name] = value


@pytest.fixture(autouse=True, scope="session")
def redirect_old_seeds_to_ours() -> Generator[None]:
    """Read our structure wherever a committed plan's ``seed_xyz`` names one of the 23 old files.

    v0.10.7, slice 07 (lead ruling, 2026-12-23; override of "plan pins hold", listed in the proof).
    The committed e2e5/e2e8/e2e9 plans still name the old files, and a plan's digest includes its
    embedded seed geometry, so the plan-digest pins in the unit tests move to the digests of those
    plans read on our structures. Only the path of a seed is changed (``our_structures``): no plan
    file, no limit and no window changes. Slices 08 and 09 replace the committed plans and remove
    this redirect.
    """
    from our_structures import resolve_path

    import eta_rxncat.orchestrator.run_plan as run_plan

    original = run_plan._case_file

    def case_file(path: Path) -> Path:
        return original(resolve_path(path))

    patch = pytest.MonkeyPatch()
    patch.setattr(run_plan, "_case_file", case_file)
    yield
    patch.undo()


@pytest.fixture(autouse=True, scope="module")
def redirect_scope(request: pytest.FixtureRequest) -> Generator[None]:
    """Turn the seed redirect on for tests outside ``tests/e2e/`` and ``test_five_tier_harness``.

    Module scope, so a module-scoped fixture of a test module reads through the same setting.
    """
    import our_structures

    path = Path(str(request.module.__file__)).resolve()
    exempt = "e2e" in path.parts or path.name == "test_five_tier_harness.py"
    our_structures.redirect_on = not exempt
    yield
    our_structures.redirect_on = False


def _acceptance() -> bool:
    """Whether this is an acceptance run (``ETA_RXNCAT_ACCEPTANCE=1`` exactly)."""
    return os.environ.get(ACCEPTANCE_ENV) == "1"


def _skip_reason(longrepr: object) -> str:
    """Return the reason text of a skipped report's ``longrepr``."""
    return str(longrepr[2]) if isinstance(longrepr, tuple) else str(longrepr)


@pytest.hookimpl(wrapper=True)
def pytest_make_collect_report(
    collector: pytest.Collector,
) -> Generator[None, pytest.CollectReport, pytest.CollectReport]:
    """Under ``ETA_RXNCAT_ACCEPTANCE=1``, report a skipped collector as a collection failure.

    A module-level ``pytest.skip(..., allow_module_level=True)`` or ``pytest.importorskip`` skips
    the module's collector; here it fails, naming the module, so the run exits non-zero (R32).
    """
    report = yield
    if _acceptance() and report.skipped:
        reason = _skip_reason(report.longrepr)
        report.outcome = "failed"
        report.longrepr = (
            f"{ACCEPTANCE_ENV}=1: {collector.nodeid or collector.name} was skipped at "
            f"collection, which is a failure in an acceptance run: {reason}"
        )
    return report


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item, call: pytest.CallInfo[None]
) -> Generator[None, pytest.TestReport, pytest.TestReport]:
    """Under ``ETA_RXNCAT_ACCEPTANCE=1``, report a skipped (any phase) or xfail test as failed.

    An ``xfail`` test fails whether it xfailed or xpassed (R32); ``wasxfail`` is removed so the
    terminal and exit code count it as a failure.
    """
    report = yield
    if not _acceptance():
        return report
    if hasattr(report, "wasxfail"):
        reason = report.wasxfail
        del report.wasxfail
        report.outcome = "failed"
        report.longrepr = (
            f"{ACCEPTANCE_ENV}=1: an xfail test is a failure in an acceptance run "
            f"({report.when}): {reason}"
        )
    elif report.skipped and report.when in ("setup", "call", "teardown"):
        reason = _skip_reason(report.longrepr)
        report.outcome = "failed"
        report.longrepr = f"{ACCEPTANCE_ENV}=1: a skip is a failure in an acceptance run: {reason}"
    return report
