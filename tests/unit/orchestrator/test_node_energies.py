"""The node electronic energy (v0.10.3 slice 01, ADR-0093; TJ Q-F4 B).

``e_hartree_by_level`` is the electronic energy of the level's lowest-G member (ties to the lowest
member index), count-summed as G is. Expected values are read from the store rows, or built by
hand, never from the code under test.
"""

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from test_barrier import CPE, ensemble, read_xyz, record, thermo
from test_refine_kinds import job, previous_level
from test_refine_scheduler import (  # noqa: F401 - ``reference_stubs`` is autouse
    NODES,
    payload,
    reference_stubs,
    refine_plan,
    run,
    stubs,
)
from test_reporting import real_pairs
from test_scheduler_wiring import species_plan
from test_ts_ensemble import (
    DE_KCAL,
    tag_engine,  # noqa: F401 - autouse: xtb_subprocess is the tag engine
)

import eta_rxncat.orchestrator.scheduler as module
from eta_rxncat.core import RefineLevel, SchedulerRun
from eta_rxncat.orchestrator.refine import (
    LevelGeometry,
    RefineJob,
    lowest_conformer_energy,
    lowest_member_energy,
    run_refinement,
)
from eta_rxncat.orchestrator.reporting import (
    ENERGY_COLUMNS,
    ENERGY_TABLE,
    RunPair,
    SummaryReport,
    summarize,
    summary_text,
    write_summary,
)
from eta_rxncat.store import ArtifactStore
from eta_rxncat.thermo.near_tie import pick

# --- Fresh runs on the fake engine ---------------------------------------------------------------


def row_energy(found: SchedulerRun, path: Path, node_id: str, level_id: str) -> float:
    """The node's E at ``level_id`` from its store row: the single point's, else the frequency's.

    Every toy node has one member (or one conformer) and one component.
    """
    keys = {
        task.stage_kind: task.stage_keys
        for task in found.tasks
        if (task.node_id, task.level_id) == (node_id, level_id)
    }
    (key,) = keys.get("single_point") or keys["frequency"]
    return float(payload(path, key)["energy_hartree"])


@pytest.mark.parametrize(
    "kinds", [("single_point",), ("reoptimize", "ts_refine")], ids=["single_point", "reopt_refine"]
)
def test_a_fresh_run_carries_e_at_the_opt_and_refinement_levels(
    tmp_path: Path, kinds: tuple[str, ...]
) -> None:
    """E is on exactly the levels with G and equals the energy of the member's own row."""
    path = tmp_path / "s.sqlite"
    plan = refine_plan(*kinds)
    found = run(plan, path)
    for node_id in NODES:
        node = found.nodes[node_id]
        assert set(node.e_hartree_by_level) == set(node.g_hartree_by_level) == {"low", "high"}
        for level_id in ("low", "high"):
            e = node.e_hartree_by_level[level_id]
            assert e == pytest.approx(row_energy(found, path, node_id, level_id), abs=1e-12)
            assert abs(e - node.g_hartree_by_level[level_id]) > 1e-3  # not G under E's name
        assert node.e_hartree_by_level["high"] != node.e_hartree_by_level["low"]
    assert SchedulerRun.model_validate_json(found.model_dump_json()) == found

    report = summarize([RunPair(found, plan, "0" * 64)])
    rows = report.runs[0].node_energies
    assert [(r["node_id"], r["level_id"], r["e_hartree"]) for r in rows] == [
        (n, level_id, found.nodes[n].e_hartree_by_level[level_id])
        for n in sorted(NODES)
        for level_id in ("high", "low")
    ]
    assert report.csv_columns[ENERGY_TABLE] == list(ENERGY_COLUMNS)
    assert all("e_hartree" not in r for r in report.runs[0].nodes)
    assert "e_hartree" not in report.csv_columns["nodes"]
    written = write_summary(report, tmp_path / "out")
    assert written[-1].name == "node_energies.csv"
    lines = written[-1].read_text(encoding="utf-8").splitlines()
    assert lines[0] == "plan_sha256,node_id,level_id,e_hartree" and len(lines) == 11
    assert SummaryReport.model_validate_json(summary_text(report)) == report


