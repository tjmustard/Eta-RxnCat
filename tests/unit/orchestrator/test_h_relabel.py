"""The H-relabel identity rule (v0.10.0, slice 08; TJ Q-C10 B).

Same chemistry: the same heavy-atom bonds by index and the same number of H on each heavy atom,
with H labels free to permute. Engine-free: tiny graphs, the stub surface of ``test_ts_ensemble``
and the eleven committed v0.9.0 UMA geometries of ``tests/data/ts_h_relabel``.
"""

import hashlib
from collections.abc import Callable, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import test_ts_ensemble
from test_refine_scheduler import RefTS
from test_ts_ensemble import (
    CORE,
    FORMING,
    REACTANTS,
    SEED_STATE,
    STAGE,
    TagRelax,
    TagTS,
    gates,
    reasons,
    tag_engine,
    tag_of,
)
from test_ts_fallback import candidate
from test_ts_fallback import pathway as fallback_pathway

import eta_rxncat.orchestrator.refine as refine_module
from eta_rxncat.conformers._rmsd import min_rmsds, permutations_and_atoms
from eta_rxncat.conformers.ts_sampler import forming_bond_configuration
from eta_rxncat.core import (
    EngineIdentity,
    MolecularState,
    StageConfig,
    TSEnsembleOptions,
)
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.optimize import TSSearchFailedError
from eta_rxncat.orchestrator import (
    TSRecipe,
    TSSpec,
    run_transition_state,
    run_ts_ensemble_detailed,
    run_ts_with_fallback,
)
from eta_rxncat.orchestrator.refine import LevelGeometry, TSJob, refine_ts_ensemble
from eta_rxncat.orchestrator.topology_audit import (
    audit_structure,
    declared_bonds_from_smiles,
    relabel_permutation,
    relabelled,
    same_chemistry,
)
from eta_rxncat.store import ArtifactStore

__all__ = ["tag_engine"]  # the autouse fixture that routes xtb_subprocess to the tag engine

# --- the rule on a tiny graph: two methyls C0(H2 H3 H4) and C1(H5 H6 H7) --------------------------

SYMBOLS = ["C", "C", "H", "H", "H", "H", "H", "H"]
ETHANE = [(0, 1), (0, 2), (0, 3), (0, 4), (1, 5), (1, 6), (1, 7)]


def graph(parents: dict[int, int], heavy: Sequence[tuple[int, int]] = ((0, 1),)) -> list[Any]:
    """The bonds with each H of ``parents`` on its carbon."""
    return [*heavy, *((c, h) for h, c in parents.items())]


HOME = {2: 0, 3: 0, 4: 0, 5: 1, 6: 1, 7: 1}


def test_equal_bonds_are_exact_with_the_identity_permutation() -> None:
    found = same_chemistry(SYMBOLS, [(j, i) for i, j in ETHANE], ETHANE)
    assert (found.rule, found.perm, found.moved) == ("exact", tuple(range(8)), [])


def test_a_methyl_receiving_two_foreign_h_takes_its_missing_labels_in_order() -> None:
    """C0 gets H5 and H6 for H2 and H3: ascending incoming H take ascending missing labels."""
    swapped = graph({**HOME, 5: 0, 6: 0, 2: 1, 3: 1})
    found = same_chemistry(SYMBOLS, swapped, ETHANE)
    assert found.rule == "h_relabel" and found.reason is None
    assert found.moved == [(2, 5), (3, 6), (5, 2), (6, 3)]
    # relabelling the found graph gives the reference graph back
    label = {old: new for new, old in enumerate(found.perm)}
    assert sorted(tuple(sorted((label[i], label[j]))) for i, j in swapped) == ETHANE


@pytest.mark.parametrize(
    ("found_bonds", "protected", "reason"),
    [
        (graph(HOME, heavy=()), (), "heavy_bonds_differ"),
        (graph({h: c for h, c in HOME.items() if h != 2}), (), "h_not_single_parent"),
        ([*ETHANE, (1, 2)], (), "h_not_single_parent"),
        ([*ETHANE, (2, 3)], (), "h_not_single_parent"),
        (graph({**HOME, 2: 1}), (), "h_count_differs"),
        (graph({**HOME, 2: 1, 5: 0}), (2,), "protected_h_moved"),
        (graph({**HOME, 2: 1, 5: 0}), (5,), "protected_h_moved"),
    ],
)
def test_each_reason_is_closed_and_moves_nothing(
    found_bonds: list[Any], protected: tuple[int, ...], reason: str
) -> None:
    found = same_chemistry(SYMBOLS, found_bonds, ETHANE, protected_atoms=protected)
    assert (found.rule, found.reason, found.moved) == (None, reason, [])


