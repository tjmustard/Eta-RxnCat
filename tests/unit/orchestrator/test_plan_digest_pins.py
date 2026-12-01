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
        "ac534e5893f5c53dcede94f39b6d6a1aa28b022b8f6f012dcae05ff12f4c123e"
    ),
    "t3_ts1a_n_dft.plan.yaml": "78af1daad63ebc1afd7fa5db1639413c5c57df5d13d2f2ce373dbaa9bca89404",
    "t4_endo_exo_unmapped.gfn2.plan.yaml": (
        "f2408075bd2204498ff946bd2be4275512fe8a39f433671ea6a37707e05bc391"
    ),
    "t4_endo_exo_unmapped.uma.plan.yaml": (
        "f4a446926deca5e2207b6bef14ddafbf2695a20266e5686321f87be3a054fa7b"
    ),
    "t4_mapped_selectivity_pruned.gfn2.plan.yaml": (
        "f5c56caf38946dcddceac1b58ff1a5e3ca1192460043439a5353fbb0efa01af9"
    ),
    "t4_mapped_selectivity_pruned.uma.plan.yaml": (
        "31f88e7fd6be1263ccad73e28fb00105e050154fa1c13b1203c1e016f55d0fc0"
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
