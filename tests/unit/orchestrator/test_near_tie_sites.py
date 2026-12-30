"""The near-tie pick at the five TS sites (OPR.0.10.7.13, ADR-0113).

Sites: the merge visit order in ``run_ts_ensemble``, ``lowest_is_seed_bool``, ``_lowest``, the
merge visit order in ``_merge_shapes`` and the review page's lowest member. The helper is in
``tests/unit/thermo/test_near_tie.py``. Expected values are written by hand from the rule.
Mutations, each run against these tests:

* the helper back to ``(G, index)`` -> every ``*_inside_the_window`` test fails;
* a site left on ``min``/``sorted`` -> that site's test fails (the merge pair keeps sample 1);
* a window of 1 Eh -> the ``*_outside_the_window`` tests fail.
"""

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest
import test_ts_ensemble as surface
from test_dedup_sites_ts import refine_results
from test_ts_ensemble import idle_host, tag_engine  # noqa: F401  (autouse fixtures)

import eta_rxncat.review.bundle as bundle
from eta_rxncat.core import TSEnsembleOptions
from eta_rxncat.engines import HARTREE_KCAL_MOL
from eta_rxncat.orchestrator.refine import _lowest, _merge_shapes
from eta_rxncat.thermo.near_tie import G_TIE_WINDOW_HARTREE, pick

__all__ = ["idle_host", "tag_engine"]

W = G_TIE_WINDOW_HARTREE
W_KCAL = W * HARTREE_KCAL_MOL
GEOMETRY_KCAL = 2e-4
"""A member's G is its scripted energy plus a thermal term that moves with its geometry: about
5e-5 kcal/mol (8e-8 Eh, 1% of the window) for a 1e-3 A move of the stub saddle."""
OPTIONS = surface.OPTIONS