def test_a_protected_h_that_stays_keeps_its_label() -> None:
    """A forming-bond H that did not move never takes another label."""
    swapped = graph({**HOME, 3: 1, 6: 0})
    found = same_chemistry(SYMBOLS, swapped, ETHANE, protected_atoms=(2, 5))
    assert found.moved == [(3, 6), (6, 3)]


def test_a_forming_bond_h_is_never_relabelled() -> None:
    """The ignored pair (1, 2) is H2's forming bond; H2 swapped with H5 is refused."""
    swapped = [*graph({**HOME, 2: 1, 5: 0}), (1, 2)]
    found = same_chemistry(SYMBOLS, swapped, ETHANE, ignored_pairs=[(1, 2)], protected_atoms=(1, 2))
    assert found.rule is None


def test_ignored_pairs_are_left_out_of_both_graphs() -> None:
    found = same_chemistry(SYMBOLS, [*ETHANE, (0, 5)], ETHANE, ignored_pairs=[(5, 0)])
    assert found.rule == "exact"


# --- the topology audit (ADR-0074, amended by ADR-0085) ------------------------------------------


def embedded(smiles: str) -> MolecularState:
    """An embedded geometry of ``smiles`` in ``AddHs`` order."""
    from rdkit import Chem
    from rdkit.Chem import AllChem

    molecule = Chem.AddHs(Chem.MolFromSmiles(smiles))
    assert AllChem.EmbedMolecule(molecule, randomSeed=7) == 0
    return MolecularState(
        symbols=[a.GetSymbol() for a in molecule.GetAtoms()],
        coordinates=molecule.GetConformer().GetPositions().tolist(),
        charge=0,
        spin_multiplicity=1,
    )


def swap(state: MolecularState, a: int, b: int) -> MolecularState:
    """``state`` with atoms ``a`` and ``b`` trading places."""
    return relabelled(state, relabel_permutation(len(state.symbols), [(a, b), (b, a)]))


def test_a_minimum_with_a_swapped_methyl_h_stays_intact() -> None:
    """Dimethyl ether, one H of each methyl swapped: intact, recorded as a relabel."""
    state = embedded("COC")
    reference = declared_bonds_from_smiles("COC", state.symbols)
    found = audit_structure(reference, swap(state, 3, 6))
    assert found.intact_bool and found.changes == []
    assert (found.identity_rule, found.h_relabel) == ("h_relabel", [(3, 6), (6, 3)])
    assert found.n_bonds_end == found.n_bonds_reference
    plain = audit_structure(reference, state)
    assert "identity_rule" not in plain.model_dump() and "h_relabel" not in plain.model_dump()
    assert type(found).model_validate_json(found.model_dump_json()) == found


def test_a_proton_shift_still_fails() -> None:
    """Ethanol's OH proton moved to the methyl carbon changes the H counts."""
    state = embedded("CCO")
    xyz = np.asarray(state.coordinates)
    oh = state.symbols.index("H", 8)  # AddHs order: the hydroxyl H is last
    outward = xyz[0] - xyz.mean(axis=0)
    xyz[oh] = xyz[0] + 1.0 * outward / np.linalg.norm(outward)
    moved = state.model_copy(update={"coordinates": xyz.tolist()})
    reference = declared_bonds_from_smiles("CCO", state.symbols)
    found = audit_structure(reference, moved)
    assert not found.intact_bool and found.identity_rule == "exact"
    assert {c.kind for c in found.changes} == {"spectator_broken", "spectator_formed"}


def test_an_active_h_that_moved_is_still_a_change() -> None:
    state = embedded("COC")
    reference = declared_bonds_from_smiles("COC", state.symbols)
    found = audit_structure(reference, swap(state, 3, 6), active_atom_indices=(3,))
    assert not found.intact_bool and found.h_relabel == []


# --- the ensemble sites, on the TS1a_n stub: C6 has H14 and H15, C7 has H16 and H17 --------------

