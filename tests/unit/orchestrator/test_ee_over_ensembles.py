"""ee over TS ensembles under the absolute orientation check (v0.10.4, slice 14; TJ b and A).

Four things: the reflected member the face tuple cannot see, the near-flat rule at eps = 0.5 A^3
(TJ, absolute), the stage keys that the declared centres must not reach, and the scheduler's
derivation of ``orientation_checked``. The ensemble tests reuse the stub surface of
``test_ts_ensemble`` (TS1a_n, scripted fates per sample); nothing mocks ``_orientation_signs``.
"""

import sqlite3
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest
import test_ts_ensemble
from test_scheduler import run as run_plan_at
from test_scheduler import toy_plan
from test_scheduler_wiring import fake_species
from test_selectivity_score import G0, T, ensemble, gap
from test_ts_ensemble import FORMING, TagRelax, reasons, saddle_coordinates, seed_spec, tag_engine
from test_ts_ensemble_guards import BONDS, CENTER, neighbours, run

import eta_rxncat.orchestrator.scheduler as scheduler_module
import eta_rxncat.orchestrator.ts_ensemble as module
from eta_rxncat.orchestrator import SelectivityInputError

__all__ = ["tag_engine"]  # the autouse fixture that routes xtb_subprocess to the tag engine

EPSILON = module.ORIENTATION_EPSILON_ANGSTROM3
A = saddle_coordinates("A")
FRAME = neighbours(CENTER)[:3]


def volume(coords: np.ndarray, center: int = CENTER) -> float:
    """The signed volume over the centre's three lowest-index seed neighbours (A^3)."""
    return module._orientation_volumes(coords, [center], BONDS)[0]


SEED_V = volume(A)
SIGN = float(np.sign(SEED_V))


def with_volume(target: float) -> np.ndarray:
    """The seed's saddle with the frame's third neighbour moved along the plane normal to |V|."""
    a, b, d = FRAME
    xyz = A.copy()
    cross = np.cross(xyz[a] - xyz[CENTER], xyz[b] - xyz[CENTER])
    area = float(np.linalg.norm(cross))
    xyz[d] += (target - SEED_V) / area * cross / area
    assert volume(xyz) == pytest.approx(target, abs=1e-9)
    return xyz


B = saddle_coordinates("B")  # a distinct, chiral member: its mirror image is not the seed's shape
MIRROR = B * np.array([-1.0, 1.0, 1.0])
GEOMETRIES = {
    "mirror": MIRROR,
    "v025": with_volume(SIGN * 0.25),
    "v0": with_volume(0.0),
    "v1": with_volume(SIGN * 1.0),
    "v1neg": with_volume(-SIGN * 1.0),
}


@pytest.fixture(autouse=True)
def tagged_saddles(monkeypatch: pytest.MonkeyPatch) -> None:
    """The stub saddle of each new tag is one of ``GEOMETRIES``; the others are unchanged."""
    real = test_ts_ensemble.saddle_coordinates
    monkeypatch.setattr(
        test_ts_ensemble,
        "saddle_coordinates",
        lambda tag: GEOMETRIES[tag] if tag in GEOMETRIES else real(tag),
    )


def test_the_seed_is_well_clear_of_epsilon() -> None:
    """The toy seed's |V| at the centre is far above eps, so the older tests keep their meaning."""
    assert abs(SEED_V) > 4 * EPSILON
    for name, expected in (("v025", 0.25), ("v0", 0.0), ("v1", 1.0), ("v1neg", 1.0)):
        assert abs(volume(GEOMETRIES[name])) == pytest.approx(expected, abs=1e-9)


# --- The reflected member (Mini-requirement 2) ---------------------------------------------------


def perceive(state: Any) -> list[tuple[int, int]]:
    """Perceive the bonds of a state."""
    from eta_rxncat.mapping import perceive_bonds

    return perceive_bonds(state)


