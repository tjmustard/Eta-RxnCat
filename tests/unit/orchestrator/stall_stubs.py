"""Fake stalls for the ensemble, fallback and species tests (v0.8.0, slice 06).

``WorkerStallRelax`` stalls a real geomeTRIC worker child (the optimizer's test-only job flag)
under a patched inactivity budget; ``StallingRelax`` raises the same error at once.
"""

from collections.abc import Sequence
from typing import Any

from test_ts_ensemble import TagRelax

from eta_rxncat.core import MolecularState
from eta_rxncat.engines import RDKitFFEngine
from eta_rxncat.optimize import GeometricOptimizer, OptimizerStallError, OptimizerWorkerDiedError


def stall_error() -> OptimizerStallError:
    """The error a missed inactivity budget raises."""
    return OptimizerStallError("inactivity", 90.0, 90.25, {})


class StallingRelax(TagRelax):
    """A minimizer whose ``stall`` calls stall and whose ``died`` calls lose the worker."""

    def minimize(self, state: MolecularState, engine: Any, **kwargs: Any) -> Any:
        """Raise the scripted worker failure, else behave as ``TagRelax``."""
        tag = self.script[self.calls] if self.calls < len(self.script) else "A"
        if tag in ("stall", "died"):
            self.calls += 1
            if tag == "stall":
                raise stall_error()
            raise OptimizerWorkerDiedError(-9)
        return super().minimize(state, engine, **kwargs)


class WorkerStallRelax(TagRelax):
    """``TagRelax`` whose listed calls run a real worker child that never answers."""

    def __init__(self, script: Sequence[str], stall_calls: Sequence[int]) -> None:
        """``stall_calls`` are the zero-based call numbers that stall; the child starts here."""
        super().__init__(script)
        self.stall_calls = set(stall_calls)
        self.worker = GeometricOptimizer()
        warm_up(self.worker)
        self.stalled_pids: list[int] = []

    def minimize(self, state: MolecularState, engine: Any, **kwargs: Any) -> Any:
        """Stall in the child when scripted, else behave as ``TagRelax``."""
        if self.calls not in self.stall_calls:
            return super().minimize(state, engine, **kwargs)
        self.calls += 1
        assert self.worker._worker is not None and self.worker._worker.pid is not None
        self.stalled_pids.append(self.worker._worker.pid)
        self.worker._test_mode = "busy_loop"
        return self.worker.minimize(state, engine)


def warm_up(optimizer: GeometricOptimizer) -> None:
    """Start the child and import geomeTRIC there, outside any patched budget."""
    from eta_rxncat.core import StageConfig

    water = MolecularState(
        symbols=["O", "H", "H"],
        coordinates=[[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [-0.3, 0.95, 0.0]],
        charge=0,
        spin_multiplicity=1,
    )
    stage = StageConfig(kind="geometry_opt", engine="rdkit_ff", method="uff")
    optimizer.minimize(water, RDKitFFEngine(stage))
