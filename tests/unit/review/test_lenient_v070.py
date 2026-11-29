"""The shipped v0.7.0 lenient reader loads a v0.8.0 document with every new code (R27).

The reader is ``review/run_data.py`` at tag ``v0.7.0``, read from git: the shipped code, not a
copy that could drift.
"""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from review_helpers import put, stub_record

from eta_rxncat.review import RunData, canonical_run_data_json, export_run_data
from eta_rxncat.store import ArtifactStore

ROOT = Path(__file__).parents[3]
STALL = "pre_relax_failed:OptimizerStallError"
BINDER_CODES = [
    "duplicate_level:low",
    "duplicate_cycle:c",
    "duplicate_binding:R",
    "binding_atom_order_mismatch:R:t1:0",
    "charged_run_not_supported_v080:R",
    "composition_mismatch:c:overall",
    "reactant_priority_after_ts:TS:R",
    "unknown_level:high",
    "unbound_node:R",
    "ts_binding_missing_rank1:TS",
    "cycle_not_alternating:c",
    "cycle_unknown_node:c:X",
]
ANALYZER_CODES = [
    "missing_state:R",
    "non_finite_result:c",
    "composition_mismatch:c:I@2",
    "not_exergonic",
    "off_cycle_sink_not_comparable:S",
    "off_cycle_sink_below_tdi:S",
]
NEW_CODES = [
    STALL,
    "optimizer_stall",
    "graft_pre_relax_stall",
    "optimizer_worker_died",
    "geometric_other:LinAlgError",
    *BINDER_CODES,
    *ANALYZER_CODES,
    "no_valid_member:endo",
]


@pytest.fixture(scope="module")
def reader(tmp_path_factory: pytest.TempPathFactory) -> ModuleType:
    """The v0.7.0 ``run_data`` module, imported from the tag's source."""
    source = subprocess.run(
        ["git", "show", "v0.7.0:src/eta_rxncat/review/run_data.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    path = tmp_path_factory.mktemp("v070") / "run_data_v070.py"
    path.write_text(source, encoding="utf-8")
    spec = importlib.util.spec_from_file_location("run_data_v070", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def cycle(index: int, reason: str | None, notes: list[str]) -> dict[str, Any]:
    """A cycle entry; a ``missing_state`` refusal has a null reaction free energy."""
    early = reason is not None and reason.startswith("missing_state")
    return {
        "cycle_id": f"c{index}",
        "energy_level_id": "low",
        "temperature_k": 298.15,
        "delta_g_rxn_kcal_mol": None if early else -5.0,
        "g_rel_kcal_mol_by_state": {} if early else {"I": 0.0, "T": 10.0},
        "energetic_span_kcal_mol": None,
        "tdi_node_id": None,
        "tdts_node_id": None,
        "tdts_before_tdi_bool": None,
        "tof_span_per_s": None,
        "tof_sos_per_s": None,
        "x_tof_by_state": {},
        "refused_reason": reason,
        "notes_codes": notes,
    }


def new_document(tmp_path: Path) -> dict[str, Any]:
    """A v0.8.0 document: the stub export with the three sections and every new code in it."""
    path = tmp_path / "stub.sqlite"
    put(path, {})
    with ArtifactStore(path) as store:
        base = export_run_data(stub_record(), store)
    data: dict[str, Any] = json.loads(canonical_run_data_json(base))
    candidate = data["candidates"][0]
    candidate["fallback_attempts"].append(
        {"template_id": "t3", "rank": 3, "outcome": "stopped", "reason_code": NEW_CODES[2]}
    )
    candidate["stop_reason_code"] = "stopped:optimizer_worker_died"
    candidate["sample_dispositions"][0]["reason_code"] = STALL
    candidate["graft_refusals"][0]["reason_code"] = "geometric_other:LinAlgError"
    species_id = data["species"][0]["species_id"]
    data["trajectories"].append(
        {
            "status": "missing",
            "trajectory_id": "pre_relax:stalled",
            "kind": "pre_relax",
            "species_id": species_id,
            "label": "stalled",
            "stage_key": "e" * 64,
            "missing_reason": STALL,
        }
    )
    data["network"] = {
        "nodes": [
            {
                "id": "R",
                "kind": "reactant",
                "tier": 1,
                "pathway": None,
                "status": "computed",
                "template_id_used": "t1",
                "g_hartree_by_level": {"low": -1.0},
            }
        ],
        "edges": [],
        "tiers": [{"tier": 1, "node_ids": ["R"]}],
        "pruning": [
            {
                "rule_id": "gap",
                "pathways": ["endo", "exo"],
                "ddG_dagger_kcal_mol": None,
                "signed_ddG_dagger_kcal_mol": {},
                "threshold_kcal_mol": 1.5,
                "pruned_node_ids": [],
                "reason_code": "no_valid_member:endo",
            }
        ],
    }
    refusals = [c for c in ANALYZER_CODES if not c.startswith("off_cycle")]
    cycles = [cycle(i, code, []) for i, code in enumerate(refusals)]
    cycles.append(cycle(len(cycles), None, [*ANALYZER_CODES[4:], *BINDER_CODES]))
    data["cycles"] = cycles
    stall_codes = [STALL, "optimizer_stall", "graft_pre_relax_stall", "optimizer_worker_died"]
    data["run_summary"] = {
        "task_counts": {"computed": 1},
        "rows_created": 1,
        "cache_hits": 0,
        "engine_calls": 1,
        "inert_pruning_rule_ids": [],
        "stalls": [
            {
                "node_id": "R",
                "template_id": "t1",
                "level_id": "low",
                "stage_kind": "geometry_opt",
                "sample_index": i,
                "code": code,
                "budget_kind": None,
                "budget_s": None,
                "last_gap_s": None,
            }
            for i, code in enumerate([*stall_codes, "geometric_other:LinAlgError"])
        ],
    }
    return data


def test_every_new_code_is_in_the_document(tmp_path: Path) -> None:
    """The writer accepts the document, and it holds every code of the list."""
    document = RunData.model_validate(new_document(tmp_path))
    text = canonical_run_data_json(document).decode("ascii")
    assert [c for c in NEW_CODES if f'"{c}"' not in text and c not in text] == []
    assert document.cycles is not None
    assert document.cycles[0].delta_g_rxn_kcal_mol is None


def test_the_v070_reader_loads_the_v080_document(reader: ModuleType, tmp_path: Path) -> None:
    """Requirement 3: the shipped reader ignores the new keys and keeps the codes it knows."""
    assert "network" not in reader.RunData.model_fields
    encoded = canonical_run_data_json(RunData.model_validate(new_document(tmp_path)))
    for section in (b'"network"', b'"cycles"', b'"run_summary"', b'"missing_reason"'):
        assert section in encoded
    loaded = reader.read_run_data(encoded)
    assert loaded.schema_version == 1
    candidate = loaded.candidates[0]
    assert candidate.sample_dispositions[0].reason_code == STALL
    assert candidate.stop_reason_code == "stopped:optimizer_worker_died"
    assert candidate.graft_refusals[0].reason_code == "geometric_other:LinAlgError"
    assert [t.status for t in loaded.trajectories].count("missing") >= 1
    assert not hasattr(loaded, "network")


def test_a_null_reaction_free_energy_needs_a_refusal(tmp_path: Path) -> None:
    """R53: ``delta_g_rxn_kcal_mol`` is null only with a ``refused_reason``."""
    data = new_document(tmp_path)
    data["cycles"][0]["refused_reason"] = None
    with pytest.raises(ValueError, match="refused_reason"):
        RunData.model_validate(data)
