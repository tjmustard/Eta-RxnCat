"""The ensemble re-search follows the start's single negative mode (v0.10.4, slice 15; TJ C).

Scoping is the point: only a plan that declares ``research_initial_mode: single_negative`` (CPA's
ensemble plan) changes anything, and in it only the re-search ``ts_opt`` keys. The optimizer's own
pick is tested in ``tests/unit/optimize/test_prfo_single_negative.py``; here the real ensemble
runner drives a stub saddle search on the ``test_ts_ensemble`` surface, so the recipe swap, the
keys, the member and exclusion records and the plan loading are the production code's.
"""

import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import pytest
from si_data import si_mark
from test_ts_ensemble import (
    CORE,
    OPTIONS,
    REACTANTS,
    TagRelax,
    TagTS,
    gates,
    reasons,
    recipe,
    seed_spec,
    tag_engine,
)

import eta_rxncat.orchestrator.ts_ensemble as module
from eta_rxncat.core import InitialModePick, MolecularState, TSSearchResult
from eta_rxncat.core.models import ScalarValue
from eta_rxncat.engines import Engine
from eta_rxncat.optimize import PRFOOptimizer
from eta_rxncat.optimize.prfo_single_negative import SingleNegativePRFOOptimizer
from eta_rxncat.orchestrator import run_ts_ensemble_detailed
from eta_rxncat.orchestrator.run_plan import load_run_plan
from eta_rxncat.store import ArtifactStore

__all__ = ["tag_engine"]  # the autouse fixture that routes xtb_subprocess to the tag engine

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "tests" / "e2e" / "data"
CPA_ENSEMBLE = "cases/cpa-aza-cope-falcone2021/plans/uma.ens.plan.yaml"
PICK = InitialModePick(
    rule="single_negative",
    n_negative=1,
    followed_index=0,
    followed_eigenvalue_hartree_per_bohr2=-0.0185,
    forming_overlap_followed=0.568,
    forming_overlap_best=0.568,
    forming_overlap_best_index=0,
)
SINGLE = OPTIONS.model_copy(update={"research_initial_mode": "single_negative"})


class StubSingleNegative(TagTS):
    """The stub saddle search that carries the real optimizer's key entry and records a pick."""

    @property
    def stage_key_options(self) -> Mapping[str, ScalarValue]:
        """The real optimizer's extra stage-key options."""
        return SingleNegativePRFOOptimizer().stage_key_options

    def find_saddle(
        self,
        state: MolecularState,
        engine: Engine,
        *,
        forming_bonds: Sequence[tuple[int, int]] = (),
        options: Mapping[str, ScalarValue] | None = None,
    ) -> TSSearchResult:
        """As the stub, with the single-negative pick recorded on the result."""
        result = super().find_saddle(state, engine, forming_bonds=forming_bonds, options=options)
        return result.model_copy(update={"initial_mode": PICK})


@pytest.fixture(autouse=True)
def single_negative_stub(monkeypatch: pytest.MonkeyPatch) -> None:
    """The ensemble runner builds the stub where it would build the real optimizer."""
    monkeypatch.setattr(module, "SingleNegativePRFOOptimizer", StubSingleNegative)


def run(path: Path, relax: TagRelax, options: Any = OPTIONS) -> Any:
    """Run the detailed ensemble once with ``options``."""
    with ArtifactStore(path) as store:
        return run_ts_ensemble_detailed(
            seed_spec(),
            recipe(),
            store,
            optimizer=relax,
            core_indices=CORE,
            pathway="endo",
            reactant_key=REACTANTS,
            options=options,
            member_gates=gates,
        )


def keys(result: Any, kind: str) -> list[str | None]:
    """The stage key of every searched start (the seed first), for ``ts_opt`` or ``frequency``."""
    return [getattr(sample, f"{kind}_key") for sample in result.samples]


# --- The keys, both ways (test 3 and 4) -------------------------------------------------------


def test_only_the_research_ts_opt_keys_change(tmp_path: Path) -> None:
    """The seed's, frequency and pre-relaxation keys are equal; every research key differs."""
    script = ["B", "A"]
    default = run(tmp_path / "default.sqlite", TagRelax(script))
    single = run(tmp_path / "single.sqlite", TagRelax(script), SINGLE)
    assert len(keys(default, "ts_opt")) == len(keys(single, "ts_opt")) >= 3
    assert keys(single, "ts_opt")[0] == keys(default, "ts_opt")[0]  # the seed
    for plain, followed in zip(
        keys(default, "ts_opt")[1:], keys(single, "ts_opt")[1:], strict=True
    ):
        assert plain is not None
        assert followed is not None
        assert plain != followed
    assert keys(single, "frequency") == keys(default, "frequency")
    # the pre-relaxation keys: the stored constrained_preopt stages are the same set
    from_default = sorted(_stage_keys(tmp_path / "default.sqlite", "constrained_preopt"))
    from_single = sorted(_stage_keys(tmp_path / "single.sqlite", "constrained_preopt"))
    assert from_default == from_single
    assert from_default  # there were some


