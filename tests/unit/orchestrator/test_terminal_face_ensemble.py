"""A forming bond with a terminal end has a face; forming bonds are not bonds (v0.9.0, slice 12).

Reuses the stub surface of ``test_ts_ensemble`` (TS1a_n, scripted fates per sample). A terminal
end is made by hiding every bond of atom 2 but one in the graph the ensemble perceives, as the
nitroso O of Tier 5 has one neighbour besides its partner. R36 and T21 (mission), ADR-0042.
"""

from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import test_ts_ensemble
from stall_stubs import StallingRelax  # noqa: F401  (stub routing used by the shared fixtures)
from test_refine_kinds import job, previous_level
from test_ts_ensemble import (
    CORE,
    FORMING,
    OPTIONS,
    REACTANTS,
    SEED_XYZ,
    TagRelax,
    _crossover,  # noqa: PLC2701
    _group,  # noqa: PLC2701
    ensemble,
    gates,
    reasons,
    recipe,
    seed_spec,
    tag_engine,
)
from test_ts_fallback import fallback

import eta_rxncat.orchestrator.refine as refine_module
import eta_rxncat.orchestrator.ts_ensemble as module
import eta_rxncat.orchestrator.ts_fallback as fallback_module
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.orchestrator import run_ts_ensemble_detailed
from eta_rxncat.orchestrator.refine import refine_ts_ensemble
from eta_rxncat.store import ArtifactStore

__all__ = ["tag_engine"]  # the autouse fixture that routes xtb_subprocess to the tag engine


@pytest.fixture
def terminal_end(monkeypatch: pytest.MonkeyPatch) -> None:
    """The ensemble perceives atom 2 with one neighbour besides its partner (atom 1)."""
    real = module.perceive_bonds

    def perceive(state: Any) -> list[tuple[int, int]]:
        bonds = real(state)
        keep = next(n for a, b in sorted(bonds) for n in (a + b - 2,) if 2 in (a, b))
        return [b for b in bonds if 2 not in b or keep in b]

    for target in (module, fallback_module, refine_module):
        monkeypatch.setattr(target, "perceive_bonds", perceive)


def seed_face(tmp_path: Path) -> tuple[int, ...]:
    """The face the seed gets on the terminal graph (a member of the ensemble)."""
    run, _ = ensemble(tmp_path / "face.sqlite", [])
    assert run.ensemble.failed_reason is None, run.ensemble.failed_reason
    return tuple(run.ensemble.members[0].face)


def test_a_terminal_forming_end_gets_past_the_seed_face(tmp_path: Path, terminal_end: None) -> None:
    """Slice 12: no ``seed:face_undetermined``; every member carries the seed's one-end face."""
    run, _ = ensemble(tmp_path / "s.sqlite", ["B"])
    assert run.ensemble.failed_reason is None
    faces = {tuple(m.face) for m in run.ensemble.members}
    assert len(faces) == 1 and len(next(iter(faces))) == len(FORMING)
    assert len(run.ensemble.members) >= 2


def test_a_member_of_another_face_is_excluded_on_a_terminal_graph(
    tmp_path: Path, terminal_end: None
) -> None:
    """Slice 12: the crossover (the other face of the defined end of bond (3, 5)) is excluded."""
    run, _ = ensemble(tmp_path / "s.sqlite", ["X"])
    assert reasons(run.ensemble) == {1: "face_mismatch"}


def test_the_pathway_face_is_the_defined_ends_sign(tmp_path: Path, terminal_end: None) -> None:
    """Slice 12: ``expected_face`` equal to the seed's face passes; its opposite fails."""
    face = seed_face(tmp_path)
    opposite = (-face[0], face[1])

    def run(expected: tuple[int, ...]) -> Any:
        with ArtifactStore(tmp_path / f"e{expected}.sqlite") as store:
            return run_ts_ensemble_detailed(
                seed_spec(),
                recipe(),
                store,
                optimizer=TagRelax(),
                core_indices=CORE,
                pathway="endo",
                reactant_key=REACTANTS,
                options=OPTIONS,
                member_gates=gates,
                expected_face=expected,
            )

    assert run(face).ensemble.failed_reason is None
    assert run(opposite).ensemble.failed_reason == "seed:face_mismatch_pathway"


def test_the_fallback_judges_the_pre_relaxed_start_with_the_terminal_face(
    tmp_path: Path, terminal_end: None
) -> None:
    """Slice 12: of the four faces, exactly the seed's passes the pre-relaxed start check."""
    chosen = []
    for a in (1, -1):
        for b in (1, -1):
            record, _ = fallback(tmp_path / f"f{a}{b}.sqlite", TagRelax(), face=(a, b))
            if record.chosen_template_id is not None:
                chosen.append((a, b))
            else:
                assert {x.reason for x in record.attempts} == {"seed:face_mismatch_pathway"}
    assert len(chosen) == 1 and chosen[0] == seed_face(tmp_path)