@pytest.fixture(autouse=True)
def coverage_records(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ask for the v0.10.4 coverage record on the ETKDG surface, where its options are refused.

    ``ensemble_records_bool`` is true only for a plan that sets a CREST option, which the ETKDG
    surface rejects; the record is what holds ``lowest_is_seed_bool``, so the property is forced.
    """
    monkeypatch.setattr(TSEnsembleOptions, "ensemble_records_bool", property(lambda self: True))


def tilt(monkeypatch: pytest.MonkeyPatch, **offsets_w: float) -> None:
    """Set the scripted tags' energy offsets (kcal/mol) from multiples of the window."""
    for tag, times_w in offsets_w.items():
        monkeypatch.setitem(surface.DE_KCAL, tag, times_w * W_KCAL)


def add_b2(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make the tag ``B2`` a saddle of ``B``'s shape: ``B`` moved 1e-3 A.

    The same shape but its own rows: a saddle at ``B``'s geometry would reuse ``B``'s frequency
    row, and so its G, from the store.
    """
    original = surface.saddle_coordinates

    def coordinates(tag: str) -> Any:
        """Return the saddle of a tag; ``B2`` is ``B`` moved."""
        if tag != "B2":
            return original(tag)
        moved = original("B")
        moved[6:] += np.array([1.0e-3, 0.0, 0.0])
        return moved

    monkeypatch.setattr(surface, "saddle_coordinates", coordinates)


# --- site 1: the merge in run_ts_ensemble, and lowest_is_seed_bool ------------------------------


def test_a_sample_below_the_seed_inside_the_window_merges_into_the_seed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Sample 1 is the same TS, 0.4 W lower: the seed is kept and sample 1 merges into it."""
    tilt(monkeypatch, lowdg=-0.4)
    run, _ = surface.ensemble(tmp_path / "s.sqlite", ["lowdg"], options=OPTIONS)
    result = run.ensemble
    assert [m.index for m in result.members] == [0]
    by_merged = {m.merged_index: m for m in result.merges}
    assert by_merged[1].kept_index == 0 and 0 not in by_merged
    assert by_merged[1].dG_kcal_mol == pytest.approx(-0.4 * W_KCAL, abs=GEOMETRY_KCAL)
    assert result.flagged_merges == []  # |dG| far below the 0.05 flag
    assert result.coverage is not None and result.coverage.lowest_is_seed_bool is True


def test_a_sample_below_the_seed_outside_the_window_is_kept(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """At 1.5 W lower the lower G still wins: sample 1 is kept and the seed merges into it."""
    tilt(monkeypatch, lowdg=-1.5)
    run, _ = surface.ensemble(tmp_path / "s.sqlite", ["lowdg"], options=OPTIONS)
    result = run.ensemble
    assert [m.index for m in result.members] == [1]
    by_merged = {m.merged_index: m for m in result.merges}
    assert by_merged[0].kept_index == 1
    assert by_merged[0].dG_kcal_mol == pytest.approx(1.5 * W_KCAL, abs=GEOMETRY_KCAL)
    assert result.coverage is not None and result.coverage.lowest_is_seed_bool is False


def test_the_three_member_case_names_index_one_at_every_site(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Index 3 at 0 merges into index 2 at 0.5 W; a distinct index 1 sits at 1.4 W (SPEC §2).

    The merge visits index 2 first; the pick over the record is index 1. ``lowest_is_seed_bool``,
    ``_lowest`` over the members and the review page all read the record, so all name index 1.
    The seed (4 kcal/mol up, the same energy as every unscripted copy) is outside the window.
    """
    add_b2(monkeypatch)
    tilt(monkeypatch, seed=4.0 / W_KCAL, A=4.0 / W_KCAL, far=1.4, B=0.5, B2=0.0)
    run, _ = surface.ensemble(tmp_path / "s.sqlite", ["far", "B", "B2"], options=OPTIONS)
    result = run.ensemble
    by_merged = {m.merged_index: m for m in result.merges}
    assert (by_merged[3].kept_index, by_merged[3].merged_index) == (2, 3)
    assert by_merged[3].dG_kcal_mol == pytest.approx(-0.5 * W_KCAL, abs=GEOMETRY_KCAL)
    assert [m.index for m in result.members] == [1, 2]
    assert [e.index for e in result.excluded] == [0] and result.excluded[0].reason == (
        "outside_window"
    )
    assert result.coverage is not None and result.coverage.lowest_is_seed_bool is False
    assert _lowest(result.members).index == 1
    assert pick(result.members, g=lambda m: m.G_hartree, index=lambda m: m.index).index == 1
    assert shown_by_the_page(result.members) == 1


SHAPE_B = 3.17
"""``B``'s shape sits this many windows above the seed's at an equal scripted energy: the thermal
term of the stub surface (read at zero tilt, 3.172 W). A tilt of ``x`` for ``B`` puts its G
``x + SHAPE_B`` windows above the seed's at a seed tilt of 0."""


def test_a_distinct_sample_below_the_seed_inside_the_window_leaves_the_seed_the_pick(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two kept members, ``B`` 0.4 W below the seed: the seed is the pick (index 0 inside W).

    The old rule, an exact argmin of the kept members, names ``B`` and reports False.
    """
    tilt(monkeypatch, seed=0.0, B=-0.4 - SHAPE_B)
    run, _ = surface.ensemble(tmp_path / "s.sqlite", ["B"], options=OPTIONS)
    result = run.ensemble
    # the surface's other unscripted samples are copies of the seed and merge into it
    assert [m.index for m in result.members] == [0, 1]
    assert 1 not in {m.merged_index for m in result.merges}
    by_index = {m.index: m.G_hartree for m in result.members}
    assert by_index[0] - by_index[1] == pytest.approx(0.4 * W, abs=0.05 * W)
    assert result.coverage is not None and result.coverage.lowest_is_seed_bool is True


def test_lowest_is_seed_reads_the_kept_members_not_the_merged_samples(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The pick over the kept members is the seed, and over every candidate it is not.

    Index 2 (``B2``, G 0) merges into index 1 (``B``, 0.9 W), which is visited first (index 1 is
    the lowest index inside W of the lowest G). The seed sits at 1.5 W, outside W of index 2, so
    over the candidates the pick is index 1 and the flag would read False. Once index 2 has
    merged away, the kept set is {1, 0}: the lowest kept G is 0.9 W, the seed is 0.6 W above it,
    inside W, so the pick is the seed and the flag reads True. The old rule (an exact argmin of
    the kept members) names index 1 and reads False.
    """
    add_b2(monkeypatch)
    tilt(monkeypatch, seed=SHAPE_B + 1.5, B=0.9, B2=0.0)
    run, _ = surface.ensemble(tmp_path / "s.sqlite", ["B", "B2"], options=OPTIONS)
    result = run.ensemble
    by_merged = {m.merged_index: m for m in result.merges}
    assert by_merged[2].kept_index == 1  # the other merges are the unscripted copies of the seed
    assert 1 not in by_merged and 0 not in by_merged
    assert [m.index for m in result.members] == [0, 1]
    by_index = {m.index: m.G_hartree for m in result.members}
    assert by_index[0] - by_index[1] == pytest.approx(0.6 * W, abs=0.05 * W)
    assert result.coverage is not None and result.coverage.lowest_is_seed_bool is True
    assert _lowest(result.members).index == 0


# --- site 3: _lowest -----------------------------------------------------------------------------


def listed(*pairs: tuple[int, float]) -> list[Any]:
    """Members with an index and a G."""
    return [SimpleNamespace(index=i, G_hartree=g) for i, g in pairs]


@pytest.mark.parametrize("reverse", [False, True], ids=["as_given", "reversed"])
def test_lowest_inside_the_window_is_the_lower_index(reverse: bool) -> None:
    """Sample 1 is 0.4 W lower than the seed: ``_lowest`` is still the seed, in both orders."""
    members = listed((0, -1.0), (1, -1.0 - 0.4 * W))
    assert _lowest(members[::-1] if reverse else members).index == 0


def test_lowest_outside_the_window_is_the_lower_g() -> None:
    """1.5 W lower: sample 1."""
    assert _lowest(listed((0, -1.0), (1, -1.0 - 1.5 * W))).index == 1


# --- site 4: _merge_shapes ----------------------------------------------------------------------


@pytest.mark.parametrize("reverse", [False, True], ids=["as_given", "reversed"])
def test_the_refinement_merge_keeps_the_seed_inside_the_window(reverse: bool) -> None:
    """The rigid copy (index 1) is 0.4 W lower than the seed: the seed is kept, in both orders."""
    results = lower_the_copy(0.4)
    members, merges, flagged, _ = _merge_shapes(
        SimpleNamespace(options=TSEnsembleOptions()),  # type: ignore[arg-type]
        results[::-1] if reverse else results,  # type: ignore[arg-type]
        surface.BONDS,
        surface.FORMING,
    )
    assert [m.index for m in members] == [0, 2]
    (merge,) = merges
    assert (merge.kept_index, merge.merged_index) == (0, 1)
    assert merge.dG_kcal_mol == pytest.approx(-0.4 * W_KCAL, rel=1e-6) and flagged == []


def test_the_refinement_merge_keeps_the_lower_g_outside_the_window() -> None:
    """At 1.5 W lower the copy is visited first and the seed merges into it."""
    members, merges, _, _ = _merge_shapes(
        SimpleNamespace(options=TSEnsembleOptions()),  # type: ignore[arg-type]
        lower_the_copy(1.5),  # type: ignore[arg-type]
        surface.BONDS,
        surface.FORMING,
    )
    assert [m.index for m in members] == [1, 2]
    (merge,) = merges
    assert (merge.kept_index, merge.merged_index) == (1, 0)
    assert merge.dG_kcal_mol == pytest.approx(1.5 * W_KCAL, rel=1e-6)


def lower_the_copy(times_w: float) -> list[tuple[Any, Any, str]]:
    """``refine_results`` with the seed at G = -1 and its rigid copy ``times_w`` windows lower.

    The third member is the one displaced in one atom; it is far above and stays apart.
    """
    shifted = surface.SEED_XYZ.copy()
    shifted[7] += np.array([1.0, 0.0, 0.0])
    results = refine_results(shifted)
    gs = {0: -1.0, 1: -1.0 - times_w * W, 2: -1.0 + 1e-3}
    for member, _, _ in results:
        member.G_hartree = gs[member.index]
    return results


# --- site 5: the review page --------------------------------------------------------------------


class _Entry:
    """Stands in for a completed frequency row: the page reads only its id."""

    def __init__(self, frequency_id: str) -> None:
        self.frequency_id = frequency_id


def shown_by_the_page(members: Any) -> int:
    """The member index the review page names as the candidate's lowest transition state."""
    ids = {m.index: f"f{m.index}" for m in members}
    run_data = SimpleNamespace(
        frequencies=[_Entry(i) for i in ids.values()],
        species=[],
        conformers=None,
        candidates=[
            SimpleNamespace(
                candidate_id="c0",
                pathway="endo",
                endpoint_frequency_ids=[],
                endpoint_dispositions=[],
                members=[
                    SimpleNamespace(
                        frequency_id=ids[m.index],
                        gibbs_free_energy_hartree=m.G_hartree,
                        member_index=m.index,
                    )
                    for m in members
                ],
            )
        ],
    )
    page = pytest.MonkeyPatch()
    try:
        page.setattr(bundle, "FrequencyCompleted", _Entry)
        (row,) = bundle._mode_sources(run_data)  # type: ignore[arg-type]
    finally:
        page.undo()
    assert row[1].startswith("lowest-G member ")
    return int(row[1].rsplit(" ", 1)[1])


def test_the_page_names_the_member_eta_refined_inside_the_window() -> None:
    """Index 1 is 0.4 W lower than index 0: the page, like ``_lowest``, names index 0."""
    members = listed((0, -1.0), (1, -1.0 - 0.4 * W))
    assert shown_by_the_page(members) == _lowest(members).index == 0


def test_the_page_names_the_lower_g_outside_the_window() -> None:
    """1.5 W lower: both name index 1."""
    members = listed((0, -1.0), (1, -1.0 - 1.5 * W))
    assert shown_by_the_page(members) == _lowest(members).index == 1
