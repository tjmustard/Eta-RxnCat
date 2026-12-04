"""The real CREST 3.0.2 binary through ``_CrestSearch`` (v0.10.0, slice 10, R26; CPU).

Marker ``crest`` (deselected by default). The binary is ``$ETA_RXNCAT_CREST``; under
``ETA_RXNCAT_ACCEPTANCE=1`` an unset variable fails the run, whatever ``PATH`` holds (L-8).
GFN-FF runs are stochastic: counts are reported, never pinned. The recipe's engine only keys the
row (it is never evaluated), so the RDKit force field stands in for the TS engine.
"""

import os
from pathlib import Path

import pytest

from eta_rxncat.conformers.crest_sampler import CrestRuntime, check_crest, run_crest, write_cinp
from eta_rxncat.core import MolecularState, StageConfig
from eta_rxncat.optimize import PRFOOptimizer
from eta_rxncat.orchestrator import TSRecipe
from eta_rxncat.orchestrator.ts_ensemble import _CrestSearch
from eta_rxncat.store import ArtifactStore

pytestmark = [pytest.mark.e2e, pytest.mark.slow, pytest.mark.crest]

DATA = Path(__file__).resolve().parents[1] / "data" / "crest"
FROZEN = (3, 4, 6, 7, 8, 9, 10, 11, 12)


def proline_seed() -> MolecularState:
    """The recorded proline_N ``N_Anti_12`` TS seed (``tests/data/crest/SOURCES.md``)."""
    text = (DATA / "TS_proline_N.N_Anti_12.uma.m1.xyz").read_text()
    rows = [line.split() for line in text.splitlines()[2:] if line.strip()]
    return MolecularState(
        symbols=[row[0] for row in rows],
        coordinates=[[float(v) for v in row[1:4]] for row in rows],
        charge=0,
        spin_multiplicity=1,
    )


@pytest.fixture
def crest_binary() -> str:
    """``$ETA_RXNCAT_CREST``; an acceptance run fails without it."""
    binary = os.environ.get("ETA_RXNCAT_CREST")
    if not binary:
        message = "ETA_RXNCAT_CREST is not set"
        if os.environ.get("ETA_RXNCAT_ACCEPTANCE") == "1":
            pytest.fail(message)
        pytest.skip(message)
    return binary


def test_a_real_search_is_stored_and_replayed(crest_binary: str, tmp_path: Path) -> None:
    """Exit 0, at least one conformer, and a second call is a hit with no search."""
    stage = StageConfig(kind="geometry_opt", engine="rdkit_ff", method="uff")
    recipe = TSRecipe(name="k", engine_stage=stage, ts_optimizer=PRFOOptimizer())
    seed = proline_seed()
    runtime = CrestRuntime.from_env()
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        first = _CrestSearch(recipe, store, method="gfnff", binary=crest_binary).run(seed, FROZEN)
        again = _CrestSearch(recipe, store, method="gfnff", binary=crest_binary)
        second = again.run(seed, FROZEN)
    print(
        f"crest: n_conformers={first.n_crest_conformers} wall_s={first.wall_time_s:.1f} "
        f"threads={first.threads} memory_max_mb={first.memory_max_mb} argv={first.argv}"
    )
    assert not first.cache_hit and first.n_crest_conformers >= 1
    assert first.memory_max_mb == runtime.memory_max_mb
    assert (first.argv[0] == "systemd-run") == (runtime.memory_max_mb is not None)
    assert second.cache_hit and again.metrics.rows_created == 0
    assert second.coordinates == first.coordinates and second.key == first.key


def test_two_single_thread_runs_are_reported(crest_binary: str) -> None:
    """L-10: whether two ``-T 1`` GFN-FF runs give identical blocks is reported, not required."""
    binary = check_crest(crest_binary)
    seed = proline_seed()
    cinp = write_cinp(FROZEN, len(seed.symbols))
    runtime = CrestRuntime(threads=1, memory_max_mb=CrestRuntime.from_env().memory_max_mb)
    one, two = (run_crest(binary, seed, cinp, "gfnff", runtime) for _ in range(2))
    identical = (one.coordinates, one.energies_hartree) == (two.coordinates, two.energies_hartree)
    print(
        f"L-10: n={len(one.coordinates)},{len(two.coordinates)} identical={identical} "
        f"wall_s={one.wall_time_s:.1f},{two.wall_time_s:.1f}"
    )
    assert one.coordinates and two.coordinates


def test_a_one_atom_list_is_accepted(crest_binary: str) -> None:
    """The writer's twice-written single atom runs on v3.0.2 (one fixed atom).

    A single *mobile* atom is not tried: CREST then has nothing to search and exits non-zero.
    """
    binary = check_crest(crest_binary)
    seed = proline_seed()
    cinp = write_cinp([7], len(seed.symbols))
    assert "$fix\n  atoms: 8,8\n" in cinp
    found = run_crest(binary, seed, cinp, "gfnff", CrestRuntime.from_env())
    print(f"one-atom list: n_conformers={len(found.coordinates)} wall_s={found.wall_time_s:.1f}")
    assert found.coordinates
