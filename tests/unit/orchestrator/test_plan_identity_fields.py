"""``breaking_bonds`` and ``allowed_h_moves`` of a TS template (v0.10.4, slice 02, R7, R8, T1).

The fields load, bind (each refusal a closed code), stay out of the dump while empty, reach the
identity rule on every path that judges a TS (the runner's failed-frame record, the seed, the CREST
starts, the samples and the refined members), and are read by nothing else: the TS optimizer is
never handed them. Engine-free.
"""

import json
from pathlib import Path
from typing import Any

import pytest
from test_crest_ensemble import crest  # noqa: F401  (a fixture: the fake CREST binary)
from test_identity_wiring import (
    CORE,
    FAR,
    FORMING,
    OPTIONS,
    SEED,
    SI_XYZ,
    LostContactTS,
    ToyEngine,
    write_block,
)
from test_identity_wiring import refine as refine_toy
from test_run_plan import plan_of
from test_ts_ensemble import TagRelax, gates
from test_ts_runner import ONE_IMAGINARY, STAGE, FakeEngine, FakeTS, recipe, spec, ts_key

import eta_rxncat.orchestrator.run_plan as run_plan_module
import eta_rxncat.orchestrator.species as species
import eta_rxncat.orchestrator.ts as ts_module
import eta_rxncat.orchestrator.ts_ensemble as ensemble_module
from eta_rxncat.core import MolecularState
from eta_rxncat.core.models import ScalarValue
from eta_rxncat.core.run_plan_models import TSTemplateBinding
from eta_rxncat.optimize import TSSearchFailedError
from eta_rxncat.orchestrator import (
    ENGINE_CLASSES,
    TSRecipe,
    TSSpec,
    build_engine,
    run_transition_state,
)
from eta_rxncat.orchestrator.run_plan import PlanBindingError, bind_plan
from eta_rxncat.orchestrator.ts_ensemble import run_ts_ensemble_detailed
from eta_rxncat.store import ArtifactStore, build_stage_key


@pytest.fixture
def fake_engine(monkeypatch: pytest.MonkeyPatch) -> None:
    """The 4-atom runner model: xtb_subprocess is the fake engine with one imaginary mode."""
    monkeypatch.setitem(ENGINE_CLASSES, "xtb_subprocess", FakeEngine)
    monkeypatch.setattr(FakeEngine, "frequencies", ONE_IMAGINARY)
    monkeypatch.setattr(FakeEngine, "scf_failure", False)
    monkeypatch.setattr(FakeEngine, "calls", 0)


@pytest.fixture
def toy_engine(monkeypatch: pytest.MonkeyPatch) -> None:
    """The metal toy: xtb_subprocess is the toy engine; the load average held at zero."""
    monkeypatch.setitem(ENGINE_CLASSES, "xtb_subprocess", ToyEngine)
    monkeypatch.setattr(ToyEngine, "calls", 0)
    monkeypatch.setattr("os.getloadavg", lambda: (0.0, 0.0, 0.0))


# the plan's TS template ``a`` of node ``T``: forming H1-O2, core [1, 2], atoms O, H, O, H
SYMBOLS = ["O", "H", "O", "H"]


def declare(**fields: Any) -> Any:
    """Make the toy plan's TS template ``a`` an O, H, N, H one with ``fields`` set on it."""

    def change(data: dict[str, Any]) -> None:
        data["cycles"] = []  # the cycle's composition check would see the changed elements
        for item in data["graph"]["nodes"][2]["templates"]:  # H4 is shared: copy, never edit
            component = item["components"][0]
            component["state"] = {**component["state"], "symbols": SYMBOLS}
        template = data["ts"][0]["templates"][0]
        template["constrained_core"] = [1, 2]
        template.update(fields)

    return change


