"""The pairing at the TS ensemble, the refinement and the species stage (OPR.0.10.4.9, ADR-0098).

Sites 2 (``orchestrator/ts_ensemble.py``) and 3 (``orchestrator/refine.py``), and the species
stage's cache key. The sampler, the species dedup and the pool pre-dedup are in
``tests/unit/conformers/test_dedup_sites.py``. Mutations:

* the sampler and the ensemble given different graphs -> ``test_the_sampler_and_the_ensemble_get_
  the_same_graph``;
* a site left on the automorphism table -> ``test_the_ensemble_decides_with_the_pairing`` and
  ``test_the_refinement_decides_with_the_pairing``;
* ``dedup.rule`` left out of a key whose content depends on a dedup ->
  ``test_the_pool_key_carries_the_dedup_rule_only_when_two_members_could_be_compared``.
"""

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest
import test_ts_ensemble as surface
from orchestrator_helpers import butane, uff_recipe, water_state
from test_ts_ensemble import idle_host, tag_engine  # noqa: F401  (autouse fixtures)

import eta_rxncat.orchestrator.species as species_module
from eta_rxncat.conformers import ConformerOptions
from eta_rxncat.conformers import pairing as P
from eta_rxncat.conformers.ts_sampler import reference_graph
from eta_rxncat.core import MolecularState, TSEnsembleMerge, TSEnsembleOptions
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.orchestrator import run_species
from eta_rxncat.orchestrator.refine import _merge_shapes
from eta_rxncat.orchestrator.species import SpeciesSpec
from eta_rxncat.store import ArtifactStore

__all__ = ["idle_host", "surface", "tag_engine"]


@pytest.fixture
def builds(monkeypatch: pytest.MonkeyPatch) -> list[tuple[tuple[tuple[int, int], ...], int]]:
    """Record each ``EnsemblePairing.build``: its reference graph and how many structures."""
    calls: list[tuple[tuple[tuple[int, int], ...], int]] = []
    real = P.EnsemblePairing.build.__func__  # type: ignore[attr-defined]

    def build(cls: Any, symbols: Any, bonds: Any, structures: Any, **kw: Any) -> Any:
        calls.append((tuple(map(tuple, bonds)), len(structures)))
        return real(cls, symbols, bonds, structures, **kw)

    monkeypatch.setattr(P.EnsemblePairing, "build", classmethod(build))
    return calls