def test_a_refined_member_whose_defined_end_inverts_fails_the_face(
    tmp_path: Path, terminal_end: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Slice 12: refinement judges the member's face on the seed graph, terminal end included."""
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        previous = previous_level(store, ["B"])
        real = test_ts_ensemble.saddle_coordinates
        monkeypatch.setattr(
            test_ts_ensemble, "saddle_coordinates", lambda tag: _crossover(real(tag))
        )
        outcome = refine_ts_ensemble(previous, job(), store, only_lowest_bool=True)
    assert outcome.failed_reason == "face_mismatch"


# --- Forming bonds are not bonds (design 3) ------------------------------------------------------


def _compressed(tag: str) -> Callable[[str], Any]:
    """A ``saddle_coordinates`` that moves the dienophile toward the diene for the tag ``tag``."""
    real = test_ts_ensemble.saddle_coordinates
    dienophile = [2, 3, *sorted({6, 7} | set(_group(6)) | set(_group(7)))]
    axis = SEED_XYZ[[0, 1, 4]].mean(axis=0) - SEED_XYZ[[2, 3]].mean(axis=0)
    axis /= np.linalg.norm(axis)

    def saddle(name: str) -> Any:
        xyz = real(name)
        if ("A" if name == "seed" else name) == tag:  # the seed's own saddle is tag A
            xyz[dienophile] += 0.5 * axis
        return xyz

    return saddle


def test_a_forming_bond_perceived_only_in_a_member_is_not_a_connectivity_change(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Slice 12: a forming bond crossing the perceiver's cutoff is not ``connectivity_changed``."""
    monkeypatch.setattr(test_ts_ensemble, "saddle_coordinates", _compressed("B"))
    seed_bonds = perceive_bonds(test_ts_ensemble.SEED_STATE)
    assert not {(1, 2), (3, 5)} & set(seed_bonds)
    run, _ = ensemble(tmp_path / "s.sqlite", ["B"])
    assert run.ensemble.failed_reason is None
    assert "connectivity_changed" not in reasons(run.ensemble).values()
    assert len(run.ensemble.members) >= 2  # the compressed member is a member


def test_a_forming_bond_perceived_only_in_the_seed_is_not_a_connectivity_change(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Slice 12: the same the other way round: the seed's saddle is the compressed one."""
    monkeypatch.setattr(test_ts_ensemble, "saddle_coordinates", _compressed("A"))
    run, _ = ensemble(tmp_path / "s.sqlite", ["B"])
    assert run.ensemble.failed_reason is None
    assert "connectivity_changed" not in reasons(run.ensemble).values()


def test_the_ensemble_hands_the_sampler_no_forming_pair(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Slice 12, requirement 4, through ``run_ts_ensemble_detailed``.

    The real sampler is entered with the forming pairs in ``bonds``; it uses none, and the
    reactants embed as separate fragments.
    """
    import eta_rxncat.conformers.ts_sampler as sampler

    seen: list[tuple[list[tuple[int, int]], list[list[int]]]] = []
    real = sampler._components

    def record(bonds: list[tuple[int, int]], n_atoms: int) -> list[list[int]]:
        out = real(bonds, n_atoms)
        seen.append((list(bonds), out))
        return out

    monkeypatch.setattr(sampler, "_components", record)
    monkeypatch.setattr(test_ts_ensemble, "saddle_coordinates", _compressed("A"))
    handed: list[list[tuple[int, int]]] = []
    real_sample = module.search_ts_samples

    def spy(seed: Any, core: Any, pairs: Any, bonds: Any, options: Any, **kw: Any) -> Any:
        handed.append([tuple(b) for b in bonds])
        return real_sample(seed, core, pairs, bonds, options, **kw)

    monkeypatch.setattr(module, "search_ts_samples", spy)
    run, _ = ensemble(tmp_path / "s.sqlite", ["B"])
    assert run.ensemble.failed_reason is None
    forming = {tuple(sorted(p)) for p in FORMING}
    assert handed and any(forming <= {tuple(sorted(b)) for b in bonds} for bonds in handed), (
        "the ensemble must hand the sampler the perceived graph, forming pairs included"
    )
    assert seen
    for used, fragments in seen:
        assert not forming & {tuple(sorted(b)) for b in used}
        assert not [f for f in fragments if 1 in f and 2 in f]  # diene and dienophile apart
        assert len(fragments) >= 2


def test_another_bond_changing_is_still_a_connectivity_change(tmp_path: Path) -> None:
    """Slice 12: only forming pairs are ignored; another broken bond is still excluded."""
    run, _ = ensemble(tmp_path / "s.sqlite", ["conn"])
    # v0.10.4: the main path judges the sample against the SI graph (``identity_changed``)
    assert reasons(run.ensemble) == {1: "identity_changed:h_not_single_parent"}
