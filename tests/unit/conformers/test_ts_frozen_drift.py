"""Frozen drift, CREST start energies and the v0.10.4 option keys (slice 05, R14-R16).

Engine-free: the proline fixture of ``tests/data/crest`` with a synthetic CREST block, the way
``test_crest_wiring`` builds one. Each guard has a test that fails under its named mutation:

* the drift check moved after ``crest_check`` -> ``test_the_drift_is_judged_before_the_bond_check``;
* the option on by default -> ``test_every_new_option_is_omitted_from_a_default_dump``.
"""

import json

import numpy as np
import pytest
from numpy.typing import NDArray
from pydantic import ValidationError
from test_crest_wiring import FIXTURES, graph, moved, read_seed

from eta_rxncat.conformers import ConformerInputError, place_and_reset, search_ts_samples
from eta_rxncat.core import MolecularState, TSEnsembleOptions
from eta_rxncat.engines.units import HARTREE_KCAL_MOL

SEED = read_seed(FIXTURES["proline_N"][0])
FROZEN = FIXTURES["proline_N"][2]
FORMING = FIXTURES["proline_N"][3]
SHIFTS = (0.0, 0.3, 0.9)
"""How far each synthetic CREST conformer moves its first frozen atom, in Angstrom."""


def block() -> list[list[list[float]]]:
    """Three conformers: one frozen atom displaced by ``SHIFTS[k]`` and one mobile atom by 1.5 A.

    Each moves a different mobile atom, so the pre-dedup keeps all of them.
    """
    xyz = np.asarray(SEED.coordinates)
    frozen = sorted(FROZEN)
    mobile = [i for i in range(len(xyz)) if i not in frozen]
    conformers: list[NDArray[np.float64]] = []
    for k, shift in enumerate(SHIFTS):
        coords = xyz.copy()
        coords[frozen[0]] += np.array([shift, 0.0, 0.0])
        coords[mobile[k]] += np.array([0.0, 1.5, 0.0])
        conformers.append(moved(coords))
    return [c.tolist() for c in conformers]


def drifts() -> list[float]:
    """The drift ``place_and_reset`` measures for each conformer."""
    _, found = place_and_reset(block(), SEED, FROZEN)
    return [float(d) for d in found]


def options(**given: object) -> TSEnsembleOptions:
    """CREST options with ``given`` keys."""
    return TSEnsembleOptions.model_validate({"sampler": "crest", **given})


def test_the_synthetic_drifts_straddle_the_ceiling() -> None:
    """The fixture is a fixture: increasing drifts, the middle one below and the last above 0.2."""
    found = drifts()
    assert found == sorted(found) and found[0] < 1e-6 and found[1] < 0.2 < found[2]


def test_a_start_over_the_ceiling_is_refused_and_counted_and_every_drift_recorded() -> None:
    """R14: refused as ``frozen_drift``; the drift of every start is on the record."""
    checked: list[int] = []

    def check(state: MolecularState) -> None:
        checked.append(len(checked))
        return None

    found = search_ts_samples(
        SEED,
        FROZEN,
        FORMING,
        graph(SEED, FORMING),
        options(frozen_drift_max_angstrom=0.2),
        crest_block=block(),
        crest_check=check,
    )
    assert found.crest_excluded_frozen_drift == 1
    assert found.crest_start_drifts_angstrom == pytest.approx(tuple(drifts()), abs=1e-12)
    assert [s.source for s in found.samples] == ["crest:0", "crest:1"]
    assert len(checked) == 2  # the refused start never reached the check


def test_the_drift_is_judged_before_the_bond_check() -> None:
    """R14: a start CREST displaced is ``frozen_drift`` even if its bonds also changed.

    Mutation: the drift test after ``crest_check`` counts it as ``bond_changed`` here.
    """
    found = search_ts_samples(
        SEED,
        FROZEN,
        FORMING,
        graph(SEED, FORMING),
        options(frozen_drift_max_angstrom=0.2),
        crest_block=block(),
        crest_check=lambda state: "bond_changed",
    )
    assert found.crest_excluded_frozen_drift == 1
    assert found.crest_excluded_bond_changed == 2
    assert found.samples == ()


def test_the_check_cannot_refuse_frozen_drift() -> None:
    """The reason belongs to the sampler; a caller's check returning it is a programming error."""
    with pytest.raises(ConformerInputError, match="frozen_drift"):
        search_ts_samples(
            SEED,
            FROZEN,
            FORMING,
            graph(SEED, FORMING),
            options(),
            crest_block=block(),
            crest_check=lambda state: "frozen_drift",
        )


