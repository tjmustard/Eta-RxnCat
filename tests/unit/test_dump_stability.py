"""Every committed plan and record re-dumps byte-equal (v0.10.0, slice 02, R4, T2, H-1).

JSON files eta wrote (plans, scheduler runs, run data, summaries) are read by their model and
written by the writer that wrote them; the bytes must not move. A hand-written YAML run plan has
no canonical bytes of its own, so its ``plan_sha256`` is pinned instead, at the values computed at
the start of the slice (``e909056``), before any v0.10.0 plan key existed. Slice 03 extends the
list to the TS options.
"""

import hashlib
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from si_data import CASES, si_mark

from eta_rxncat.core import (
    EngineIdentity,
    RunPlan,
    SchedulerRun,
    SeedCheckDetail,
    TopologyAudit,
    TSEnsemble,
    TSEnsembleMember,
    TSEnsembleMerge,
    TSEnsembleOptions,
)
from eta_rxncat.orchestrator.reporting import SummaryReport, summary_text
from eta_rxncat.orchestrator.run_plan import load_run_plan
from eta_rxncat.orchestrator.scheduler import canonical_json
from eta_rxncat.review import RunData, canonical_run_data_json
from eta_rxncat.review.run_data import SampleDisposition

TESTS = Path(__file__).resolve().parents[1]
ROOTS = (TESTS / "fixtures", TESTS / "e2e" / "data")

WRITERS: dict[str, tuple[Any, Callable[[Any], bytes]]] = {
    "plan.json": (RunPlan, lambda m: canonical_json(m.model_dump(mode="json"))),
    "scheduler_run.json": (SchedulerRun, lambda m: canonical_json(m.model_dump(mode="json"))),
    "run_data.json": (RunData, canonical_run_data_json),
    "summary.json": (SummaryReport, lambda m: summary_text(m).encode("utf-8")),
}
COUNTS = {"plan.json": 33, "run_data.json": 7, "scheduler_run.json": 120, "summary.json": 41}
"""Committed files of each kind; a new one is covered by name and counted here.

v0.10.4's promotion (commit 6830230, TJ's Phase 3) adds, under ``tests/fixtures/v0.10.4/``:
``run_data.json`` +2 (the CPA and Ru ``*.uma-ens/review/`` files; NHC ships numbers only and has
none), ``scheduler_run.json`` +3 (CPA, NHC, Ru ``*.uma-ens/``) and ``summary.json`` +3 (CPA, NHC,
Ru ``*.uma-ens/summary/``); ``plan.json`` is unchanged (74). Counted from the tree, not from the
slice text.

v0.10.5's promotion (commit 40ac927, TJ's Phase 3) adds, under ``tests/fixtures/v0.10.5/``:
``run_data.json`` +1 (the S_N2 ``*.uma/review/`` file; the promoted GFN2 run has no
``review/``), ``scheduler_run.json`` +2 and ``summary.json`` +2 (the S_N2 ``*.uma/`` and
``*.gfn2/`` runs); ``plan.json`` is unchanged (74). Counted from the tree.

v0.10.6's promotion (commit b862a15, TJ's Phase 3) adds, under ``tests/fixtures/v0.10.6/``:
``ir-ps-hydrogenation-faiges2021.uma/scheduler_run.json`` and
``sn2-cl-identity-parthiban2001.gfn2/scheduler_run.json`` (``scheduler_run.json`` +2), and the
``summary/summary.json`` of the same two (``summary.json`` +2); ``plan.json`` (74) and
``run_data.json`` (29) are unchanged. Counted from the tree.

v0.10.7 slice 02 moved the two CPA review bundles' ``run_data.json`` out of the repository with
the structures they hold (``run_data.json`` -2, now 27); the other counts are unchanged.

v0.10.7's promotion (the commit after slice 05, TJ's Phase 3) brought ``plan.json`` 74 to 104,
``scheduler_run.json`` 89 to 120 and ``summary.json`` 31 to 41; ``run_data.json`` stayed 27.

v0.10.7 slice 06 removed the old results that held Liu 2013 or Cheong 2004 geometry: 38 old
``plan.json`` (18 in v0.8.0, 20 in v0.9.0) and 19 old ``run_data.json`` (v0.8.0). Now ``plan.json``
66 (104 - 38), ``run_data.json`` 8 (27 - 19), ``scheduler_run.json`` 120 and ``summary.json`` 41
(no old record or summary left the tree). ``<name>.numbers.json`` files are not counted: the
counted names are exact basenames. Counted from the tree.

v0.10.7 slice 10 removed the 78 geometry files of ``tests/fixtures/v0.10.0/``: 33 ``plan.json`` and
1 ``run_data.json`` among them (R30). Now ``plan.json`` 33 (66 - 33), ``run_data.json`` 7 (8 - 1),
``scheduler_run.json`` 120 and ``summary.json`` 41 (none of those left). Counted from the tree."""