def bound_spec(**fields: Any) -> TSSpec:
    """The bound TS request of template ``a`` of the all-H toy plan (breaking pairs only)."""

    def change(data: dict[str, Any]) -> None:
        data["ts"][0]["templates"][0].update(fields)

    return bind_plan(plan_of(change)).ts["T"].templates[0].spec


START = MolecularState(
    symbols=["O", "H", "O", "H", "C", "C"],
    coordinates=[[float(i) * 3.0, 0.0, 0.0] for i in range(6)],
    charge=0,
    spin_multiplicity=1,
)
"""Six atoms far apart: an O, an H, an O, an H and two C."""


def check(**fields: Any) -> Any:
    """``_bind_identity_fields`` on ``START`` for a template with forming H1-O2, core [1, 2]."""
    binding = TSTemplateBinding(
        template_id="a", forming_bonds=[(1, 2)], constrained_core=[1, 2], **fields
    )
    return run_plan_module._bind_identity_fields("T", "a", START, binding)


# --- The model and the binder -----------------------------------------------------------------


def test_a_plan_without_the_fields_dumps_neither_key() -> None:
    """Empty, they are omitted: every committed ``plan_sha256`` stays (R7)."""
    dump = plan_of(declare()).model_dump_json()
    assert "breaking_bonds" not in dump and "allowed_h_moves" not in dump
    both = plan_of(declare(breaking_bonds=[[0, 3]], allowed_h_moves=[[1, 2, 0]])).model_dump_json()
    assert json.loads(both)["ts"][0]["templates"][0]["breaking_bonds"] == [[0, 3]]
    assert json.loads(both)["ts"][0]["templates"][0]["allowed_h_moves"] == [[1, 2, 0]]


def test_the_binder_carries_the_breaking_bonds_to_the_request() -> None:
    """Breaking pairs come back sorted on the bound request; with none, both are empty."""
    request = bound_spec(breaking_bonds=[[3, 0]])
    assert request.breaking_bonds == ((0, 3),)
    plain = bound_spec()
    assert plain.breaking_bonds == () and plain.allowed_h_moves == ()


def test_the_checked_fields_come_back_normalised() -> None:
    """Sorted pairs and the triples as written."""
    assert check(breaking_bonds=[(4, 5), (3, 0)], allowed_h_moves=[(1, 2, 0)]) == (
        ((4, 5), (0, 3)),
        ((1, 2, 0),),
    )
    assert check() == ((), ())


@pytest.mark.parametrize(
    "fields, code",
    [
        ({"breaking_bonds": [(0, 9)]}, "breaking_bond_out_of_range:T:a:0-9"),
        ({"breaking_bonds": [(2, 2)]}, "breaking_bond_self:T:a:2-2"),
        ({"breaking_bonds": [(0, 3), (3, 0)]}, "breaking_bond_duplicate:T:a:3-0"),
        ({"breaking_bonds": [(2, 1)]}, "breaking_bond_is_forming:T:a:2-1"),
        ({"allowed_h_moves": [(1, 2, 9)]}, "allowed_h_move_out_of_range:T:a:1-2-9"),
        ({"allowed_h_moves": [(0, 2, 1)]}, "allowed_h_move_not_h:T:a:0-2-1"),
        ({"allowed_h_moves": [(1, 2, 3)]}, "allowed_h_move_partner_element:T:a:1-2-3"),
        ({"allowed_h_moves": [(1, 2, 2)]}, "allowed_h_move_same_partner:T:a:1-2-2"),
        (
            {"allowed_h_moves": [(1, 2, 0)]},
            "allowed_h_move_not_active:T:a:1-2-0",
        ),
        (
            {"breaking_bonds": [(0, 3)], "allowed_h_moves": [(1, 2, 0), (1, 2, 0)]},
            "allowed_h_move_duplicate:T:a:1-2-0",
        ),
    ],
    ids=lambda v: v if isinstance(v, str) else "-".join(v),
)
def test_each_refusal_is_a_closed_code(fields: dict[str, Any], code: str) -> None:
    """R7, R8: the binder refuses before any engine call, with its own code."""
    with pytest.raises(PlanBindingError) as refusal:
        check(**fields)
    assert refusal.value.code == code


