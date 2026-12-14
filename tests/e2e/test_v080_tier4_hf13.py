"""v0.8.0 slice 14: the HF-13 cure E2E (mission G11, R32, R67) and the start argument's checks.

The unit is the UMA TS1b_x graft ensemble from the start the v0.6.0 replan-3 runs stalled on: the
exo graft relaxed on UMA (``t4.grafted_exo_start``), reused from the Tier 4 UMA pruned run. 13
commands, each on a fresh store, each its own host check: ``test_hf13_unit[NN]``. The two tests
without the ``e2e`` marker are offline.

Structures, forming bonds and core: Liu, Paton, Kim, Liang, Houk, J. Am. Chem. Soc. 2013, 135,
15642, DOI 10.1021/ja408437u. Quasi-RRHO free energies: Grimme, Chem. Eur. J. 2012, 18, 9955,
DOI 10.1002/chem.201200497.
"""

import json

import plans
import pytest
import v080
from json_close import assert_json_close_coords
from test_v080_tier4 import exo_start_rmsd

from eta_rxncat.core import MolecularState
from eta_rxncat.orchestrator.run_plan import load_run_plan

N_RUNS = 13
"""The v0.6.0 denominator (G11)."""


def _ts_start(plan, node_id: str = "TS1b_x") -> MolecularState:  # type: ignore[no-untyped-def]
    node = next(n for n in plan.graph.nodes if n.id == node_id)
    return node.templates[0].components[0].state


def test_hf13_plan_without_starts_is_the_committed_plan() -> None:
    """No argument, and an empty one, give the committed pure-graft plan (R67)."""
    committed = load_run_plan(plans.E2E8 / "hf13_ts1b_x_graft.uma.plan.yaml")
    want = committed.model_dump(mode="json")
    # the graft's last bits differ across CPUs (slices 16, 09): coordinates and the alignment RMSD
    # within 1e-9 Å, all else exact
    assert_json_close_coords(plans.hf13_plan().model_dump(mode="json"), want)
    assert_json_close_coords(plans.hf13_plan(starts={}).model_dump(mode="json"), want)
    assert_json_close_coords(plans.hf13_plan(starts=None).model_dump(mode="json"), want)


def test_hf13_plan_supplied_exo_start_reaches_ts1b_x() -> None:
    """A supplied exo state is TS1b_x's start; nothing else of the plan changes."""
    pure = plans.pure_graft_start()
    coordinates = [list(row) for row in pure.coordinates]
    coordinates[0][0] += 0.125
    moved = MolecularState.model_validate({**pure.model_dump(), "coordinates": coordinates})
    default = plans.hf13_plan()
    plan = plans.hf13_plan(starts={"exo": moved})
    assert _ts_start(plan) == moved
    assert _ts_start(default) == pure
    assert plan.species == default.species
    assert plan.ts == default.ts
    assert [n.id for n in plan.graph.nodes] == [n.id for n in default.graph.nodes]
    assert [n for n in plan.graph.nodes if n.id != "TS1b_x"] == [
        n for n in default.graph.nodes if n.id != "TS1b_x"
    ]
    assert plan.model_dump(exclude={"graph"}) == default.model_dump(exclude={"graph"})


@pytest.mark.e2e
@pytest.mark.slow
@pytest.mark.mlip_uma
@pytest.mark.parametrize("n", range(1, N_RUNS + 1), ids=lambda n: f"{n:02d}")
def test_hf13_unit(n: int) -> None:
    """One command: the run completes and every stall is killed in budget and left uncached."""
    exo = v080.load_state("exo_start.uma")
    plan = plans.hf13_plan(starts={"exo": exo})
    run_name = f"hf13_{n:02d}.uma"
    unit = v080.run_unit(run_name, plan)
    verdict = v080.judge_hf13(
        unit["record"],
        unit["run_data"],
        unit["observer"],
        v080.pre_relax_keys(unit["store_path"]),
    )
    proof = {
        **unit["facts"],
        "exo_start_rmsd_to_pure_graft": exo_start_rmsd(exo),
        "hf13": verdict,
    }
    v080.dump_json(v080.candidate_dir(run_name) / "proof.json", proof)
    v080.dump_json(v080.state_dir() / f"{run_name}.facts.json", proof)
    print(f"\n{run_name}: {json.dumps(proof, sort_keys=True)}")
    assert unit["facts"]["worker_blas_threads_recorded"] == [4]
    assert verdict["status"] == "pass", verdict["problems"]
