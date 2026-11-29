"""Tier 4 parity (v0.8.0 slice 07, mission R26, R58): plan and binder against the v0.6.0 harness.

Offline: engine identities are fakes, and no engine is evaluated. The harness side is captured from
the harness itself: ``run_pair`` and ``run_mapped_pair`` run with their runners replaced by
recorders, so the specs compared are the ones the harness code builds. Specs are compared field by
field except ``TSSpec.reference`` and ``reference_map`` (report-only, no plan field, R58), and the
first-stage keys byte for byte.

Starts the YAML does not hold are supplied: endo is the harness's own per-engine fixture start,
exo is the pure graft (unrelaxed), compared with the harness's keys for that same supplied start,
never with a real run (slice 14 checks the real exo start on the engine). P1b_x gets the options
``run_mapped_pair`` hardcodes (``tests/e2e/t4.py:649``). Member gates are not plan data.
"""

from collections.abc import Mapping
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any, ClassVar

import pytest
import t4 as harness
from e2e_env import recipe_for
from fixtures import DATA, T4Fixture, load_t4_fixture
from plans import ENGINE_NAMES, harness_to_plan
from t3 import ts_recipe

from eta_rxncat.conformers import ConformerOptions
from eta_rxncat.core import EngineIdentity, MolecularState, RunPlan
from eta_rxncat.engines import Engine, OptionSpec, RawResult
from eta_rxncat.optimize import GeometricOptimizer
from eta_rxncat.orchestrator import ENGINE_CLASSES, Recipe, SpeciesSpec, TSRecipe, TSSpec
from eta_rxncat.orchestrator.run_plan import BoundLevel, BoundPlan, bind_plan
from eta_rxncat.orchestrator.species import _Runner
from eta_rxncat.orchestrator.ts import _TSRun
from eta_rxncat.orchestrator.ts_ensemble import _PreRelax
from eta_rxncat.store import ArtifactStore, build_stage_key

E2E5 = DATA / "e2e5"
UNMAPPED = "t4_endo_exo_unmapped.yaml"
MAPPED = "t4_mapped_selectivity_pruned.yaml"
ENGINES = sorted(ENGINE_NAMES)
REPORT_ONLY = ("reference", "reference_map")
P1B_OPTIONS = ConformerOptions(n_embed=10, seed=42)
"""The value ``run_mapped_pair`` hardcodes for P1b_x (``tests/e2e/t4.py:649``)."""


def _fake_engine(tag: str) -> type[Engine]:
    """A stand-in with the real engine's tag, options and implementation number."""
    real = ENGINE_CLASSES[tag]

    class Fake(Engine):
        ENGINE_IMPL: ClassVar[int] = real.ENGINE_IMPL
        OPTIONS: ClassVar[dict[str, OptionSpec]] = real.OPTIONS

        def __init__(self, stage: Any, **runtime: Any) -> None:
            super().__init__(stage)

        @property
        def identity(self) -> EngineIdentity:
            return EngineIdentity(name=tag, version="fake-1")

        def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
            raise AssertionError("parity never evaluates an engine")

    Fake.tag = tag
    return Fake


@pytest.fixture(autouse=True)
def fake_engines(monkeypatch: pytest.MonkeyPatch) -> None:
    """Replace both engines' classes with fakes (identities only, never evaluated)."""
    for tag in ("xtb_subprocess", "uma_direct"):
        monkeypatch.setitem(ENGINE_CLASSES, tag, _fake_engine(tag))


# --- The harness side, captured ----------------------------------------------------------------


class _Stop(Exception):
    """Ends the harness once its inputs are recorded."""


@dataclass
class Harness:
    """What the harness builds: species with recipes, and each pathway's TS inputs."""

    species: dict[str, tuple[SpeciesSpec, Recipe]]
    ts: dict[str, dict[str, Any]]
    graph: Any = None
    options: Any = None