def test_an_h_move_may_sit_on_a_breaking_pair_atom() -> None:
    """The active atoms are the core and the atoms of a forming or breaking pair."""
    _, moves = check(breaking_bonds=[(0, 3)], allowed_h_moves=[(3, 2, 0)])
    assert moves == ((3, 2, 0),)


# --- The stage key and the optimizer ------------------------------------------------------------


@pytest.mark.usefixtures("fake_engine")
def test_the_breaking_bonds_key_the_ts_opt_stage_only_when_declared(tmp_path: Path) -> None:
    """R2: empty leaves the key; non-empty changes it; ``allowed_h_moves`` never does."""
    base = ts_key(tmp_path, "base")
    assert ts_key(tmp_path, "empty", breaking_bonds=()) == base
    assert ts_key(tmp_path, "moves", allowed_h_moves=((2, 1, 3),)) == base
    keyed = ts_key(tmp_path, "breaking", breaking_bonds=((0, 1),))
    assert keyed != base
    assert ts_key(tmp_path, "other", breaking_bonds=((1, 2),)) != keyed
    assert ts_key(tmp_path, "order", breaking_bonds=((1, 0),)) == keyed


@pytest.mark.usefixtures("fake_engine")
def test_the_key_of_a_request_without_breaking_bonds_is_the_one_every_cache_holds(
    tmp_path: Path,
) -> None:
    """R2: the stage key built by hand from the pre-v0.10.4 options equals the runner's.

    A runner that keyed an empty ``breaking_bonds`` would move it, which the equality tests
    above (both sides built by the runner) cannot see.
    """
    engine = build_engine(STAGE, {})
    optimizer = FakeTS()
    options: dict[str, ScalarValue] = dict(engine.stage.options)
    options.update({f"opt.{k}": v for k, v in optimizer.resolved_options({}).items()})
    options.update({"opt.name": "prfo", "opt.version": optimizer.version})
    options["opt.forming_bonds"] = "0-3"
    stage = species._with_kind(engine.stage, "ts_opt", options)
    by_hand = build_stage_key(spec().start, stage, engine.identity).key
    assert ts_key(tmp_path, "empty") == by_hand
    options["opt.breaking_bonds"] = "0-1"
    stage = species._with_kind(engine.stage, "ts_opt", options)
    declared = build_stage_key(spec().start, stage, engine.identity).key
    assert ts_key(tmp_path, "declared", breaking_bonds=((0, 1),)) == declared


class Recording(FakeTS):
    """A search that keeps what it was handed."""

    def __init__(self) -> None:
        """Start with no call."""
        super().__init__()
        self.handed: list[dict[str, Any]] = []

    def find_saddle(self, state: Any, engine: Any, **kwargs: Any) -> Any:
        """Record the keyword arguments, then search as ``FakeTS``."""
        self.handed.append(dict(kwargs))
        return super().find_saddle(state, engine, **kwargs)


@pytest.mark.usefixtures("fake_engine")
def test_the_optimizer_and_the_validator_never_read_the_breaking_bonds(tmp_path: Path) -> None:
    """Q-I7 A: a run declaring the field is handed what a run without it is, and judged alike."""
    results = {}
    handed = {}
    for name, extra in (("without", {}), ("with", {"breaking_bonds": ((0, 1),)})):
        optimizer = Recording()
        with ArtifactStore(tmp_path / f"{name}.sqlite") as store:
            results[name] = run_transition_state(spec(**extra), recipe(optimizer), store)
        handed[name] = optimizer.handed
    assert handed["with"] == handed["without"]
    assert set(handed["with"][0]) == {"forming_bonds", "options"}
    a, b = results["with"], results["without"]
    assert a.record is not None and b.record is not None
    assert a.validation == b.validation
    assert a.search == b.search


