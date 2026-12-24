"""Frozen atoms and the openconf TS sampler (v0.10.0, slice 03; R2, R7-R10, T10, T17).

Engine-free: only openconf, RDKit and numpy run.
"""

from pathlib import Path
from typing import get_args

import numpy as np
import openconf
import pytest
from our_structures import our_xyz
from pydantic import ValidationError

import eta_rxncat.conformers.ts_sampler as sampler
from eta_rxncat.conformers import (
    ConformerInputError,
    DedupCappedError,
    OpenconfError,
    OpenconfFailedError,
    OpenconfSettings,
    build_openconf_mol,
    frozen_atoms,
    search_from_pose,
    search_ts_samples,
    ts_openconf_settings,
)
from eta_rxncat.conformers import pairing as P
from eta_rxncat.conformers._rmsd import graph_permutations
from eta_rxncat.core import (
    TS_OPENCONF_PRESET,
    FrozenAtoms,
    MolecularState,
    OpenconfPreset,
    TSEnsembleOptions,
)
from eta_rxncat.mapping import perceive_bonds

DATA = Path(__file__).resolve().parents[2] / "e2e" / "data"


def read_xyz(path: Path) -> MolecularState:
    """Read a neutral singlet from an xyz file."""
    lines = path.read_text(encoding="utf-8").splitlines()
    rows = [line.split() for line in lines[2 : 2 + int(lines[0])]]
    return MolecularState(
        symbols=[r[0] for r in rows],
        coordinates=[[float(v) for v in r[1:4]] for r in rows],
        charge=0,
        spin_multiplicity=1,
    )


#: proline_N: ``N_Anti_12`` with the forming bond and core of the t5 plan's ``TS_proline_N``.
PROLINE = read_xyz(our_xyz("N_Anti_12"))
PROLINE_FORMING = [(8, 10)]
PROLINE_CORE = [6, 7, 8, 3, 4, 10, 11]
PROLINE_BONDS = [b for b in perceive_bonds(PROLINE) if tuple(sorted(b)) != (8, 10)]
PROLINE_FROZEN = frozen_atoms(
    len(PROLINE.symbols), PROLINE_FORMING, PROLINE_CORE, [], PROLINE_BONDS
)

#: The Cu hydrocupration TS; the forming bond is the migrating H79 to C81, the shell is frozen.
CU = read_xyz(DATA / "openconf_cu" / "hydrocupration_ts.xyz")
CU_BONDS = perceive_bonds(CU)
CU_FORMING = [(79, 81)]
CU_FROZEN = sorted({a for pair in CU_BONDS if 78 in pair for a in pair})

CU_PHOSPHINE = "CC(C)(C)P([Cu]Cl)(C(C)(C)C)C(C)(C)C"
"""CuCl(PtBu3), 43 atoms: a synthetic methyl-rich phosphine complex."""
CU_BIS_PHOSPHINE = "CC(C)(C)[P](C(C)(C)C)(C(C)(C)C)[Cu+][P](C(C)(C)C)(C(C)(C)C)C(C)(C)C"
"""Cu(PtBu3)2+, 81 atoms: more heavy-atom automorphisms than the cap."""


def test_frozen_atoms_name_every_reason() -> None:
    """R2: active, face closure and selectivity, each atom once, ascending."""
    found = frozen_atoms(len(PROLINE.symbols), PROLINE_FORMING, PROLINE_CORE, [0, 8], PROLINE_BONDS)
    assert found.indices == [0, 3, 4, 6, 7, 8, 9, 10, 11, 12]
    assert found.reasons[3] == ["active"]  # a core atom outside the face closure
    assert found.reasons[8] == ["active", "face_closure", "selectivity"]
    assert found.reasons[9] == ["face_closure"]
    assert found.reasons[0] == ["selectivity"]
    assert FrozenAtoms.model_validate_json(found.model_dump_json()) == found


@pytest.mark.parametrize(
    "forming, core, selectivity",
    [([(8, 99)], [], []), (PROLINE_FORMING, [99], []), (PROLINE_FORMING, [], [99])],
    ids=["forming", "core", "selectivity"],
)
def test_frozen_atoms_refuse_an_atom_out_of_range(
    forming: list[tuple[int, int]], core: list[int], selectivity: list[int]
) -> None:
    """An atom the molecule does not have is an input error."""
    with pytest.raises(ConformerInputError):
        frozen_atoms(len(PROLINE.symbols), forming, core, selectivity, PROLINE_BONDS)


@pytest.mark.parametrize(
    "indices, reasons",
    [
        ([1, 0], {0: ["active"], 1: ["active"]}),
        ([0], {1: ["active"]}),
        ([0], {0: ["selectivity", "active"]}),
        ([0], {0: []}),
    ],
    ids=["unordered", "mismatch", "reason_order", "no_reason"],
)
def test_the_frozen_contract_refuses_a_malformed_set(
    indices: list[int], reasons: dict[int, list[str]]
) -> None:
    """Ascending unique indices; reasons name exactly those, in the contract's order."""
    with pytest.raises(ValidationError):
        FrozenAtoms.model_validate({"indices": indices, "reasons": reasons})


