"""Documents for the bundle tests: the stub export, edited to carry chosen imaginary counts."""

from pathlib import Path
from typing import Any

from review_helpers import HOSTILE, put, stub_record

from eta_rxncat.review import RunData, export_run_data
from eta_rxncat.store import ArtifactStore


def exported(tmp_path: Path, label: str = "endo TS", entry_id: str = "ethyl") -> RunData:
    """Return the ``RunData`` of the stub run (one TS frequency with one imaginary mode)."""
    path = tmp_path / "stub.sqlite"
    if not path.exists():
        put(path, {})
    with ArtifactStore(path) as store:
        return export_run_data(stub_record(label, entry_id), store)


def with_network(run_data: RunData, node_id: str = "TS1") -> RunData:
    """Return ``run_data`` with a three-node network and one cycle over them."""
    data: dict[str, Any] = run_data.model_dump(mode="json")
    nodes = [
        ("R", "reactant", 1, None, "computed", {"low": -1.25}),
        (node_id, "transition_state", 1, node_id, "computed", {"high": -1.5, "low": -1.0}),
        ("P", "product", 2, "endo", "pruned", {}),
    ]
    data["network"] = {
        "nodes": [
            {
                "id": i,
                "kind": kind,
                "tier": tier,
                "pathway": pathway,
                "status": status,
                "template_id_used": "t1" if status == "computed" else None,
                "g_hartree_by_level": energies,
            }
            for i, kind, tier, pathway, status, energies in nodes
        ],
        "edges": [{"source": "R", "target": node_id}, {"source": node_id, "target": "P"}],
        "tiers": [{"tier": 1, "node_ids": ["R", node_id]}, {"tier": 2, "node_ids": ["P"]}],
        "pruning": [],
    }
    data["cycles"] = [
        {
            "cycle_id": "main",
            "energy_level_id": "low",
            "temperature_k": 298.15,
            "delta_g_rxn_kcal_mol": -3.0,
            "g_rel_kcal_mol_by_state": {"R": 0.0, node_id: 12.5},
            "energetic_span_kcal_mol": 12.5,
            "tdi_node_id": "R",
            "tdts_node_id": node_id,
            "tdts_before_tdi_bool": False,
            "tof_span_per_s": 0.0125,
            "tof_sos_per_s": 0.012,
            "x_tof_by_state": {"R": 0.25, node_id: 1.0},
            "refused_reason": None,
            "notes_codes": [],
            "state_keys": [node_id, "R"],
        }
    ]
    return RunData.model_validate(data)


def hostile(tmp_path: Path) -> RunData:
    """Return the stub document with hostile species, entry and provenance strings."""
    data = exported(tmp_path, label=HOSTILE, entry_id=HOSTILE).model_dump(mode="json")
    data["provenance"]["store_file_name"] = "<!--    -->.sqlite"
    return RunData.model_validate(data)


def with_modes(run_data: RunData, ts: int, minimum: int | None = None) -> RunData:
    """Return ``run_data`` whose TS frequency has ``ts`` imaginary modes.

    With ``minimum``, a copy of that frequency, with ``minimum`` imaginary modes, is added as the
    endpoint (minimum) frequency of the candidate.
    """
    data: dict[str, Any] = run_data.model_dump(mode="json")
    (entry,) = [f for f in data["frequencies"] if f["status"] == "completed"]

    def modes(item: dict[str, Any], n: int) -> None:
        item["frequencies_cm1"] = [-500.0 - k for k in range(n)] + [10.0, 1200.0]
        item["n_imaginary"] = n
        item["imaginary_modes"] = [
            {"frequency_cm1": -500.0 - k, "displacements_angstrom": [[0.0, 0.0, 0.0]] * 2}
            for k in range(n)
        ]

    modes(entry, ts)
    if minimum is not None:
        copy = {**entry, "frequency_id": "frequency:minimum"}
        modes(copy, minimum)
        data["frequencies"].append(copy)
        data["candidates"][0]["endpoint_frequency_ids"] = ["frequency:minimum"]
    return RunData.model_validate(data)