def _harness_unmapped(
    fixture: T4Fixture, name: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> Harness:
    out = Harness({}, {})

    def run_species(spec: SpeciesSpec, recipe: Recipe, store: ArtifactStore) -> None:
        out.species[spec.species_id] = (spec, recipe)

    def run_ensemble(seed: TSSpec, recipe: TSRecipe, store: ArtifactStore, **kw: Any) -> None:
        out.ts[kw["pathway"]] = {"seed": seed, "recipe": recipe, **kw}
        out.options = kw["options"]
        if len(out.ts) == len(fixture.pathways):
            raise _Stop

    monkeypatch.setattr(harness, "run_species", run_species)
    monkeypatch.setattr(harness, "run_ts_ensemble_detailed", run_ensemble)
    with pytest.raises(_Stop):
        harness.run_pair(fixture, recipe_for(name), name, tmp_path / "h.sqlite")
    return out


def _harness_mapped(
    fixture: T4Fixture,
    name: str,
    starts: Mapping[str, MolecularState],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> Harness:
    out = Harness({}, {})

    def run_species(spec: SpeciesSpec, recipe: Recipe, store: ArtifactStore) -> None:
        out.species[spec.species_id] = (spec, recipe)

    def run_selectivity(graph: Any, store: ArtifactStore, **kw: Any) -> None:
        out.graph, out.options = graph, kw["options"]
        for label, inputs in kw["pathways"].items():
            out.ts[label] = {
                "seed": inputs.seed,
                "recipe": inputs.recipe,
                "core_indices": inputs.core_indices,
                "reactant_key": inputs.reactant_key,
            }
        for node in kw["downstream"].values():
            out.species[node.spec.species_id] = (node.spec, node.recipe)
        raise _Stop

    monkeypatch.setattr(harness, "run_species", run_species)
    monkeypatch.setattr(harness, "run_selectivity", run_selectivity)
    with pytest.raises(_Stop):
        harness.run_mapped_pair(fixture, recipe_for(name), name, tmp_path / "h.sqlite", starts)
    return out


# --- Comparison --------------------------------------------------------------------------------


def _species_keys(spec: SpeciesSpec, recipe: Recipe, store_path: Path) -> list[str]:
    """The first-stage keys: the conformer search and the opt of every pool survivor."""
    with ArtifactStore(store_path) as store:
        runner = _Runner(spec, recipe, store)
        pool = runner.conformer_search()
        keys = list(runner.keys["conformer_search"])
        keys += [
            build_stage_key(m.state, runner.opt_stage(), runner.engine.identity).key
            for m in pool.survivors()
        ]
    return keys


def _ts_keys(spec: TSSpec, recipe: TSRecipe, core: Any, store_path: Path) -> dict[str, str]:
    """The pre-relaxation and ``ts_opt`` keys of the start geometry."""
    with ArtifactStore(store_path) as store:
        run = _TSRun(spec, recipe, store)
        pre = _PreRelax(recipe, store, GeometricOptimizer(), list(core))
        identity = run.engine.identity
        return {
            "constrained_preopt": build_stage_key(spec.start, pre.stage(), identity).key,
            "ts_opt": build_stage_key(spec.start, run.ts_stage(), identity).key,
        }


def _bound_recipe(level: BoundLevel) -> Recipe:
    """The species recipe a scheduler builds from a bound level."""
    assert level.optimizer == "geometric"
    return Recipe(
        level.level_id,
        level.engine_stage,
        GeometricOptimizer(),
        optimizer_options=level.optimizer_options,
        engine_runtime=level.engine_runtime,
    )


def _assert_level(level: BoundLevel, recipe: Recipe) -> None:
    assert level.engine_stage == recipe.engine_stage
    assert dict(level.engine_runtime) == dict(recipe.engine_runtime)
    assert dict(level.optimizer_options) == dict(recipe.optimizer_options)


def _check_species(bound: BoundPlan, expected: Harness, engine: str, tmp_path: Path) -> None:
    level = bound.levels[engine]
    found = {item.spec.species_id: item.spec for items in bound.species.values() for item in items}
    assert sorted(found) == sorted(expected.species)
    for species_id, (spec, recipe) in expected.species.items():
        mine = found[species_id]
        for field in fields(spec):
            assert getattr(mine, field.name) == getattr(spec, field.name), (species_id, field.name)
        _assert_level(level, recipe)
        theirs = _species_keys(spec, recipe, tmp_path / f"h-{species_id}.sqlite")
        ours = _species_keys(mine, _bound_recipe(level), tmp_path / f"b-{species_id}.sqlite")
        assert ours == theirs, species_id
        print(
            f"| {engine} | {species_id} | spec fields equal | conformer {theirs[0]} "
            f"| opt {len(theirs) - 1}: {' '.join(theirs[1:])} |"
        )


def _check_ts(
    bound: BoundPlan, expected: Harness, engine: str, tmp_path: Path, marks: Mapping[str, str]
) -> None:
    level = bound.levels[engine]
    for label, inputs in expected.ts.items():
        ts_id = inputs["seed"].ts_id
        entry = bound.ts[ts_id]
        assert len(entry.templates) == 1
        (template,) = entry.templates
        for field in fields(TSSpec):
            if field.name in REPORT_ONLY:
                continue
            ours, theirs = getattr(template.spec, field.name), getattr(inputs["seed"], field.name)
            assert ours == theirs, (ts_id, field.name)
        assert (template.spec.reference, template.spec.reference_map) == (None, None)
        assert inputs["seed"].reference is not None and inputs["seed"].reference_map is not None
        assert template.core_indices == tuple(inputs["core_indices"])
        assert entry.reactant_key == tuple(inputs["reactant_key"])
        assert template.expected_face is None and template.orientation_centers == ()
        assert inputs.get("expected_face") is None
        assert not inputs.get("orientation_centers")
        recipe: TSRecipe = inputs["recipe"]
        assert level.engine_stage == recipe.engine_stage
        assert dict(level.engine_runtime) == dict(recipe.engine_runtime)
        theirs = _ts_keys(
            inputs["seed"], recipe, inputs["core_indices"], tmp_path / f"h-{ts_id}.sqlite"
        )
        ours = _ts_keys(
            template.spec,
            ts_recipe(_bound_recipe(level)),
            template.core_indices,
            tmp_path / f"b-{ts_id}.sqlite",
        )
        assert ours == theirs, ts_id
        print(
            f"| {engine} | {ts_id} ({label}; {marks.get(label, 'YAML start_xyz')}) | spec fields "
            f"equal except reference/reference_map (bound None) | constrained_preopt "
            f"{theirs['constrained_preopt']} | ts_opt {theirs['ts_opt']} |"
        )


# --- Cases -------------------------------------------------------------------------------------


@pytest.mark.parametrize("engine", ENGINES)
def test_unmapped_parity(engine: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Reactants and TS1a_n/TS1a_x (YAML starts) equal the harness's, keys byte for byte."""
    name = ENGINE_NAMES[engine]
    fixture = load_t4_fixture(E2E5 / UNMAPPED)
    expected = _harness_unmapped(fixture, name, monkeypatch, tmp_path)
    plan = harness_to_plan(E2E5 / UNMAPPED, engine)
    bound = bind_plan(plan)
    assert bound.plan.ensemble_options == expected.options
    assert sorted(expected.species) == ["cyclopentadiene", "cyclopropene"]
    _check_species(bound, expected, engine, tmp_path)
    assert sorted(expected.ts) == ["endo", "exo"]
    _check_ts(bound, expected, engine, tmp_path, {})


@pytest.mark.parametrize("engine", ENGINES)
def test_mapped_parity(engine: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Reactants, P1b_x (supplied options), endo (fixture start) and exo (supplied pure graft)."""
    name = ENGINE_NAMES[engine]
    fixture = load_t4_fixture(E2E5 / MAPPED)
    exo = fixture.pathway("exo")
    graft_state = harness.exo_graft(fixture)[0].product
    supplied = {
        "endo": fixture.pathway("endo").start_state(name),
        "exo": MolecularState.model_validate(
            {**graft_state.model_dump(), "active_atom_indices": list(exo.active_atom_indices)}
        ),
    }
    expected = _harness_mapped(fixture, name, supplied, monkeypatch, tmp_path)
    plan = harness_to_plan(
        E2E5 / MAPPED, engine, starts=supplied, conformer_options={"P1b_x": P1B_OPTIONS}
    )
    bound = bind_plan(plan)
    assert bound.plan.ensemble_options == expected.options
    assert sorted(expected.species) == ["P1b_x", "cyclobutene", "cyclopentadiene"]
    _check_species(bound, expected, engine, tmp_path)
    assert bound.plan.graph.pathway_pruning_rules == expected.graph.pathway_pruning_rules
    nodes = {n.id: (n.kind, n.priority, n.pathway) for n in bound.plan.graph.nodes}
    for node in expected.graph.nodes:
        assert nodes[node.id] == (node.kind, node.priority, node.pathway), node.id
    assert sorted(expected.ts) == ["endo", "exo"]
    marks = {
        "endo": f"supplied start: start_from_fixture, {name}",
        "exo": "SUPPLIED PURE GRAFT (unrelaxed), not a real run's start",
    }
    _check_ts(bound, expected, engine, tmp_path, marks)
    print(f"| {engine} | P1b_x | SUPPLIED ConformerOptions(n_embed=10, seed=42) |")


@pytest.mark.parametrize(
    ("supplied", "missing"), [({}, "endo"), ({"endo": "fixture"}, "exo")], ids=["endo", "exo"]
)
def test_pathway_without_a_start_is_refused(supplied: dict[str, str], missing: str) -> None:
    """A mapped pathway with neither ``start_xyz`` nor a supplied start raises, naming it."""
    fixture = load_t4_fixture(E2E5 / MAPPED)
    starts = {label: fixture.pathway(label).start_state("xtb") for label in supplied}
    with pytest.raises(ValueError, match=f"pathway '{missing}'"):
        harness_to_plan(E2E5 / MAPPED, "gfn2", starts=starts)


def test_conformer_options_fall_back_to_the_yaml_then_the_default() -> None:
    """A supplied option wins; a species without one keeps the YAML's, else eta's default."""
    fixture = load_t4_fixture(E2E5 / MAPPED)
    starts = {label: fixture.pathway("endo").start_state("xtb") for label in ("endo", "exo")}

    def chosen(plan: RunPlan) -> dict[str, ConformerOptions]:
        return {
            b.node_id: ConformerOptions.model_validate(b.conformer_options) for b in plan.species
        }

    plain = chosen(harness_to_plan(E2E5 / MAPPED, "uma", starts=starts))
    assert plain["downstream_exo_minor"] == ConformerOptions()
    assert plain["cyclobutene"] == ConformerOptions(n_embed=10, seed=42)
    wanted = ConformerOptions(n_embed=3, seed=1)
    override = chosen(
        harness_to_plan(
            E2E5 / MAPPED, "uma", starts=starts, conformer_options={"cyclobutene": wanted}
        )
    )
    assert override["cyclobutene"] == wanted


def test_unknown_engine_is_refused() -> None:
    """Only ``gfn2`` and ``uma`` have level definitions."""
    with pytest.raises(ValueError, match="engine"):
        harness_to_plan(E2E5 / UNMAPPED, "xtb")
