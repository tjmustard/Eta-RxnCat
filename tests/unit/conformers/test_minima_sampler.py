"""openconf as the minima default, its fallback and the diene supplement (v0.10.0, slice 02).

Mission R4, R4c, R5, R5a, R10b, T1-T4, T7. The s-cis counts here hold in both uv.lock numpy forks.
"""

import copy
import importlib
import json
from pathlib import Path
from typing import Any

import pytest
from conformers_helpers import BUTADIENE, T1
from openconf import TorsionLibrary
from pydantic import ValidationError

from eta_rxncat.conformers import (
    ConformerInputError,
    ConformerOptions,
    EnsembleEmptyError,
    OpenconfError,
    OpenconfFailedError,
    dihedral_deg,
    generate,
    openconf_sampler,
)
from eta_rxncat.conformers.openconf_sampler import DIENE_V1_SHA256, torsion_library
from eta_rxncat.core import SchedulerRun
from eta_rxncat.orchestrator.scheduler import canonical_json

generate_module = importlib.import_module("eta_rxncat.conformers.generate")

V090_STAGE_OPTIONS = (
    b'{"energy_window_kcal_mol":6.0,"include_h_in_rmsd":true,"max_automorphisms":100000,'
    b'"n_embed":50,"pre_dedup_rmsd_angstrom":0.125,"rmsd_dedup_angstrom":0.125,"seed":42,'
    b'"torsion_free_pass":true}'
)
"""``canonical_json(ConformerOptions().as_stage_options())`` at v0.9.0 (``2f7b09c``)."""

ADDED_KEYS = (
    "sampler",
    "openconf_preset",
    "openconf_max_out",
    "openconf_pool_max",
    "openconf_n_steps",
    "openconf_energy_window_kcal_mol",
    "openconf_torsion_supplement",
)
FIXTURES = Path(__file__).resolve().parents[2] / "fixtures"
NEUTRAL: dict[str, Any] = {"charge": 0, "spin_multiplicity": 1}
ZINC_CHLORIDE = "[Cl][Zn][Cl]"


def s_cis(smiles: str, options: ConformerOptions, origin: str) -> tuple[int, int]:
    """``(s-cis, total)`` over the pool's members of ``origin`` (|phi(0-1-2-3)| < 90)."""
    pool = generate(smiles, options=options, **NEUTRAL)
    found = [m for m in pool.members if m.origin == origin]
    return sum(abs(dihedral_deg(m.state, 0, 1, 2, 3)) < 90.0 for m in found), len(found)


# --- options (R4, T2, T4) ------------------------------------------------------------------------


def test_openconf_is_the_default_and_no_added_key_is_dumped_at_its_default() -> None:
    """A default dump holds exactly v0.9.0's keys."""
    options = ConformerOptions()
    assert options.sampler == "openconf"
    assert options.openconf_torsion_supplement == "diene_v1"
    assert not set(ADDED_KEYS) & set(options.model_dump())
    assert canonical_json(options.model_dump(mode="json")) == V090_STAGE_OPTIONS


def test_a_non_default_key_is_dumped_and_read_back() -> None:
    """Only the keys that differ from their defaults are written."""
    options = ConformerOptions(openconf_preset="rapid", openconf_max_out=7)
    dumped = options.model_dump()
    assert {k: dumped[k] for k in set(ADDED_KEYS) & set(dumped)} == {
        "openconf_preset": "rapid",
        "openconf_max_out": 7,
    }
    assert ConformerOptions.model_validate(dumped) == options


def test_etkdg_stage_options_are_v090s_byte_for_byte() -> None:
    """``sampler`` is never keyed (M-a)."""
    stage = ConformerOptions(sampler="etkdg").as_stage_options()
    assert canonical_json(stage) == V090_STAGE_OPTIONS


