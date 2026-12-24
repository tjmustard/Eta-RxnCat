"""v0.10.1 slice 03: opt-in seeds-only search (R23) and the per-TS-node forming window (R24).

The TS runs use the stub surface of ``test_ts_ensemble``. The ``short`` saddle is TS1a_n with the
dienophile moved until the first C-C forming bond is 1.75 Angstrom (the second is 1.738 on our
structure, 1.75 on the old one): below the validator's default
1.90 minimum, inside [1.55, 2.55]. The pinned digests and stage keys are the released v0.10.0's
(``fbf1462``), computed before either field existed; the plan digests v0.9.0 had are unchanged.
"""

import hashlib
import importlib
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import test_scheduler as sch
import test_ts_ensemble as surface
from orchestrator_helpers import uff_recipe, water_state
from pydantic import ValidationError
from test_scheduler import stubs  # noqa: F401  (an autouse fixture)
from test_ts_ensemble import CORE, FORMING, SEED_STATE, TagRelax, tag_engine

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mapping"))

from test_ts_fallback import ReasonTS, candidate, pathway, stub_recipe

import eta_rxncat.conformers.ts_sampler as sampler_module
import eta_rxncat.orchestrator.scheduler as scheduler_module
from eta_rxncat.conformers import (
    ConformerInputError,
    ConformerOptions,
    DedupCappedError,
    EnsembleEmptyError,
    generate,
    sample_ts_conformers,
)
from eta_rxncat.conformers._rmsd import permutations_and_atoms
from eta_rxncat.conformers.generate import generate_graph
from eta_rxncat.conformers.ts_sampler import search_ts_samples
from eta_rxncat.core import (
    RunPlan,
    TSEnsembleOptions,
    TSTemplateBinding,
    TSValidationOptions,
)
from eta_rxncat.core.ts_models import forming_window_for
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.optimize import GeometricOptimizer, OptimizationFailedError
from eta_rxncat.orchestrator import (
    Recipe,
    SpeciesSpec,
    TSRunResult,
    run_species,
    run_transition_state,
    run_ts_ensemble_detailed,
    run_ts_with_fallback,
)
from eta_rxncat.orchestrator.run_plan import PlanBindingError, bind_plan, load_run_plan
from eta_rxncat.orchestrator.scheduler import canonical_json
from eta_rxncat.orchestrator.ts import with_forming_window
from eta_rxncat.store import ArtifactStore

__all__ = ["tag_engine"]

generate_module = importlib.import_module("eta_rxncat.conformers.generate")
ensemble_module = importlib.import_module("eta_rxncat.orchestrator.ts_ensemble")

WINDOW = (1.55, 2.55)
DIENOPHILE = [2, 3, 7, 10, 11, 16, 17]
TESTS = Path(__file__).resolve().parents[2]


def short_coordinates() -> np.ndarray:
    """TS1a_n with both forming bonds at 1.75 Angstrom."""
    xyz = surface.SEED_XYZ.copy()
    toward = (xyz[1] + xyz[5]) / 2 - (xyz[2] + xyz[3]) / 2
    toward /= np.linalg.norm(toward)
    low, high = 0.0, 1.5
    for _ in range(60):
        middle = (low + high) / 2
        if np.linalg.norm(xyz[2] + middle * toward - xyz[1]) > 1.75:
            low = middle
        else:
            high = middle
    xyz[DIENOPHILE] += low * toward
    return xyz


@pytest.fixture
def short_saddle(monkeypatch: pytest.MonkeyPatch) -> None:
    """Teach the stub P-RFO the ``short`` tag."""
    original = surface.saddle_coordinates

    def coordinates(tag: str) -> np.ndarray:
        return short_coordinates() if tag == "short" else original(tag)

    monkeypatch.setattr(surface, "saddle_coordinates", coordinates)