def without_e(pairs: list[Any]) -> list[Any]:
    """The same pairs as an older release recorded them: no ``e_hartree_by_level`` on any node."""
    return [
        type(pair)(
            pair.run.model_copy(
                update={
                    "nodes": {
                        key: node.model_copy(update={"e_hartree_by_level": {}})
                        for key, node in pair.run.nodes.items()
                    }
                }
            ),
            pair.plan,
            pair.run_file_sha256,
        )
        for pair in pairs
    ]


def test_a_record_without_e_has_no_energy_table(tmp_path: Path) -> None:
    """An older run (the v0.10.7 pairs with E removed): no key, no column list entry, no CSV."""
    pairs = without_e(real_pairs())
    assert all(not n.e_hartree_by_level for p in pairs for n in p.run.nodes.values())
    report = summarize(pairs)
    body = json.loads(summary_text(report))
    assert all(ENERGY_TABLE not in r for r in body["runs"])
    assert ENERGY_TABLE not in body["csv_columns"]
    names = [p.name for p in write_summary(report, tmp_path)]
    assert "node_energies.csv" not in names and "nodes.csv" in names
    assert all("e_hartree_by_level" not in n.model_dump() for n in pairs[0].run.nodes.values())


# --- Two members: E is the lowest-G member's, not an average ------------------------------------


def two_conformers(g_second_offset: float) -> Any:
    """Two conformers: the first has the lower E; the second has G = -9.900 + the offset."""
    state = read_xyz("5_cyclopropene.xyz")
    n = len(state.symbols)
    first = record(state, thermo(n, -10.000, 0.07, 0.100))  # G = -9.900
    second = record(state, thermo(n, -9.990, 0.07, 0.090 + g_second_offset))
    return ensemble("c", CPE, [first, second], [0.25, 0.75], -9.9013)


def test_a_two_member_node_takes_the_e_of_the_lowest_g_member_count_summed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """G is the ensemble's; E is one member's: not the lowest E, not the weighted E (M-7 a)."""
    two = two_conformers(-0.050)  # second: G = -9.950, the lower
    assert two.lowest_index == 1
    monkeypatch.setattr(
        module, "run_species", lambda spec, recipe, store: SimpleNamespace(ensemble=two)
    )
    plan = species_plan("good")
    data = plan.model_dump(mode="json")
    data["graph"]["nodes"][0]["templates"][0]["components"][0]["count"] = 2
    found = run(type(plan).model_validate(data), tmp_path / "s.sqlite")
    node = found.nodes["R"]
    e = node.e_hartree_by_level["low"]
    assert e == pytest.approx(2 * -9.990, abs=1e-12)
    assert node.g_hartree_by_level["low"] == pytest.approx(2 * -9.9013, abs=1e-12)
    weighted = 2 * (0.25 * -10.000 + 0.75 * -9.990)
    assert abs(e - weighted) > 1e-3 and abs(e - 2 * -10.000) > 1e-3


def test_a_tie_in_g_takes_the_lowest_conformer_index() -> None:
    """Equal G: record 0's E."""
    state = read_xyz("5_cyclopropene.xyz")
    n = len(state.symbols)
    records = [
        record(state, thermo(n, -10.0, 0.07, 0.125)),
        record(state, thermo(n, -10.5, 0.07, 0.625)),
    ]
    assert records[0].thermo.gibbs_free_energy_hartree == -9.875
    assert records[1].thermo.gibbs_free_energy_hartree == -9.875
    tied = ensemble("c", CPE, records, [0.5, 0.5], -9.876)
    assert lowest_conformer_energy(tied) == -10.0


def frequency_energy(
    store: ArtifactStore, path: Path, previous: LevelGeometry, index: int
) -> float:
    """The energy of member ``index``'s frequency row."""
    key = next(s.frequency_key for s in previous.samples if s.index == index)
    assert key is not None
    return float(payload(path, key)["energy_hartree"])


