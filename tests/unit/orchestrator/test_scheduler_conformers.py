"""``SchedulerRun.species_conformers`` (v0.9.0 R11, T12, C-1) on the toy graph.

The runs are ``test_scheduler``'s fake-engine plans. The record is written by the scheduler from the
``SpeciesResult`` that ``run_species`` returns; these tests compare it with that result and check
that the new list changes no digest and no projected byte.
"""

import json
import math
from pathlib import Path

import pytest
from test_scheduler import (
    run,
    stubs,  # noqa: F401  (an autouse fixture)
    toy_plan,
)

from eta_rxncat.core import SchedulerRun
from eta_rxncat.core.run_plan_models import SpeciesConformerRecord, species_conformer_order
from eta_rxncat.engines import HARTREE_KCAL_MOL
from eta_rxncat.orchestrator import scheduler as scheduler_module
from eta_rxncat.orchestrator.scheduler import canonical_json, result_projection
from eta_rxncat.orchestrator.species import SpeciesResult


def test_one_record_per_species_unit_in_canonical_order(tmp_path: Path) -> None:
    """Each species unit that ran has a record under the same key; the list is sorted."""
    record = run(toy_plan(exo=("seed",)), tmp_path / "s.sqlite")
    keys = [species_conformer_order(c) for c in record.species_conformers]
    assert keys and keys == sorted(keys)
    unit_keys = {
        (u.node_id, u.template_id, u.component_index, u.level_id) for u in record.species_units
    }
    assert set(keys) == unit_keys


