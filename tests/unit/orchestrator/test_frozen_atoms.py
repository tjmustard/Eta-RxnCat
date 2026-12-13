"""Frozen atoms in plans and records, ``dedup_capped`` and the metal stop (v0.10.0, slice 03).

Engine-free: the toy plan of ``test_scheduler`` on its fake engine.
"""

import csv
import io
import json
from collections.abc import Callable, Sequence
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from test_run_plan import plan_dict, plan_of
from test_scheduler import (
    run,
    stubs,  # noqa: F401  (an autouse fixture)
    toy_plan,
)
from test_ts_ensemble import OPTIONS, TagRelax, ensemble
from test_ts_ensemble_guards import run as run_ensemble
from test_ts_ensemble_guards import tag_engine  # noqa: F401  (an autouse fixture)

import eta_rxncat.orchestrator.ts_ensemble as ensemble_module
from eta_rxncat.conformers import OpenconfFailedError, frozen_atoms
from eta_rxncat.core import FrozenAtoms, RunPlan
from eta_rxncat.orchestrator.reporting import RunPair, csv_text, summarize
from eta_rxncat.orchestrator.run_plan import PlanBindingError, bind_plan
from eta_rxncat.orchestrator.scheduler import _conformer_record
from eta_rxncat.orchestrator.ts_fallback import falls_through
from eta_rxncat.review import export_scheduler_run, write_review_bundle
from eta_rxncat.store import ArtifactStore

FROZEN = [0, 1, 2, 3, 4, 5, 6, 7]
"""The toy TS templates: the core 0-5 and the face closure 6, 7."""


def declare(atoms: Sequence[int]) -> Callable[[dict[str, Any]], None]:
    """Set ``selectivity_atoms`` on the first TS template of ``test_run_plan``'s H2/H4 plan."""

    def change(data: dict[str, Any]) -> None:
        data["ts"][0]["templates"][0]["selectivity_atoms"] = list(atoms)

    return change


@pytest.mark.parametrize(
    "atoms, code",
    [
        ([4], "selectivity_atom_out_of_range:T:a:4"),
        ([0, 0], "selectivity_atom_duplicate:T:a:0"),
        ([0, 3], "frozen_atoms_cover_all:T:a"),
    ],
    ids=["range", "duplicate", "cover_all"],
)
def test_the_bind_codes(atoms: list[int], code: str) -> None:
    """R3: the three refusals, before any engine call."""
    with pytest.raises(PlanBindingError) as refusal:
        bind_plan(plan_of(declare(atoms)))
    assert refusal.value.code == code


def test_a_declared_selectivity_atom_is_frozen_and_not_active() -> None:
    """The binder adds it with its reason; the gate's active core does not move."""
    bound = bind_plan(plan_of(declare([0]))).ts["T"].templates[0]
    assert bound.frozen == FrozenAtoms(
        indices=[0, 1, 2], reasons={0: ["selectivity"], 1: ["active"], 2: ["active"]}
    )
    assert bound.frozen_indices == (0, 1, 2)
    assert bound.core_indices == (1, 2)
    assert bound.spec.start.active_atom_indices == [1, 2]


def test_a_plan_without_selectivity_atoms_dumps_no_key() -> None:
    """The key is omitted while empty, so ``plan_sha256`` does not move."""
    assert "selectivity_atoms" not in plan_of(lambda _: None).model_dump_json()
    assert "selectivity_atoms" in plan_of(declare([0])).model_dump_json()
    assert "sampler" not in RunPlan.model_validate(plan_dict()).model_dump_json()


def test_max_out_above_the_pool_is_refused_at_bind() -> None:
    """An unusable openconf pool is refused before the seed search."""

    def change(data: dict[str, Any]) -> None:
        data["ensemble_options"] = {"openconf_pool_max": 3}  # the preset's max_out is 5

    with pytest.raises(ValueError, match="openconf_max_out_exceeds_pool"):
        bind_plan(plan_of(change))