def test_the_face_check_is_blind_to_the_mirror_image() -> None:
    """Every forming-bond end flips its sign, the face tuple (a product of two) does not (F8)."""
    start = seed_spec().start
    seed = start.model_copy(update={"coordinates": A.tolist()})
    member = start.model_copy(update={"coordinates": B.tolist()})
    mirror = start.model_copy(update={"coordinates": MIRROR.tolist()})
    assert sorted(perceive(mirror)) == sorted(BONDS)  # the same bonds: every identity gate passes
    face = module.forming_bond_configuration
    assert face(mirror, FORMING, BONDS) == face(member, FORMING, BONDS) == (1, 1)
    assert face(mirror, FORMING, BONDS) == face(seed, FORMING, BONDS)
    ends = [atom for pair in FORMING for atom in pair]
    flipped = module._orientation_signs(MIRROR, ends, BONDS)
    assert flipped == [-s for s in module._orientation_signs(B, ends, BONDS)]
    assert module._orientation_signs(MIRROR, [CENTER], BONDS) == [-int(SIGN)]


def test_a_mirror_member_is_excluded_with_centres_and_kept_without(tmp_path: Path) -> None:
    """With the centre declared the mirror is ``orientation_mismatch``; with none it is summed."""
    with_check = run(tmp_path / "a.sqlite", TagRelax(["mirror"]), orientation_centers=(CENTER,))
    assert reasons(with_check.ensemble) == {1: "orientation_mismatch"}
    assert [m.index for m in with_check.ensemble.members] == [0]
    without = run(tmp_path / "b.sqlite", TagRelax(["mirror"]))
    assert reasons(without.ensemble) == {}
    assert [m.index for m in without.ensemble.members] == [0, 1]  # the gap F8 described


# --- The near-flat rule (Mini-requirement 3), eps = 0.5 A^3 ---------------------------------------


def test_a_member_inside_epsilon_is_ambiguous_and_names_its_centre(tmp_path: Path) -> None:
    """|V| = 0.25 at the centre: ``orientation_ambiguous``, with the centre and |V| recorded."""
    result = run(tmp_path / "s.sqlite", TagRelax(["v025"]), orientation_centers=(CENTER,))
    assert reasons(result.ensemble) == {1: f"orientation_ambiguous:{CENTER}=0.2500"}
    assert [m.index for m in result.ensemble.members] == [0]


def test_a_flat_member_is_ambiguous_not_a_mismatch(tmp_path: Path) -> None:
    """|V| = 0: the ambiguity test runs before the sign comparison (sign(0) is not a sign)."""
    result = run(tmp_path / "s.sqlite", TagRelax(["v0"]), orientation_centers=(CENTER,))
    (reason,) = reasons(result.ensemble).values()
    assert reason == f"orientation_ambiguous:{CENTER}=0.0000"
    assert reason != "orientation_mismatch"


def test_a_member_clear_of_epsilon_is_judged_by_its_sign(tmp_path: Path) -> None:
    """|V| = 1.0: the seed's sign is kept; the opposite sign is ``orientation_mismatch``."""
    kept = run(tmp_path / "a.sqlite", TagRelax(["v1"]), orientation_centers=(CENTER,))
    assert reasons(kept.ensemble) == {}  # not excluded: it is a member, or merged into the seed
    placed = {m.index for m in kept.ensemble.members} | {
        g.merged_index for g in kept.ensemble.merges
    }
    assert 1 in placed
    flipped = run(tmp_path / "b.sqlite", TagRelax(["v1neg"]), orientation_centers=(CENTER,))
    assert reasons(flipped.ensemble) == {1: "orientation_mismatch"}


def test_a_seed_inside_epsilon_stops_the_node(tmp_path: Path) -> None:
    """The seed's own |V| < eps: the ensemble fails ``seed:orientation_ambiguous``."""
    relax = TagRelax()
    result = run(tmp_path / "s.sqlite", relax, seed_tag="v025", orientation_centers=(CENTER,))
    assert result.ensemble.failed_reason == "seed:orientation_ambiguous"
    assert result.ensemble.members == [] and relax.calls == 0


