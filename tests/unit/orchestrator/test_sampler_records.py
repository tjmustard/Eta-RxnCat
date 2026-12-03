"""``sampler_used`` from the species runner to the record, RunData, bundle and summary (v0.10.0).

Slice 02, requirements 3 and 4 (mission R4c, R10b). Toy plans on ``test_scheduler``'s fake engine;
the species runner runs the real conformer search.
"""

import csv
import importlib
import io
import json
import sqlite3
from pathlib import Path
from typing import Any

import pytest
from orchestrator_helpers import uff_recipe
from test_no_embedding_plan import species_plan
from test_scheduler import (
    run,
    stubs,  # noqa: F401  (an autouse fixture)
    toy_plan,
)

from eta_rxncat.conformers import (
    ConformerOptions,
    EnsembleEmptyError,
    OpenconfError,
    OpenconfFailedError,
)
from eta_rxncat.conformers.openconf_sampler import DIENE_V1_SHA256
from eta_rxncat.core import SchedulerRun
from eta_rxncat.orchestrator import SpeciesSpec, run_species
from eta_rxncat.orchestrator.reporting import RunPair, csv_text, plan_digest, summarize
from eta_rxncat.orchestrator.scheduler import canonical_json
from eta_rxncat.review import (
    RunData,
    canonical_run_data_json,
    export_scheduler_run,
    write_review_bundle,
)
from eta_rxncat.store import ArtifactStore

generate_module = importlib.import_module("eta_rxncat.conformers.generate")
species_module = importlib.import_module("eta_rxncat.orchestrator.species")
FAILED = "openconf_failed:openconf_sanitize_failed"


def failing_openconf(monkeypatch: pytest.MonkeyPatch) -> None:
    """The adapter's search raises a forced sanitize failure."""

    def search(*args: Any, **kwargs: Any) -> Any:
        raise OpenconfError("openconf_sanitize_failed", "forced")

    monkeypatch.setattr(generate_module, "search_minimum", search)


def stored_pool(path: Path, key: str) -> dict[str, Any]:
    """The ``conformer_search`` payload under ``key``."""
    with sqlite3.connect(path) as conn:
        columns = [c[1] for c in conn.execute("PRAGMA table_info(stage_artifacts)")]
        column = next(c for c in columns if "payload" in c)
        (text,) = conn.execute(
            f"SELECT {column} FROM stage_artifacts WHERE key = ?",  # noqa: S608
            (key,),
        ).fetchone()
    payload = json.loads(text)
    assert isinstance(payload, dict)
    return payload


def species_run(tmp_path: Path, name: str, options: ConformerOptions) -> tuple[Any, dict[str, Any]]:
    """Run n-butane on UFF; return the result and its ``conformer_search`` payload."""
    path = tmp_path / f"{name}.sqlite"
    spec = SpeciesSpec("n_butane", "CCCC", 0, 1, options)
    with ArtifactStore(path) as store:
        result = run_species(spec, uff_recipe(), store)
    return result, stored_pool(path, result.keys["conformer_search"][0])


def test_the_result_and_payload_state_openconf(tmp_path: Path) -> None:
    """A new result always states its sampler, and openconf states its supplement."""
    result, payload = species_run(tmp_path, "openconf", ConformerOptions())
    expected = {
        "sampler_used": "openconf",
        "torsion_supplement": "diene_v1",
        "torsion_supplement_sha256": DIENE_V1_SHA256,
    }
    assert {k: v for k, v in payload.items() if k.startswith(("sampler", "torsion"))} == expected
    assert result.sampler_used == "openconf" and result.sampler_fallback_reason is None
    assert result.torsion_supplement_sha256 == DIENE_V1_SHA256