H_A, H_B = 14, 16
PAIRS = [(H_A, H_B), (H_B, H_A)]
ONE = TSEnsembleOptions(sampler="etkdg", n_perturb=2, max_research=1)


def swap_methylene(state: MolecularState) -> MolecularState:
    return swap(state, H_A, H_B)


class SwapRelax(TagRelax):
    """A minimizer whose result has the two methylene H swapped, tagged ``tag``."""

    def minimize(self, state: MolecularState, engine: Any, **kwargs: Any) -> Any:
        result = super().minimize(state, engine, **kwargs)
        return result.model_copy(update={"final_state": swap_methylene(result.final_state)})


class SwapTS(TagTS):
    """A search whose ``swap``-tagged starts converge to the swapped saddle; it keeps its inputs."""

    starts: list[MolecularState] = []

    def find_saddle(self, state: MolecularState, engine: Any, **kwargs: Any) -> Any:
        type(self).starts.append(state)
        result = super().find_saddle(state, engine, **kwargs)
        if tag_of(state) != "swap":
            return result
        saddle = result.final_state.model_copy(
            update={"coordinates": test_ts_ensemble.saddle_coordinates("A").tolist()}
        )
        return result.model_copy(update={"final_state": swap_methylene(saddle)})


def run(
    path: Path,
    relax: TagRelax,
    *,
    seed_tag: str = "seed",
    seed_checks: bool = True,
    protected: Sequence[int] = (),
    forming: Sequence[tuple[int, int]] = FORMING,
) -> Any:
    """One ensemble of the seed and one sample."""
    SwapTS.starts = []
    start = SEED_STATE.model_copy(
        update={"metadata": {"tag": seed_tag}, "active_atom_indices": [*CORE, *protected]}
    )
    with ArtifactStore(path) as store:
        return run_ts_ensemble_detailed(
            TSSpec(ts_id="TS1a_n", start=start, forming_bonds=tuple(forming)),
            TSRecipe(name="stub", engine_stage=STAGE, ts_optimizer=SwapTS()),
            store,
            optimizer=relax,
            core_indices=CORE,
            pathway="endo",
            reactant_key=REACTANTS,
            options=ONE,
            member_gates=gates,
            seed_checks=seed_checks,
        )


@pytest.mark.parametrize("seed_checks", [False, True])
def test_a_sample_with_swapped_h_merges_into_the_seed(tmp_path: Path, seed_checks: bool) -> None:
    result = run(tmp_path / "s.sqlite", TagRelax(["swap"]), seed_checks=seed_checks)
    ensemble = result.ensemble
    assert ensemble.excluded == [] and [m.index for m in ensemble.members] == [0]
    (merge,) = ensemble.merges
    assert (merge.kept_index, merge.merged_index) == (0, 1)
    assert (merge.identity_rule, merge.h_relabel) == ("h_relabel", PAIRS)
    assert merge.rmsd_angstrom == pytest.approx(0.0, abs=1e-6)
    assert ensemble.members[0].identity_rule == "exact"
    dumped = ensemble.model_dump(mode="json")
    assert "identity_rule" not in dumped["members"][0] and "seed_identity_rule" not in dumped
    assert dumped["merges"][0]["h_relabel"] == [list(p) for p in PAIRS]


@pytest.mark.parametrize(
    ("seed_checks", "code"),
    [(False, "identity_changed:protected_h_moved"), (True, "bond_changed:ts")],
)
def test_the_same_swap_of_a_protected_h_keeps_todays_code(
    tmp_path: Path, seed_checks: bool, code: str
) -> None:
    result = run(
        tmp_path / "s.sqlite", TagRelax(["swap"]), seed_checks=seed_checks, protected=(H_A,)
    )
    assert reasons(result.ensemble) == {1: code}
    (excluded,) = result.ensemble.excluded
    assert excluded.detail is not None
    assert excluded.detail.identity_reason == "protected_h_moved"
    assert excluded.detail.bonds_formed and excluded.detail.bonds_broken