def test_members_carry_the_runners_ensemble(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The recorded weights, temperature, lowest index and energies are the runner's own."""
    seen: list[SpeciesResult] = []
    real = scheduler_module.run_species

    def spy(*args: object, **kwargs: object) -> SpeciesResult:
        result = real(*args, **kwargs)  # type: ignore[arg-type]
        seen.append(result)
        return result

    monkeypatch.setattr(scheduler_module, "run_species", spy)
    record = run(toy_plan(exo=("seed",)), tmp_path / "s.sqlite")
    assert seen
    runner = sorted(
        (
            res.ensemble.temperature_k,
            res.ensemble.lowest_index,
            res.ensemble.ensemble_gibbs_hartree,
            tuple(res.ensemble.boltzmann_weights),
            tuple(r.thermo.gibbs_free_energy_hartree for r in res.ensemble.records),
            tuple(sorted(res.dropped)),
        )
        for res in seen
    )
    recorded = sorted(
        (
            c.temperature_k,
            c.lowest_index,
            c.ensemble_gibbs_hartree,
            tuple(m.boltzmann_weight for m in c.members),
            tuple(m.g_hartree for m in c.members),
            tuple((d.source_id, d.reason_code) for d in c.dropped),
        )
        for c in record.species_conformers
    )
    # equal as sets: two units with identical ensembles share one tuple
    assert set(recorded) == set(runner)


def test_g_rel_is_vs_the_lowest_member_in_kcal_per_mol(tmp_path: Path) -> None:
    """``g_rel_kcal_mol`` is (G - G_lowest) x the Hartree-to-kcal/mol factor; the lowest is 0."""
    record = run(toy_plan(exo=("seed",)), tmp_path / "s.sqlite")
    for conformers in record.species_conformers:
        lowest = conformers.members[conformers.lowest_index]
        assert lowest.g_rel_kcal_mol == 0.0
        assert math.isclose(sum(m.boltzmann_weight for m in conformers.members), 1.0, abs_tol=1e-12)
        for member in conformers.members:
            expected = (member.g_hartree - lowest.g_hartree) * HARTREE_KCAL_MOL
            assert member.g_rel_kcal_mol == pytest.approx(expected, abs=1e-12)
            assert member.g_rel_kcal_mol >= 0.0


def test_the_list_is_outside_the_projection(tmp_path: Path) -> None:
    """C-1: with or without the field, ``result_projection`` is byte-equal."""
    record = run(toy_plan(), tmp_path / "s.sqlite")
    assert record.species_conformers
    bare = record.model_copy(update={"species_conformers": []})
    assert canonical_json(result_projection(bare)) == canonical_json(result_projection(record))
    assert "species_conformers" not in result_projection(record)


def test_a_record_without_the_field_round_trips_byte_equal(tmp_path: Path) -> None:
    """The list is omitted when empty, so a v0.8.0 record reads back and writes back unchanged."""
    record = run(toy_plan(), tmp_path / "s.sqlite")
    bare = record.model_copy(update={"species_conformers": []})
    text = bare.model_dump_json()
    assert "species_conformers" not in text
    again = SchedulerRun.model_validate_json(text)
    assert again == bare
    assert again.model_dump_json() == text


def test_a_record_with_the_field_round_trips(tmp_path: Path) -> None:
    """A non-empty list is written and read back equal."""
    record = run(toy_plan(), tmp_path / "s.sqlite")
    assert "species_conformers" in record.model_dump_json()
    assert SchedulerRun.model_validate_json(record.model_dump_json()) == record
    assert all(isinstance(c, SpeciesConformerRecord) for c in record.species_conformers)


def test_unordered_or_repeated_conformer_records_are_refused(tmp_path: Path) -> None:
    """The list keeps the canonical order and one record per key (as the unit lists do)."""
    record = run(toy_plan(exo=("seed",)), tmp_path / "s.sqlite")
    conformers = record.species_conformers
    assert len(conformers) >= 2
    with pytest.raises(ValueError, match="species_conformers"):
        SchedulerRun.model_validate(
            record.model_copy(
                update={"species_conformers": [conformers[1], conformers[0], *conformers[2:]]}
            ).model_dump()
        )
    with pytest.raises(ValueError, match="species_conformers"):
        SchedulerRun.model_validate(
            record.model_copy(
                update={"species_conformers": [conformers[0], conformers[0], *conformers[1:]]}
            ).model_dump()
        )


# --- Fix round (T15): each member carries the runner's frequency key ---------------------------


def test_each_member_carries_the_runners_frequency_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Requirement 6: ``frequency_key`` is the runner's ``freq_key`` for the member's source ids."""
    seen: list[SpeciesResult] = []
    real = scheduler_module.run_species

    def spy(*args: object, **kwargs: object) -> SpeciesResult:
        result = real(*args, **kwargs)  # type: ignore[arg-type]
        seen.append(result)
        return result

    monkeypatch.setattr(scheduler_module, "run_species", spy)
    record = run(toy_plan(exo=("seed",), opt_level_ids=["low", "mid"]), tmp_path / "s.sqlite")
    runner = {
        (tuple(r.source_ids), res.frequency_keys[tuple(r.source_ids)])
        for res in seen
        for r in res.ensemble.records
    }
    assert runner and all(key for _, key in runner)
    recorded = {
        (tuple(m.source_ids), m.frequency_key) for c in record.species_conformers for m in c.members
    }
    assert recorded == runner
    # the key of a ``kept`` row of the same unit, not a position in any list
    units = {
        (u.node_id, u.template_id, u.component_index, u.level_id): u for u in record.species_units
    }
    for c in record.species_conformers:
        unit = units[(c.node_id, c.template_id, c.component_index, c.level_id)]
        kept = {d.frequency_key for d in unit.frequency_dispositions if d.kind == "kept"}
        assert {m.frequency_key for m in c.members} <= kept


def test_frequency_key_is_outside_the_digest_and_the_projection(tmp_path: Path) -> None:
    """C-1: the key changes no projected byte, and an empty key is left out of the record."""
    record = run(toy_plan(), tmp_path / "s.sqlite")
    stripped = record.model_copy(
        update={
            "species_conformers": [
                c.model_copy(
                    update={
                        "members": [m.model_copy(update={"frequency_key": ""}) for m in c.members]
                    }
                )
                for c in record.species_conformers
            ]
        }
    )
    assert canonical_json(result_projection(stripped)) == canonical_json(result_projection(record))
    # the dispositions of the species units carry their own ``frequency_key``: look at the members
    members = json.loads(record.model_dump_json())["species_conformers"]
    assert all("frequency_key" in m for c in members for m in c["members"])
    text = stripped.model_dump_json()
    bare = json.loads(text)["species_conformers"]
    assert all("frequency_key" not in m for c in bare for m in c["members"])
    again = SchedulerRun.model_validate_json(text)
    assert again == stripped
    assert again.model_dump_json() == text
