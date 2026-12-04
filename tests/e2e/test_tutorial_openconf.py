"""The openconf tutorial's blocks run verbatim on GFN2 (v0.10.0 R20).

Every ``bash`` fence in ``docs/tutorials/openconf-conformers.md`` that follows a
``<!-- tutorial-e2e -->`` line is run, in order, in one scratch directory. A fence after
``<!-- tutorial-not-run: why -->`` needs UMA or a download and is not run. The ``## Setup`` fence is
the reader's own environment and is the only unmarked one.

What the run blocks use, re-cited (all in README ``### References``):

- openconf: Wagen, C. openconf (Rowan), version 0.0.21, commit fdc1af5, MIT; software, no paper.
- Torsion rules: Guba et al., J. Chem. Inf. Model. 2016, 56, 1, DOI 10.1021/acs.jcim.5b00522.
- ETKDG: Riniker, Landrum, J. Chem. Inf. Model. 2015, 55, 2562, DOI 10.1021/acs.jcim.5b00654.
- MMFF94: Halgren, J. Comput. Chem. 1996, 17, 490, DOI
  10.1002/(SICI)1096-987X(199604)17:5/6<490::AID-JCC1>3.0.CO;2-P.
- MMFF94s: Halgren, J. Comput. Chem. 1999, 20, 720, DOI
  10.1002/(SICI)1096-987X(199905)20:7<720::AID-JCC7>3.0.CO;2-X.
- UFF: Rappé et al., J. Am. Chem. Soc. 1992, 114, 10024, DOI 10.1021/ja00051a040.
- GFN2-xTB: Bannwarth, Ehlert, Grimme, J. Chem. Theory Comput. 2019, 15, 1652, DOI
  10.1021/acs.jctc.8b01176.
- Diene: Liu et al., J. Am. Chem. Soc. 2013, 135, 15642, DOI 10.1021/ja408437u.
- Proline TS: Cheong, Houk, J. Am. Chem. Soc. 2004, 126, 13912, DOI 10.1021/ja0464746.
- Quasi-RRHO free energies: Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497.
"""

import csv
import os
import re
import subprocess
from pathlib import Path

import pytest

from eta_rxncat.core import SchedulerRun

pytestmark = [pytest.mark.e2e, pytest.mark.slow, pytest.mark.xtb]

REPO = Path(__file__).resolve().parents[2]
TUTORIAL = REPO / "docs" / "tutorials" / "openconf-conformers.md"
FENCE = re.compile(
    r"(?:<!-- (tutorial-e2e|tutorial-not-run: [^>]*) -->\n)?^```bash\n(.*?)^```$",
    re.MULTILINE | re.DOTALL,
)
RUN_BLOCKS = 5
NOT_RUN_BLOCKS = 3
BLOCK_TIMEOUT_S = 1800


def blocks() -> list[tuple[str, str]]:
    """``(marker, script)`` of every bash fence, in order."""
    return [(m.group(1) or "", m.group(2)) for m in FENCE.finditer(TUTORIAL.read_text("utf-8"))]


def test_every_bash_block_is_run_or_marked_not_run() -> None:
    """No bash fence besides the setup one is left unmarked."""
    markers = [marker for marker, _ in blocks()]
    assert markers.count("") == 1 and markers[0] == ""
    assert markers.count("tutorial-e2e") == RUN_BLOCKS
    assert sum(m.startswith("tutorial-not-run") for m in markers) == NOT_RUN_BLOCKS


def record(work: Path, name: str) -> SchedulerRun:
    """The scheduler record a block wrote."""
    return SchedulerRun.model_validate_json((work / name / "scheduler_run.json").read_bytes())


def test_tutorial_blocks_run_on_gfn2(tmp_path: Path) -> None:
    """Each marked block exits 0, and the records say what the tutorial says."""
    (tmp_path / "tests").symlink_to(REPO / "tests")
    env = {**os.environ, "UV_PROJECT": str(REPO), "UV_NO_SYNC": "1"}
    outputs = []
    for marker, script in blocks():
        if marker != "tutorial-e2e":
            continue
        done = subprocess.run(
            ["bash", "-euo", "pipefail", "-c", script],
            cwd=tmp_path,
            env=env,
            capture_output=True,
            text=True,
            timeout=BLOCK_TIMEOUT_S,
            check=False,
        )
        assert done.returncode == 0, f"{script}\n{done.stdout}\n{done.stderr}"
        outputs.append(done.stdout)
    assert len(outputs) == RUN_BLOCKS

    work = tmp_path / "work"
    with (work / "diene_summary" / "samplers.csv").open(newline="") as handle:
        samplers = {row["sampler_used"] for row in csv.DictReader(handle)}
    assert samplers == {"openconf", "etkdg"}

    printed = [line.split()[0] for line in outputs[2].splitlines() if line.strip()]
    assert printed == ["3", "4", "6", "7", "8", "9", "10", "11", "12"]

    for name in ("diene_openconf", "diene_etkdg", "cu_pyridine", "cu_ts"):
        dumped = record(work, name).model_dump(mode="json")
        assert dumped["nodes"], name
        assert all(node["status"] == "computed" for node in dumped["nodes"].values()), name
    members = record(work, "cu_ts").model_dump(mode="json")["ts_units"][0]["ensemble"]["members"]
    assert any(member["validation_passed_bool"] for member in members)