@pytest.mark.parametrize("seed_checks", [False, True])
def test_a_forming_bond_h_that_is_not_near_its_partner_fails_the_seed(
    tmp_path: Path, seed_checks: bool
) -> None:
    """v0.10.4, RT-13 (superseding the swap this test asserted before).

    A third forming bond is declared between atom 2 and ``H_A``, but ``H_A`` sits on its own
    carbon, beyond the forming-distance maximum of atom 2. An H in a declared X-H pair leaves the
    single-parent check, so the swap of ``H_A`` is no longer judged; the flown-off H is: the seed
    fails ``seed:identity_changed:h_not_single_parent``, on both paths.
    """
    result = run(
        tmp_path / "s.sqlite",
        TagRelax(["swap"]),
        seed_checks=seed_checks,
        forming=(*FORMING, (2, H_A)),
    )
    assert result.ensemble.failed_reason == "seed:identity_changed:h_not_single_parent"
    detail = result.ensemble.failed_detail
    assert detail is not None and detail.identity_reason == "h_not_single_parent"


def test_a_swap_at_pre_relax_is_accepted_and_the_search_input_is_not_permuted(
    tmp_path: Path,
) -> None:
    checked = run(tmp_path / "a.sqlite", SwapRelax())
    assert checked.ensemble.excluded == []
    sample_start = SwapTS.starts[-1]
    xyz = np.asarray(sample_start.coordinates)
    # H_A still sits on C7 and H_B on C6: the state went into the search as pre-relaxed
    assert np.linalg.norm(xyz[H_A] - xyz[7]) < 1.2 < np.linalg.norm(xyz[H_A] - xyz[6])
    unchecked = run(tmp_path / "b.sqlite", SwapRelax(), seed_checks=False)
    assert checked.samples[1].ts_opt_key == unchecked.samples[1].ts_opt_key
    assert checked.samples[1].pre_relax_key == unchecked.samples[1].pre_relax_key


def test_a_protected_swap_at_pre_relax_is_still_excluded(tmp_path: Path) -> None:
    result = run(tmp_path / "s.sqlite", SwapRelax(), protected=(H_A,))
    assert reasons(result.ensemble) == {1: "bond_changed:pre_relax"}
    (excluded,) = result.ensemble.excluded
    assert excluded.detail is not None
    assert excluded.detail.identity_reason == "protected_h_moved"


def test_the_seed_check_accepts_and_records_a_relabel(tmp_path: Path) -> None:
    result = run(tmp_path / "s.sqlite", TagRelax(), seed_tag="swap")
    ensemble = result.ensemble
    assert ensemble.failed_reason is None
    assert (ensemble.seed_identity_rule, ensemble.seed_h_relabel) == ("h_relabel", PAIRS)
    assert ensemble.model_dump(mode="json")["seed_identity_rule"] == "h_relabel"
    # the sample is compared with the seed's own perceived graph, so it relabels back
    assert ensemble.excluded == []


def test_the_seed_check_refuses_a_protected_swap_with_todays_code(tmp_path: Path) -> None:
    result = run(tmp_path / "s.sqlite", TagRelax(), seed_tag="swap", protected=(H_A,))
    assert result.ensemble.failed_reason == "seed:bond_changed:ts"
    assert result.ensemble.failed_detail is not None
    assert result.ensemble.failed_detail.identity_reason == "protected_h_moved"


class RefSwapTS(SwapTS, RefTS):
    """``SwapTS`` with the refinement's wall-time option."""


def test_refinement_relabels_before_its_face_and_merge(tmp_path: Path) -> None:
    """A relabelled sample, refined at a higher level, merges into the seed again."""
    high = StageConfig(
        kind="geometry_opt", engine="xtb_subprocess", method="gfn2", options={"accuracy": 0.5}
    )
    template = TSSpec(ts_id="t", start=SEED_STATE, forming_bonds=FORMING)
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        run_ = run_ts_ensemble_detailed(
            template,
            TSRecipe(name="x", engine_stage=STAGE, ts_optimizer=SwapTS()),
            store,
            optimizer=TagRelax(["swap"]),
            core_indices=CORE,
            pathway="endo",
            reactant_key=REACTANTS,
            options=ONE,
            member_gates=gates,
        )
        # unmerge the pair, so that the refinement sees both members
        merged = run_.ensemble.merges[0]
        seed_member = run_.ensemble.members[0].model_copy(update={"weight": 0.5})
        sample_member = seed_member.model_copy(
            update={
                "index": merged.merged_index,
                "identity_rule": merged.identity_rule,
                "h_relabel": merged.h_relabel,
            }
        )
        ensemble = run_.ensemble.model_copy(
            update={"members": [seed_member, sample_member], "merges": []}
        )
        job = TSJob(
            template=template,
            recipe=TSRecipe(name="x", engine_stage=high, ts_optimizer=RefSwapTS()),
            gates=gates,
            identity=EngineIdentity(name="xtb_subprocess", version="fake-1"),
        )
        outcome = refine_ts_ensemble(
            LevelGeometry(ensemble=ensemble, samples=run_.samples),
            job,
            store,
            only_lowest_bool=False,
        )
    assert outcome.failed_reason is None and outcome.ensemble is not None
    (again,) = outcome.ensemble.merges
    assert (again.identity_rule, again.h_relabel) == ("h_relabel", PAIRS)
    assert again.rmsd_angstrom == pytest.approx(0.0, abs=1e-6)
    # from an opt-level ensemble the seed graph comes from the first chosen member: relabelled
    lowest = sample_member.model_copy(update={"G_hartree": seed_member.G_hartree - 1e-3})
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        alone = refine_ts_ensemble(
            LevelGeometry(
                ensemble=ensemble.model_copy(update={"members": [seed_member, lowest]}),
                samples=run_.samples,
            ),
            job,
            store,
            only_lowest_bool=True,
        )
    assert alone.geometry is not None and alone.ensemble is not None
    assert sorted(alone.geometry.bonds or ()) == perceive_bonds(SEED_STATE)
    assert alone.ensemble.members[0].h_relabel == PAIRS