@pytest.fixture
def embeddings(monkeypatch: pytest.MonkeyPatch) -> dict[str, int]:
    """Count species ETKDG passes and TS fragment embeddings."""
    calls = {"species": 0, "fragment": 0}
    species = generate_module._embed
    fragment = sampler_module._embed_fragment

    def count_species(*args: Any, **kwargs: Any) -> Any:
        calls["species"] += 1
        return species(*args, **kwargs)

    def count_fragment(*args: Any, **kwargs: Any) -> Any:
        calls["fragment"] += 1
        return fragment(*args, **kwargs)

    monkeypatch.setattr(generate_module, "_embed", count_species)
    monkeypatch.setattr(sampler_module, "_embed_fragment", count_fragment)
    return calls


# --- Seeds-only species (R23) ----------------------------------------------------------------


def water_spec(**options: Any) -> SpeciesSpec:
    """Water seeded from one geometry."""
    return SpeciesSpec(
        "water",
        "O",
        0,
        1,
        ConformerOptions(n_embed=2, **options),
        seed_geometries=(water_state(),),
    )


def test_a_seeds_only_pool_is_exactly_the_seeds(embeddings: dict[str, int]) -> None:
    options = ConformerOptions(n_embed=3, seeds_only_bool=True)
    pool = generate(
        "O",
        charge=0,
        spin_multiplicity=1,
        options=options,
        seed_geometries=[water_state(), water_state()],
    )
    assert embeddings == {"species": 0, "fragment": 0}
    assert [(m.source_id, m.origin) for m in pool.members] == [(6, "seed"), (7, "seed")]
    assert pool.pre_dedup_survivors == (6, 7)
    assert pool.failure_counts == {}


def test_a_seeds_only_species_run_embeds_nothing(
    tmp_path: Path, embeddings: dict[str, int]
) -> None:
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        result = run_species(water_spec(seeds_only_bool=True), uff_recipe(), store)
    assert embeddings["species"] == 0
    assert len(result.ensemble.records) == 1
    with ArtifactStore(tmp_path / "d.sqlite") as store:
        run_species(water_spec(sampler="etkdg"), uff_recipe(), store)
    assert embeddings["species"] == 2  # the ETKDG path runs both passes


def test_a_seeds_only_seed_that_fails_has_no_member_and_no_embedding(
    tmp_path: Path, embeddings: dict[str, int]
) -> None:
    class Failing(GeometricOptimizer):
        def minimize(self, state: Any, engine: Any, **kwargs: Any) -> Any:
            raise OptimizationFailedError("stub", steps=(), last_energy_hartree=None)

    recipe = uff_recipe()
    failing = Recipe(recipe.name, recipe.engine_stage, Failing())
    with ArtifactStore(tmp_path / "s.sqlite") as store, pytest.raises(EnsembleEmptyError):
        run_species(water_spec(seeds_only_bool=True), failing, store)
    assert embeddings["species"] == 0