@pytest.mark.parametrize(
    "change, code",
    [
        ({"sampler": "etkdg", "openconf_max_out": 3}, "openconf_option_with_etkdg"),
        ({"random_seed": 0}, "openconf_seed_not_positive"),
        ({"openconf_max_out": 9, "openconf_pool_max": 3}, "openconf_max_out_exceeds_pool"),
    ],
)
def test_the_options_refuse(change: dict[str, object], code: str) -> None:
    """R7: openconf keys need openconf, a seed of at least 1 and a large enough pool."""
    with pytest.raises(ValidationError, match=code):
        TSEnsembleOptions.model_validate(change)


def test_the_preset_names_are_openconfs() -> None:
    """The contract's preset names are exactly the installed openconf's."""
    assert get_args(OpenconfPreset) == get_args(openconf.ConformerPreset)


def test_a_metal_seed_defaults_max_out_to_the_pool() -> None:
    """R8: openconf's force-field cut removes nothing a plan did not ask for; a value wins."""
    options = TSEnsembleOptions(openconf_preset="transition_metal")
    assert ts_openconf_settings(options, False).config().max_out == 100
    assert ts_openconf_settings(options, True).config().max_out == 500
    explicit = options.model_copy(update={"openconf_max_out": 7})
    assert ts_openconf_settings(explicit, True).config().max_out == 7
    assert TSEnsembleOptions().openconf_preset == TS_OPENCONF_PRESET == "rapid"


def test_the_proline_search_keeps_the_frozen_atoms_before_any_reset() -> None:
    """The coordinates openconf returns already hold the frozen atoms byte for byte."""
    options = TSEnsembleOptions()
    found = search_from_pose(
        build_openconf_mol(PROLINE, PROLINE_BONDS),
        PROLINE_FROZEN.indices,
        ts_openconf_settings(options, False),
    )
    assert found.conformers
    start = np.asarray(PROLINE.coordinates)[PROLINE_FROZEN.indices]
    for conformer in found.conformers:
        assert conformer.coordinates[PROLINE_FROZEN.indices].tobytes() == start.tobytes()


def test_proline_openconf_starts_that_differ_by_a_free_rotor_merge_into_the_seed() -> None:
    """Requirement 5, rewritten for ADR-0098 (was: one ``openconf:`` sample survives the table).

    A start that differs from the seed only by the free methyl hydrogens (33, 34, 35) merges into
    it, once those leave the comparison (slice 11, decision 8); under the table it was 0.125 A or
    more away. On the old structure there were two starts, at RMSD 0.071 and 0.098 A, and both
    merged. On our N_Anti_12 (v0.10.7, slice 07, R30) there are three: ``openconf:0`` merges (0.077
    A, under D) and ``openconf:1`` and ``openconf:2`` differ from the seed by more and stay as
    samples. The limit D did not move.
    """
    options = TSEnsembleOptions()
    found = search_ts_samples(
        PROLINE, PROLINE_FROZEN.indices, PROLINE_FORMING, perceive_bonds(PROLINE), options
    )
    assert found.sampler_used == "openconf" and found.sampler_fallback_reason is None
    assert found.torsion_supplement == "diene_v1" and found.torsion_supplement_sha256
    assert found.truncated_by_ff_energy is False
    assert found.generated_before_truncation == 3
    assert [s.source for s in found.samples] == ["openconf:1", "openconf:2"]
    assert found.rmsd_heavy_atom_only is None and found.dedup is not None
    record = found.dedup
    assert (
        record.pairing.free_rotor_hydrogens == [33, 34, 35] and record.pairing.refused_rotors == []
    )
    assert [(m.kept, m.merged) for m in record.merges] == [("seed", "openconf:0")]
    for merge in record.merges:
        assert merge.rmsd_angstrom < options.pre_dedup_rmsd_angstrom
        assert merge.max_displacement_angstrom < P.DISPLACEMENT_MAX_ANGSTROM
        assert merge.in_gap_bool is False


#: A Diels-Alder TS ETKDG can embed (it embeds nothing for proline_N's fragment, as in v0.9.0).
DA = read_xyz(our_xyz("TS1a_n"))
DA_FORMING = [(1, 2), (3, 5)]
DA_BONDS = [b for b in perceive_bonds(DA) if tuple(sorted(b)) not in DA_FORMING]
DA_FROZEN = frozen_atoms(len(DA.symbols), DA_FORMING, range(6), [], DA_BONDS).indices


def test_etkdg_sampling_has_no_openconf_source() -> None:
    """``sampler: etkdg`` is v0.9.0's sampler: embeddings and perturbations only."""
    found = search_ts_samples(
        DA,
        DA_FROZEN,
        DA_FORMING,
        DA_BONDS,
        TSEnsembleOptions(sampler="etkdg", n_embed=3, n_perturb=3),
    )
    kinds = {s.source.split(":")[0] for s in found.samples}
    assert found.sampler_used == "etkdg" and kinds <= {"fragment_embed", "perturb"}
    assert "perturb" in kinds
    assert found.torsion_supplement is None and found.generated_before_truncation is None


