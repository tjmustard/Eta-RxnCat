"""The geomeTRIC worker equals ``inline`` byte for byte on real GFN2 (v0.8.0, PM1, G6).

Runs CPU xtb, so it is marked ``xtb``. The comparison runs in a fresh process whose BLAS has the
worker's thread count from the start; the thread variables are then removed so that both modes give
the xtb engine the same environment.

The method under test is GFN2-xTB: C. Bannwarth, S. Ehlert and S. Grimme, J. Chem. Theory Comput.
2019, 15, 1652-1671, doi:10.1021/acs.jctc.8b01176. No number from the paper is checked here.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from eta_rxncat import _geometric_worker

DATA = Path(__file__).resolve().parents[2] / "e2e" / "data" / "e2e5" / "xyz"

SCRIPT = """
import hashlib, json, os, sys
from pathlib import Path

import numpy as np

from eta_rxncat import _geometric_worker

np.linalg.eigh(np.eye(300) + 1e-3)  # start this process's BLAS pool at the capped count
for name in _geometric_worker.THREAD_VARIABLES:
    del os.environ[name]  # the xtb engine sees the same environment in both modes

from eta_rxncat.core import MolecularState, StageConfig
from eta_rxncat.optimize import GeometricOptimizer, OptimizationFailedError, capture_frames
from eta_rxncat.orchestrator import build_engine
from eta_rxncat.orchestrator.ts_ensemble import PRE_RELAX_OPTIONS


def read(path, active=()):
    lines = path.read_text(encoding="utf-8").splitlines()
    rows = [line.split() for line in lines[2 : 2 + int(lines[0])]]
    return MolecularState(
        symbols=[r[0] for r in rows],
        coordinates=[[float(x) for x in r[1:4]] for r in rows],
        charge=0,
        spin_multiplicity=1,
        active_atom_indices=list(active),
    )


class Recording:
    def __init__(self, engine):
        self.engine, self.geometries = engine, []

    def evaluate(self, state, forces=True):
        self.geometries.append(np.asarray(state.coordinates, dtype=np.float64).tobytes())
        return self.engine.evaluate(state, forces=forces)


data = Path(sys.argv[1])
core = tuple(range(6))
cases = {
    "ts1a_n_core_frozen": (read(data / "TS1a_n.xyz", core), core, dict(PRE_RELAX_OPTIONS)),
    "cyclopentadiene": (read(data / "1_cyclopentadiene.xyz"), (), {}),
    "ladder": (read(data / "TS1a_n.xyz", core), core, {"maxiter": 3}),
}
stage = StageConfig(kind="geometry_opt", engine="xtb_subprocess", method="gfn2",
                    options={"alpb_state": "gsolv"})
engine = build_engine(stage, {})


def run(optimizer, case):
    state, frozen, options = cases[case]
    recording = Recording(engine)
    with capture_frames() as frames:
        try:
            result = optimizer.minimize(
                state, recording, frozen_atom_indices=frozen, options=options
            )
        except OptimizationFailedError as exc:
            outcome = {"failed": list(exc.steps), "energy": repr(exc.last_energy_hartree)}
        else:
            xyz = np.asarray(result.final_state.coordinates, dtype=np.float64).tobytes()
            outcome = {
                "sha256": hashlib.sha256(xyz).hexdigest(),
                "energy": repr(result.final_energy_hartree),
                "steps": result.n_steps,
                "calls": result.n_engine_calls,
                "ladder": result.recovery_steps,
            }
    return outcome, recording.geometries, [f.model_dump(mode="json") for f in frames]


report = {}
with GeometricOptimizer(process="worker") as worker:
    for case in cases:
        inline = run(GeometricOptimizer(process="inline"), case)
        child = run(worker, case)
        report[case] = {
            "inline": inline[0],
            "worker": child[0],
            "calls": len(inline[1]),
            "geometries_equal": inline[1] == child[1],
            "frames_equal": inline[2] == child[2],
        }
print(json.dumps(report))
"""


@pytest.mark.xtb
def test_worker_equals_inline_on_gfn2(tmp_path: Path) -> None:
    """A core-frozen TS pre-relax, a free minimisation and a full ladder failure are identical."""
    if not (os.environ.get("ETA_RXNCAT_XTB") or shutil.which("xtb")):
        pytest.skip("no xtb binary (set ETA_RXNCAT_XTB)")
    script = tmp_path / "compare.py"
    script.write_text(SCRIPT, encoding="utf-8")
    threads = str(_geometric_worker.WORKER_BLAS_THREADS)
    done = subprocess.run(
        [sys.executable, str(script), str(DATA)],
        capture_output=True,
        text=True,
        check=False,
        timeout=1800,
        cwd=tmp_path,
        env={**os.environ, **dict.fromkeys(_geometric_worker.THREAD_VARIABLES, threads)},
    )
    assert done.returncode == 0, done.stderr
    report: dict[str, Any] = json.loads(done.stdout.splitlines()[-1])
    print(json.dumps(report, indent=1))
    for case, got in report.items():
        assert got["calls"] > 0, case
        assert got["geometries_equal"] and got["frames_equal"], (case, got)
        assert got["worker"] == got["inline"], (case, got)
    assert report["ladder"]["inline"]["failed"] == ["tric", "tric_tight_trust", "hdlc"]
    assert "sha256" in report["ts1a_n_core_frozen"]["inline"]
    assert "sha256" in report["cyclopentadiene"]["inline"]
