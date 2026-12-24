"""C-1: every committed e2e8 plan keeps the ``plan_sha256`` it had at the v0.8.0 base.

The digests below were computed at the base (``4fcc4c7``, on v0.8.0 ``35175bb``), before
``topology_policy`` and ``spectator_rings`` existed, with the same formula ``run_plan`` uses
(``sha256(canonical_json(plan.model_dump(mode="json")))``). A plan field added after that must be
dropped from the dump at its default, so these never move.
"""

import hashlib
from pathlib import Path

import pytest

from eta_rxncat.orchestrator.run_plan import load_run_plan
from eta_rxncat.orchestrator.scheduler import canonical_json

E2E8_DIR = Path(__file__).resolve().parents[2] / "e2e" / "data" / "e2e8"

PINNED_PLAN_SHA256 = {
    "hf13_ts1b_x_graft.uma.plan.yaml": (
        "02b09fa976d551537e8b93da76817dc2894996e468d05fa5169d779c9ba52e0e"
    ),
    "t3_ts1a_n_dft.plan.yaml": "763efe808cf5a45cf8bec66f727bfc98afa5f4be73ea505291941827530b0089",
    "t4_endo_exo_unmapped.gfn2.plan.yaml": (
        "458105e4589d4c58548682f1c9579991c8604d831bedf8e6bf234bab0877d0f2"
    ),
    "t4_endo_exo_unmapped.uma.plan.yaml": (
        "83df7c722797c7c67b2b51fe83d6391229949fad7b6d4aecfb8fce64552023d6"
    ),
    "t4_mapped_selectivity_pruned.gfn2.plan.yaml": (
        "6dd5c98883f82d7e83c3a84eb89571389a1879358ef76e97b9c2014171ba2775"
    ),
    "t4_mapped_selectivity_pruned.uma.plan.yaml": (
        "f3322a2de384ab1f7d49e32ad30bcc2cb6711e7337fbeca64ae04ed508c20a08"
    ),
}


def plan_sha256(path: Path) -> str:
    """The digest ``run_plan`` writes into ``SchedulerRun.plan_sha256``."""
    plan = load_run_plan(path)
    return hashlib.sha256(canonical_json(plan.model_dump(mode="json"))).hexdigest()


def test_every_committed_e2e8_plan_is_pinned() -> None:
    """A plan added to ``e2e8`` must be pinned here too."""
    committed = sorted(p.name for p in E2E8_DIR.glob("*.plan.yaml"))
    assert committed == sorted(PINNED_PLAN_SHA256)


@pytest.mark.parametrize("name", sorted(PINNED_PLAN_SHA256))
def test_e2e8_plan_sha256_is_unchanged_from_the_base(name: str) -> None:
    """The digest equals the one computed at the base, before any v0.9.0 plan field existed."""
    assert plan_sha256(E2E8_DIR / name) == PINNED_PLAN_SHA256[name]
