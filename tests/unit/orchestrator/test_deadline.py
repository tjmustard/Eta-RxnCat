"""What is left of ``_deadline`` after v0.8.0 (slice 06): the old type and the budget check.

The in-process wall-time guard was deleted; the geomeTRIC worker's watchdog replaces it
(``tests/unit/optimize/test_geometric_worker.py``).
"""

import math
import subprocess
import sys

import pytest

from eta_rxncat.orchestrator import _deadline


def test_pre_relax_timeout_still_imports_and_nothing_else_of_the_guard_remains() -> None:
    """Requirement 1: old rows and imports resolve; the mechanism is gone."""
    assert issubclass(_deadline.PreRelaxTimeout, BaseException)
    assert _deadline.PreRelaxTimeout.__name__ == "PreRelaxTimeout"
    for name in ("deadline", "_send", "effective_budget_s", "ctypes", "threading"):
        assert not hasattr(_deadline, name), name


@pytest.mark.parametrize("budget", [0.0, -1.0, math.nan, math.inf, -math.inf])
def test_an_invalid_budget_is_refused(budget: float) -> None:
    """The ignored keyword still refuses a budget <= 0, NaN or infinite."""
    with pytest.raises(ValueError, match="budget"):
        _deadline.validate_budget(budget)


@pytest.mark.parametrize("budget", [None, 0.5, 600.0])
def test_a_valid_budget_passes(budget: float | None) -> None:
    """``None`` and finite positive numbers are accepted."""
    _deadline.validate_budget(budget)


def test_import_loads_no_optimizer_stack() -> None:
    """G8: importing the module loads none of torch, pyscf, fairchem, geometric."""
    code = (
        "import sys; import eta_rxncat.orchestrator._deadline; "
        "heavy = ('torch', 'pyscf', 'fairchem', 'geometric'); "
        "bad = [x for x in heavy if x in sys.modules]; assert not bad, bad"
    )
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
