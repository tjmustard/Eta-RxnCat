"""Tests for the seed clash and unintended-bond checks (v0.7.0, slice 15; G14, R35).

Engine-free: the stub surface of ``test_ts_ensemble`` and the fallback helpers of
``test_ts_fallback``. The known-answer geometry is our own TS1a_n start (v0.10.7, slice 04). The
clash of sample 6 is made by hand from it: until v0.10.7 (slice 10) it was a measured start of the
v0.7.0 ethyl endo GFN2 run.
"""

from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from our_structures import OURS
from test_ts_ensemble import (
    CORE,
    FORMING,
    OPTIONS,
    REACTANTS,
    SEED_STATE,
    TagEngine,
    TagRelax,
    TagTS,
    gates,
    reasons,
    seed_spec,
    tag_engine,
    tag_of,
)
from test_ts_fallback import candidate, fallback, outcomes

import eta_rxncat.orchestrator.ts_ensemble as module
import eta_rxncat.orchestrator.ts_fallback as fallback_module
from eta_rxncat.core import (
    EnumeratedCandidate,
    MolecularState,
    OptimizationResult,
    TSEnsembleOptions,
)
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.mapping.graft import CONTACT_FACTOR
from eta_rxncat.orchestrator import TSRecipe, run_ts_ensemble, run_ts_ensemble_detailed
from eta_rxncat.orchestrator.ts_ensemble import SEED_CLASH_FACTOR, bond_changes, find_clash
from eta_rxncat.store import ArtifactStore

__all__ = ["tag_engine"]  # the autouse fixture that routes xtb_subprocess to the tag engine

START = OURS / "TS1a_n.start1.relaxed_start.xyz"
"""Our TS1a_n start: 18 atoms, eight carbons then ten hydrogens."""
ONE = TSEnsembleOptions(sampler="etkdg", n_perturb=2, max_research=1)
# A hydrogen moved next to a far carbon: it breaks its bond and forms a new one.
H_ATOM, FAR_ATOM = 16, 0
CLASH_CARBON, CLASH_DISTANCE = 4, 0.438
"""The diene carbon and the distance (Angstrom) of the hydrogen placed on it in ``sample_six``."""


def moved(state: MolecularState) -> MolecularState:
    """``state`` with ``H_ATOM`` placed 1.05 Angstrom from ``FAR_ATOM``, away from the rest."""
    xyz = np.asarray(state.coordinates)
    outward = xyz[FAR_ATOM] - xyz.mean(axis=0)
    xyz = xyz.copy()
    xyz[H_ATOM] = xyz[FAR_ATOM] + 1.05 * outward / np.linalg.norm(outward)
    return state.model_copy(update={"coordinates": xyz.tolist()})


def changed_bonds() -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    """The bonds ``moved`` makes and breaks on the seed geometry."""
    detail = bond_changes(moved(SEED_STATE), perceive_bonds(SEED_STATE), FORMING)
    assert detail is not None and detail.bonds_formed and detail.bonds_broken
    return detail.bonds_formed, detail.bonds_broken


class MovingRelax(TagRelax):
    """A minimizer whose calls in ``on`` return the ``moved`` geometry."""

    def __init__(self, on: Sequence[int], script: Sequence[str] = ()) -> None:
        super().__init__(script)
        self.on = set(on)

    def minimize(self, state: MolecularState, engine: Any, **kwargs: Any) -> Any:
        """Minimize as ``TagRelax`` does, then move the hydrogen on a chosen call."""
        call = self.calls
        result: OptimizationResult = super().minimize(state, engine, **kwargs)
        if call not in self.on:
            return result
        return result.model_copy(update={"final_state": moved(result.final_state)})


class HealingRelax(TagRelax):
    """A minimizer that returns the seed's geometry, so no sample's noise changes a bond."""

    def minimize(self, state: MolecularState, engine: Any, **kwargs: Any) -> Any:
        """Minimize as ``TagRelax`` does, then restore the seed's coordinates."""
        result: OptimizationResult = super().minimize(state, engine, **kwargs)
        healed = result.final_state.model_copy(update={"coordinates": SEED_STATE.coordinates})
        return result.model_copy(update={"final_state": healed})


class CountingTS(TagTS):
    """Counts the TS searches."""

    calls = 0

    def find_saddle(self, state: MolecularState, engine: Any, **kwargs: Any) -> Any:
        """Count, then search."""
        type(self).calls += 1
        return super().find_saddle(state, engine, **kwargs)