@pytest.fixture
def compares(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    """One entry per ``EnsemblePairing.compare`` or ``measure`` (the site reached the pairing).

    ``measure`` is the TS ensemble's unfiltered seed-RMSD path (ADR-0106, slice 06).
    """
    seen: list[int] = []
    real = P.EnsemblePairing.compare
    real_measure = P.EnsemblePairing.measure

    def compare(self: P.EnsemblePairing, *args: Any, **kw: Any) -> P.Comparison:
        seen.append(1)
        return real(self, *args, **kw)

    def measure(self: P.EnsemblePairing, *args: Any, **kw: Any) -> P.Comparison:
        seen.append(1)
        return real_measure(self, *args, **kw)

    monkeypatch.setattr(P.EnsemblePairing, "compare", compare)
    monkeypatch.setattr(P.EnsemblePairing, "measure", measure)
    return seen


# --- site 2: the TS ensemble -----------------------------------------------------------------


def test_the_ensemble_decides_with_the_pairing(tmp_path: Path, compares: list[int]) -> None:
    """Each merge carries the pairing's displacement fields; the faces still gate it (ADR-0044)."""
    run, _ = surface.ensemble(tmp_path / "s.sqlite", surface.SCRIPT_TWO_SADDLES)
    result = run.ensemble
    assert compares and [m.index for m in result.members] == [0, 4]
    assert result.merges
    for merge in result.merges:
        assert merge.max_displacement_angstrom is not None and merge.moved_atom is not None
        assert merge.displacement_margin_angstrom == pytest.approx(
            P.DISPLACEMENT_MAX_ANGSTROM - merge.max_displacement_angstrom
        )
        assert merge.in_gap_bool is False
    assert result.dedup_pairing is not None
    # the spy also counts the sampler's own pairing, so the ensemble's share is part of it; a pair
    # the pre-filter skipped (ADR-0108) is a call counted in pairs_prefiltered, not pairs_compared
    assert 0 < result.dedup_pairing.pairs_compared < len(compares)
    assert result.sampler_dedup is not None
    ensemble, sampler = result.dedup_pairing, result.sampler_dedup.pairing
    assert ensemble.pairs_compared + sampler.pairs_compared + ensemble.pairs_refused + (
        sampler.pairs_refused + ensemble.pairs_prefiltered + sampler.pairs_prefiltered
    ) == len(compares)


def force_verdict(monkeypatch: pytest.MonkeyPatch, same: bool) -> None:
    """Make the pairing's verdict on every pair ``same``, leaving its fit and fields real."""
    real = P.EnsemblePairing.compare

    def compare(self: P.EnsemblePairing, *args: Any, **kw: Any) -> P.Comparison:
        c = real(self, *args, **kw)
        return P.Comparison(
            pair=c.pair, same=same, displacement_margin=c.displacement_margin, in_gap=False
        )

    monkeypatch.setattr(P.EnsemblePairing, "compare", compare)


def join_at_site_two(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make the TS ensemble's own pairing (site 2) say ``same`` for every pair.

    ``ts_ensemble`` builds its pairing through the name it imported; the sampler (site 1) builds
    its own through ``conformers``, so only the ensemble's merge loop sees the forced verdict.
    """

    class Joining(P.EnsemblePairing):
        def compare(self, *args: Any, **kw: Any) -> P.Comparison:
            c = super().compare(*args, **kw)
            return P.Comparison(
                pair=c.pair, same=True, displacement_margin=c.displacement_margin, in_gap=False
            )

    monkeypatch.setattr("eta_rxncat.orchestrator.ts_ensemble.EnsemblePairing", Joining)


def test_the_ensemble_keeps_what_the_pairing_splits(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Site 2 DECIDES with the pairing: a pairing that splits every pair leaves every member.

    The surface's re-converged copies merge under the table and under the pairing alike, so a
    test of the merges alone cannot tell the two rules apart. This one fixes the pairing's verdict
    (a stand-in for an OH rotamer or any pair over D, which the table would merge and the pairing
    splits) and reads the outcome: the merge loop's decision must follow it.

    Mutation: the merge loop decides on the automorphism table, leaving ``rmsd_to_seed`` on the
    pairing. Every re-converged copy then still merges, and this test fails.
    """
    force_verdict(monkeypatch, same=False)
    run, relax = surface.ensemble(tmp_path / "s.sqlite", surface.SCRIPT_TWO_SADDLES)
    result = run.ensemble
    assert result.merges == []
    assert [m.index for m in result.members] == list(range(relax.calls + 1))


def test_the_ensemble_merges_what_the_pairing_joins(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The other way: a pairing that joins every pair (faces all equal) leaves the seed alone.

    Under the table the two saddles stay two members; only a decision taken by the pairing folds
    the second saddle into the first. The verdict is forced at site 2 ONLY (the ensemble's own
    pairing): at site 1 (the sampler's pre-dedup) a "same" for every pair would drop every start
    before it is optimised, and the test would read ``0 == 0`` under any site-2 rule. So the
    starts must have been searched (``relax.calls > 0``) for the assertions below to bind.

    Mutation: the merge loop left on the automorphism table (M1d), or site 2 decided fully on the
    table (M1f). Neither joins the second saddle, and ``members`` stays ``[0, 4]``.
    """
    join_at_site_two(monkeypatch)
    run, relax = surface.ensemble(tmp_path / "s.sqlite", surface.SCRIPT_TWO_SADDLES)
    result = run.ensemble
    assert relax.calls > 0
    assert [m.index for m in result.members] == [0]
    assert len(result.merges) == relax.calls


def test_the_sampler_and_the_ensemble_get_the_same_graph(
    tmp_path: Path, builds: list[tuple[tuple[tuple[int, int], ...], int]]
) -> None:
    """ADR-0098, decision 1: the perceived bonds with the forming pairs, once, for both.

    Mutation: the sampler handed a different graph (for example the bonds without the pairs).
    """
    run, _ = surface.ensemble(tmp_path / "s.sqlite", surface.SCRIPT_TWO_SADDLES)
    assert len(builds) == 2
    (sampler_graph, sampler_n), (ensemble_graph, ensemble_n) = builds
    assert sampler_graph == ensemble_graph
    seed_final = run.seed_result.record.state  # type: ignore[union-attr]
    assert list(sampler_graph) == reference_graph(perceive_bonds(seed_final), surface.FORMING)
    assert all(pair in sampler_graph for pair in surface.FORMING)
    assert sampler_n > 1  # the seed and every sampled start
    assert ensemble_n > 1  # the seed and every member that passed the checks


def test_a_seeds_only_ensemble_builds_nothing(
    tmp_path: Path, builds: list[tuple[tuple[tuple[int, int], ...], int]], compares: list[int]
) -> None:
    """Count first: the seed alone is never compared, so no pairing, guard or record exists."""
    options = surface.OPTIONS.model_copy(update={"seeds_only_bool": True})
    run, _ = surface.ensemble(tmp_path / "s.sqlite", options=options)
    ensemble = run.ensemble
    # ``build`` may be asked (count first), but only ever for the seed alone, and builds nothing
    assert all(n == 1 for _, n in builds) and compares == []
    assert ensemble.dedup_pairing is None and ensemble.sampler_dedup is None
    assert ensemble.dedup_atoms is None and ensemble.merges == []


def test_the_ensemble_no_longer_fails_dedup_capped(tmp_path: Path) -> None:
    """There is no automorphism cap in dedup: ``max_automorphisms`` cannot fail an ensemble."""
    options = surface.OPTIONS.model_copy(update={"max_automorphisms": 1})
    run, _ = surface.ensemble(tmp_path / "s.sqlite", surface.SCRIPT_TWO_SADDLES, options=options)
    assert run.ensemble.failed_reason is None and run.ensemble.dedup_atoms == "pairing"


# --- site 3: the refinement --------------------------------------------------------------------


def refine_results(shifted: np.ndarray) -> list[tuple[Any, Any, str]]:
    """Three members of the stub TS: the seed, a rigidly moved copy, and ``shifted``."""
    seed = surface.SEED_STATE
    xyz = surface.SEED_XYZ
    turn = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
    out = []
    for index, coords in enumerate((xyz, xyz @ turn + 2.0, shifted)):
        state = seed.model_copy(update={"coordinates": coords.tolist()})
        member = SimpleNamespace(
            index=index,
            G_hartree=-1.0 + 1e-6 * index,
            face=(0,),
            h_relabel=[],
            identity_rule="exact",
        )
        out.append((member, SimpleNamespace(record=SimpleNamespace(state=state)), f"s{index}"))
    return out


def test_the_refinement_decides_with_the_pairing(compares: list[int]) -> None:
    """A rigid copy merges (with the pairing's fields); a member 1 A off in one atom stays."""
    shifted = surface.SEED_XYZ.copy()
    shifted[7] += np.array([1.0, 0.0, 0.0])
    source = SimpleNamespace(options=TSEnsembleOptions())
    members, merges, flagged, pairing = _merge_shapes(
        source,  # type: ignore[arg-type]
        refine_results(shifted),  # type: ignore[arg-type]
        surface.BONDS,
        surface.FORMING,
    )
    assert compares and pairing is not None
    assert [m.index for m in members] == [0, 2]
    (merge,) = merges
    assert (merge.kept_index, merge.merged_index) == (0, 1) and flagged == []
    assert merge.max_displacement_angstrom == pytest.approx(0.0, abs=1e-6)
    assert merge.displacement_margin_angstrom == pytest.approx(P.DISPLACEMENT_MAX_ANGSTROM)
    # the member 1 A off in one atom has an RMSD lower bound over the limit (ADR-0108): the
    # pre-filter keeps it apart without pairing, so it is counted in pairs_prefiltered
    record = pairing.record()
    assert record.pairs_compared + record.pairs_refused + record.pairs_prefiltered == len(compares)


def test_the_refinement_builds_nothing_for_one_member(
    builds: list[tuple[tuple[tuple[int, int], ...], int]],
) -> None:
    """Count first: a single member is returned as it is and no pairing exists."""
    source = SimpleNamespace(options=TSEnsembleOptions())
    only = refine_results(surface.SEED_XYZ)[:1]
    members, merges, flagged, pairing = _merge_shapes(
        source,  # type: ignore[arg-type]
        only,  # type: ignore[arg-type]
        surface.BONDS,
        surface.FORMING,
    )
    assert [m.index for m in members] == [0] and merges == [] and pairing is None
    assert builds == []  # returned before asking: one member has nothing to compare


def test_a_merge_dump_omits_the_pairing_fields_until_it_has_them() -> None:
    """Older merges keep their bytes; a pairing merge carries its four fields."""
    plain = TSEnsembleMerge(kept_index=0, merged_index=1, dG_kcal_mol=0.1, rmsd_angstrom=0.01)
    assert set(plain.model_dump()) == {"kept_index", "merged_index", "dG_kcal_mol", "rmsd_angstrom"}
    rich = TSEnsembleMerge(
        kept_index=0,
        merged_index=1,
        dG_kcal_mol=0.1,
        rmsd_angstrom=0.01,
        max_displacement_angstrom=0.3,
        moved_atom=5,
        displacement_margin_angstrom=0.481,
        in_gap_bool=False,
    )
    assert rich.model_dump()["moved_atom"] == 5 and rich.model_dump()["in_gap_bool"] is False
    assert TSEnsembleMerge.model_validate_json(rich.model_dump_json()) == rich


# --- the species stage's cache key -------------------------------------------------------------


def test_the_pool_key_carries_the_dedup_rule_only_when_two_members_could_be_compared(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The stored survivors depend on the dedup rule only for a pool of two or more.

    A one-member pool keeps its key (the released one-state paths are byte-identical).
    """
    options_seen: list[dict[str, Any]] = []
    real = species_module.build_stage_key

    def build_stage_key(state: MolecularState, stage: Any, identity: Any) -> Any:
        if stage.kind == "conformer_search":
            options_seen.append(dict(stage.options))
        return real(state, stage, identity)

    monkeypatch.setattr(species_module, "build_stage_key", build_stage_key)
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        many = run_species(butane(), uff_recipe(), store)
    assert many.pool_size is not None and many.pool_size >= 2
    assert options_seen[-1]["dedup.rule"] == P.DEDUP_RULE == 2
    assert many.pool_dedup is not None and many.pool_dedup.pairing.pairs_compared > 0

    one = SpeciesSpec(
        "water",
        "O",
        0,
        1,
        ConformerOptions(seeds_only_bool=True),
        seed_geometries=(water_state(),),
    )
    with ArtifactStore(tmp_path / "t.sqlite") as store:
        single = run_species(one, uff_recipe(), store)
    assert single.pool_size == 1 and single.pool_dedup is None
    assert "dedup.rule" not in options_seen[-1]
    assert single.dedup_run is None and single.dedup_after_push_run is None