PLAN_SHA256 = {
    "e2e8/hf13_ts1b_x_graft.uma.plan.yaml": "a1e8fa026380e4c3",
    "e2e8/t3_ts1a_n_dft.plan.yaml": "bdb6f4cae6e49986",
    "e2e8/t4_endo_exo_unmapped.gfn2.plan.yaml": "338d39f7b126eaa3",
    "e2e8/t4_endo_exo_unmapped.uma.plan.yaml": "ef3e79bce39d9445",
    "e2e8/t4_mapped_selectivity_pruned.gfn2.plan.yaml": "377caeff9bbbf5f0",
    "e2e8/t4_mapped_selectivity_pruned.uma.plan.yaml": "0cade34c5b88ad55",
    "e2e9/t1.gfn2.plan.yaml": "ff0d3daef974487a",
    "e2e9/t1.uma.plan.yaml": "bda98a6fd28d38ff",
    "e2e9/t2.gfn2.gas.plan.yaml": "6bc5b5c9637229ee",
    "e2e9/t2.gfn2.plan.yaml": "5ae5f80727eddb4a",
    "e2e9/t2.uma.gas.plan.yaml": "32ac35fc91c54daf",
    "e2e9/t2.uma.plan.yaml": "2abc25c9d1b353bf",
    "e2e9/t3.gfn2.plan.yaml": "25f96f973907ee56",
    "e2e9/t3.uma.plan.yaml": "91b4f619ed1cc0e9",
    "e2e9/t5.gfn2.plan.yaml": "f1a9114f1f845c41",
    "e2e9/t5.uma.plan.yaml": "34814bb734c8ab5a",
}
"""The first 16 hex digits of each YAML run plan's ``plan_sha256`` at ``e909056``."""

PLAN_SHA256_V0100 = {
    "openconf_cu/cu_ts.gfn2.plan.yaml": "9e5201a5697312d4",
    "openconf_cu/cu_ts.uma.plan.yaml": "90177e5a51867941",
    # written by tests/e2e/cu_minimum.py from the located UMA Cu TS (slice 09)
    "openconf_cu/cu_min.uma.plan.yaml": "2fa6d9756daebf0b",
    # the CREST twins of the Tier 5 UMA and Cu UMA plans (slice 12)
    "e2e9/t5.crest.uma.plan.yaml": "efaa81caa156c82e",
    "openconf_cu/cu_ts.crest.uma.plan.yaml": "4f5c7cc77cd6cf9c",
}
"""The plans added in v0.10.0 (slices 04, 09 and 12); they may name v0.10.0 keys."""

PLAN_SHA256_V0101 = {
    "cases/cpa-aza-cope-falcone2021/plans/gfn2.plan.yaml": "51a7f95801142018",
    "cases/cpa-aza-cope-falcone2021/plans/uma.plan.yaml": "71572a881a03935a",
}
"""The CPA case's plans (v0.10.1); the digests its promoted runs recorded."""

PLAN_SHA256_V0102 = {
    "cases/nhc-michael-wang2020/plans/gfn2.plan.yaml": "8a2f6c3385699042",
    "cases/nhc-michael-wang2020/plans/uma.plan.yaml": "c3690d133d25f577",
}
"""The NHC case's plans (v0.10.2); the digests its promoted runs recorded."""