def failing_search(monkeypatch: pytest.MonkeyPatch, code: str) -> None:
    """Make openconf's search raise ``code``."""

    def search(*args: object, **kwargs: object) -> None:
        raise OpenconfError(code, "forced")

    monkeypatch.setattr(sampler, "search_from_pose", search)


def test_an_organic_failure_falls_back_to_etkdg(monkeypatch: pytest.MonkeyPatch) -> None:
    """R10: the same options run v0.9.0's sampler, and the code is recorded."""
    options = TSEnsembleOptions(n_embed=3, n_perturb=3)
    arguments = (DA, DA_FROZEN, DA_FORMING, DA_BONDS)
    etkdg = search_ts_samples(*arguments, options.model_copy(update={"sampler": "etkdg"}))
    failing_search(monkeypatch, "openconf_no_conformers")
    found = search_ts_samples(*arguments, options)
    assert (found.sampler_used, found.sampler_fallback_reason) == (
        "etkdg_fallback",
        "openconf_no_conformers",
    )
    assert [(s.source, s.start_sha256) for s in found.samples] == [
        (s.source, s.start_sha256) for s in etkdg.samples
    ]


def test_a_metal_failure_stops(monkeypatch: pytest.MonkeyPatch) -> None:
    """R10b: a metal seed never falls back."""
    failing_search(monkeypatch, "openconf_sanitize_failed")
    with pytest.raises(OpenconfFailedError) as failure:
        search_ts_samples(CU, CU_FROZEN, CU_FORMING, CU_BONDS, TSEnsembleOptions())
    assert failure.value.reasons == ((0, "openconf_failed:openconf_sanitize_failed"),)


def test_a_host_fault_never_falls_back(monkeypatch: pytest.MonkeyPatch) -> None:
    """A version mismatch is not a sampling failure: it propagates."""
    failing_search(monkeypatch, "openconf_version_mismatch")
    with pytest.raises(OpenconfError) as failure:
        search_ts_samples(
            PROLINE, PROLINE_FROZEN.indices, PROLINE_FORMING, PROLINE_BONDS, TSEnsembleOptions()
        )
    assert failure.value.code == "openconf_version_mismatch"


def cu_options(**change: object) -> TSEnsembleOptions:
    """The Cu TS settings of slice 01's search."""
    values = {"openconf_preset": "transition_metal", "openconf_energy_window_kcal_mol": 100.0}
    return TSEnsembleOptions.model_validate({**values, **change})


def test_a_metal_ensemble_is_heavy_atom_and_records_the_truncation() -> None:
    """R8: an explicit ``max_out`` records what it cut (T10's heavy-atom flag is gone)."""
    full = search_ts_samples(CU, CU_FROZEN, CU_FORMING, CU_BONDS, cu_options())
    # ADR-0098: no heavy-only table; the pairing's own record says how it compared
    assert full.samples and full.rmsd_heavy_atom_only is None and full.dedup is not None
    assert full.truncated_by_ff_energy is False
    cut = search_ts_samples(CU, CU_FROZEN, CU_FORMING, CU_BONDS, cu_options(openconf_max_out=2))
    assert cut.truncated_by_ff_energy is True
    assert cut.generated_before_truncation == full.generated_before_truncation
    start = np.asarray(CU.coordinates)[CU_FROZEN]
    for sample in full.samples:
        assert np.asarray(sample.state.coordinates)[CU_FROZEN].tobytes() == start.tobytes()


def test_the_cu_ts_search_is_byte_equal_within_this_numpy() -> None:
    """PM2 (T17): two calls in one numpy fork give the same bytes."""
    mol = build_openconf_mol(CU, CU_BONDS)
    settings = OpenconfSettings(
        preset="transition_metal", random_seed=42, energy_window_kcal_mol=100.0
    )
    first = search_from_pose(mol, CU_FROZEN, settings)
    second = search_from_pose(mol, CU_FROZEN, settings)
    assert [c.coordinates.tobytes() for c in first.conformers] == [
        c.coordinates.tobytes() for c in second.conformers
    ]


def test_metal_dedup_suppresses_hydrogens() -> None:
    """T10: 43 atoms whose methyl rotors alone would pass the cap stay at 1296 automorphisms."""
    perms = graph_permutations(CU_PHOSPHINE, 100_000)
    assert perms.shape == (1296, 43)


def test_the_cap_is_reached_by_a_large_metal_complex() -> None:
    """R10: 81 atoms pass the cap on heavy atoms alone, as a typed refusal."""
    with pytest.raises(DedupCappedError, match="cap"):
        graph_permutations(CU_BIS_PHOSPHINE, 100_000)
