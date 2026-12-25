"""The committed v0.8.0 E2E plans (slice 13, mission R26, R35, R41, R58), checked offline.

Every plan in ``tests/e2e/data/e2e8/`` loads, binds, round-trips, holds no absolute path and equals
the bytes ``plans.plan_text`` renders. Where the harness runs the same stage, its first-stage keys
equal the harness's byte for byte (engine identities are fakes; nothing is evaluated).
"""

import os
from pathlib import Path
from typing import Any

import plans
import pytest
import t4 as harness
import yaml
from e2e_env import recipe_for
from fixtures import load_t4_fixture, load_ts_fixture
from json_close import COORD_ABS_TOL, assert_json_close_coords, assert_plan_text_close
from t3 import ts_recipe, ts_spec
from test_plans import (
    Harness,
    _bound_recipe,
    _check_species,
    _check_ts,
    _harness_mapped,
    _harness_unmapped,
    _species_keys,
    _ts_keys,
    fake_engines,  # noqa: F401  (autouse: both engines are identity-only fakes here)
)

from eta_rxncat.core import MolecularState, RunPlan
from eta_rxncat.orchestrator.run_plan import bind_plan, load_run_plan
from eta_rxncat.orchestrator.scheduler import _check_plan

STEMS = (
    "hf13_ts1b_x_graft.uma",
    "t3_ts1a_n_dft",
    "t4_endo_exo_unmapped.gfn2",
    "t4_endo_exo_unmapped.uma",
    "t4_mapped_selectivity_pruned.gfn2",
    "t4_mapped_selectivity_pruned.uma",
)


def _path(stem: str) -> Path:
    return plans.E2E8 / f"{stem}.plan.yaml"


def _load(stem: str) -> RunPlan:
    return load_run_plan(_path(stem))