def test_the_record_and_every_view_state_the_frozen_atoms(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Requirement 1: used by the sampler; in the record, RunData, the bundle and the summary."""
    handed: list[tuple[int, ...]] = []
    real = ensemble_module.search_ts_samples

    def spy(seed: Any, frozen: Any, *args: Any, **kw: Any) -> Any:
        handed.append(tuple(frozen))
        return real(seed, frozen, *args, **kw)

    monkeypatch.setattr(ensemble_module, "search_ts_samples", spy)
    plan = toy_plan()
    path = tmp_path / "s.sqlite"
    record = run(plan, path)
    assert handed == [tuple(FROZEN), tuple(FROZEN)]
    for unit in record.ts_units:
        assert unit.frozen_atoms is not None and unit.frozen_atoms.indices == FROZEN
        assert unit.frozen_atoms.reasons[6] == ["face_closure"]
        assert unit.frozen_atoms.reasons[0][0] == "active"
        assert unit.ensemble is not None and unit.ensemble.sampler_used == "openconf"
        assert all(s.source == "seed" or s.source.startswith("openconf:") for s in unit.samples)
        assert all(s.ff_energy_kcal_mol is not None for s in unit.samples[1:])
    print(json.dumps(record.ts_units[0].model_dump(mode="json")["frozen_atoms"], sort_keys=True))

    with ArtifactStore(path) as store:
        data = export_scheduler_run(record, plan, store)
    for candidate in data.candidates:
        assert candidate.sampler_used == "openconf"
        assert candidate.frozen_atoms is not None and candidate.frozen_atoms.indices == FROZEN
    print(data.candidates[0].model_dump_json(include={"sampler_used", "frozen_atoms"}))
    page = (write_review_bundle(data, tmp_path / "bundle") / "index.html").read_text()
    assert "Transition-state sampling" in page
    assert "<th>Frozen atoms (reasons)</th>" in page and ": face_closure" in page

    report = summarize([RunPair(record, plan, "0" * 64)])
    rows = list(csv.DictReader(io.StringIO(csv_text(report, "samplers"))))
    assert [r["sampler_used"] for r in rows if r["kind"] == "ts"] == ["openconf", "openconf"]


def test_pre_relaxation_holds_the_frozen_atoms(tmp_path: Path) -> None:
    """The ensemble's frozen set is what ``constrained_preopt`` keys and holds."""
    path = tmp_path / "s.sqlite"
    record = run(toy_plan(), path)
    keys = {s.pre_relax_key for u in record.ts_units for s in u.samples[1:]}
    assert keys
    with ArtifactStore(path) as store:
        rows = store.query("constrained_preopt")
        assert keys <= set(rows)


def test_a_cap_no_longer_stops_a_ts_seed(tmp_path: Path) -> None:
    """ADR-0098 (was R10, ``dedup_capped``): the TS dedup has no table, so no cap can stop it."""
    options = OPTIONS.model_copy(update={"max_automorphisms": 1})
    result, _ = ensemble(tmp_path / "s.sqlite", options=options)
    assert result.ensemble.failed_reason is None and result.ensemble.members
    assert not falls_through("dedup_capped")


def test_a_ts_node_is_no_longer_stopped_by_a_cap(tmp_path: Path) -> None:
    """ADR-0098: no TS dedup reads a table, so every TS node computes.

    Since ADR-0104 no species mirror check reads one either.
    """
    record = run(toy_plan(), tmp_path / "s.sqlite")
    assert record.nodes["TSn"].status == "computed"
    assert record.nodes["TSx"].status == "computed"
    assert record.nodes["R"].status == "computed"


def test_a_species_past_the_cap_now_computes(tmp_path: Path) -> None:
    """ADR-0104 (was R10, ``dedup_capped``): the mirror check left the table, so no cap stops it.

    Water has two automorphisms; a cap of 1 once failed the species ``dedup_capped`` through the
    mirror table. Every species dedup and the mirror check now run on the pairing.
    """
    data = toy_plan().model_dump(mode="json")
    for binding in data["species"]:
        if binding["node_id"] == "R":
            binding["conformer_options"]["max_automorphisms"] = 1  # water has two
    record = run(RunPlan.model_validate(data), tmp_path / "s.sqlite")
    assert record.nodes["R"].status == "computed"
    assert record.nodes["Dn"].status != "failed"


@pytest.mark.parametrize("symbol, flag", [("Cu", True), ("C", None)])
def test_a_metal_species_record_states_heavy_atom_rmsd(symbol: str, flag: bool | None) -> None:
    """T10: only a metal species' conformer record says ``rmsd_heavy_atom_only``."""
    member = SimpleNamespace(
        state=SimpleNamespace(symbols=[symbol, "H"]),
        thermo=SimpleNamespace(gibbs_free_energy_hartree=-1.0, sigma_provisional_reason=None),
        source_ids=[0],
        degeneracy=1,
    )
    ensemble_of_one = SimpleNamespace(
        records=[member],
        boltzmann_weights=[1.0],
        lowest_index=0,
        temperature_k=298.15,
        ensemble_gibbs_hartree=-1.0,
    )
    result = SimpleNamespace(
        ensemble=ensemble_of_one,
        frequency_keys={},
        dropped=(),
        sampler_used="openconf",
        sampler_fallback_reason=None,
        torsion_supplement=None,
        torsion_supplement_sha256=None,
        pool_dedup=None,
        dedup_run=None,
        dedup_after_push_run=None,
        mirror_method=None,
        mirror_outcome=None,
    )
    work = SimpleNamespace(node_id="R", level_id="low")
    record = _conformer_record(work, "t1", 0, result)  # type: ignore[arg-type]
    assert record.rmsd_heavy_atom_only is flag
    assert ("rmsd_heavy_atom_only" in record.model_dump_json()) is bool(flag)


def test_a_metal_failure_stops_the_node_with_openconfs_code(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R10b: ``stopped:openconf_failed:<code>``, off the ADR-0050 allow-list."""

    def fail(*args: Any, **kwargs: Any) -> Any:
        raise OpenconfFailedError("openconf_no_conformers")

    monkeypatch.setattr(ensemble_module, "search_ts_samples", fail)
    result = run_ensemble(tmp_path / "e.sqlite", TagRelax())
    assert result.ensemble.failed_reason == "openconf_failed:openconf_no_conformers"
    assert not falls_through(result.ensemble.failed_reason)
    record = run(toy_plan(), tmp_path / "s.sqlite")
    assert record.nodes["TSn"].status == "stopped"
    assert record.nodes["TSn"].reason_code == "stopped:openconf_failed:openconf_no_conformers"


# --- A declared breaking partner is no face reference (v0.10.6 slice 01, ADR-0107) ----------------


def test_the_frozen_atoms_follow_the_face_past_a_breaking_partner() -> None:
    """S_N2 saddle graph (Cl0, C1, Cl2, 3 H), core [0, 1, 2]: the two face H are both frozen."""
    bonds = [(0, 1), (1, 3), (1, 4), (1, 5)]
    core = [0, 1, 2]
    assert frozen_atoms(6, [(1, 2)], core, [], bonds).indices == [0, 1, 2, 3]
    held = frozen_atoms(6, [(1, 2)], core, [], bonds, breaking_bonds=[(1, 0)])
    assert held.indices == [0, 1, 2, 3, 4]
    assert held.reasons[4] == ["face_closure"]