def test_openconf_stage_options_add_the_effective_values() -> None:
    """v0.9.0's dict, the effective openconf values, the supplement's sha256 and the version."""
    stage = ConformerOptions().as_stage_options()
    base = json.loads(V090_STAGE_OPTIONS)
    assert list(stage) == sorted(stage)
    assert "sampler" not in stage
    assert {k: stage[k] for k in base} == base
    assert {k: v for k, v in stage.items() if k not in base} == {
        "openconf_energy_window_kcal_mol": 10.0,
        "openconf_max_out": 50,
        "openconf_n_steps": 200,
        "openconf_pool_max": 500,
        "openconf_preset": "ensemble",
        "openconf_torsion_supplement": "diene_v1",
        "openconf_torsion_supplement_sha256": DIENE_V1_SHA256,
        "openconf_version": "0.0.21",
    }
    without = ConformerOptions(openconf_torsion_supplement="none").as_stage_options()
    assert without["openconf_torsion_supplement"] == "none"
    assert "openconf_torsion_supplement_sha256" not in without


@pytest.mark.parametrize(
    ("kwargs", "code"),
    [
        ({"sampler": "etkdg", "openconf_preset": "ensemble"}, "openconf_option_with_etkdg"),
        ({"sampler": "etkdg", "openconf_torsion_supplement": "none"}, "openconf_option_with_etkdg"),
        ({"sampler": "etkdg", "openconf_max_out": 5}, "openconf_option_with_etkdg"),
        ({"seed": 0}, "openconf_seed_not_positive"),
        ({"openconf_max_out": 11, "openconf_pool_max": 10}, "openconf_max_out_exceeds_pool"),
        ({"openconf_pool_max": 10}, "openconf_max_out_exceeds_pool"),
    ],
)
def test_validation_codes(kwargs: dict[str, Any], code: str) -> None:
    """Each refusal is a validation error naming its code."""
    with pytest.raises(ValidationError, match=code):
        ConformerOptions(**kwargs)


def test_seed_zero_stays_valid_for_etkdg() -> None:
    """Only openconf needs a positive seed."""
    assert ConformerOptions(sampler="etkdg", seed=0).seed == 0


# --- pool (R5) -----------------------------------------------------------------------------------


