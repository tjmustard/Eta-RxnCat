"""The species dedup records reach the persisted species record (ADR-0098, decision 7; slice 09).

Slice 09's first audit found ``pool_dedup``, ``dedup_run`` and ``dedup_after_push_run`` set on the
in-memory ``SpeciesResult`` only, and no record carrying the pairing's starts and iterations. These
tests pin both: the scheduler's species record carries what the runner recorded, a dump omits what
was never compared, and the pairing's own counts are filled and bounded.

Mutations (each fails a test below):

* ``_conformer_record`` does not carry ``dedup_run`` -> the first test;
* ``DedupPairingRecord`` is built without ``starts`` / ``iterations`` -> the counts test;
* a record dumps its three fields while ``None`` -> the omission test.
"""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from orchestrator_helpers import butane, uff_recipe, water_state

from eta_rxncat.conformers import ConformerOptions
from eta_rxncat.conformers import pairing as P
from eta_rxncat.core.run_plan_models import SpeciesConformerRecord
from eta_rxncat.orchestrator import run_species
from eta_rxncat.orchestrator.scheduler import _conformer_record
from eta_rxncat.orchestrator.species import SpeciesSpec
from eta_rxncat.store import ArtifactStore

FIELDS = ("pool_dedup", "dedup_run", "dedup_after_push_run")


def species_record(spec: SpeciesSpec, path: Path) -> tuple[object, SpeciesConformerRecord]:
    """Run one species and build the scheduler's record of it."""
    with ArtifactStore(path) as store:
        result = run_species(spec, uff_recipe(), store)
    work = SimpleNamespace(node_id="N", level_id="low")
    return result, _conformer_record(work, "t1", 0, result)  # type: ignore[arg-type]


def test_the_species_record_carries_what_the_runner_recorded(tmp_path: Path) -> None:
    """Sites 4 and 5 reach the persisted record, with the merges and the pairing's counts."""
    result, record = species_record(butane(), tmp_path / "s.sqlite")
    assert record.pool_dedup == result.pool_dedup  # type: ignore[attr-defined]
    assert record.dedup_run == result.dedup_run  # type: ignore[attr-defined]
    assert record.dedup_after_push_run == result.dedup_after_push_run  # type: ignore[attr-defined]
    assert record.pool_dedup is not None and record.pool_dedup.pairing.pairs_compared > 0
    assert record.dedup_run is not None and record.dedup_run.pairing.pairs_compared > 0
    dumped = record.model_dump(mode="json")
    assert dumped["pool_dedup"]["pairing"]["displacement_max_angstrom"] == (
        P.DISPLACEMENT_MAX_ANGSTROM
    )
    again = SpeciesConformerRecord.model_validate_json(record.model_dump_json())
    assert again == record


def test_the_pairing_records_its_starts_and_iterations(tmp_path: Path) -> None:
    """Decision 7: starts, iterations and ``capped`` (``pairs_capped``) ride with every record."""
    _, record = species_record(butane(), tmp_path / "s.sqlite")
    for run in (record.pool_dedup, record.dedup_run):
        assert run is not None
        pairing = run.pairing
        assert pairing.pairs_compared > 0
        assert pairing.starts >= pairing.pairs_compared  # every pair begins at least one start
        assert pairing.iterations_total >= pairing.starts  # each runs at least one step
        assert 1 <= pairing.iterations_max <= P.MAX_ITERATIONS
        assert pairing.pairs_capped == 0
    assert "iterations_total" in record.model_dump(mode="json")["dedup_run"]["pairing"]


def test_a_species_that_compared_nothing_dumps_none_of_the_fields(tmp_path: Path) -> None:
    """One state: nothing is built or compared, so the three fields are omitted, not null."""
    one = SpeciesSpec(
        "water",
        "O",
        0,
        1,
        ConformerOptions(seeds_only_bool=True),
        seed_geometries=(water_state(),),
    )
    _, record = species_record(one, tmp_path / "t.sqlite")
    assert all(getattr(record, name) is None for name in FIELDS)
    dumped = record.model_dump(mode="json")
    assert not any(name in dumped for name in FIELDS)


def test_a_pair_reports_the_search_it_ran() -> None:
    """``pair_rmsd`` counts the alternations it began, their steps and the longest one."""
    symbols = ["C", "H", "H", "H", "H"]
    bonds = [(0, 1), (0, 2), (0, 3), (0, 4)]
    rng = np.random.default_rng(7)
    xyz = rng.normal(size=(5, 3))
    graph = P.PairingGraph.build(symbols, bonds)
    result = P.pair_rmsd(graph, xyz, xyz + 1e-3)
    assert result.starts >= 2 and result.steps_total >= result.starts
    assert 1 <= result.steps_max <= P.MAX_ITERATIONS
    assert result.iterations <= result.steps_max


@pytest.mark.parametrize("name", FIELDS)
def test_the_run_record_models_accept_the_fields(name: str) -> None:
    """The three fields exist on the persisted model, default to ``None`` and are optional."""
    assert SpeciesConformerRecord.model_fields[name].default is None