# --- the refined face (slice 05): an H the face reads, swapped at a forming-bond end --------------

# Two ethylenes stacked for a 2+2: C0=C1 below C2=C3, forming (0, 2) and (1, 3). At each CH2 end the
# face reads the other carbon and the lower-index H; H4 is that H of C0, and it is not in the core.
DIMER_FORMING = ((0, 2), (1, 3))
DIMER_PAIRS = [(4, 11), (11, 4)]


def ethylene_dimer() -> MolecularState:
    """The stacked ethylene pair, H4 H5 on C0, H6 H7 on C1, H8 H9 on C2, H10 H11 on C3."""
    plane = [(-0.55, 0.93), (-0.55, -0.93), (1.93, 0.93), (1.93, -0.93)]
    carbons = [[0.0, 0.0, 0.0], [1.38, 0.0, 0.0], [0.0, 0.0, 2.2], [1.38, 0.0, 2.2]]
    hydrogens = [[x, y, z] for z in (0.0, 2.2) for x, y in plane]
    return MolecularState(
        symbols=["C"] * 4 + ["H"] * 8,
        coordinates=carbons + hydrogens,
        charge=0,
        spin_multiplicity=1,
        active_atom_indices=[0, 1, 2, 3],
    )


def test_refinement_reads_the_face_on_the_relabelled_structure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Unrelabelled, the swapped H gives the other face sign; relabelled, the member passes."""
    reference = ethylene_dimer()
    bonds = perceive_bonds(reference)
    swapped = swap(reference, *DIMER_PAIRS[0])
    face = forming_bond_configuration(reference, DIMER_FORMING, bonds)
    assert forming_bond_configuration(swapped, DIMER_FORMING, bonds) != face
    base = run(tmp_path / "a.sqlite", TagRelax())
    seed_run = run_transition_state(
        TSSpec(ts_id="t", start=SEED_STATE, forming_bonds=FORMING),
        TSRecipe(name="x", engine_stage=STAGE, ts_optimizer=SwapTS()),
        ArtifactStore(tmp_path / "b.sqlite"),
    )
    assert seed_run.record is not None
    found = replace(seed_run, record=seed_run.record.model_copy(update={"state": swapped}))
    member = base.ensemble.members[0].model_copy(update={"face": list(face)})
    ensemble = base.ensemble.model_copy(update={"members": [member], "merges": []})
    monkeypatch.setattr(
        refine_module,
        "_member_rows",
        lambda *args: (base.samples[0], reference),
    )
    monkeypatch.setattr(refine_module, "run_transition_state", lambda *args: found)
    job = TSJob(
        template=TSSpec(ts_id="t", start=reference, forming_bonds=DIMER_FORMING),
        recipe=TSRecipe(name="x", engine_stage=STAGE, ts_optimizer=RefSwapTS()),
        gates=lambda _: {},
        identity=EngineIdentity(name="xtb_subprocess", version="fake-1"),
    )
    with ArtifactStore(tmp_path / "c.sqlite") as store:
        outcome = refine_ts_ensemble(
            LevelGeometry(ensemble=ensemble, samples=base.samples),
            job,
            store,
            only_lowest_bool=False,
        )
    assert outcome.failed_reason is None and outcome.ensemble is not None
    (refined,) = outcome.ensemble.members
    assert (refined.identity_rule, refined.h_relabel) == ("h_relabel", DIMER_PAIRS)
    assert refined.face == list(face)


# --- the template fallback's pre-relax check (slice 05; mission R22b) ----------------------------


class RecordingRelax(TagRelax):
    """A minimizer that applies ``alter`` to its result and keeps what it returned."""

    def __init__(self, alter: Callable[[MolecularState], MolecularState]) -> None:
        super().__init__()
        self.alter = alter
        self.returned: list[MolecularState] = []

    def minimize(self, state: MolecularState, engine: Any, **kwargs: Any) -> Any:
        result = super().minimize(state, engine, **kwargs)
        altered = self.alter(result.final_state)
        self.returned.append(altered)
        return result.model_copy(update={"final_state": altered})


def h_to_the_other_carbon(state: MolecularState) -> MolecularState:
    """H14 leaves C6 for C7: the H counts change."""
    xyz = np.asarray(state.coordinates).copy()
    outward = xyz[7] - xyz.mean(axis=0)
    xyz[H_A] = xyz[7] + 1.09 * outward / np.linalg.norm(outward)
    return state.model_copy(update={"coordinates": xyz.tolist()})


def fall_back(
    path: Path,
    relax: TagRelax,
    *,
    core: Sequence[int] = CORE,
    forming: Sequence[tuple[int, int]] = FORMING,
) -> Any:
    """The fallback on one template whose graft record names ``core`` and ``forming``."""
    SwapTS.starts = []
    built = candidate(1)
    records = [
        r.model_copy(
            update={
                "constrained_core_product_indices": list(core),
                "mapped_forming_bonds": [list(p) for p in forming],
            }
        )
        for r in built.records
    ]
    with ArtifactStore(path) as store:
        return run_ts_with_fallback(
            built.model_copy(update={"records": records}),
            "ts",
            fallback_pathway(),
            TSRecipe(name="stub", engine_stage=STAGE, ts_optimizer=SwapTS()),
            store,
            optimizer=relax,
            options=ONE,
            member_gates=gates,
            frozen={"t1__c": CORE},
        )


def test_the_fallback_accepts_a_pre_relax_relabel_and_seeds_in_template_labels(
    tmp_path: Path,
) -> None:
    relax = RecordingRelax(swap_methylene)
    record, ran = fall_back(tmp_path / "s.sqlite", relax)
    (attempt,) = record.attempts
    assert (attempt.outcome, record.chosen_template_id) == ("chosen", "t1__c")
    assert (attempt.identity_rule, attempt.h_relabel) == ("h_relabel", PAIRS)
    assert attempt.model_dump(mode="json")["h_relabel"] == [list(p) for p in PAIRS]
    assert type(record).model_validate_json(record.model_dump_json()) == record
    # the ensemble's seed start is the pre-relaxed state put back in the template's labels
    assert SwapTS.starts[0].coordinates == swap_methylene(relax.returned[0]).coordinates
    assert SwapTS.starts[0].coordinates != relax.returned[0].coordinates
    assert ran is not None and ran.ensemble.seed_identity_rule == "exact"
    assert ran.samples[0].pre_relax_key is not None


def test_the_fallback_still_refuses_an_h_count_change(tmp_path: Path) -> None:
    record, ran = fall_back(tmp_path / "s.sqlite", RecordingRelax(h_to_the_other_carbon))
    (attempt,) = record.attempts
    assert ran is None
    assert (attempt.reason, attempt.identity_rule) == ("seed:bond_changed:pre_relax", "exact")
    assert attempt.detail is not None and attempt.detail.identity_reason == "h_count_differs"


@pytest.mark.parametrize(
    ("core", "forming"),
    [((*CORE, H_A), FORMING), (CORE, (*FORMING, (2, H_A)))],
    ids=["core", "forming"],
)
def test_the_fallback_still_refuses_a_protected_swap(
    tmp_path: Path, core: Sequence[int], forming: Sequence[tuple[int, int]]
) -> None:
    record, ran = fall_back(
        tmp_path / "s.sqlite", RecordingRelax(swap_methylene), core=core, forming=forming
    )
    (attempt,) = record.attempts
    assert ran is None and SwapTS.starts == []
    assert (attempt.reason, attempt.h_relabel) == ("seed:bond_changed:pre_relax", [])
    assert attempt.detail is not None and attempt.detail.identity_reason == "protected_h_moved"


def test_an_exact_pre_relax_leaves_the_record_and_the_seed_start_as_they_were(
    tmp_path: Path,
) -> None:
    relax = RecordingRelax(lambda state: state)
    record, ran = fall_back(tmp_path / "s.sqlite", relax)
    (attempt,) = record.attempts
    dumped = attempt.model_dump(mode="json")
    assert set(dumped) == {"template_id", "rank", "outcome", "reason", "wall_time_s"}
    assert SwapTS.starts[0].coordinates == relax.returned[0].coordinates
    assert ran is not None and ran.samples[0].pre_relax_key is not None


# --- PM11 on the committed fixtures (tests/data/ts_h_relabel/SOURCES.md) -------------------------

DATA = Path(__file__).resolve().parents[2] / "data" / "ts_h_relabel"
FAMILIES = {"O_13": ("s7", (11, 13)), "N_Anti_12": ("s8", (8, 10))}


def fixture_state(name: str) -> MolecularState:
    lines = (DATA / f"{name}.xyz").read_text(encoding="utf-8").splitlines()
    rows = [line.split() for line in lines[2 : 2 + int(lines[0])]]
    return MolecularState(
        symbols=[r[0] for r in rows],
        coordinates=[[float(x) for x in r[1:4]] for r in rows],
        charge=0,
        spin_multiplicity=1,
    )


def test_the_fixtures_are_the_recorded_files() -> None:
    """Each XYZ has the sha256 its SOURCES.md row states."""
    sources = (DATA / "SOURCES.md").read_text(encoding="utf-8")
    files = sorted(DATA.glob("*.xyz"))
    assert len(files) == 11
    for path in files:
        (row,) = [line for line in sources.splitlines() if line.startswith(f"| `{path.name}`")]
        assert f"`{hashlib.sha256(path.read_bytes()).hexdigest()}`" in row


@pytest.mark.parametrize(
    ("name", "rule", "pairs"),
    [
        ("O_13_s2", "h_relabel", [(3, 23), (23, 3)]),
        ("O_13_s6", "h_relabel", [(2, 23), (23, 2)]),
        ("O_13_s10", "h_relabel", [(4, 24), (24, 4)]),
        ("O_13_s7", "exact", []),
        ("N_Anti_12_s8", "exact", []),
        ("O_13_s4", "h_count_differs", []),
        ("O_13_s8", "heavy_bonds_differ", []),
        ("N_Anti_12_s3", "h_count_differs", []),
        ("N_Anti_12_s4", "heavy_bonds_differ", []),
        ("N_Anti_12_s7", "heavy_bonds_differ", []),
        ("N_Anti_12_s9", "heavy_bonds_differ", []),
    ],
)
def test_pm11_accepts_and_rejects(name: str, rule: str, pairs: list[tuple[int, int]]) -> None:
    family = name.rsplit("_", 1)[0]
    reference_name, forming = FAMILIES[family]
    reference = fixture_state(f"{family}_{reference_name}")
    state = fixture_state(name)
    found = same_chemistry(
        state.symbols,
        perceive_bonds(state),
        perceive_bonds(reference),
        ignored_pairs=[forming],
        protected_atoms=forming,
    )
    assert (found.rule or found.reason) == rule
    assert found.moved == pairs


@pytest.mark.parametrize(
    ("name", "rmsd", "merges"),
    [("O_13_s2", 0.0, True), ("O_13_s10", 4e-5, True), ("O_13_s6", 1.875, False)],
)
def test_pm11_dedup_and_face_after_relabelling(name: str, rmsd: float, merges: bool) -> None:
    """s2 and s10 merge onto s7 only after relabelling; s6 stays a distinct member."""
    forming = [FAMILIES["O_13"][1]]
    reference = fixture_state("O_13_s7")
    bonds = perceive_bonds(reference)
    state = fixture_state(name)
    found = same_chemistry(state.symbols, perceive_bonds(state), bonds, ignored_pairs=forming)
    assert found.rule == "h_relabel"
    after = relabelled(state, found.perm)
    options = TSEnsembleOptions()
    perms, atoms = permutations_and_atoms(reference.symbols, bonds, options.max_automorphisms)
    xyz = np.asarray(reference.coordinates)
    distance = float(min_rmsds(xyz, [np.asarray(after.coordinates)], perms, atoms)[0])
    unrelabelled = float(min_rmsds(xyz, [np.asarray(state.coordinates)], perms, atoms)[0])
    assert distance == pytest.approx(rmsd, abs=1e-3)
    assert (distance < options.rmsd_dedup_angstrom) is merges
    assert unrelabelled > options.rmsd_dedup_angstrom
    assert forming_bond_configuration(after, forming, bonds) == forming_bond_configuration(
        reference, forming, bonds
    )


# --- a failed seed search records what its last frame was (v0.10.4, RT-03) -----------------------


class FrameThenFailTS(TagTS):
    """A search that evaluates one frame (the start with ``move`` applied), then fails."""

    move: Any = staticmethod(swap_methylene)

    def find_saddle(self, state: MolecularState, engine: Any, **kwargs: Any) -> Any:
        """Evaluate the moved state, which the runner keeps as the last frame, and fail."""
        engine.evaluate(type(self).move(state), forces=True)
        raise TSSearchFailedError(
            "stub", reason="max_steps", steps=("0",), last_energy_hartree=-1.0
        )


def fly_off(state: MolecularState) -> MolecularState:
    """``state`` with ``H_A`` 6 A away from every atom: an H that left its heavy atom."""
    xyz = np.asarray(state.coordinates).copy()
    xyz[H_A] += np.array([6.0, 6.0, 6.0])
    return state.model_copy(update={"coordinates": xyz.tolist()})


@pytest.mark.parametrize(
    ("move", "reason", "h_moved"),
    [
        (swap_methylene, None, [(H_A, 6, 7), (H_B, 7, 6)]),
        (fly_off, "h_not_single_parent", []),
    ],
)
def test_a_failed_seed_search_records_its_last_frames_identity(
    tmp_path: Path, move: Any, reason: str | None, h_moved: list[tuple[int, int, int]]
) -> None:
    """The record names the reason and the moved H, never gates, and a cached rerun repeats it."""
    FrameThenFailTS.move = staticmethod(move)
    records = []
    for _ in range(2):  # the second run reads the failure and its frames back from the store
        with ArtifactStore(tmp_path / "s.sqlite") as store:
            result = run_ts_ensemble_detailed(
                TSSpec(ts_id="TS1a_n", start=SEED_STATE, forming_bonds=FORMING),
                TSRecipe(name="stub", engine_stage=STAGE, ts_optimizer=FrameThenFailTS()),
                store,
                optimizer=TagRelax(),
                core_indices=CORE,
                pathway="endo",
                reactant_key=REACTANTS,
                options=ONE,
                member_gates=gates,
            )
        assert result.ensemble.failed_reason == "seed:ts_search_failed:max_steps"
        records.append(result.ensemble.last_frame_identity)
    assert records[0] is not None
    assert (records[0].reason, [tuple(m) for m in records[0].h_moved]) == (reason, h_moved)
    assert records[1] == records[0]


def test_a_search_that_failed_without_a_frame_records_no_last_frame_identity(
    tmp_path: Path,
) -> None:
    """RT-03: the field is omitted when there is no stored frame."""
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        result = run_ts_ensemble_detailed(
            TSSpec(
                ts_id="TS1a_n",
                start=SEED_STATE.model_copy(update={"metadata": {"tag": "unavail_none"}}),
                forming_bonds=FORMING,
            ),
            TSRecipe(name="stub", engine_stage=STAGE, ts_optimizer=NoFrameTS()),
            store,
            optimizer=TagRelax(),
            core_indices=CORE,
            pathway="endo",
            reactant_key=REACTANTS,
            options=ONE,
            member_gates=gates,
        )
    assert result.ensemble.failed_reason == "seed:ts_search_failed:max_steps"
    assert result.ensemble.last_frame_identity is None
    assert "last_frame_identity" not in result.ensemble.model_dump(mode="json")


class NoFrameTS(TagTS):
    """A search that fails before it evaluates anything."""

    def find_saddle(self, state: MolecularState, engine: Any, **kwargs: Any) -> Any:
        """Raise at once: no frame is kept."""
        raise TSSearchFailedError("stub", reason="max_steps", steps=(), last_energy_hartree=None)