def test_the_openconf_pool_is_seeds_then_openconf_and_runs_no_etkdg(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Seeds come first and are never removed; ids are openconf's then the seeds'."""
    first = generate("CCCC", options=ConformerOptions(), **NEUTRAL)
    sampled = [m for m in first.members if m.origin == "openconf"]
    assert sampled and len(sampled) == len(first.members)
    assert [m.source_id for m in sampled] == list(range(len(sampled)))

    def no_etkdg(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("ETKDG must not run under openconf")

    monkeypatch.setattr(generate_module, "_embed", no_etkdg)
    seed = sampled[0].state
    pool = generate("CCCC", options=ConformerOptions(), seed_geometries=[seed], **NEUTRAL)
    assert pool.members[0].origin == "seed"
    assert pool.members[0].source_id == len(pool.members) - 1
    assert {m.origin for m in pool.members[1:]} == {"openconf"}
    assert pool.pre_dedup_survivors[0] == pool.members[0].source_id
    assert sampled[0].source_id not in pool.pre_dedup_survivors  # it duplicates the seed
    assert (pool.sampler_used, pool.sampler_fallback_reason) == ("openconf", None)
    assert (pool.torsion_supplement, pool.torsion_supplement_sha256) == (
        "diene_v1",
        DIENE_V1_SHA256,
    )
    assert pool.failure_counts == {}


def test_the_etkdg_pool_is_v090s() -> None:
    """Two passes, ids ``0..2n-1``, seeds ``2n..``, and no openconf record."""
    options = ConformerOptions(sampler="etkdg", n_embed=4)
    pool = generate("CCCC", options=options, **NEUTRAL)
    assert [m.origin for m in pool.members] == ["etkdg"] * 4 + ["etkdg_free"] * 4
    assert [m.source_id for m in pool.members] == list(range(8))
    seeded = generate("CCCC", options=options, seed_geometries=[pool.members[0].state], **NEUTRAL)
    assert (seeded.members[0].origin, seeded.members[0].source_id) == ("seed", 8)
    assert pool.sampler_used == "etkdg"
    assert pool.torsion_supplement is None and pool.torsion_supplement_sha256 is None


def test_two_openconf_pools_are_byte_equal() -> None:
    """Seeded, one thread: the same coordinates twice."""
    pools = [generate(T1, options=ConformerOptions(), **NEUTRAL) for _ in range(2)]
    assert [m.state.coordinates for m in pools[0].members] == [
        m.state.coordinates for m in pools[1].members
    ]


# --- fallback (R10b, T7) -------------------------------------------------------------------------


def failing_openconf(monkeypatch: pytest.MonkeyPatch, code: str) -> None:
    """The adapter's search raises ``code``."""

    def search(*args: Any, **kwargs: Any) -> Any:
        raise OpenconfError(code, "forced")

    monkeypatch.setattr(generate_module, "search_minimum", search)


@pytest.mark.parametrize(
    "code",
    [
        "openconf_sanitize_failed",
        "openconf_no_conformers",
        "openconf_atom_order_changed",
        "openconf_ligand_bond_orders_failed",
        "openconf_error:RuntimeError",
    ],
)
def test_an_organic_species_falls_back_to_etkdg_and_records_why(
    monkeypatch: pytest.MonkeyPatch, code: str
) -> None:
    """The fallback pool is v0.9.0's two-pass pool with the same options."""
    etkdg = generate("CCCC", options=ConformerOptions(sampler="etkdg", n_embed=4), **NEUTRAL)
    failing_openconf(monkeypatch, code)
    pool = generate("CCCC", options=ConformerOptions(n_embed=4), **NEUTRAL)
    assert (pool.sampler_used, pool.sampler_fallback_reason) == ("etkdg_fallback", code)
    assert pool.torsion_supplement is None
    assert [(m.source_id, m.origin, m.state) for m in pool.members] == [
        (m.source_id, m.origin, m.state) for m in etkdg.members
    ]
    assert pool.pre_dedup_survivors == etkdg.pre_dedup_survivors


def test_a_metal_species_never_falls_back(monkeypatch: pytest.MonkeyPatch) -> None:
    """The node's reason is ``openconf_failed:<code>``."""
    failing_openconf(monkeypatch, "openconf_sanitize_failed")
    with pytest.raises(OpenconfFailedError) as failure:
        generate(ZINC_CHLORIDE, options=ConformerOptions(), **NEUTRAL)
    assert isinstance(failure.value, EnsembleEmptyError)
    assert failure.value.reasons == ((0, "openconf_failed:openconf_sanitize_failed"),)


@pytest.mark.parametrize(
    "code",
    [
        "openconf_version_mismatch",
        "openconf_torsion_supplement_mismatch",
        "openconf_max_out_exceeds_pool",
    ],
)
def test_an_install_or_plan_fault_never_falls_back(
    monkeypatch: pytest.MonkeyPatch, code: str
) -> None:
    """The error propagates."""
    failing_openconf(monkeypatch, code)
    with pytest.raises(OpenconfError) as failure:
        generate("CCCC", options=ConformerOptions(), **NEUTRAL)
    assert failure.value.code == code


def test_an_input_error_never_falls_back(monkeypatch: pytest.MonkeyPatch) -> None:
    """A refusal of the input is not an openconf failure."""

    def search(*args: Any, **kwargs: Any) -> Any:
        raise ConformerInputError("forced")

    monkeypatch.setattr(generate_module, "search_minimum", search)
    with pytest.raises(ConformerInputError):
        generate("CCCC", options=ConformerOptions(), **NEUTRAL)


# --- diene_v1 (R5a, T14) -------------------------------------------------------------------------

S_CIS_COUNTS = [
    (T1, "ensemble", (8, 10), (0, 2)),
    (T1, "rapid", (4, 5), (0, 5)),
    (BUTADIENE, "ensemble", (1, 2), (0, 1)),
    (BUTADIENE, "rapid", (1, 2), (0, 1)),
]
"""``(smiles, preset, (s-cis, total) with diene_v1, the same without)`` of the pool, seed 42."""


@pytest.mark.parametrize(("smiles", "preset", "with_it", "without"), S_CIS_COUNTS)
def test_the_supplement_restores_s_cis(
    smiles: str, preset: str, with_it: tuple[int, int], without: tuple[int, int]
) -> None:
    """At least one s-cis member with ``diene_v1``, none with ``none``."""
    on = s_cis(smiles, ConformerOptions(openconf_preset=preset), "openconf")
    off = s_cis(
        smiles,
        ConformerOptions(openconf_preset=preset, openconf_torsion_supplement="none"),
        "openconf",
    )
    assert on[0] >= 1 and off[0] == 0
    assert (on, off) == (with_it, without)


@pytest.mark.parametrize("smiles", [T1, BUTADIENE])
def test_etkdg_still_samples_s_cis(smiles: str) -> None:
    """The torsion-free pass of the keyed ETKDG path (ADR-0025)."""
    assert s_cis(smiles, ConformerOptions(sampler="etkdg"), "etkdg_free")[0] > 0


def test_the_supplement_changes_one_rule_and_keeps_the_order() -> None:
    """Every other rule of openconf's library is unchanged and in place."""
    default = TorsionLibrary().rules
    supplemented = torsion_library("diene_v1")
    assert supplemented is not None
    differ = [(a, b) for a, b in zip(default, supplemented.rules, strict=True) if a != b]
    assert len(differ) == 1
    old, new = differ[0]
    assert (old.name, new.name, new.smarts) == ("crystalff_205", "crystalff_205", old.smarts)
    assert old.angles_deg == [180.0]
    assert (new.angles_deg, new.weights) == ([180.0, 40.0, -40.0], [1.0, 1.0, 1.0])
    assert torsion_library("none") is None


def test_the_supplements_sha256_is_pinned() -> None:
    """The canonical JSON of the replacement rule."""
    assert DIENE_V1_SHA256 == "6d39843e963a12d3ffd58415691fb9aff554840b18bd6ee036dcd67d6df7c963"


@pytest.mark.parametrize("change", ["removed", "renamed", "other_smarts"])
def test_a_library_without_the_rule_is_refused(change: str) -> None:
    """The guard names its code, which never triggers a fallback."""
    rules = copy.deepcopy(TorsionLibrary().rules)
    index = next(i for i, r in enumerate(rules) if r.name == "crystalff_205")
    if change == "removed":
        del rules[index]
    elif change == "renamed":
        rules[index].name = "crystalff_x"
    else:
        rules[index].smarts = "[CX3:1]=[CX3:2]-[CX3:3]=[C:4]"
    with pytest.raises(OpenconfError) as failure:
        torsion_library("diene_v1", base=TorsionLibrary(rules=rules))
    assert failure.value.code == "openconf_torsion_supplement_mismatch"
    assert not openconf_sampler.is_fallback_code(failure.value.code)


# --- legacy records (R4c, H-C) -------------------------------------------------------------------


def test_a_v090_record_reads_etkdg_and_keeps_its_bytes() -> None:
    """A committed v0.9.0 record has no ``sampler_used`` and was ETKDG."""
    path = FIXTURES / "v0.9.0" / "t1.gfn2" / "scheduler_run.json"
    raw = path.read_bytes()
    run = SchedulerRun.model_validate_json(raw)
    assert run.species_conformers
    for record in run.species_conformers:
        assert record.sampler_used is None
        assert record.sampler == "etkdg"
        assert record.sampler_fallback_reason is None
    assert canonical_json(run.model_dump(mode="json")) == raw
    assert b"sampler_used" not in raw
