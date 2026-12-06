"""The identity rule's wiring on a metal toy (v0.10.4, slice 01, fix round 1).

The toy is Cu0 with a forming bond Cu0-C1 and metal-heavy contacts to C2, C3 and N4. Moving C2 out
of its contact is a metal-heavy change: the identity rule passes it and records it, and the face of
the forming bond must still be read on the seed graph (mission R2). A CREST start, a sample and a
refined member that lost the contact pin that, with ``test_h_relabel`` pinning the same sites on
the hydrogen surface. Engine-free.
"""

import os
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, ClassVar

import numpy as np
import pytest
from cu_fake import mode_hessian
from test_crest_ensemble import crest  # noqa: F401  (a fixture: the fake CREST binary)
from test_ts_ensemble import TagRelax, gates
from test_ts_runner import STAGE, FakeEngine, FakeTS

import eta_rxncat.orchestrator.ts_ensemble as ts_ensemble_module
from eta_rxncat.conformers import forming_bond_configuration
from eta_rxncat.core import (
    EngineIdentity,
    MolecularState,
    TSEnsembleOptions,
)
from eta_rxncat.engines import OptionSpec, RawResult
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.orchestrator import ENGINE_CLASSES, TSRecipe, TSSpec, run_ts_ensemble_detailed
from eta_rxncat.orchestrator.refine import LevelGeometry, TSJob, refine_ts_ensemble
from eta_rxncat.store import ArtifactStore

SYMBOLS = ["Cu", "C", "C", "C", "N"]
SI_XYZ = np.array(
    [[0.0, 0.0, 0.0], [0.0, 0.0, 2.0], [2.0, 0.0, 0.0], [0.0, 2.0, 0.0], [0.5, -1.9, 0.0]]
)
LOST = SI_XYZ.copy()
LOST[2] = [4.0, 0.0, 0.0]  # C2 leaves the Cu contact: a metal-heavy contact lost
FAR = LOST.copy()
FAR[4] = [0.5, -4.5, 0.0]  # and N4 out of its contact too: a start that differs from the lost seed
FORMING = ((0, 1),)
CORE = [0, 1, 3]
OPTIONS = TSEnsembleOptions(sampler="crest", max_research=4)


def toy(xyz: Any = SI_XYZ) -> MolecularState:
    """The toy at ``xyz``, its active atoms the core."""
    return MolecularState(
        symbols=SYMBOLS,
        coordinates=np.asarray(xyz).tolist(),
        charge=0,
        spin_multiplicity=1,
        active_atom_indices=CORE,
    )


SEED = toy()
SEED_BONDS = sorted(perceive_bonds(SEED))
LOST_BONDS = sorted(perceive_bonds(toy(LOST)))


class ToyEngine(FakeEngine):
    """The fake xtb engine on the toy: one imaginary mode along the forming bond."""

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
        type(self).calls += 1
        coords = np.asarray(state.coordinates)
        return RawResult(
            energy_hartree=-100.0,
            device="cpu",
            forces_hartree_per_bohr=np.zeros_like(coords).tolist() if forces else None,
            hessian_hartree_per_bohr2=mode_hessian(state, list(FORMING)) if hessian else None,
            hessian_method="analytic" if hessian else None,
            hessian_max_asymmetry=0.0 if hessian else None,
        )


class LostContactTS(FakeTS):
    """A search that ends with C2 out of its Cu contact: always, or only from a ``lost`` start."""

    OPTIONS: ClassVar[Mapping[str, OptionSpec]] = {
        **FakeTS.OPTIONS,
        "max_wall_time_s": OptionSpec(float, 1800.0),
    }

    def __init__(self, *, only_marked: bool = False) -> None:
        """``only_marked`` limits the move to a start whose metadata carries ``lost``."""
        super().__init__()
        self.only_marked = only_marked

    def find_saddle(self, state: MolecularState, engine: Any, **kwargs: Any) -> Any:
        """Return the saddle of ``FakeTS`` with C2 moved out of contact."""
        result = super().find_saddle(state, engine, **kwargs)
        if self.only_marked and not state.metadata.get("lost"):
            return result
        xyz = np.asarray(result.final_state.coordinates).copy()
        xyz[2] = LOST[2]
        return result.model_copy(
            update={
                "final_state": result.final_state.model_copy(update={"coordinates": xyz.tolist()})
            }
        )


