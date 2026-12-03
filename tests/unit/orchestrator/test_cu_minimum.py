"""The Cu minimum recipe offline (v0.10.0 R14b; slice 04, requirement 5).

The TS row is the committed Cu TS with ``cu_fake.mode_hessian``: one imaginary mode along TJ's
forming bonds. The minimiser runs on springs between every atom pair of a reference geometry.
"""

import json
import sys
from pathlib import Path
from typing import Any, ClassVar

import numpy as np
import pytest
from cu_fake import CU_DIR, FORMING, cu_state, mode_hessian
from test_cu_plans import CuEngine, StubPreRelax
from test_ts_runner import FakeTS

import eta_rxncat.orchestrator.scheduler as scheduler_module
from eta_rxncat.core import EngineIdentity, MolecularState, SchedulerRun, StageConfig
from eta_rxncat.engines import Engine, OptionSpec, RawResult
from eta_rxncat.mapping.report import perceive_bonds
from eta_rxncat.optimize import GeometricOptimizer
from eta_rxncat.orchestrator.run_plan import bind_plan, load_run_plan
from eta_rxncat.orchestrator.scheduler import run_plan

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "e2e"))

import cu_minimum as recipe  # noqa: E402
from five_tier import labelled_mode  # noqa: E402

BOHR = 0.529177210903
HYDROGEN, CARBON = recipe.HC_PAIR


class Springs(Engine):
    """Springs between all atom pairs at the reference's distances."""

    tag = "xtb_subprocess"
    ENGINE_IMPL: ClassVar[int] = 1
    OPTIONS: ClassVar[dict[str, OptionSpec]] = {}
    spring: ClassVar[float] = 0.02

    def __init__(self, reference: MolecularState) -> None:
        """Rest every spring at the reference's distance."""
        super().__init__(StageConfig(kind="geometry_opt", engine="xtb_subprocess", method="gfn2"))
        self.reference = np.asarray(reference.coordinates) / BOHR

    @property
    def identity(self) -> EngineIdentity:
        """A fixed fake identity."""
        return EngineIdentity(name="xtb_subprocess", version="springs-1")

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
        xyz = np.asarray(state.coordinates) / BOHR
        n = len(xyz)
        i, j = np.triu_indices(n, 1)
        r = xyz[i] - xyz[j]
        d = np.linalg.norm(r, axis=1)
        d0 = np.linalg.norm(self.reference[i] - self.reference[j], axis=1)
        unit = r / d[:, None]
        pull = (self.spring * (d - d0))[:, None] * unit
        gradient = np.zeros((n, 3))
        np.add.at(gradient, i, pull)
        np.add.at(gradient, j, -pull)
        second = None
        if hessian:
            blocks = self.spring * unit[:, :, None] * unit[:, None, :]
            tensor = np.zeros((n, n, 3, 3))
            np.add.at(tensor, (i, i), blocks)
            np.add.at(tensor, (j, j), blocks)
            np.add.at(tensor, (i, j), -blocks)
            np.add.at(tensor, (j, i), -blocks)
            matrix = tensor.transpose(0, 2, 1, 3).reshape(3 * n, 3 * n)
            second = (0.5 * (matrix + matrix.T)).tolist()
        return RawResult(
            energy_hartree=-100.0 + float(0.5 * self.spring * np.sum((d - d0) ** 2)),
            device="cpu",
            forces_hartree_per_bohr=(-gradient).tolist() if forces else None,
            hessian_hartree_per_bohr2=second,
            hessian_method="analytic" if hessian else None,
            hessian_max_asymmetry=0.0 if hessian else None,
        )


def ts_row(pairs: list[tuple[int, int]] | None = None) -> dict[str, Any]:
    """The located TS's frequency row."""
    state = cu_state()
    return {
        "geometry": state.model_dump(mode="json"),
        "hessian_hartree_per_bohr2": mode_hessian(state, pairs or FORMING),
    }


def hc(state: MolecularState) -> float:
    """The H79-C81 distance."""
    xyz = np.asarray(state.coordinates)
    return float(np.linalg.norm(xyz[HYDROGEN] - xyz[CARBON]))


def levels() -> list[Any]:
    """The UMA Cu plan's levels."""
    return list(load_run_plan(CU_DIR / "cu_ts.uma.plan.yaml").levels)


def displaced() -> MolecularState:
    """The reactant-side start the recipe takes."""
    state, _, imaginary, vector = labelled_mode(ts_row())
    assert len(imaginary) == 1
    return recipe.reactant_side(state, vector)[0]