def test_the_band_is_strict_at_epsilon() -> None:
    """At exactly eps a centre is not ambiguous (strict ``<``); just inside it is."""
    below = float(np.nextafter(EPSILON, 0.0))
    assert EPSILON == 0.5
    assert module._ambiguous_centres([4, 9], [EPSILON, -EPSILON]) == []
    assert module._ambiguous_centres([4, 9], [-below, EPSILON]) == [(4, below)]
    assert module._ambiguous_centres([4], [0.0]) == [(4, 0.0)]


def test_no_centres_means_no_ambiguity_check(tmp_path: Path) -> None:
    """A plan with no centres is exactly v0.10.3 behaviour: a flat sample is simply a member."""
    result = run(tmp_path / "s.sqlite", TagRelax(["v0"]))
    assert reasons(result.ensemble) == {}


# --- Stage keys -----------------------------------------------------------------------------------


def stage_keys(path: Path) -> list[tuple[str, str]]:
    """Every stored stage kind with its key."""
    with sqlite3.connect(f"file:{path}?mode=ro", uri=True) as con:
        return sorted(con.execute("select stage_kind, key from stage_artifacts").fetchall())


def test_orientation_centres_do_not_reach_a_stage_key(tmp_path: Path) -> None:
    """The pre-relaxation, ``ts_opt`` and frequency keys are equal with and without centres."""
    script = ["A", "B", "mirror", "v1"]
    run(tmp_path / "without.sqlite", TagRelax(script))
    run(tmp_path / "with.sqlite", TagRelax(script), orientation_centers=(CENTER,))
    without = stage_keys(tmp_path / "without.sqlite")
    with_centres = stage_keys(tmp_path / "with.sqlite")
    assert without and without == with_centres
    assert {kind for kind, _ in without} >= {"constrained_preopt", "ts_opt", "frequency"}


# --- The scheduler's derivation (Mini-requirement 4) ----------------------------------------------


def ee_plan(centres: tuple[int, ...]) -> Any:
    """The toy plan with kind ee, every TS template declaring ``centres``."""
    plan = toy_plan(selectivity_kind="ee")
    ts = [
        b.model_copy(
            update={
                "templates": [
                    t.model_copy(update={"orientation_centers": list(centres)}) for t in b.templates
                ]
            }
        )
        for b in plan.ts
    ]
    return plan.model_copy(update={"ts": ts})


def fake_two_member_pathways(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every pathway is an ensemble of two members; the engines are not used."""
    energies = {"endo": [G0, gap(0.4)], "exo": [gap(0.9), gap(1.1)]}

    def fake(spec: Any, recipe: Any, store: Any, **kwargs: Any) -> Any:
        body = ensemble(kwargs["pathway"], energies[kwargs["pathway"]])
        body = body.model_copy(update={"G_pathway_hartree": min(energies[kwargs["pathway"]])})
        return SimpleNamespace(ensemble=body, samples=(), total_pre_relax_wall_time_s=0.0)

    monkeypatch.setattr(scheduler_module, "run_ts_ensemble_detailed", fake)
    monkeypatch.setattr(scheduler_module, "run_species", lambda s, r, st: fake_species(-1.0))
    monkeypatch.setattr(scheduler_module.refine, "lowest_member_energy", lambda *args: G0)
    assert T == 298.15


def test_ee_over_two_multi_member_pathways_is_scored_when_centres_are_declared(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Both templates declare centres: the scheduler passes ``orientation_checked=True``."""
    fake_two_member_pathways(monkeypatch)
    record = run_plan_at(ee_plan((CENTER,)), tmp_path / "s.sqlite")
    assert record.selectivity is not None and record.selectivity.kind == "ee"
    assert [p.n_members for p in record.selectivity.per_pathway.values()] == [2, 2]


def test_ee_over_multi_member_pathways_is_refused_without_centres(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No centres on the templates: the refusal names F8 and DV-08."""
    fake_two_member_pathways(monkeypatch)
    with pytest.raises(SelectivityInputError, match=r"F8, DV-08"):
        run_plan_at(ee_plan(()), tmp_path / "s.sqlite")
