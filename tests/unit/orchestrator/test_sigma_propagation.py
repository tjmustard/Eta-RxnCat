"""A provisional sigma reaches every ΔG, ΔG‡ and ΔΔG‡ row built on it (v0.10.0, R12, L-a).

Slice 04, requirement 2. The toy plan on ``test_scheduler``'s fake engine, with the sigma
functions forced to the automorphism cap; the cap itself is tested on 98 atoms in
``tests/unit/thermo/test_sigma_provisional.py``.
"""

import csv
import dataclasses
import io
from pathlib import Path
from typing import Any

import pytest
from orchestrator_helpers import uff_recipe, water
from test_energetic_span import analyze, cycle, energies, names
from test_scheduler import (
    run,
    stubs,  # noqa: F401  (an autouse fixture)
    toy_plan,
)

import eta_rxncat.thermo.rrho as rrho
import eta_rxncat.thermo.ts as thermo_ts
from eta_rxncat.core import SchedulerRun, ThermoConfig
from eta_rxncat.orchestrator import ReactionSpec, reaction_free_energy, run_species
from eta_rxncat.orchestrator.reporting import RunPair, csv_text, summarize
from eta_rxncat.review import export_scheduler_run
from eta_rxncat.store import ArtifactStore
from eta_rxncat.thermo._geometry import AutomorphismCapError

REASON = "automorphism_cap"
TABLES = ("nodes", "selectivity")


def force_the_cap(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every sigma search reaches the cap."""

    def capped(*args: Any, **kwargs: Any) -> int:
        raise AutomorphismCapError("forced")

    monkeypatch.setattr(rrho, "rotational_symmetry_number", capped)
    monkeypatch.setattr(rrho, "rotational_symmetry_number_from_bonds", capped)
    monkeypatch.setattr(thermo_ts, "rotational_symmetry_number_from_bonds", capped)


def header(text: str) -> list[str]:
    """A CSV's column names."""
    return next(csv.reader(io.StringIO(text)))


def test_every_free_energy_row_of_a_run_is_marked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Species sets, TS ensembles and members, nodes, selectivity, pruning and the views."""
    force_the_cap(monkeypatch)
    plan = toy_plan()
    path = tmp_path / "s.sqlite"
    record = run(plan, path)

    assert {c.sigma_provisional_reason for c in record.species_conformers} == {REASON}
    ensembles = [u.ensemble for u in record.ts_units if u.ensemble and u.ensemble.members]
    assert ensembles
    for ensemble in ensembles:
        assert ensemble.sigma_provisional_reason == REASON
        assert {m.sigma_provisional_reason for m in ensemble.members} == {REASON}
    marked = {n.node_id for n in record.nodes.values() if n.g_hartree_by_level}
    assert marked
    assert {record.nodes[n].sigma_provisional_reason for n in marked} == {REASON}
    assert record.selectivity is not None
    assert record.selectivity.sigma_provisional_reason == REASON
    assert [d.sigma_provisional_reason for d in record.pruning] == [REASON]
    assert SchedulerRun.model_validate_json(record.model_dump_json()) == record

    report = summarize([RunPair(record, plan, "0" * 64)])
    for table in TABLES:
        assert report.csv_columns[table][-1] == "sigma_provisional_reason"
        assert header(csv_text(report, table)) == report.csv_columns[table]
        assert REASON in csv_text(report, table)

    with ArtifactStore(path) as store:
        data = export_scheduler_run(record, plan, store)
    assert data.network is not None
    assert REASON in {n.sigma_provisional_reason for n in data.network.nodes}
    assert [p.sigma_provisional_reason for p in data.network.pruning] == [REASON]
    assert REASON in {c.sigma_provisional_reason for c in data.conformers or []}
    assert REASON in {c.sigma_provisional_reason for c in data.candidates}
    assert REASON in {m.sigma_provisional_reason for c in data.candidates for m in c.members}


def test_a_firm_run_carries_no_mark_and_no_column(tmp_path: Path) -> None:
    """Nothing is added to the record, the tables or the document."""
    plan = toy_plan()
    path = tmp_path / "s.sqlite"
    record = run(plan, path)
    assert "sigma_provisional" not in record.model_dump_json()
    report = summarize([RunPair(record, plan, "0" * 64)])
    assert all("sigma_provisional_reason" not in c for c in report.csv_columns.values())
    with ArtifactStore(path) as store:
        data = export_scheduler_run(record, plan, store)
    assert "sigma_provisional" not in data.model_dump_json()


def test_a_cycle_notes_each_provisional_node_it_uses() -> None:
    """Refused or not, the cycle says which of its free energies are provisional."""
    ids = names(4)
    g = energies(ids, [0.0, 10.0, -2.0, 8.0], -5.0)
    firm = analyze(cycle(ids), g)
    assert not [n for n in firm.notes_codes if n.startswith("sigma_provisional")]

    from eta_rxncat.orchestrator.energetic_span import NodeComposition, analyze_cycle

    marked = analyze_cycle(
        cycle(ids),
        g,
        composition_by_node={node: NodeComposition(("H",), 0) for node in g},
        energy_level_id="level",
        temperature_k=ThermoConfig().temperature_k,
        thermo_config=ThermoConfig(),
        sigma_provisional_nodes=["S", ids[1], "elsewhere"],
    )
    assert marked.notes_codes == [f"sigma_provisional:{ids[1]}", "sigma_provisional:S"]


def test_a_reaction_energy_from_a_capped_species_is_marked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``reaction_free_energy`` carries the species' reason."""
    force_the_cap(monkeypatch)
    spec = dataclasses.replace(water(), species_id="w")
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        result = run_species(spec, uff_recipe(), store)
    reaction = ReactionSpec(reactants=(("w", 1),), products=(("w", 1),), smiles={"w": "O"})
    found = reaction_free_energy(reaction, {"w": result.ensemble}, ThermoConfig())
    assert found.sigma_provisional_reason == REASON
