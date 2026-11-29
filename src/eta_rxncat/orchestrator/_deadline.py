"""What remains of the in-process pre-relax guard (v0.6.0 to v0.7.1; removed in v0.8.0).

A stalled pre-relaxation is now bounded by the geomeTRIC worker's watchdog
(``optimize.worker_client``), so nothing here interrupts a thread. The module keeps the type that
old cached rows name and the check of the ignored ``pre_relax_budget_s`` keyword.
"""

import math


class PreRelaxTimeout(BaseException):  # noqa: N818 - a deadline signal, not an error
    """Kept so old cached rows and imports resolve; v0.8.0 raises nothing of this type."""


def validate_budget(budget_s: float | None) -> None:
    """Raise ``ValueError`` unless ``budget_s`` is ``None`` or a finite positive number."""
    if budget_s is None:
        return
    if not math.isfinite(budget_s) or budget_s <= 0:
        raise ValueError(f"pre-relax budget must be a finite number > 0 or None, got {budget_s!r}")