def relabelled_g(previous: LevelGeometry, g_by_position: dict[int, float]) -> LevelGeometry:
    """``previous`` with the G of the members at the given positions replaced."""
    assert previous.ensemble is not None
    members = [
        m.model_copy(update={"G_hartree": g_by_position[i]}) if i in g_by_position else m
        for i, m in enumerate(previous.ensemble.members)
    ]
    ensemble_ = previous.ensemble.model_copy(update={"members": members})
    return LevelGeometry(ensemble=ensemble_, samples=previous.samples)


def test_a_ts_ensemble_reads_the_lowest_member_and_breaks_a_tie_by_index(tmp_path: Path) -> None:
    """The lowest-G member's frequency row; equal G takes the lower member index."""
    path = tmp_path / "s.sqlite"
    with ArtifactStore(path) as store:
        previous = previous_level(store, ["B", "far"])
        assert previous.ensemble is not None
        members = previous.ensemble.members
        first, last = members[0], members[-1]
        e_first = frequency_energy(store, path, previous, first.index)
        e_last = frequency_energy(store, path, previous, last.index)
        assert first.index < last.index and abs(e_first - e_last) > 1e-9
        low = min(m.G_hartree for m in members) - 1e-3
        lowered = relabelled_g(previous, {len(members) - 1: low})
        assert lowered.ensemble is not None
        assert lowest_member_energy(lowered.ensemble, lowered.samples, store) == e_last
        tied = relabelled_g(previous, {0: low, len(members) - 1: low})
        assert tied.ensemble is not None
        reversed_ = tied.ensemble.model_copy(update={"members": tied.ensemble.members[::-1]})
        assert lowest_member_energy(reversed_, tied.samples, store) == e_first


@pytest.mark.parametrize("kind", ["single_point", "ts_refine"])
def test_a_ts_refinement_of_two_members_takes_the_refined_lowest_members_e(
    tmp_path: Path, kind: str
) -> None:
    """At a refinement level, E is that level's own energy of its lowest-G member."""
    path = tmp_path / "s.sqlite"
    level = RefineLevel(level_id="high", kind=kind, only_lowest_bool=False)
    with ArtifactStore(path) as store:
        previous = previous_level(store, ["B", "far"])
        assert previous.ensemble is not None
        members = previous.ensemble.members
        # make the last member clearly the lowest after a single point (G = E_ref + G_corr)
        shifted = relabelled_g(previous, {len(members) - 1: members[-1].G_hartree - 0.5})
        assert shifted.ensemble is not None
        source = shifted if kind == "single_point" else previous
        outcome = run_refinement("TS", level, store, RefineJob(source, ts=job()))
        assert outcome.failed_reason is None and outcome.ensemble is not None
        lowest = pick(outcome.ensemble.members, g=lambda m: m.G_hartree, index=lambda m: m.index)
        if kind == "single_point":
            before = shifted.ensemble.members[-1]
            assert lowest.index == before.index
            correction = before.G_hartree - frequency_energy(store, path, previous, before.index)
            expected = lowest.G_hartree - correction
        else:
            assert outcome.geometry is not None
            expected = frequency_energy(store, path, outcome.geometry, lowest.index)
    assert outcome.e_hartree == pytest.approx(expected, abs=1e-12)


def test_a_ts_refine_whose_second_member_is_lowest_takes_that_members_e(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The refined lowest-G member is not the first result: E is that member's, not result 0's."""
    path = tmp_path / "s.sqlite"
    level = RefineLevel(level_id="high", kind="ts_refine", only_lowest_bool=False)
    with ArtifactStore(path) as store:
        previous = previous_level(store, ["B", "far"])
        # only the refinement level sees this: its rows are not computed yet
        monkeypatch.setitem(DE_KCAL, "B", -1.0)
        outcome = run_refinement("TS", level, store, RefineJob(previous, ts=job()))
        assert outcome.failed_reason is None and outcome.ensemble is not None
        assert outcome.geometry is not None
        members = outcome.ensemble.members
        lowest = pick(members, g=lambda m: m.G_hartree, index=lambda m: m.index)
        first = min(m.index for m in members)
        assert lowest.index != first
        expected = frequency_energy(store, path, outcome.geometry, lowest.index)
        assert abs(expected - frequency_energy(store, path, outcome.geometry, first)) > 1e-4
    assert outcome.e_hartree == pytest.approx(expected, abs=1e-12)