PLAN_SHA256_V0103 = {
    "cases/ru-metathesis-martinez2022/plans/gfn2.plan.yaml": "52f8c79c99864814",
    "cases/ru-metathesis-martinez2022/plans/uma.plan.yaml": "1bb0112b4797d587",
}
"""The Ru case's plans (v0.10.3 slice 03)."""

PLAN_SHA256_V0104 = {
    "cases/nhc-michael-wang2020/plans/uma.gate.plan.yaml": "c081aa8664374fc0",
    "cases/ru-metathesis-martinez2022/plans/uma.ens.plan.yaml": "bb95113298853d06",
    "cases/cpa-aza-cope-falcone2021/plans/uma.ens.plan.yaml": "0b1693ce6aced967",
    "cases/nhc-michael-wang2020/plans/uma.ens.plan.yaml": "7869fabf724349f3",
}
"""The NHC gate plan (v0.10.4 slice 02): the shipped plan plus ``allowed_h_moves``.

The three ``uma.ens.plan.yaml`` plans (v0.10.4 slice 05, R19) are the CREST ensemble plans.
"""

PLAN_SHA256_V0105 = {
    "cases/sn2-cl-identity-parthiban2001/plans/uma.plan.yaml": "c215aaaa78407ba8",
    "cases/sn2-cl-identity-parthiban2001/plans/gfn2.plan.yaml": "328534c33331cef1",
}
"""The charged S_N2 benchmark's plans (v0.10.5 slice 03): charge -1, G-E opted in."""

PLAN_SHA256_V0106 = {
    "cases/ir-ps-hydrogenation-faiges2021/plans/uma.plan.yaml": "1278623458e61801",
}
"""The Ir case's plan (v0.10.6 slice 03): charge +1, four seeds-only TSs, G-E opted in."""


def committed(name: str) -> list[Path]:
    """The committed files called ``name``."""
    return sorted(path for root in ROOTS for path in root.rglob(name))


RECORDS = [path for name in WRITERS for path in committed(name)]


def test_the_record_files_are_all_there() -> None:
    """The parametrized list below is the whole of it."""
    assert {name: len(committed(name)) for name in WRITERS} == COUNTS


@pytest.mark.parametrize("path", RECORDS, ids=lambda p: str(p.relative_to(TESTS)))
def test_a_committed_record_re_dumps_byte_equal(path: Path) -> None:
    """Read by its model, written by its writer: the same bytes."""
    model, write = WRITERS[path.name]
    raw = path.read_bytes()
    assert write(model.model_validate_json(raw)) == raw


def test_every_committed_yaml_plan_is_pinned() -> None:
    """A YAML run plan added under ``tests/e2e/data`` must be pinned here."""
    found = sorted(str(p.relative_to(TESTS / "e2e" / "data")) for p in committed("*.plan.yaml"))
    assert found == sorted(PLAN_SHA256 | LATER_PLAN_SHA256)


LATER_PLAN_SHA256 = (
    PLAN_SHA256_V0100
    | PLAN_SHA256_V0101
    | PLAN_SHA256_V0102
    | PLAN_SHA256_V0103
    | PLAN_SHA256_V0104
    | PLAN_SHA256_V0105
    | PLAN_SHA256_V0106
)


def _plan_params(pins: dict[str, str]) -> list[Any]:
    """A pinned plan per name; a plan of an external-SI case skips when its SI is not supplied.

    The NHC plans inline the graph (``load_run_plan``), so their digests need the SI copy: the
    four NHC digests must hold with it, and are not checked without it.
    """
    return [pytest.param(name, marks=si_mark(CASES / name.split("/")[1])) for name in sorted(pins)]


@pytest.mark.parametrize("name", _plan_params(LATER_PLAN_SHA256))
def test_a_later_yaml_plan_keeps_its_sha256(name: str) -> None:
    """The digest of a plan added in v0.10.0 or later is pinned too."""
    plan = load_run_plan(TESTS / "e2e" / "data" / name)
    dump = canonical_json(plan.model_dump(mode="json"))
    assert hashlib.sha256(dump).hexdigest()[:16] == LATER_PLAN_SHA256[name]