# --- The identity rule is handed both on every path ---------------------------------------------

BREAKING = ((0, 2),)
MOVES = ((1, 0, 3),)


def spy_on(monkeypatch: pytest.MonkeyPatch, module: Any) -> list[dict[str, Any]]:
    """Record what ``module.identity_check`` receives; judge with the moves set aside.

    The toy has no hydrogen, so a declared move cannot be judged on it: the real rule runs with
    none, and the test reads what it was handed.
    """
    seen: list[dict[str, Any]] = []
    real = module.identity_check

    def spy(*args: Any, **kwargs: Any) -> Any:
        seen.append(
            {k: tuple(map(tuple, kwargs.get(k) or ())) for k in ("breaking", "allowed_h_moves")}
        )
        return real(*args, **{**kwargs, "allowed_h_moves": ()})

    monkeypatch.setattr(module, "identity_check", spy)
    return seen


DECLARED = TSSpec(
    ts_id="Cu",
    start=SEED,
    forming_bonds=FORMING,
    breaking_bonds=BREAKING,
    allowed_h_moves=MOVES,
)
"""The toy request with a breaking pair and one declared move."""


def ensemble_of(path: Path, template: TSSpec) -> Any:
    """The CREST ensemble of the toy for ``template``."""
    with ArtifactStore(path) as store:
        return run_ts_ensemble_detailed(
            template,
            TSRecipe(name="toy", engine_stage=STAGE, ts_optimizer=LostContactTS(only_marked=True)),
            store,
            optimizer=TagRelax(),
            core_indices=CORE,
            pathway="endo",
            reactant_key=(("[Cu]C", 1),),
            options=OPTIONS,
            member_gates=gates,
        )


@pytest.mark.usefixtures("crest", "toy_engine")
def test_the_seed_the_crest_starts_and_the_samples_are_handed_both(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R7: every judgement of the ensemble runner carries the plan's fields."""
    write_block(FAR)
    seen = spy_on(monkeypatch, ensemble_module)
    run = ensemble_of(tmp_path / "s.sqlite", DECLARED)
    assert run.ensemble.failed_reason is None, run.ensemble.failed_reason
    assert len(seen) >= 3  # the seed, a CREST start, a sample
    assert all(item == {"breaking": BREAKING, "allowed_h_moves": MOVES} for item in seen)


@pytest.mark.usefixtures("crest", "toy_engine")
def test_the_refined_members_are_handed_both(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R7, the lead's ruling of 12-07: refinement judges with the plan's fields, and passes."""
    write_block(SI_XYZ)
    path = tmp_path / "s.sqlite"
    seen = spy_on(monkeypatch, ensemble_module)  # the toy has no H: moves are set aside
    run = ensemble_of(path, DECLARED)
    assert run.ensemble.failed_reason is None, run.ensemble.failed_reason
    seen.clear()  # what the ensemble run was handed is the previous test's
    outcome = refine_toy(path, run, DECLARED)
    assert outcome.failed_reason is None, outcome.failed_reason
    assert seen, "the refined member reached its identity check"
    assert all(item == {"breaking": BREAKING, "allowed_h_moves": MOVES} for item in seen)


@pytest.mark.usefixtures("fake_engine")
def test_the_failed_frame_record_is_handed_both(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RT-03: the last frame of a failed search is judged with the plan's fields too."""
    seen = spy_on(monkeypatch, ts_module)
    failing = FakeTS(
        error=TSSearchFailedError("fake", reason="max_steps", steps=("0",), last_energy_hartree=-1)
    )
    request = spec(breaking_bonds=((0, 1),), allowed_h_moves=((2, 1, 3),))
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        result = run_transition_state(request, recipe(failing), store)
    assert result.failed_reason == "ts_search_failed:max_steps"
    assert result.last_frame_identity is not None
    assert seen == [{"breaking": ((0, 1),), "allowed_h_moves": ((2, 1, 3),)}]