def test_without_the_ceiling_nothing_is_refused_and_nothing_extra_is_recorded() -> None:
    """The default is off: every start reaches the check, and no drift list or count appears."""
    found = search_ts_samples(
        SEED,
        FROZEN,
        FORMING,
        graph(SEED, FORMING),
        options(),
        crest_block=block(),
        crest_check=lambda state: None,
    )
    assert found.crest_excluded_frozen_drift is None and found.crest_start_drifts_angstrom is None
    assert [s.source for s in found.samples] == ["crest:0", "crest:1", "crest:2"]


def test_each_sample_carries_its_energy_relative_to_the_blocks_lowest() -> None:
    """R16: kcal/mol relative to the lowest of the whole block, including a refused start's."""
    energies = [-10.002, -10.000, -10.004]  # the refused-by-nothing block; the lowest is crest:2
    found = search_ts_samples(
        SEED,
        FROZEN,
        FORMING,
        graph(SEED, FORMING),
        options(),
        crest_block=block(),
        crest_check=lambda state: None,
        crest_energies_hartree=energies,
    )
    expected = [(e - min(energies)) * HARTREE_KCAL_MOL for e in energies]
    assert found.crest_start_energies_rel_kcal_mol == pytest.approx(tuple(expected), abs=1e-9)
    by_source = {s.source: s.sampling_energy_rel_kcal_mol for s in found.samples}
    assert by_source == pytest.approx(dict(zip(["crest:0", "crest:1", "crest:2"], expected)))
    assert min(expected) == 0.0 and all(e >= 0 for e in expected)


def test_a_wrong_number_of_energies_is_refused() -> None:
    """One energy per CREST conformer, or the block is refused."""
    with pytest.raises(ConformerInputError, match="energies"):
        search_ts_samples(
            SEED,
            FROZEN,
            FORMING,
            graph(SEED, FORMING),
            options(),
            crest_block=block(),
            crest_check=lambda state: None,
            crest_energies_hartree=[-1.0],
        )


def test_the_energies_leave_the_samples_geometry_and_order_unchanged() -> None:
    """Provenance only: the same starts, in the same order, with or without the energies."""
    args = (SEED, FROZEN, FORMING, graph(SEED, FORMING), options())
    plain = search_ts_samples(*args, crest_block=block(), crest_check=lambda s: None)
    with_energy = search_ts_samples(
        *args,
        crest_block=block(),
        crest_check=lambda s: None,
        crest_energies_hartree=[-1.0, -2.0, -3.0],
    )
    assert [(s.source, s.start_sha256) for s in plain.samples] == [
        (s.source, s.start_sha256) for s in with_energy.samples
    ]
    assert all(s.sampling_energy_rel_kcal_mol is None for s in plain.samples)


def test_every_new_option_is_omitted_from_a_default_dump() -> None:
    """The four v0.10.4 keys never appear while ``None``: a shipped plan keeps its bytes.

    Mutation: any of them with a non-``None`` default appears here.
    """
    dumped = TSEnsembleOptions().model_dump(mode="json")
    new = (
        "frozen_drift_max_angstrom",
        "crest_energy_window_kcal_mol",
        "crest_window_basis_kcal_mol",
        "crest_window_margin_kcal_mol",
    )
    assert not set(new) & set(dumped)
    full = options(
        frozen_drift_max_angstrom=0.5,
        crest_energy_window_kcal_mol=8.7,
        crest_window_basis_kcal_mol=6.72,
        crest_window_margin_kcal_mol=2.0,
    ).model_dump(mode="json")
    assert set(new) <= set(full) and full["crest_energy_window_kcal_mol"] == 8.7
    assert json.loads(json.dumps(full)) == full


def test_the_new_options_need_crest_and_a_positive_number() -> None:
    """``crest_*`` keys are refused with another sampler; the drift ceiling names its own code."""
    with pytest.raises(ValidationError, match="crest_option_without_crest"):
        TSEnsembleOptions(crest_energy_window_kcal_mol=8.7)
    with pytest.raises(ValidationError, match="frozen_drift_without_crest"):
        TSEnsembleOptions(frozen_drift_max_angstrom=0.5)
    for key in ("frozen_drift_max_angstrom", "crest_energy_window_kcal_mol"):
        with pytest.raises(ValidationError):
            options(**{key: 0.0})
    assert options(frozen_drift_max_angstrom=0.5).ensemble_records_bool
    assert options(crest_energy_window_kcal_mol=8.7).ensemble_records_bool
    assert not options().ensemble_records_bool