def test_the_etkdg_and_fallback_keys_never_collide(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Three paths of one species give three ``conformer_search`` keys."""
    openconf, _ = species_run(tmp_path, "openconf", ConformerOptions(n_embed=4))
    etkdg, etkdg_payload = species_run(
        tmp_path, "etkdg", ConformerOptions(sampler="etkdg", n_embed=4)
    )
    failing_openconf(monkeypatch)
    fallback, payload = species_run(tmp_path, "fallback", ConformerOptions(n_embed=4))
    keys = {r.keys["conformer_search"][0] for r in (openconf, etkdg, fallback)}
    assert len(keys) == 3
    assert etkdg_payload["sampler_used"] == "etkdg"
    assert "torsion_supplement" not in etkdg_payload
    assert payload["sampler_used"] == "etkdg_fallback"
    assert payload["sampler_fallback_reason"] == "openconf_sanitize_failed"
    assert fallback.sampler_used == "etkdg_fallback"
    assert fallback.sampler_fallback_reason == "openconf_sanitize_failed"


def test_a_metal_species_run_fails_with_the_code(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No engine is called and no ETKDG pool is made."""
    failing_openconf(monkeypatch)
    spec = SpeciesSpec("zncl2", "[Cl][Zn][Cl]", 0, 1)
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        with pytest.raises(EnsembleEmptyError) as failure:
            run_species(spec, uff_recipe(), store)
    assert failure.value.reasons == ((0, FAILED),)


def test_a_metal_failure_fails_the_node_and_the_plan_continues(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The node fails with ``openconf_failed:<code>``; no other template is tried.

    It is not the template's fault, so the scheduler records it as ``stopped`` with the reason
    ``stopped:openconf_failed:<code>``.
    """
    real = species_module.generate

    def generate(*args: Any, **kwargs: Any) -> Any:
        if kwargs["options"].n_embed == 2:
            raise OpenconfFailedError("openconf_sanitize_failed")
        return real(*args, **kwargs)

    monkeypatch.setattr(species_module, "generate", generate)
    record = run(species_plan("Dn", 2, 1), tmp_path / "s.sqlite")
    node = record.nodes["Dn"]
    assert (node.status, node.reason_code) == ("stopped", f"stopped:{FAILED}")
    assert node.fallback is not None
    assert [a.template_id for a in node.fallback.attempts] == ["t1"]
    for node_id in ("R", "TSn", "TSx"):
        assert record.nodes[node_id].status == "computed"
    path = tmp_path / "scheduler_run.json"
    path.write_bytes(canonical_json(record.model_dump(mode="json")))
    assert SchedulerRun.model_validate_json(path.read_bytes()) == record


@pytest.mark.parametrize("forced", [False, True])
def test_record_run_data_bundle_and_summary_state_the_sampler(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, forced: bool
) -> None:
    """One fake-engine run, all four places (requirement 3)."""
    if forced:
        failing_openconf(monkeypatch)
    used = "etkdg_fallback" if forced else "openconf"
    reason = "openconf_sanitize_failed" if forced else None
    plan = toy_plan(exo=("seed",))
    path = tmp_path / "s.sqlite"
    record = run(plan, path)
    assert record.species_conformers
    for conformers in record.species_conformers:
        assert (conformers.sampler_used, conformers.sampler_fallback_reason) == (used, reason)

    with ArtifactStore(path) as store:
        data = export_scheduler_run(record, plan, store)
    assert data.conformers
    assert {(c.sampler_used, c.sampler_fallback_reason) for c in data.conformers} == {
        (used, reason)
    }
    text = canonical_run_data_json(data)
    assert canonical_run_data_json(RunData.model_validate_json(text)) == text

    page = (write_review_bundle(data, tmp_path / "bundle") / "index.html").read_text()
    assert "<th>Sampler</th>" in page and "<th>Fallback reason</th>" in page
    assert f"<td>{used}</td>" in page

    report = summarize([RunPair(record, plan, "0" * 64)])
    rows = list(csv.DictReader(io.StringIO(csv_text(report, "samplers"))))
    assert list(rows[0]) == [
        "plan_sha256",
        "node_id",
        "level_id",
        "kind",
        "sampler_used",
        "sampler_fallback_reason",
    ]
    species_rows = [r for r in rows if r["kind"] == "species"]
    assert len(species_rows) == len(record.species_conformers)
    assert {(r["sampler_used"], r["sampler_fallback_reason"]) for r in species_rows} == {
        (used, reason or "")
    }
    ts_rows = [r for r in rows if r["kind"] == "ts"]  # the plan's TS ensembles: openconf
    assert {(r["node_id"], r["sampler_used"]) for r in ts_rows} == {
        ("TSn", "openconf"),
        ("TSx", "openconf"),
    }
    assert {r["plan_sha256"] for r in rows} == {plan_digest(plan)}
    assert report.model_dump(mode="json")["runs"][0]["samplers"] == report.runs[0].samplers
    assert report.csv_columns["samplers"] == list(rows[0])


def test_a_record_without_the_sampler_reads_etkdg_in_every_view(tmp_path: Path) -> None:
    """A v0.9.0-shaped record exports and summarizes as ETKDG."""
    plan = toy_plan(exo=("seed",))
    path = tmp_path / "s.sqlite"
    record = run(plan, path)
    legacy_ts = {
        name: None
        for name in (
            "sampler_used",
            "sampler_fallback_reason",
            "torsion_supplement",
            "torsion_supplement_sha256",
            "generated_before_truncation",
            "truncated_by_ff_energy",
            "rmsd_heavy_atom_only",
        )
    }
    legacy = record.model_copy(
        update={
            "ts_units": [
                u.model_copy(
                    update={
                        "ensemble": u.ensemble.model_copy(update=legacy_ts) if u.ensemble else None
                    }
                )
                for u in record.ts_units
            ],
            "species_conformers": [
                c.model_copy(
                    update={
                        "sampler_used": None,
                        "torsion_supplement": None,
                        "torsion_supplement_sha256": None,
                    }
                )
                for c in record.species_conformers
            ],
        }
    )
    assert "sampler_used" not in legacy.model_dump_json()
    with ArtifactStore(path) as store:
        data = export_scheduler_run(legacy, plan, store)
    assert {c.sampler_used for c in data.conformers or []} == {"etkdg"}
    report = summarize([RunPair(legacy, plan, "0" * 64)])
    assert {row["sampler_used"] for row in report.runs[0].samplers} == {"etkdg"}
