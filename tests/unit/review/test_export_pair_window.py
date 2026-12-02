"""The review export re-judges each TS with the same window table (v0.9.0 slice 08; H-1).

A fake C-N TS at 1.80 Angstrom exports ``TSIdentity.passed_bool == True``; the same Hessian with
the table entry removed exports ``False``. No per-template data path exists.
"""

from pathlib import Path

import pytest
from review_helpers import put, stub_record
from test_dispositions import ts_search

import eta_rxncat.core.ts_models as ts_models
from eta_rxncat.core import MolecularState
from eta_rxncat.review import RunData, RunRecord, export_run_data
from eta_rxncat.store import ArtifactStore, geometry_payload

ATOMIC_NUMBER = {"H": 1, "C": 6, "N": 7, "O": 8}
SPRING = [[0.0] * 6 for _ in range(6)]
SPRING[0][0] = SPRING[3][3] = -0.3
SPRING[0][3] = SPRING[3][0] = 0.3


def pair_state(first: str, second: str, distance: float) -> MolecularState:
    """A two-atom state at ``distance`` Angstrom."""
    return MolecularState(
        symbols=[first, second],
        coordinates=[[0.0, 0.0, 0.0], [distance, 0.0, 0.0]],
        charge=0,
        spin_multiplicity=2 if sum(ATOMIC_NUMBER[s] for s in (first, second)) % 2 else 1,
        active_atom_indices=[0, 1],
    )


def export_pair(tmp_path: Path, first: str, second: str, distance: float) -> RunData:
    """Export the stub record over a ``first``-``second`` TS whose forming bond is 0-1."""
    state = pair_state(first, second, distance)
    path = tmp_path / "pair.sqlite"
    put(
        path,
        {
            "ts": ("ts", ts_search(state)),
            "freq": (
                "freq",
                {
                    "energy_hartree": -1.1,
                    "hessian_hartree_per_bohr2": SPRING,
                    "hessian_method": "analytic",
                    "geometry": geometry_payload(state),
                },
            ),
        },
    )
    data = stub_record().model_dump(mode="json")
    for species in data["species"]:
        if species["species_id"] == "ts":
            species["state"] = state.model_dump()
    with ArtifactStore(path) as store:
        return export_run_data(RunRecord.model_validate(data), store)


def identity_of(data: RunData):  # type: ignore[no-untyped-def]
    """The first sample's TS identity."""
    identity = data.candidates[0].sample_dispositions[0].identity
    assert identity is not None
    return identity


def test_a_c_n_ts_at_1_80_exports_as_passing(tmp_path: Path) -> None:
    """The export applies the table: 1.80 A passes for C-N."""
    identity = identity_of(export_pair(tmp_path, "C", "N", 1.80))
    assert identity.passed_bool is True
    assert identity.reason_codes == []
    assert identity.forming_distances[0].distance_angstrom == pytest.approx(1.80)


def test_a_c_o_ts_at_1_68_exports_as_passing(tmp_path: Path) -> None:
    """C-O is in the table too."""
    assert identity_of(export_pair(tmp_path, "C", "O", 1.68)).passed_bool is True


def test_the_same_hessian_without_the_table_entry_exports_as_failing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With the table emptied the 1.90 A global minimum rejects the same TS."""
    monkeypatch.setattr(ts_models, "FORMING_DISTANCE_WINDOWS_ANGSTROM", {})
    identity = identity_of(export_pair(tmp_path, "C", "N", 1.80))
    assert identity.passed_bool is False
    assert identity.reason_codes == ["forming_distance_out_of_window"]


def test_a_c_c_ts_at_1_80_still_exports_as_failing(tmp_path: Path) -> None:
    """C-C has no entry, so the export keeps rejecting it."""
    identity = identity_of(export_pair(tmp_path, "C", "C", 1.80))
    assert identity.passed_bool is False
    assert identity.reason_codes == ["forming_distance_out_of_window"]
