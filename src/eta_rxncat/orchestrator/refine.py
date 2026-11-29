"""The scheduler's refinement hook (v0.8.0). Slice 09 replaces this stub with the three kinds.

``run_plan`` calls :func:`run_refinement` only for a plan with ``refine_levels``, once per
(refinement level, node), inside that level's engine scope and recording store.
"""

from dataclasses import dataclass

from eta_rxncat.core import RefineLevel, TSEnsemble
from eta_rxncat.orchestrator.run_plan import BoundPlan
from eta_rxncat.store import ArtifactStore


@dataclass(frozen=True)
class RefinementOutcome:
    """What refining one node at one level gave.

    Attributes:
        g_hartree: The node's free energy at the level, or ``None`` if it failed.
        ensemble: A TS node's refined ensemble (used by a gate at this level), else ``None``.
        failed_reason: Why the node failed at the level, or ``None``.
    """

    g_hartree: float | None
    ensemble: TSEnsemble | None = None
    failed_reason: str | None = None


def run_refinement(
    bound: BoundPlan, node_id: str, refine_level: RefineLevel, store: ArtifactStore
) -> RefinementOutcome:
    """Refine one computed node at one refinement level (not built until slice 09).

    Raises:
        NotImplementedError: Always.
    """
    raise NotImplementedError(
        f"refinement ({refine_level.kind} at level '{refine_level.level_id}') is not built yet"
    )


__all__ = ["RefinementOutcome", "run_refinement"]
