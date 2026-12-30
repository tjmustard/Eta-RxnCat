# ruff: noqa: F811
"""Coverage, window and sampling-energy records of a CREST ensemble (slice 05, R16-R18).

The stub surface and the fake CREST binary of ``test_crest_ensemble``. Mutations the auditor runs:

* an energy fed to the Boltzmann sum -> ``test_the_sampling_energy_is_never_weighted``;
* the records written at defaults -> ``test_a_default_crest_ensemble_writes_no_coverage_or_window``;
* the minima wiring dropped or the gate removed -> ``test_a_species_record_*``.
"""

import json
from pathlib import Path

import pytest
from test_crest_ensemble import (  # noqa: F401 (the fixtures)
    OPTIONS,
    crest,
    only_crest,
    tags,
)
from test_ts_ensemble import ensemble

from eta_rxncat.core import TSEnsembleOptions
from eta_rxncat.engines.units import HARTREE_KCAL_MOL
from eta_rxncat.thermo.near_tie import pick

V0104 = TSEnsembleOptions(
    sampler="crest",
    max_research=4,
    frozen_drift_max_angstrom=0.5,
    crest_energy_window_kcal_mol=8.7,
    crest_window_basis_kcal_mol=6.72,
    crest_window_margin_kcal_mol=2.0,
)
"""A plan's v0.10.4 CREST options (the case plans' values, ``max_research`` shortened)."""


def test_the_coverage_and_window_are_recorded_when_a_plan_asks(
    tmp_path: Path, crest: Path, tags: None, only_crest: None
) -> None:
    """R17, R18: what CREST gave, what survived, the table used and the window's basis."""
    run, _ = ensemble(tmp_path / "s.sqlite", ["B"], options=V0104)
    result = run.ensemble
    cover = result.coverage
    assert cover is not None
    assert cover.crest_conformers == 3
    assert cover.refused_starts_by_reason == {"identity_changed": 1}
    assert (cover.distinct_starts, cover.starts_searched) == (1, 1)
    assert cover.max_research_reached_bool is False
    assert (cover.members_kept, cover.members_in_window) == (2, 2)
    assert cover.excluded_by_reason == {}
    # ADR-0098: the conformer dedup builds no automorphism table, so the coverage no longer
    # states one; the pairing record is on the ensemble instead
    assert cover.automorphism_count is None and cover.dedup_basis is None
    assert result.dedup_atoms == "pairing" and result.dedup_pairing is not None
    # the member eta refines is the near-tie pick (ADR-0113), not an exact argmin
    picked = pick(run.ensemble.members, g=lambda m: m.G_hartree, index=lambda m: m.index)
    assert cover.lowest_is_seed_bool == (picked.index == 0)
    window = result.window
    assert window is not None
    assert (window.pre_opt_window_kcal_mol, window.pre_opt_window_basis_kcal_mol) == (8.7, 6.72)
    assert (window.pre_opt_window_margin_kcal_mol, window.sampling_level) == (2.0, "gfnff")
    assert window.gated_level == "xtb_subprocess"
    assert result.crest_excluded_frozen_drift == 0
    assert (
        result.crest_start_drifts_angstrom is not None
        and len(result.crest_start_drifts_angstrom) == 3
    )


def test_the_window_reaches_crest_and_its_key(
    tmp_path: Path, crest: Path, tags: None, only_crest: None
) -> None:
    """R15: ``-ewin 8.7`` is on CREST's argv for a plan that sets it."""
    ensemble(tmp_path / "s.sqlite", ["B"], options=V0104)
    seen = json.loads(Path(f"{crest}.seen.json").read_text(encoding="utf-8"))
    assert seen["argv"][seen["argv"].index("-ewin") + 1] == "8.7"


def test_a_default_crest_ensemble_writes_no_coverage_or_window(
    tmp_path: Path, crest: Path, tags: None, only_crest: None
) -> None:
    """Default-off: no new option, so no coverage, no window and no drift record.

    Mutation: writing the records unconditionally fails here.
    """
    run, _ = ensemble(tmp_path / "s.sqlite", ["B"], options=OPTIONS)
    dumped = run.ensemble.model_dump(mode="json")
    for key in (
        "coverage",
        "window",
        "crest_excluded_frozen_drift",
        "crest_start_drifts_angstrom",
    ):
        assert key not in dumped
    assert "frozen_drift_max_angstrom" not in dumped["options"]
    assert "-ewin" not in json.loads(Path(f"{crest}.seen.json").read_text())["argv"]


def test_the_members_carry_their_start_energy(
    tmp_path: Path, crest: Path, tags: None, only_crest: None
) -> None:
    """R16: crest:0 is CREST's frame -3.0 Eh, the block's lowest; the seed has none."""
    run, _ = ensemble(tmp_path / "s.sqlite", ["B"], options=OPTIONS)
    by_source = {m.source: m.sampling_energy_rel_kcal_mol for m in run.ensemble.members}
    assert by_source == {"seed": None, "crest:0": pytest.approx(0.0)}
    assert run.ensemble.crest_start_energies_rel_kcal_mol == pytest.approx(
        [0.0, 1.0 * HARTREE_KCAL_MOL, 2.0 * HARTREE_KCAL_MOL]
    )


def test_the_sampling_energy_is_never_weighted(
    tmp_path: Path, crest: Path, tags: None, only_crest: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R16: other CREST energies change the provenance and nothing else.

    Mutation: feeding the energy into the Boltzmann sum moves the weights here.
    """
    first, _ = ensemble(tmp_path / "a.sqlite", ["B"], options=OPTIONS)
    other = crest.parent / "other.xyz"
    text = Path(str(crest.parent / "output.xyz")).read_text(encoding="utf-8")
    lines = text.splitlines()
    n = int(lines[0])
    lines[n + 3] = "  -300.0"  # the second frame becomes far lower: crest:0 is now 100s of kcal up
    other.write_text("\n".join(lines) + "\n", encoding="utf-8")
    monkeypatch.setenv("FAKE_CREST_OUTPUT", str(other))
    second, _ = ensemble(tmp_path / "b.sqlite", ["B"], options=OPTIONS)
    a, b = first.ensemble, second.ensemble
    assert b.crest_start_energies_rel_kcal_mol != a.crest_start_energies_rel_kcal_mol
    assert [(m.source, m.weight, m.G_hartree) for m in a.members] == [
        (m.source, m.weight, m.G_hartree) for m in b.members
    ]
    assert a.G_pathway_hartree == b.G_pathway_hartree