def test_the_reactant_side_is_where_h79_c81_is_longer_whatever_the_modes_sign() -> None:
    """Flipping the mode picks the other sign and so the same geometry."""
    state, _, _, vector = labelled_mode(ts_row())
    chosen, sign = recipe.reactant_side(state, vector)
    again, flipped = recipe.reactant_side(state, -vector)
    assert flipped == -sign
    assert np.allclose(chosen.coordinates, again.coordinates)
    other = np.asarray(state.coordinates) * 2 - np.asarray(chosen.coordinates)
    assert hc(chosen) > hc(state) > hc(state.model_copy(update={"coordinates": other.tolist()}))
    moves = np.linalg.norm(np.asarray(chosen.coordinates) - np.asarray(state.coordinates), axis=1)
    assert moves.max() == pytest.approx(recipe.STEP_ANGSTROM)


def test_the_recipe_writes_a_perceived_graph_species_plan(tmp_path: Path) -> None:
    """Minimum, no imaginary mode, the displaced graph, then the plan binds."""
    start = displaced()
    path = recipe.cu_minimum(
        ts_row(),
        [],
        tmp_path,
        engine=Springs(start),
        optimizer=GeometricOptimizer(),
        levels=levels(),
        plan_dir=tmp_path,
    )
    report = json.loads((tmp_path / recipe.RECORD_FILE).read_text())
    assert "stopped" not in report
    assert report["provenance"] == "derived from openconf's Rowan example; no paper"
    assert report["minimum_imaginary_cm1"] == []
    assert report["bonds_lost"] == report["bonds_gained"] == []
    distances = report["h79_c81_angstrom"]
    assert distances["displaced"] > distances["ts"]

    assert path.name == "cu_min.uma.plan.yaml"
    plan = load_run_plan(path)
    (species,) = plan.species
    assert species.identity == "perceived_graph" and plan.ts == []
    assert plan.levels == levels()
    (component,) = bind_plan(plan).species["cu_min"]
    assert component.spec.smiles.startswith("graph:")
    assert set(component.spec.bonds or ()) == {tuple(p) for p in perceive_bonds(start)}


def test_a_minimum_of_another_graph_stops_and_reports(tmp_path: Path) -> None:
    """Springs that pull the hydride off Cu change the graph: no plan is written."""
    reference = displaced()
    xyz = np.array(reference.coordinates)
    away = xyz[HYDROGEN] - xyz[78]
    xyz[HYDROGEN] += 2.5 * away / np.linalg.norm(away)
    moved = reference.model_copy(update={"coordinates": xyz.tolist()})
    with pytest.raises(recipe.StopAndReport, match="graph"):
        recipe.cu_minimum(
            ts_row(),
            [],
            tmp_path,
            engine=Springs(moved),
            optimizer=GeometricOptimizer(),
            levels=levels(),
            plan_dir=tmp_path,
        )
    report = json.loads((tmp_path / recipe.RECORD_FILE).read_text())
    assert report["stopped"] and report["bonds_lost"]
    assert not (tmp_path / recipe.PLAN_FILE).exists()


def test_a_ts_without_exactly_one_imaginary_mode_stops(tmp_path: Path) -> None:
    """A Hessian with no negative mode is not the located TS."""
    row = ts_row()
    hessian = np.array(row["hessian_hartree_per_bohr2"])
    row["hessian_hartree_per_bohr2"] = (hessian @ hessian.T).tolist()
    with pytest.raises(recipe.StopAndReport, match="imaginary"):
        recipe.cu_minimum(
            row,
            [],
            tmp_path,
            engine=Springs(cu_state()),
            optimizer=GeometricOptimizer(),
            levels=levels(),
            plan_dir=tmp_path,
        )
    assert not (tmp_path / recipe.PLAN_FILE).exists()


def test_the_command_reads_a_ts_runs_record_and_store(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A TS-only run on the fake engine, then ``main`` on its record and store."""
    monkeypatch.setattr(scheduler_module, "_ts_optimizer", lambda level: FakeTS())
    monkeypatch.setattr(scheduler_module, "_minimizer", lambda level: StubPreRelax())
    monkeypatch.setattr("os.getloadavg", lambda: (0.0, 0.0, 0.0))
    plan = load_run_plan(CU_DIR / "cu_ts.gfn2.plan.yaml")
    store = tmp_path / "s.sqlite"
    record: SchedulerRun = run_plan(plan, store, _engine_factory=lambda stage: CuEngine)
    (tmp_path / "scheduler_run.json").write_text(record.model_dump_json())

    payload, moved = recipe.located_ts(record, store)
    assert len(payload["hessian_hartree_per_bohr2"]) == 3 * 95 and moved == []

    built = Springs(displaced())
    monkeypatch.setattr(recipe, "build_engine", lambda stage, runtime: built)
    monkeypatch.setattr(recipe, "DATA_DIR", tmp_path)
    argv = ["--record", str(tmp_path / "scheduler_run.json"), "--store", str(store)]
    argv += ["--out", str(tmp_path / "min"), "--plan", str(CU_DIR / "cu_ts.uma.plan.yaml")]
    assert recipe.main(argv) == 0
    assert capsys.readouterr().out.strip() == str(tmp_path / recipe.PLAN_FILE)