@pytest.mark.parametrize("name", _plan_params(PLAN_SHA256))
def test_a_committed_yaml_plan_keeps_its_sha256(name: str) -> None:
    """The digest ``run_plan`` records is unchanged, and the dump names no v0.10.0 key."""
    plan = load_run_plan(TESTS / "e2e" / "data" / name)
    dump = canonical_json(plan.model_dump(mode="json"))
    assert hashlib.sha256(dump).hexdigest()[:16] == PLAN_SHA256[name]
    assert b"sampler" not in dump and b"openconf" not in dump
    assert b"selectivity_atoms" not in dump


V090_TS_OPTIONS = (
    '{"n_embed":10,"n_perturb":10,"perturb_sigma_angstrom":0.3,"pre_dedup_rmsd_angstrom":0.125,'
    '"random_seed":42,"max_research":10,"rmsd_dedup_angstrom":0.125,"flag_dG_kcal_mol":0.05,'
    '"energy_window_kcal_mol":3.0,"max_automorphisms":100000}'
)
"""``TSEnsembleOptions()``'s dump at v0.9.0 (slice 03 adds keys, all omitted at defaults)."""


def test_default_ts_options_dump_as_v090() -> None:
    """A plan without new keys keeps its bytes; a new key appears only off its default."""
    options = TSEnsembleOptions()
    assert options.model_dump_json() == V090_TS_OPTIONS
    assert TSEnsembleOptions.model_validate_json(V090_TS_OPTIONS) == options
    etkdg = TSEnsembleOptions(sampler="etkdg").model_dump(mode="json")
    assert set(etkdg) - set(options.model_dump()) == {"sampler"}


def test_a_ts_ensemble_without_new_fields_dumps_none_of_them() -> None:
    """A v0.9.0 TS ensemble (a failed one here) keeps its keys and reads as ETKDG."""
    ensemble = TSEnsemble(
        pathway="endo",
        temperature_k=298.15,
        reactant_key=(("C=C", 1),),
        recipe_identity=EngineIdentity(name="rdkit_ff", model="uff", version="1"),
        failed_reason="seed:no_embedding",
    )
    dumped = ensemble.model_dump(mode="json")
    assert ensemble.sampler == "etkdg"
    assert not {
        "sampler_used",
        "sampler_fallback_reason",
        "torsion_supplement",
        "torsion_supplement_sha256",
        "generated_before_truncation",
        "truncated_by_ff_energy",
        "rmsd_heavy_atom_only",
    } & set(dumped)
    assert dumped["options"] == TSEnsembleOptions().model_dump(mode="json")


def test_exact_identity_fields_are_never_dumped() -> None:
    """Slice 08: every identity key is left out at its default, so older bytes stay."""
    member = TSEnsembleMember(
        index=0,
        source="seed",
        start_sha256="0" * 64,
        G_hartree=-1.0,
        degeneracy=1,
        rmsd_to_seed_angstrom=0.0,
        face=[1],
        validation_passed_bool=True,
        weight=1.0,
    )
    records = [
        member,
        TSEnsembleMerge(kept_index=0, merged_index=1, dG_kcal_mol=0.0, rmsd_angstrom=0.0),
        TopologyAudit(
            n_bonds_reference=0,
            n_bonds_end=0,
            fragments_reference=1,
            fragments_end=1,
            intact_bool=True,
        ),
        SeedCheckDetail(check="bond_changed"),
        SampleDisposition(template_id="t", sample_index=0, source="seed", kind="member"),
    ]
    added = {"identity_rule", "h_relabel", "identity_reason", "accepted_h_relabel"}
    for record in records:
        assert not added & set(record.model_dump(mode="json")), type(record).__name__
    failed = TSEnsemble(
        pathway="endo",
        temperature_k=298.15,
        reactant_key=(("C=C", 1),),
        recipe_identity=EngineIdentity(name="rdkit_ff", model="uff", version="1"),
        failed_reason="seed:no_embedding",
    )
    assert not {"seed_identity_rule", "seed_h_relabel"} & set(failed.model_dump(mode="json"))