def _strings(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [s for k, v in value.items() for s in (*_strings(k), *_strings(v))]
    if isinstance(value, list):
        return [s for item in value for s in _strings(item)]
    return []


def test_the_directory_holds_exactly_the_six_plans() -> None:
    """Six plans, each with a builder, and the sources file."""
    assert sorted(plans.COMMITTED) == sorted(STEMS)
    found = sorted(p.name for p in plans.E2E8.iterdir())
    assert found == sorted(["SOURCES.md", *(f"{s}.plan.yaml" for s in STEMS)])


@pytest.mark.parametrize("stem", STEMS)
def test_regeneration_gives_the_committed_bytes(stem: str) -> None:
    """The builder renders the committed file: byte for byte, but for the graft's last bits.

    The TS1b_x pure graft differs by 1-3 ULP across CPUs (v0.10.4 slice 16, v0.10.6 slice 09), so a
    coordinate row and the alignment RMSD line match within 1e-9 Å; every other line is exact.
    """
    assert_plan_text_close(plans.plan_text(stem), _path(stem).read_text(encoding="utf-8"))


@pytest.mark.parametrize("stem", STEMS)
def test_plan_loads_binds_and_round_trips(stem: str) -> None:
    """The file loads to the builder's plan, binds, passes pre-run checks and round-trips."""
    plan = _load(stem)
    # the graft's last bits differ across CPUs (slices 16, 09): coordinates and the alignment RMSD
    # within 1e-9 Å, all else exact
    assert_json_close_coords(
        plan.model_dump(mode="json"), plans.COMMITTED[stem][0]().model_dump(mode="json")
    )
    bound = bind_plan(plan)
    _check_plan(bound)  # what run_plan refuses before the lock and any engine call
    assert sorted([*bound.species, *bound.ts]) == sorted(n.id for n in plan.graph.nodes)
    text = plan.model_dump_json()
    again = RunPlan.model_validate_json(text)
    assert again == plan
    assert again.model_dump_json() == text
    print(
        f"| {stem} | bound: species {sorted(bound.species)} | ts {sorted(bound.ts)} "
        f"| levels {list(bound.levels)} |"
    )


@pytest.mark.parametrize("stem", STEMS)
def test_plan_holds_no_absolute_path(stem: str) -> None:
    """No string is absolute or names the checkout; every seed is embedded in the plan.

    R30 (slice 08): the seeds were ``e2e5`` files named by relative path; they are now eta's own
    geometries embedded in the plan, so no path is needed and none may remain.
    """
    text = _path(stem).read_text(encoding="utf-8")
    data = yaml.safe_load(text)
    assert str(plans.DATA.parents[2]) not in text
    assert not [s for s in _strings(data) if os.path.isabs(s)]
    assert data["species"]
    for binding in data["species"]:
        assert binding["seed_geometries"], binding["node_id"]
        assert "seed_xyz" not in binding, binding["node_id"]


def test_dft_plan_has_the_r15_r35_ladder() -> None:
    """UMA opt level; DFT reoptimisation and lowest-member TS refinement; DFT energies."""
    plan = _load("t3_ts1a_n_dft")
    assert plan.opt_level_ids == ["uma"]
    assert [(r.level_id, r.kind, r.only_lowest_bool) for r in plan.refine_levels] == [
        ("m062x", "reoptimize", False),
        ("m062x", "ts_refine", True),
    ]
    assert plan.energy_level_id == "m062x"
    assert plan.gate_level_id is None
    assert plan.selectivity_kind is None
    dft = {level.id: level for level in plan.levels}["m062x"]
    stage = dft.engine_stage
    assert (stage.engine, stage.method, stage.basis) == ("pyscf_gpu_cpu", "m06-2x", "6-31g*")
    assert dict(stage.options) == {
        "cartesian_basis": True,
        "density_fit": True,
        "auxbasis": "def2-universal-jkfit",
        "grids_level": 3,
        "conv_tol": 1e-10,
    }
    assert dict(dft.engine_runtime) == {"device": "cuda"}
    kinds = {n.id: n.kind for n in plan.graph.nodes}
    assert kinds == {
        "cyclopentadiene": "reactant",
        "cyclopropene": "reactant",
        "TS1a_n": "transition_state",
    }
    (ts,) = plan.ts
    (template,) = ts.templates
    assert template.forming_bonds == [(1, 2), (3, 5)]
    assert template.constrained_core == [0, 1, 2, 3, 4, 5]


def test_the_pruned_plans_use_the_r58_inputs() -> None:
    """P1b_x options, the typed rule, the engine's endo fixture start and the pure graft."""
    fixture = load_t4_fixture(plans.MAPPED_YAML)
    graft = harness.exo_graft(fixture)[0].product
    for engine, recipe in plans.ENGINE_NAMES.items():
        plan = _load(f"t4_mapped_selectivity_pruned.{engine}")
        options = {b.node_id: b.conformer_options for b in plan.species}
        assert options["downstream_exo_minor"]["n_embed"] == 10
        assert options["downstream_exo_minor"]["seed"] == 42
        assert plan.selectivity_kind == "de"
        (rule,) = plan.graph.pathway_pruning_rules
        assert rule == fixture.pruning_rule
        states = {
            n.id: n.templates[0].components[0].state
            for n in plan.graph.nodes
            if n.kind == "transition_state"
        }
        assert states["TS1b_n"] == fixture.pathway("endo").start_state(recipe)
        # the graft's last bits differ across CPUs (slice 16): shape exact, elements within 1e-9 Å
        got, want = states["TS1b_x"].coordinates, graft.coordinates
        assert len(got) == len(want)
        for row_got, row_want in zip(got, want, strict=True):
            assert len(row_got) == len(row_want) == 3
            assert all(abs(g - w) <= COORD_ABS_TOL for g, w in zip(row_got, row_want, strict=True))
        assert states["TS1b_x"].symbols == graft.symbols


def test_the_hf13_unit_is_the_mapped_plans_exo_pathway() -> None:
    """TS1b_x and its reactants only, at the UMA level, with no selectivity or rule."""
    plan = _load("hf13_ts1b_x_graft.uma")
    mapped = _load("t4_mapped_selectivity_pruned.uma")
    assert [n.id for n in plan.graph.nodes] == ["cyclopentadiene", "cyclobutene", "TS1b_x"]
    by_id = {n.id: n for n in mapped.graph.nodes}
    assert all(n == by_id[n.id] for n in plan.graph.nodes)
    assert plan.ts == [b for b in mapped.ts if b.node_id == "TS1b_x"]
    assert plan.levels == mapped.levels
    assert plan.ensemble_options == mapped.ensemble_options
    assert plan.selectivity_kind is None
    assert not plan.graph.pathway_pruning_rules


# --- First-stage key parity with the harness -----------------------------------------------------


@pytest.mark.parametrize("engine", sorted(plans.ENGINE_NAMES))
def test_unmapped_plan_first_stage_keys_equal_the_harness(
    engine: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Conformer, opt, pre-relax and ts_opt keys of the committed unmapped plan."""
    name = plans.ENGINE_NAMES[engine]
    fixture = load_t4_fixture(plans.UNMAPPED_YAML)
    expected = _harness_unmapped(fixture, name, monkeypatch, tmp_path)
    bound = bind_plan(_load(f"t4_endo_exo_unmapped.{engine}"))
    assert bound.plan.ensemble_options == expected.options
    _check_species(bound, expected, engine, tmp_path)
    _check_ts(bound, expected, engine, tmp_path, {})


def _mapped_starts(plan: RunPlan, name: str) -> dict[str, MolecularState]:
    """The harness's starts: endo from the fixture, exo read from the committed plan under test.

    A stage key hashes the exact start coordinates (ADR-0016), so a start one ULP away has another
    key. The graft's last bits differ across CPUs (slices 16, 09), so the exo start is the committed
    plan's own, after a check that it is the pure graft within 1e-9 Å. The harness and the plan
    then get bit-identical inputs and every key assert stays exact.
    """
    fixture = load_t4_fixture(plans.MAPPED_YAML)
    node = next(n for n in plan.graph.nodes if n.id == "TS1b_x")
    exo = node.templates[0].components[0].state
    assert_json_close_coords(
        exo.model_dump(mode="json"), plans.pure_graft_start().model_dump(mode="json")
    )
    return {"endo": fixture.pathway("endo").start_state(name), "exo": exo}


@pytest.mark.parametrize("engine", sorted(plans.ENGINE_NAMES))
def test_mapped_plan_first_stage_keys_equal_the_harness(
    engine: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The committed pruned plan equals the harness given the same supplied starts."""
    name = plans.ENGINE_NAMES[engine]
    fixture = load_t4_fixture(plans.MAPPED_YAML)
    plan = _load(f"t4_mapped_selectivity_pruned.{engine}")
    expected = _harness_mapped(fixture, name, _mapped_starts(plan, name), monkeypatch, tmp_path)
    bound = bind_plan(plan)
    assert bound.plan.ensemble_options == expected.options
    _check_species(bound, expected, engine, tmp_path)
    marks = {"exo": "PURE GRAFT (unrelaxed), not a real run's start"}
    _check_ts(bound, expected, engine, tmp_path, marks)


def test_hf13_plan_first_stage_keys_equal_the_harness(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The unit's reactants and TS1b_x, against the harness given the pure graft."""
    fixture = load_t4_fixture(plans.MAPPED_YAML)
    plan = _load("hf13_ts1b_x_graft.uma")
    full = _harness_mapped(fixture, "uma", _mapped_starts(plan, "uma"), monkeypatch, tmp_path)
    unit = Harness(
        {k: v for k, v in full.species.items() if k != "P1b_x"},
        {"exo": full.ts["exo"]},
    )
    bound = bind_plan(plan)
    assert bound.plan.ensemble_options == full.options
    _check_species(bound, unit, "uma", tmp_path)
    _check_ts(bound, unit, "uma", tmp_path, {"exo": "PURE GRAFT (unrelaxed)"})


def test_dft_plan_uma_first_stage_keys_equal_the_tier_3_harness(tmp_path: Path) -> None:
    """The reactants' conformer and opt keys and the TS start's ``ts_opt`` key (no pre-relax)."""
    fixture = load_ts_fixture(plans.TS1A_N_YAML)
    recipe = recipe_for("uma")
    bound = bind_plan(_load("t3_ts1a_n_dft"))
    level = bound.levels["uma"]
    assert level.engine_stage == recipe.engine_stage
    assert dict(level.engine_runtime) == dict(recipe.engine_runtime)
    found = {item.spec.species_id: item.spec for items in bound.species.values() for item in items}
    assert sorted(found) == sorted(s.species_id for s in fixture.species)
    for spec in fixture.species:
        assert found[spec.species_id] == spec
        theirs = _species_keys(spec, recipe, tmp_path / f"h-{spec.species_id}.sqlite")
        ours = _species_keys(
            found[spec.species_id], _bound_recipe(level), tmp_path / f"b-{spec.species_id}.sqlite"
        )
        assert ours == theirs, spec.species_id
    (template,) = bound.ts["TS1a_n"].templates
    harness_spec = ts_spec(fixture, "uma")
    assert template.spec.start == harness_spec.start
    assert template.spec.forming_bonds == harness_spec.forming_bonds
    assert template.spec.ts_id == harness_spec.ts_id
    theirs_ts = _ts_keys(
        harness_spec, ts_recipe(recipe), template.core_indices, tmp_path / "h-ts.sqlite"
    )
    ours_ts = _ts_keys(
        template.spec,
        ts_recipe(_bound_recipe(level)),
        template.core_indices,
        tmp_path / "b-ts.sqlite",
    )
    assert ours_ts["ts_opt"] == theirs_ts["ts_opt"]