class MovingTS(TagTS):
    """A search whose ``move``-tagged starts converge to the ``moved`` saddle."""

    def find_saddle(self, state: MolecularState, engine: Any, **kwargs: Any) -> Any:
        """Search as ``TagTS`` does, then move the hydrogen for a ``move`` tag."""
        move = tag_of(state) == "move"
        result = super().find_saddle(state, engine, **kwargs)
        if not move:
            return result
        return result.model_copy(update={"final_state": moved(result.final_state)})


def run(
    path: Path,
    relax: TagRelax,
    *,
    ts: type[TagTS] = CountingTS,
    options: TSEnsembleOptions = ONE,
    seed_tag: str = "seed",
    seed_checks: bool = True,
    member_gates: Any = gates,
) -> Any:
    """Run the detailed ensemble once, counting the TS searches."""
    from test_ts_ensemble import STAGE

    CountingTS.calls = 0
    with ArtifactStore(path) as store:
        return run_ts_ensemble_detailed(
            seed_spec(seed_tag),
            TSRecipe(name="stub", engine_stage=STAGE, ts_optimizer=ts()),
            store,
            optimizer=relax,
            core_indices=CORE,
            pathway="endo",
            reactant_key=REACTANTS,
            options=options,
            member_gates=member_gates,
            seed_checks=seed_checks,
        )


# --- The known-answer geometries ----------------------------------------------------------------


def member_start() -> MolecularState:
    """Our TS1a_n start geometry: the member start of the checks below."""
    lines = START.read_text(encoding="utf-8").splitlines()
    rows = [line.split() for line in lines[2 : 2 + int(lines[0])]]
    return MolecularState(
        symbols=[r[0] for r in rows],
        coordinates=[[float(x) for x in r[1:4]] for r in rows],
        charge=0,
        spin_multiplicity=1,
    )


def topology() -> list[tuple[int, int]]:
    """The seed's topology: the member start's perceived bonds plus the forming bonds.

    Until v0.10.7 (slice 10) the member start was a stored v0.7.0 geometry of 24 atoms, ending in
    an ethyl group. Ours has 18 atoms and the same first 17 elements.
    """
    return [*perceive_bonds(member_start()), *FORMING]


def sample_six() -> MolecularState:
    """A made clash: ``member_start`` with ``H_ATOM`` placed 0.438 Angstrom from diene C4.

    The hydrogen goes outward from the molecule's centre, so no other atom is nearer to it than C4
    is. Until v0.10.7 (slice 10) sample 6 was a start that eta's own sampler had clashed.
    """
    state = member_start()
    xyz = np.asarray(state.coordinates)
    outward = xyz[CLASH_CARBON] - xyz.mean(axis=0)
    xyz = xyz.copy()
    xyz[H_ATOM] = xyz[CLASH_CARBON] + CLASH_DISTANCE * outward / np.linalg.norm(outward)
    return state.model_copy(update={"coordinates": xyz.tolist()})


def test_the_factor_is_the_grafts() -> None:
    """The clash factor is graft's contact factor."""
    assert SEED_CLASH_FACTOR is CONTACT_FACTOR


def test_sample_six_start_clashes() -> None:
    """Sample 6 (made by hand): H16 sits 0.438 Angstrom from diene C4."""
    detail = find_clash(sample_six(), topology())
    assert detail is not None and detail.check == "clash"
    assert detail.pair == (CLASH_CARBON, H_ATOM)
    assert detail.distance_angstrom == pytest.approx(0.438, abs=0.001)
    assert detail.ratio_to_covalent_sum == pytest.approx(0.409, abs=0.001)


def test_a_member_start_does_not_clash() -> None:
    """Our member start passes."""
    assert find_clash(member_start(), topology()) is None


@pytest.mark.parametrize(
    "topology_bonds, clashes",
    [([(0, 1), (1, 2)], False), ([(0, 1)], True), ([(0, 1), (1, 3), (3, 2)], True)],
    ids=["one-three", "unconnected", "one-four"],
)
def test_only_pairs_three_bonds_apart_are_judged(
    topology_bonds: list[tuple[int, int]], clashes: bool
) -> None:
    """Pairs within two bonds are skipped; unconnected and 1-4 pairs are judged."""
    state = MolecularState(
        symbols=["C"] * 4,
        coordinates=[[0, 0, 0], [1.4, 0, 0], [0.4, 0.4, 0], [9, 9, 9]],
        charge=0,
        spin_multiplicity=1,
    )
    detail = find_clash(state, topology_bonds)
    assert (detail is not None and detail.pair == (0, 2)) is clashes


