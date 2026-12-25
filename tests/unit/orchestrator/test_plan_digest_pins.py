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
        "a1e8fa026380e4c37658c9b42831afc550b89262dbf827f7fd6edf3668c56f40"
    ),
    "t3_ts1a_n_dft.plan.yaml": "bdb6f4cae6e49986049da87225dec6b9e32b0043addf53dd766a92a18b5e4afa",
    "t4_endo_exo_unmapped.gfn2.plan.yaml": (
        "338d39f7b126eaa345bdbaae2d8404a6dce2289da416e2e55075e4022f0be85d"
    ),
    "t4_endo_exo_unmapped.uma.plan.yaml": (
        "ef3e79bce39d9445823cf377db641127d9025c50d571f654451fe34c108af652"
    ),
    "t4_mapped_selectivity_pruned.gfn2.plan.yaml": (
        "377caeff9bbbf5f035acea63916ba5812211b21aaf7c83254e83f1a485514f78"
    ),
    "t4_mapped_selectivity_pruned.uma.plan.yaml": (
        "0cade34c5b88ad55a666b8c10f3cd94416dce91f58a4d089a26409ec2d54a813"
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
