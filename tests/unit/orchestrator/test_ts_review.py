"""The TS review step on fake-engine records (v0.10.0, mission R13b, T16; slice 04, requirement 6).

The toy plan's TS nodes run on ``test_scheduler``'s fake engine, whose stored Hessian has the
frequencies of ``ONE_IMAGINARY``: exactly one known negative mode.
"""

import json
import sqlite3
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from test_scheduler import (
    run,
    stubs,  # noqa: F401  (an autouse fixture)
    toy_plan,
)
from test_ts_ensemble import FORMING
from test_ts_runner import ONE_IMAGINARY

from eta_rxncat.core import SchedulerRun

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "e2e"))

import five_tier as ft  # noqa: E402


@pytest.fixture
def toy(tmp_path: Path) -> tuple[Any, SchedulerRun, Path]:
    """A toy run: its plan, record and store."""
    plan = toy_plan(exo=("seed",))
    store = tmp_path / "s.sqlite"
    return plan, run(plan, store), store


def distance(xyz: np.ndarray, i: int, j: int) -> float:
    """The distance of atoms ``i`` and ``j``."""
    return float(np.linalg.norm(xyz[i] - xyz[j]))


def read_xyz(path: Path) -> np.ndarray:
    """The coordinates of an xyz file."""
    lines = path.read_text().splitlines()
    assert int(lines[0]) == len(lines) - 2
    return np.array([[float(x) for x in line.split()[1:]] for line in lines[2:]])


def test_every_gated_ts_gets_a_row_and_its_files(
    tmp_path: Path, toy: tuple[Any, SchedulerRun, Path]
) -> None:
    """The frequency, the pair distances at the TS and both ends, and the two files."""
    plan, record, store = toy
    out = tmp_path / "run"
    entries = ft.ts_review(out, plan, record, store)
    assert entries == json.loads((out / "ts_review.json").read_text())
    members = sum(len(u.ensemble.members) for u in record.ts_units if u.ensemble)
    assert len(entries) == members > 0
    assert len({e["ts_id"] for e in entries}) == members

    forming = sorted(tuple(sorted(p)) for p in FORMING)
    for entry in entries:
        assert entry["status"] == "ok"
        assert entry["bundle_id"] is not None
        assert entry["identity_rule"] == "exact" and entry["h_relabel"] == []
        assert entry["tj_verdict"] == "" and entry["tj_note"] == ""
        assert entry["n_imaginary"] == 1
        assert entry["imaginary_frequency_cm1"] == pytest.approx(min(ONE_IMAGINARY), rel=1e-6)

        mode = json.loads((out / entry["mode_file"]).read_text())
        xyz = np.array(mode["coordinates_angstrom"])
        vector = np.array(mode["imaginary_mode_max_atom_normalised"])
        assert np.linalg.norm(vector, axis=1).max() == pytest.approx(1.0)
        assert len(mode["frequencies_cm1"]) > 1
        assert np.allclose(read_xyz(out / entry["xyz"]), xyz, atol=1e-6)

        named = [(p["i"], p["j"]) for p in entry["pairs"] if p["role"] == "forming"]
        assert named == forming
        others = [p for p in entry["pairs"] if p["role"] == "other"]
        assert len(others) == 3
        assert all(p["d_ts_angstrom"] <= 3.0 for p in others)
        changes = [abs(p["d_plus_angstrom"] - p["d_minus_angstrom"]) for p in others]
        assert changes == sorted(changes, reverse=True)
        for pair in entry["pairs"]:
            i, j = pair["i"], pair["j"]
            assert pair["d_ts_angstrom"] == pytest.approx(distance(xyz, i, j))
            assert pair["d_plus_angstrom"] == pytest.approx(distance(xyz + 0.05 * vector, i, j))
            assert pair["d_minus_angstrom"] == pytest.approx(distance(xyz - 0.05 * vector, i, j))


def test_a_missing_hessian_is_listed_never_skipped(
    tmp_path: Path, toy: tuple[Any, SchedulerRun, Path]
) -> None:
    """The row stays, with ``mode_unavailable`` and no files."""
    plan, record, store = toy
    unit = next(u for u in record.ts_units if u.ensemble and u.ensemble.members)
    assert unit.ensemble is not None
    index = unit.ensemble.members[0].index
    key = next(s.frequency_key for s in unit.samples if s.index == index)
    with sqlite3.connect(store) as conn:
        assert conn.execute("DELETE FROM stage_artifacts WHERE key = ?", (key,)).rowcount == 1
    out = tmp_path / "run"
    entries = ft.ts_review(out, plan, record, store)
    gone = [e for e in entries if e["status"] == "mode_unavailable"]
    assert gone
    assert all("pairs" not in e and "xyz" not in e for e in gone)
    assert not any((out / f"{e['ts_id']}.xyz").exists() for e in gone)


def test_a_member_accepted_by_h_relabel_is_reviewed_in_the_templates_labels(
    tmp_path: Path, toy: tuple[Any, SchedulerRun, Path]
) -> None:
    """The row shows the rule and its pairs, and the geometry has them applied."""
    plan, record, store = toy
    plain = ft.ts_review(tmp_path / "plain", plan, record, store)
    symbols = json.loads((tmp_path / "plain" / plain[0]["mode_file"]).read_text())["symbols"]
    first, second = [i for i, s in enumerate(symbols) if s == "H"][:2]
    moved = [(first, second), (second, first)]
    units = []
    for unit in record.ts_units:
        ensemble = unit.ensemble
        assert ensemble is not None
        members = [
            m.model_copy(update={"identity_rule": "h_relabel", "h_relabel": moved})
            for m in ensemble.members
        ]
        units.append(
            unit.model_copy(update={"ensemble": ensemble.model_copy(update={"members": members})})
        )
    relabelled = record.model_copy(update={"ts_units": units})
    entries = ft.ts_review(tmp_path / "moved", plan, relabelled, store)

    assert entries[0]["identity_rule"] == "h_relabel"
    assert entries[0]["h_relabel"] == [list(p) for p in moved]
    before = read_xyz(tmp_path / "plain" / plain[0]["xyz"])
    after = read_xyz(tmp_path / "moved" / entries[0]["xyz"])
    assert np.allclose(after[first], before[second]) and np.allclose(after[second], before[first])
    assert not np.allclose(after[first], before[first])