def test_forming_bonds_are_ignored_on_both_sides() -> None:
    """A forming pair is never a change, present or absent, in either order."""
    bonds = perceive_bonds(SEED_STATE)
    reversed_forming = [(j, i) for i, j in FORMING]
    assert bond_changes(SEED_STATE, [*bonds, *FORMING], reversed_forming) is None


# --- The ensemble -------------------------------------------------------------------------------


def clash_first_sample(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make sample 1's start clash."""
    real = module.search_ts_samples

    def sampler(*args: Any, **kwargs: Any) -> Any:
        sampling = real(*args, **kwargs)
        first, *rest = sampling.samples
        state = first.state
        xyz = np.asarray(state.coordinates).copy()
        xyz[H_ATOM] = xyz[FAR_ATOM] + np.array([0.0, 0.0, 0.4])
        clashing = state.model_copy(update={"coordinates": xyz.tolist()})
        assert find_clash(clashing, [*perceive_bonds(SEED_STATE), *FORMING]) is not None
        changed = first.__class__(**{**vars(first), "state": clashing})
        return replace(sampling, samples=(changed, *rest))

    monkeypatch.setattr(module, "search_ts_samples", sampler)


def test_a_clashing_sample_reaches_no_engine(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``seed_clash``: no pre-relax, no search, no wall time, the slot kept."""
    clash_first_sample(monkeypatch)
    relax = TagRelax()
    result = run(tmp_path / "s.sqlite", relax)
    (exclusion,) = result.ensemble.excluded
    assert (exclusion.index, exclusion.reason) == (1, "seed_clash")
    assert exclusion.pre_relax_wall_time_s is None
    assert exclusion.detail is not None and exclusion.detail.pair is not None
    assert H_ATOM in exclusion.detail.pair
    assert relax.calls == 0 and CountingTS.calls == 1
    assert result.metrics["constrained_preopt"].engine_calls == 0
    assert result.metrics["constrained_preopt"].rows_created == 0
    assert result.max_pre_relax_wall_time_s is None
    assert result.ensemble.failed_reason is None


def test_the_other_samples_keep_their_index(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Nothing is drawn in a clashing sample's place."""
    clash_first_sample(monkeypatch)
    relax = HealingRelax()
    result = run(tmp_path / "s.sqlite", relax, options=OPTIONS)
    assert reasons(result.ensemble) == {1: "seed_clash"}
    assert relax.calls == OPTIONS.max_research - 1
    assert sorted(m.merged_index for m in result.ensemble.merges) == list(
        range(2, OPTIONS.max_research + 1)
    )


def test_a_pre_relax_that_changes_a_bond_is_excluded_before_the_search(tmp_path: Path) -> None:
    """``bond_changed:pre_relax``: no ``ts_opt`` call for the sample."""
    relax = MovingRelax([0])
    result = run(tmp_path / "s.sqlite", relax)
    (exclusion,) = result.ensemble.excluded
    assert (exclusion.index, exclusion.reason) == (1, "bond_changed:pre_relax")
    assert exclusion.pre_relax_wall_time_s is not None
    formed, broken = changed_bonds()
    assert exclusion.detail is not None
    assert (exclusion.detail.bonds_formed, exclusion.detail.bonds_broken) == (formed, broken)
    assert relax.calls == 1 and CountingTS.calls == 1  # the seed's search only


def test_a_search_that_changes_a_bond_is_excluded_before_the_gates(tmp_path: Path) -> None:
    """``bond_changed:ts``: the member gates never see the sample."""
    judged: list[str] = []

    def spy(result: Any) -> dict[str, bool]:
        judged.append(tag_of(result.record.state))
        return gates(result)

    result = run(tmp_path / "s.sqlite", TagRelax(["move"]), ts=MovingTS, member_gates=spy)
    (exclusion,) = result.ensemble.excluded
    assert (exclusion.index, exclusion.reason) == (1, "bond_changed:ts")
    assert exclusion.detail is not None and exclusion.detail.bonds_formed
    assert judged == ["seed"]  # the seed only


def test_a_seed_search_that_changes_a_bond_fails_the_seed(tmp_path: Path) -> None:
    """``seed:bond_changed:ts`` before the gates; nothing sampled."""
    relax = TagRelax()
    result = run(tmp_path / "s.sqlite", relax, ts=MovingTS, seed_tag="move")
    assert result.ensemble.failed_reason == "seed:bond_changed:ts"
    detail = result.ensemble.failed_detail
    assert detail is not None and detail.check == "bond_changed"
    assert detail.bonds_formed and detail.bonds_broken
    assert result.ensemble.members == [] and relax.calls == 0


def test_without_seed_checks_nothing_is_checked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The default is v0.6.0: the clashing start is relaxed; a changed TS is ``connectivity``."""
    clash_first_sample(monkeypatch)
    relax = TagRelax(["move"])
    result = run(tmp_path / "s.sqlite", relax, ts=MovingTS, seed_checks=False)
    assert relax.calls == 1
    # v0.10.4: the main path judges the sample against the SI graph (``identity_changed``)
    assert reasons(result.ensemble) == {1: "identity_changed:h_count_differs"}
    # v0.10.0 (slice 08): the exclusion says why even relabelled hydrogens would not do
    (excluded,) = result.ensemble.excluded
    assert excluded.detail is not None and excluded.detail.identity_reason is not None


def test_the_plain_entry_point_passes_seed_checks(tmp_path: Path) -> None:
    """``run_ts_ensemble`` takes the keyword."""
    from test_ts_ensemble import recipe

    with ArtifactStore(tmp_path / "s.sqlite") as store:
        ensemble = run_ts_ensemble(
            seed_spec(),
            recipe(),
            store,
            optimizer=MovingRelax([0]),
            core_indices=CORE,
            pathway="endo",
            reactant_key=REACTANTS,
            options=ONE,
            member_gates=gates,
            seed_checks=True,
        )
    assert reasons(ensemble) == {1: "bond_changed:pre_relax"}


# --- The fallback -------------------------------------------------------------------------------


def with_contacts(built: EnumeratedCandidate, template_ref: str) -> EnumeratedCandidate:
    """``built`` with one close contact recorded on ``template_ref``'s graft record."""
    records = [
        r.model_copy(update={"close_contact_count": 1}) if r.template_id == template_ref else r
        for r in built.records
    ]
    return built.model_copy(update={"records": records})


def test_a_graft_with_close_contacts_is_never_seeded(tmp_path: Path) -> None:
    """``seed:seed_clash`` with no engine call."""
    relax = TagRelax()
    record, ran = fallback(tmp_path / "s.sqlite", relax, with_contacts(candidate(1), "t1"))
    assert outcomes(record) == [(1, "fell_through", "seed:seed_clash")]
    assert record.stop_reason == "all_templates_failed" and ran is None
    detail = record.attempts[0].detail
    assert detail is not None and detail.close_contact_count == 1
    assert record.attempts[0].wall_time_s == 0.0
    assert relax.calls == 0 and TagEngine.calls == 0


def test_close_contacts_fall_through_to_rank_two(tmp_path: Path) -> None:
    """Rank 2 is chosen."""
    record, ran = fallback(tmp_path / "s.sqlite", TagRelax(), with_contacts(candidate(), "t1"))
    assert record.chosen_template_id == "t2__c" and ran is not None
    assert outcomes(record) == [(1, "fell_through", "seed:seed_clash"), (2, "chosen", None)]
    assert record.attempts[1].detail is None


def test_a_graft_pre_relax_that_changes_a_bond_falls_through(tmp_path: Path) -> None:
    """``seed:bond_changed:pre_relax`` before the face check; rank 2 is chosen."""
    record, _ = fallback(tmp_path / "s.sqlite", MovingRelax([0]))
    assert outcomes(record) == [
        (1, "fell_through", "seed:bond_changed:pre_relax"),
        (2, "chosen", None),
    ]
    detail = record.attempts[0].detail
    assert detail is not None and detail.bonds_formed and detail.bonds_broken


def test_a_seed_search_that_changes_a_bond_falls_through(tmp_path: Path) -> None:
    """The ensemble's ``seed:bond_changed:ts`` carries its detail into the attempt."""
    record, _ = fallback(tmp_path / "s.sqlite", TagRelax(["move"]), ts=MovingTS)
    assert outcomes(record) == [
        (1, "fell_through", "seed:bond_changed:ts"),
        (2, "chosen", None),
    ]
    detail = record.attempts[0].detail
    assert detail is not None and detail.bonds_formed


def test_the_fallback_turns_seed_checks_on(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The fallback's ensemble is run with ``seed_checks=True``."""
    seen: list[object] = []
    real = fallback_module.run_ts_ensemble_detailed

    def spy(*args: Any, **kwargs: Any) -> Any:
        seen.append(kwargs.get("seed_checks"))
        return real(*args, **kwargs)

    monkeypatch.setattr(fallback_module, "run_ts_ensemble_detailed", spy)
    fallback(tmp_path / "s.sqlite", TagRelax())
    assert seen == [True]
