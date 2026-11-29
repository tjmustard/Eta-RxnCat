"""The typed error contract of every optimizer (mission §5 Contracts, Optimizer interface).

None of these subclasses ``ValueError``: a check inside a pydantic validator that raises one of
them propagates unchanged instead of being folded into a ``ValidationError``.
"""

from typing import Any, Literal


class OptimizerError(Exception):
    """Base of every optimizer error."""


class OptimizerUnavailableError(OptimizerError):
    """The optimizer library is not installed; the message names the install step."""


class OptimizerInputError(OptimizerError):
    """An unknown or mistyped option, a bad constraint, or an empty or mismatched state."""


class OptimizationFailedError(OptimizerError):
    """Every recovery step failed, or a converged run broke a constraint.

    Attributes:
        steps: The recovery steps tried, in order.
        last_energy_hartree: The last energy seen (Eh), if any evaluation completed.
    """

    def __init__(
        self, message: str, *, steps: tuple[str, ...], last_energy_hartree: float | None
    ) -> None:
        """Record the steps and the last energy, and name them in the message."""
        self.steps = steps
        self.last_energy_hartree = last_energy_hartree
        super().__init__(f"{message} (steps {list(steps)}, last energy {last_energy_hartree})")


class OptimizerWorkerError(OptimizerError):
    """geomeTRIC or numpy raised an unexpected error in the worker process (v0.8.0, R30).

    Attributes:
        kind: ``geometric_other:<ExceptionName>``, or ``protocol:<detail>`` for a bad message.
    """

    def __init__(self, kind: str) -> None:
        """Record the kind and name it in the message."""
        self.kind = kind
        super().__init__(f"the geomeTRIC worker failed ({kind})")


class OptimizerWorkerDiedError(OptimizerError):
    """The worker process ended without finishing its job (v0.8.0, R30).

    Attributes:
        exit_code: Its exit status; negative is the signal that killed it (an OOM kill is -9).
    """

    def __init__(self, exit_code: int) -> None:
        """Record the exit status and name it in the message."""
        self.exit_code = exit_code
        super().__init__(f"the geomeTRIC worker died (exit code {exit_code})")


StallBudgetKind = Literal["startup", "inactivity"]
"""Which watchdog budget a worker missed: its first message, or a later turn."""


class OptimizerStallError(OptimizerError):
    """The worker process missed a watchdog budget and was killed (v0.8.0, R4, R31).

    Attributes:
        budget_kind: ``startup`` or ``inactivity``.
        budget_s: The budget, in seconds.
        last_gap_s: Seconds from the parent's last send (or the spawn) to the kill.
        request: What is needed to replay the stall: ``symbols``, ``coordinates_angstrom`` (the
            worker's latest request, else the start), ``start_coordinates_angstrom``,
            ``constraint_text``, ``options`` and ``eta_version``; empty for a startup stall.
    """

    def __init__(
        self,
        budget_kind: StallBudgetKind,
        budget_s: float,
        last_gap_s: float,
        request: dict[str, Any],
    ) -> None:
        """Record the budget, the gap and the request, and name them in the message."""
        self.budget_kind: StallBudgetKind = budget_kind
        self.budget_s = budget_s
        self.last_gap_s = last_gap_s
        self.request = request
        super().__init__(
            f"the geomeTRIC worker stalled: no message within the {budget_kind} budget of "
            f"{budget_s:g} s (waited {last_gap_s:.3f} s); it was killed"
        )


TSSearchFailureReason = Literal[
    "max_steps", "too_many_rejections", "mode_lost", "no_reaction_mode", "wall_time_exceeded"
]
"""Why a transition-state search failed (v0.5.0, mission §5 "P-RFO")."""


class TSSearchFailedError(OptimizationFailedError):
    """A transition-state search stopped without converging.

    Attributes:
        reason: Why it stopped.
        steps: The search's step labels, in order.
        last_energy_hartree: The last energy seen (Eh), if any evaluation completed.
    """

    def __init__(
        self,
        message: str,
        *,
        reason: TSSearchFailureReason,
        steps: tuple[str, ...],
        last_energy_hartree: float | None,
    ) -> None:
        """Record the reason, steps and last energy, and name the reason in the message."""
        self.reason: TSSearchFailureReason = reason
        super().__init__(
            f"TS search failed ({reason}): {message}",
            steps=steps,
            last_energy_hartree=last_energy_hartree,
        )