def _stage_keys(path: Path, kind: str) -> list[str]:
    import sqlite3

    with sqlite3.connect(f"file:{path}?mode=ro", uri=True) as con:
        return [
            row[0]
            for row in con.execute("select key from stage_artifacts where stage_kind=?", (kind,))
        ]


def test_the_seed_and_a_seeds_only_member_are_unchanged(tmp_path: Path) -> None:
    """The seed member is field for field the default's; a seeds-only run is the same ensemble."""
    default = run(tmp_path / "default.sqlite", TagRelax(["B"]))
    single = run(tmp_path / "single.sqlite", TagRelax(["B"]), SINGLE)
    seed_default, seed_single = default.ensemble.members[0], single.ensemble.members[0]
    assert seed_single == seed_default
    assert seed_single.initial_mode is None
    seeds_only = SINGLE.model_copy(update={"seeds_only_bool": True})
    plain_only = OPTIONS.model_copy(update={"seeds_only_bool": True})
    a = run(tmp_path / "a.sqlite", TagRelax(), seeds_only)
    b = run(tmp_path / "b.sqlite", TagRelax(), plain_only)
    assert [m.model_dump() for m in a.ensemble.members] == [
        m.model_dump() for m in b.ensemble.members
    ]
    assert keys(a, "ts_opt") == keys(b, "ts_opt")


def test_a_default_run_dumps_no_new_field(tmp_path: Path) -> None:
    """With the option at its default nothing new reaches the ensemble's dump (bytes unchanged)."""
    default = run(tmp_path / "default.sqlite", TagRelax(["B", "fail", "gate"]))
    text = json.dumps(default.ensemble.model_dump(mode="json"))
    assert "initial_mode" not in text
    assert "research_initial_mode" not in text
    assert all(m.initial_mode is None for m in default.ensemble.members)


# --- The records (Mini-requirement 4) ---------------------------------------------------------


def test_members_and_converged_exclusions_carry_the_pick(tmp_path: Path) -> None:
    """A kept member and a member excluded after it converged carry it; a failed search has none."""
    script = ["B", "fail", "gate"]
    result = run(tmp_path / "single.sqlite", TagRelax(script), SINGLE)
    ensemble = result.ensemble
    by_index = {e.index: e for e in ensemble.excluded}
    assert reasons(ensemble)  # something was excluded
    assert [m.initial_mode for m in ensemble.members if m.index != 0]
    for member in ensemble.members:
        assert member.initial_mode == (None if member.index == 0 else PICK)
    failed = [e for e in by_index.values() if e.reason.startswith("ts_search_failed")]
    gated = [e for e in by_index.values() if e.reason.startswith("gate_failed")]
    assert failed
    assert gated
    assert all(e.initial_mode is None for e in failed)
    assert all(e.initial_mode == PICK for e in gated)
    dumped = json.dumps(ensemble.model_dump(mode="json"))
    assert dumped.count('"initial_mode"') == sum(
        1 for m in ensemble.members if m.initial_mode is not None
    ) + sum(1 for e in ensemble.excluded if e.initial_mode is not None)


# --- The plans (test 4) -----------------------------------------------------------------------


def _plan_paths() -> list[Any]:
    out: list[Any] = []
    for path in sorted(DATA.rglob("*.plan.yaml")):
        name = str(path.relative_to(DATA))
        marks = [si_mark(DATA / "cases" / name.split("/")[1])] if name.startswith("cases/") else []
        out.append(pytest.param(name, marks=marks, id=name))
    return out


@pytest.mark.parametrize("name", _plan_paths())
def test_only_cpas_ensemble_plan_declares_the_rule(name: str) -> None:
    """Every committed plan loads at the default except CPA's ``uma.ens.plan.yaml``."""
    plan = load_run_plan(DATA / name)
    expected = "single_negative" if name == CPA_ENSEMBLE else "forming_overlap"
    assert plan.ensemble_options.research_initial_mode == expected


def test_only_cpas_ensemble_plan_file_sets_the_rule() -> None:
    """The plan files alone, so it holds without any supporting information."""
    setting = [
        path.relative_to(DATA).as_posix()
        for path in sorted(DATA.rglob("*.plan.yaml"))
        if "research_initial_mode" in path.read_text(encoding="utf-8")
    ]
    assert setting == [CPA_ENSEMBLE]


def test_nothing_else_reads_the_setting() -> None:
    """The setting is read by the recipe swap alone: no other module of the package names it."""
    src = ROOT / "src" / "eta_rxncat"
    users = sorted(
        str(path.relative_to(src))
        for path in src.rglob("*.py")
        if "research_initial_mode" in path.read_text()
    )
    # the optimizer's own docstring names it; no code of any other module reads it
    assert users == [
        "core/selectivity_models.py",
        "optimize/prfo_single_negative.py",
        "orchestrator/ts_ensemble.py",
    ]


def test_prfo_is_untouched_by_the_new_module() -> None:
    """The base optimizer's identity is its own source and does not name the new rule."""
    assert PRFOOptimizer().stage_key_options == {}
    assert "single_negative" not in (ROOT / "src/eta_rxncat/optimize/prfo.py").read_text()