def test_seeds_only_calls_no_openconf_whatever_the_sampler(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def refuse(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("a seeds-only search runs no sampler")

    monkeypatch.setattr(generate_module, "search_minimum", refuse)
    monkeypatch.setattr(sampler_module, "search_from_pose", refuse)
    options = ConformerOptions(seeds_only_bool=True)
    assert options.sampler == "openconf"
    smiles_pool = generate(
        "O", charge=0, spin_multiplicity=1, options=options, seed_geometries=[water_state()]
    )
    graph_pool = generate_graph(
        "water", [(0, 1), (0, 2)], options=options, seed_geometries=[water_state()]
    )
    for pool in (smiles_pool, graph_pool):
        assert [m.origin for m in pool.members] == ["seed"]
        assert pool.sampler_used == "seeds_only"
        assert pool.torsion_supplement is None and pool.torsion_supplement_sha256 is None
    sampling = search_ts_samples(
        SEED_STATE,
        CORE,
        FORMING,
        perceive_bonds(SEED_STATE),
        TSEnsembleOptions(seeds_only_bool=True),
    )
    assert [s.source for s in sampling.samples] == ["seed"]
    assert sampling.sampler_used == "seeds_only"
    assert not [k for k in options.as_stage_options() if k.startswith("openconf_")]


def test_a_seeds_only_crest_plan_runs_no_crest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("a seeds-only search needs no CREST")

    monkeypatch.setattr(ensemble_module, "_CrestSearch", refuse)
    options = TSEnsembleOptions(sampler="crest", seeds_only_bool=True)
    run, _ = surface.ensemble(tmp_path / "s.sqlite", options=options)
    assert [m.source for m in run.ensemble.members] == ["seed"]
    assert run.ensemble.sampler_used == "seeds_only"


def test_seeds_only_without_a_seed_is_an_input_error() -> None:
    with pytest.raises(ConformerInputError, match="needs a seed geometry"):
        generate("O", charge=0, spin_multiplicity=1, options=ConformerOptions(seeds_only_bool=True))


def seeded_toy(*, seeded: bool) -> RunPlan:
    """The toy plan with every species seeds-only, with or without its seed."""
    base = sch.toy_plan()
    species = [
        binding.model_copy(
            update={
                "conformer_options": {"n_embed": 1, "seeds_only_bool": True},
                "seed_geometries": [water_state()] if seeded else [],
            }
        )
        for binding in base.species
    ]
    return base.model_copy(update={"species": species})


def test_bind_refuses_seeds_only_without_a_seed() -> None:
    with pytest.raises(PlanBindingError) as caught:
        bind_plan(seeded_toy(seeded=False))
    assert str(caught.value) == "seeds_only_without_seed:R"
    assert bind_plan(seeded_toy(seeded=True)).species["R"][0].spec.conformer_options.seeds_only_bool


def test_seeds_only_enters_the_stage_options_only_when_true() -> None:
    assert "seeds_only_bool" not in ConformerOptions().as_stage_options()
    assert "seeds_only_bool" not in ConformerOptions().model_dump()
    assert ConformerOptions(seeds_only_bool=True).as_stage_options()["seeds_only_bool"] is True


# --- Seeds-only TS (R23) ---------------------------------------------------------------------

SEEDS_ONLY = TSEnsembleOptions(seeds_only_bool=True)


def test_the_seeds_only_sampler_returns_the_seed_alone(
    monkeypatch: pytest.MonkeyPatch, embeddings: dict[str, int]
) -> None:
    def no_noise(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("a seeds-only search draws no perturbation")

    monkeypatch.setattr(sampler_module.np.random, "default_rng", no_noise)
    samples = sample_ts_conformers(
        SEED_STATE, CORE, FORMING, perceive_bonds(SEED_STATE), SEEDS_ONLY
    )
    assert embeddings["fragment"] == 0
    assert [s.source for s in samples] == ["seed"]
    assert samples[0].state == SEED_STATE


def test_a_seeds_only_ensemble_searches_the_seed_once(
    tmp_path: Path, embeddings: dict[str, int]
) -> None:
    run, relax = surface.ensemble(tmp_path / "s.sqlite", options=SEEDS_ONLY)
    assert embeddings["fragment"] == 0
    assert relax.calls == 0
    assert [k.source for k in run.samples] == ["seed"]
    assert run.metrics["ts_opt"].rows_created == 1
    assert [m.source for m in run.ensemble.members] == ["seed"]
    assert run.ensemble.excluded == []
    assert run.ensemble.options.model_dump()["seeds_only_bool"] is True
    default, relax = surface.ensemble(tmp_path / "d.sqlite")
    assert relax.calls > 0 and embeddings["fragment"] > 0
    assert "seeds_only_bool" not in default.ensemble.options.model_dump()


def test_a_seeds_only_ensemble_past_the_automorphism_cap_keeps_its_seed(tmp_path: Path) -> None:
    """Nothing is compared with the seed, so no relabelling table is built and no cap applies."""
    # the premise: the toy seed graph has more than one automorphism
    with pytest.raises(DedupCappedError):
        permutations_and_atoms(SEED_STATE.symbols, perceive_bonds(SEED_STATE), 1)
    options = SEEDS_ONLY.model_copy(update={"max_automorphisms": 1})
    run, _ = surface.ensemble(tmp_path / "s.sqlite", options=options)
    assert run.ensemble.failed_reason is None
    assert [m.source for m in run.ensemble.members] == ["seed"]


# --- The forming window (R24) ----------------------------------------------------------------


def identity(result: TSRunResult) -> dict[str, bool]:
    """The identity gate, which carries the forming-distance check."""
    assert result.validation is not None
    return {"identity": result.validation.identity_passed_bool}


def short_seed() -> Any:
    return surface.seed_spec("short")


@pytest.mark.usefixtures("short_saddle")
def test_the_window_changes_the_direct_verdict(tmp_path: Path) -> None:
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        default = run_transition_state(short_seed(), surface.recipe(), store)
        widened = run_transition_state(
            short_seed(), with_forming_window(surface.recipe(), WINDOW), store
        )
    assert default.validation is not None and widened.validation is not None
    # v0.10.7 slice 07 (R30): on our TS1a_n the rigid move puts the first forming bond at 1.75 and
    # the second at 1.7381 (old: both 1.75); both stay below the default minimum, same tolerance
    distances = sorted(default.validation.forming_distances_angstrom.values())
    assert distances == pytest.approx([1.7381, 1.75], abs=1e-3)
    assert "forming_distance_out_of_window" in default.validation.reasons
    assert not default.validation.identity_passed_bool
    assert widened.validation.identity_passed_bool
    # the window keys no stage: the second run reused the search and the Hessian
    assert widened.keys == default.keys
    assert widened.metrics["ts_opt"].rows_created == 0


@pytest.mark.usefixtures("short_saddle")
def test_the_window_reaches_the_ensemble_seed_and_every_member(tmp_path: Path) -> None:
    def run(recipe: Any, path: Path) -> Any:
        with ArtifactStore(path) as store:
            return run_ts_ensemble_detailed(
                short_seed(),
                recipe,
                store,
                optimizer=TagRelax(["short"] * 4),
                core_indices=CORE,
                pathway="endo",
                reactant_key=surface.REACTANTS,
                options=TSEnsembleOptions(sampler="etkdg", n_perturb=4, max_research=2),
                member_gates=identity,
            )

    default = run(surface.recipe(), tmp_path / "d.sqlite")
    assert default.ensemble.failed_reason == "seed:gate_failed:identity"
    widened = run(with_forming_window(surface.recipe(), WINDOW), tmp_path / "w.sqlite")
    assert widened.ensemble.failed_reason is None
    assert len(widened.samples) == 3  # the seed and two re-searched samples
    assert not [e for e in widened.ensemble.excluded if e.reason.startswith("gate_failed")]
    assert all(m.validation_passed_bool for m in widened.ensemble.members)


@pytest.mark.usefixtures("short_saddle")
def test_the_window_reaches_the_fallback_templates(tmp_path: Path) -> None:
    built = candidate(1)

    def run(path: Path, windows: dict[str, tuple[float, float]] | None) -> Any:
        with ArtifactStore(path) as store:
            return run_ts_with_fallback(
                built,
                "ts",
                pathway(),
                stub_recipe(ReasonTS),
                store,
                optimizer=TagRelax(["short"] * 8),
                options=TSEnsembleOptions(n_perturb=1, max_research=1),
                member_gates=identity,
                forming_windows=windows,
            )

    record, _ = run(tmp_path / "d.sqlite", None)
    assert [a.reason for a in record.attempts] == ["seed:gate_failed:identity"]
    record, chosen = run(tmp_path / "w.sqlite", {"t1__c": WINDOW})
    assert record.chosen_template_id == "t1__c"
    assert chosen is not None and all(m.validation_passed_bool for m in chosen.ensemble.members)


def windowed_toy(window: tuple[float, float] | None, **overrides: Any) -> RunPlan:
    """The toy plan with both TS nodes on the ``short`` saddle and, optionally, the window."""
    base = sch.toy_plan(endo=("short",), exo=("short",), **overrides)
    ts = [
        binding.model_copy(
            update={
                "templates": [
                    t.model_copy(update={"forming_window_angstrom": window})
                    for t in binding.templates
                ]
            }
        )
        for binding in base.ts
    ]
    return base.model_copy(update={"ts": ts})


@pytest.mark.usefixtures("short_saddle")
def test_a_planned_window_changes_the_scheduler_verdict(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # the toy level is GFN2-tagged, which gates no distance (ADR-0047): gate the full identity,
    # as every other engine does
    monkeypatch.setattr(scheduler_module, "member_gates_for", lambda level, **kw: identity)
    default = sch.run(windowed_toy(None), tmp_path / "d.sqlite")
    assert default.nodes["TSn"].status == "failed"
    widened = sch.run(windowed_toy(WINDOW), tmp_path / "w.sqlite")
    assert [widened.nodes[n].status for n in ("TSn", "TSx")] == ["computed", "computed"]


@pytest.mark.usefixtures("short_saddle")
def test_the_window_reaches_the_refinement_recipe(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seen: dict[str, tuple[float, float]] = {}

    def refine(node_id: str, refine_level: Any, store: Any, job: Any) -> Any:
        if job.ts is not None:
            options = job.ts.recipe.validation_options
            seen[node_id] = (
                options.forming_distance_min_angstrom,
                options.forming_distance_max_angstrom,
            )
        return sch.RefinementOutcome(g_hartree=-1.0)

    monkeypatch.setattr(scheduler_module.refine, "run_refinement", refine)
    plan = windowed_toy(WINDOW, refine_levels=[{"level_id": "high", "kind": "ts_refine"}])
    sch.run(plan, tmp_path / "s.sqlite")
    assert seen == {"TSn": WINDOW, "TSx": WINDOW}


def test_an_element_pair_entry_still_wins_and_none_changes_nothing() -> None:
    recipe = surface.recipe()
    assert with_forming_window(recipe, None) is recipe
    options = with_forming_window(recipe, (2.0, 2.2)).validation_options
    assert forming_window_for("C", "C", options) == (2.0, 2.2, "default")
    assert forming_window_for("N", "C", options) == (1.55, 2.55, "element_pair")
    assert recipe.validation_options == TSValidationOptions()


@pytest.mark.parametrize("window", [(2.0, 2.0), (2.5, 1.5), (0.0, 2.0), (1.5, float("inf"))])
def test_a_bad_window_is_refused(window: tuple[float, float]) -> None:
    with pytest.raises(ValidationError):
        TSTemplateBinding(
            template_id="t",
            forming_bonds=[(0, 1)],
            constrained_core=[0, 1],
            forming_window_angstrom=window,
        )


# --- Digest and key neutrality ---------------------------------------------------------------

E2E9_PLAN_SHA256 = {
    "t1.gfn2": "46a8c48324d787f8ab5fd467adfe8061341ecf267e6771974466c622f8d3dab7",
    "t1.uma": "5df0d633e7f552f0ab3a29c725efacbb9c032fba45b6a54919e791e93decf04d",
    "t2.gfn2.gas": "f08a363093860d37b9be81a0eba111a1f10c263281547dbb9f6ec4c9e65ca42c",
    "t2.gfn2": "ee1bda411c00692e8b1ef350035dd2b1b214112961901ab71d9edf2b354241ec",
    "t2.uma.gas": "8f1a15974d5b036970cbe6a5250f8962eebaaf34d5aed4100bce2acbf46bcaa8",
    "t2.uma": "a89813ff48012fc16caead8f2b1a2aa9cd626d706ad0f85d6af69ee380e6620c",
    "t3.gfn2": "6fce7041a22108c7d95258de00903bc1c2c5aa53a03f6213e6493f47e5e883f9",
    "t3.uma": "b77a64ccba84e94928e89ab351fba2219194b408a76c6e43e52c2f52c50e8bcb",
    "t5.crest.uma": "42ddb89dc56ab8707630dfd9ccf324fcdf99e492137937bfe41fc1f92af2b682",
    "t5.gfn2": "63b180111701e52f677c8b0677de2d0fbe6400f80ccb539a593f3e97735777e9",
    "t5.uma": "a1e4980e29c9482e91ed1c827954b08512d1f90c1f900e6e298a037531ad159e",
}
"""The e2e9 plans (``test_plan_digest_pins`` holds e2e8's)."""

STAGE_KEYS_SHA256 = {
    "default": "f144063927795b6c04f2c3dad8b91f135a86e30fcf64b760d803963aa5aa9516",
    "fall_through": "0ff81bb082289c8380c3c99e4cbaa1ad13aa3f603e4dea356206fdc956be504f",
    "two_levels": "9951bcf16e1ab4ef7c79967bd609e17a54499c1e3da26ddd489ea481accbd816",
}
"""sha256 of each toy run's sorted ``[stage key, kind]`` rows."""

VARIANTS: dict[str, dict[str, Any]] = {
    "default": {},
    "fall_through": {"endo": ("two_imag", "seed")},
    "two_levels": {"opt_level_ids": ["low", "mid"]},
}


def digest(plan: RunPlan) -> str:
    return hashlib.sha256(canonical_json(plan.model_dump(mode="json"))).hexdigest()


def test_every_e2e9_plan_keeps_its_digest() -> None:
    directory = TESTS / "e2e" / "data" / "e2e9"
    names = {p.name.removesuffix(".plan.yaml"): p for p in directory.glob("*.plan.yaml")}
    assert sorted(names) == sorted(E2E9_PLAN_SHA256)
    assert {n: digest(load_run_plan(p)) for n, p in names.items()} == E2E9_PLAN_SHA256


def test_every_v090_fixture_plan_keeps_its_recorded_digest() -> None:
    """The ten v0.10.7 tier runs (the v0.9.0 plans left in slice 06 with their geometry)."""
    paths = sorted((TESTS / "fixtures" / "v0.10.7").glob("t[1-5].*/plan.json"))
    assert len(paths) == 10
    for path in paths:
        recorded = json.loads((path.parent / "scheduler_run.json").read_text())["plan_sha256"]
        assert digest(RunPlan.model_validate_json(path.read_text())) == recorded, path


@pytest.mark.parametrize("name", sorted(STAGE_KEYS_SHA256))
def test_default_stage_keys_are_byte_equal_to_the_base(name: str, tmp_path: Path) -> None:
    path = tmp_path / "s.sqlite"
    sch.run(sch.toy_plan(**VARIANTS[name]), path)
    rows = [[key, kind] for key, kind, _, _ in sch.store_rows(path)]
    assert hashlib.sha256(canonical_json(rows)).hexdigest() == STAGE_KEYS_SHA256[name]


def test_each_set_field_round_trips_and_changes_the_digest() -> None:
    base = sch.toy_plan()
    seeded = seeded_toy(seeded=True)
    unflagged = seeded.model_copy(
        update={
            "species": [
                b.model_copy(update={"conformer_options": {"n_embed": 1}}) for b in seeded.species
            ]
        }
    )
    ts_options = base.ensemble_options.model_copy(update={"seeds_only_bool": True})
    changed = {
        "species": (unflagged, seeded),
        "ensemble": (base, base.model_copy(update={"ensemble_options": ts_options})),
        "window": (sch.toy_plan(endo=("short",), exo=("short",)), windowed_toy(WINDOW)),
    }
    for name, (before, after) in changed.items():
        text = after.model_dump_json()
        assert RunPlan.model_validate_json(text) == RunPlan.model_validate(json.loads(text)), name
        assert RunPlan.model_validate_json(text).model_dump_json() == text, name
        assert digest(after) != digest(before), name
    dumped = canonical_json(base.model_dump(mode="json")).decode()
    assert "seeds_only_bool" not in dumped and "forming_window_angstrom" not in dumped