@pytest.fixture(autouse=True)
def toy_engine(monkeypatch: pytest.MonkeyPatch) -> None:
    """Route xtb_subprocess to the toy engine; hold the load average at zero."""
    monkeypatch.setitem(ENGINE_CLASSES, "xtb_subprocess", ToyEngine)
    monkeypatch.setattr(ToyEngine, "calls", 0)
    monkeypatch.setattr("os.getloadavg", lambda: (0.0, 0.0, 0.0))


def crest_frames(*blocks: Any) -> str:
    """CREST's output: each block rotated and translated as CREST's frame may be."""
    turn = np.array([[0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
    out = []
    for energy, block in enumerate(blocks):
        moved = np.asarray(block) @ turn + np.array([2.0, -1.0, 0.5])
        rows = [
            f"{s} {x:.10f} {y:.10f} {z:.10f}" for s, (x, y, z) in zip(SYMBOLS, moved, strict=True)
        ]
        out.extend([str(len(rows)), f"  {-3.0 + energy}", *rows])
    return "\n".join(out) + "\n"


def run_toy(path: Path, *, seed_lost: bool = False) -> Any:
    """The CREST ensemble of the toy; ``seed_lost``: the seed itself ends with C2 out of contact."""
    start = SEED.model_copy(update={"metadata": {"lost": True}}) if seed_lost else SEED
    template = TSSpec(ts_id="Cu", start=start, forming_bonds=FORMING)
    with ArtifactStore(path) as store:
        run = run_ts_ensemble_detailed(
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
    return template, run


def reference_graphs(monkeypatch: pytest.MonkeyPatch) -> list[list[tuple[int, int]]]:
    """Record the reference graph of every identity check the ensemble runner makes."""
    seen: list[list[tuple[int, int]]] = []
    real = ts_ensemble_module.identity_check

    def spy(symbols: Sequence[str], reference: Any, found: Any, **kwargs: Any) -> Any:
        seen.append(sorted((min(i, j), max(i, j)) for i, j in reference))
        return real(symbols, reference, found, **kwargs)

    monkeypatch.setattr(ts_ensemble_module, "identity_check", spy)
    return seen


def write_block(*blocks: Any) -> None:
    """Make the fake CREST return ``blocks``."""
    Path(os.environ["FAKE_CREST_OUTPUT"]).write_text(crest_frames(*blocks))


def test_the_toy_is_a_metal_contact_change_with_two_faces() -> None:
    """The premise: the lost contact changes the perceived graph and, with it, the face."""
    assert SEED_BONDS != LOST_BONDS
    own = forming_bond_configuration(toy(LOST), list(FORMING), LOST_BONDS)
    seed = forming_bond_configuration(toy(LOST), list(FORMING), SEED_BONDS)
    assert own != seed


@pytest.mark.usefixtures("crest")
def test_a_crest_start_that_lost_a_metal_contact_passes_and_keeps_the_seed_face(
    tmp_path: Path,
) -> None:
    """M-1 (U3): the start passes the check, is not excluded, and its face is the seed's (U4)."""
    write_block(LOST, SI_XYZ)
    _, run = run_toy(tmp_path / "s.sqlite")
    ensemble = run.ensemble
    assert ensemble.failed_reason is None, ensemble.failed_reason
    assert not ensemble.crest_excluded_identity_changed
    assert ensemble.excluded == []
    lost = [a for a in run.topology_audits if a.identity.metal_contacts_lost]
    assert lost, "a sample records the contact it lost"
    ((i, j, d_ref, d_found),) = [c for c in lost[0].identity.metal_contacts_lost]
    assert (i, j) == (0, 2) and d_ref == pytest.approx(2.0, abs=1e-3) and d_found > 3.0


@pytest.mark.usefixtures("crest")
def test_every_identity_check_of_the_runner_reads_the_si_graph(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """U1: the seed, the CREST starts and the samples are judged against the template start.

    The seed itself ends with a contact lost, so its own graph is not the SI graph: a check that
    read the seed's end point instead would hand a different graph to every one of them.
    """
    write_block(FAR)
    seen = reference_graphs(monkeypatch)
    _, run = run_toy(tmp_path / "s.sqlite", seed_lost=True)
    assert run.ensemble.failed_reason is None, run.ensemble.failed_reason
    assert run.ensemble.seed_metal_contacts_lost  # the seed's end graph is not the SI graph
    assert [a.source for a in run.topology_audits] == ["crest:0"]  # a sample reached its check
    assert len(seen) == 3  # the seed, the CREST start, the sample
    assert all(graph == SEED_BONDS for graph in seen)


def refine(path: Path, run: Any, template: TSSpec) -> Any:
    """Refine the toy at a higher level, with a search that ends with C2 out of contact."""
    job = TSJob(
        template=template,
        recipe=TSRecipe(
            name="high",
            engine_stage=STAGE.model_copy(update={"options": {"accuracy": 0.5}}),
            ts_optimizer=LostContactTS(),
        ),
        gates=gates,
        identity=EngineIdentity(name="xtb_subprocess", version="fake-1"),
    )
    with ArtifactStore(path) as store:
        return refine_ts_ensemble(
            LevelGeometry(ensemble=run.ensemble, samples=run.samples),
            job,
            store,
            only_lowest_bool=True,
        )


@pytest.mark.usefixtures("crest")
def test_the_refined_member_that_lost_a_metal_contact_keeps_the_seed_face(tmp_path: Path) -> None:
    """U4: refine judges the face on the seed graph though the member's own graph lost a contact."""
    write_block(SI_XYZ)
    template, run = run_toy(tmp_path / "s.sqlite")
    assert run.ensemble.failed_reason is None
    outcome = refine(tmp_path / "s.sqlite", run, template)
    assert outcome.failed_reason is None, outcome.failed_reason
    assert outcome.geometry is not None and outcome.geometry.bonds is not None
    assert sorted(outcome.geometry.bonds) == SEED_BONDS  # the seed graph, not the member's own
    assert outcome.ensemble is not None and outcome.ensemble.members


@pytest.mark.usefixtures("crest")
def test_refine_judges_a_member_against_the_si_graph_not_its_own_start(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """U1: the previous level's member already lost a contact, so its start is not the SI graph."""
    write_block(SI_XYZ)
    template, run = run_toy(tmp_path / "s.sqlite", seed_lost=True)
    assert run.ensemble.failed_reason is None
    seen = reference_graphs(monkeypatch)
    outcome = refine(tmp_path / "s.sqlite", run, template)
    assert outcome.failed_reason is None, outcome.failed_reason
    assert seen and all(graph == SEED_BONDS for graph in seen)


def test_the_crest_start_check_passes_a_lost_metal_contact_and_records_it() -> None:
    """M-1 (U3): the check refuses neither a lost nor a gained metal-heavy contact."""
    check = ts_ensemble_module._crest_start_check(SEED, SEED_BONDS, list(FORMING), {0, 1, 3})
    assert check(toy(LOST)) is None
    gained = SI_XYZ.copy()
    gained[4] = [0.0, 0.0, -2.0]  # N4 swings to the other side of Cu0: one contact kept, one new
    assert check(toy(gained)) is None
    verdict = ts_ensemble_module.identity_verdict(SEED, toy(LOST), list(FORMING), {0, 1, 3})
    assert verdict.passed and [c[:2] for c in verdict.metal_contacts_lost] == [(0, 2)]
