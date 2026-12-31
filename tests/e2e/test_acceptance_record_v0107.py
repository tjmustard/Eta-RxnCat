"""The v0.10.7 release record is byte-stable, its numbers hold, and it refuses a false row.

The script reads committed files only, so the test needs no engine, no SI and no GPU. The golden
values below were measured outside the script, at the slice's Start sha, and are written here by
hand: the script is never asked what they should be.
"""

import builtins
import json
import re
import shutil
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import acceptance_record_v0100 as v0100
import acceptance_record_v0107 as module
import own_structures
import pytest
from acceptance_record_v0107 import RecordError, build_record, main

REPO = Path(__file__).resolve().parents[2]
RECORD = REPO / "docs/prd/v0.10.7/ACCEPTANCE_RESULT.json"
NEW = module.NEW
OLD = module.OLD
STRUCTURES = module.STRUCTURES


@pytest.fixture(scope="module")
def built() -> dict[str, Any]:
    """The record built from this repository."""
    return build_record(REPO)


def test_the_committed_record_is_the_scripts_output_byte_for_byte(tmp_path: Path) -> None:
    """Part 1: run the script into a temp file; it equals the committed record."""
    out = tmp_path / "out.json"
    assert main([str(REPO), str(out)]) == 0
    assert out.read_bytes() == RECORD.read_bytes()
    assert RECORD.read_bytes().endswith(b"}\n")


def test_the_record_keeps_the_numbers_measured_outside_the_script(built: dict[str, Any]) -> None:
    """Part 2: counts, outcomes and marks measured at Start (and by the red team at 151905d)."""
    assert built["version"] == "0.10.7"
    assert built["changed_rows"]["counts"] == {
        "same": 59,
        "value_changed": 18,
        "status_changed": 9,
        "pre_ruled": 2,
    }
    assert [(p["engine"], p["id"], p["status"], p["note"]) for p in built["pre_ruled"]] == [
        ("uma", "t5.dma_O13_ts_gate", "fail", "not computable: no_node:TS_dma_O"),
        ("uma", "t5.dma_gap_negative", "fail", "not computable: no_node:TS_dma_O"),
    ]
    ts = built["structures"]["ts"]
    assert sorted(ts) == sorted(module.TS_NAMES) and len(ts) == 12
    assert sorted(n for n, v in ts.items() if v["outcome"] == "found") == sorted(
        set(module.TS_NAMES) - {"O_13"}
    )
    assert ts["O_13"] == {"outcome": "stop"}
    molecules = built["structures"]["molecules"]
    assert len(molecules) == 11
    assert [n for n, v in molecules.items() if v["counts"]] == sorted(
        set(module.MOLECULE_NAMES) - {"dimethyltetrazine"}
    )
    assert molecules["dimethyltetrazine"] == {"outcome": "stop", "counts": False}
    assert {v["outcome"] for n, v in molecules.items() if n != "dimethyltetrazine"} == {"found"}
    compared = {n: v for n, v in ts.items() if v.get("compared")}
    assert len(compared) == 7
    assert {n for n, v in compared.items() if not v["marked"]} == {
        "TS1a_n",
        "TS1a_x",
        "TS1b_n",
        "TS1b_x",
    }
    assert {n for n, v in compared.items() if v["marked"]} == {"TS4a", "N_14_prime", "N_Anti_12"}
    for name, entry in compared.items():
        assert entry["marked"] == (
            abs(entry["difference_kcal_mol"]) > own_structures.MARK_KCAL_MOL
        ), name
    assert built["structures"]["recovered"] == {"O_Anti_10": True}
    assert built["structures"]["grafts"] == {
        "graft_ts1b_n.gfn2": {"converged": True},
        "graft_ts1b_n.uma": {"converged": True},
    }
    assert len(built["ts_review"]) == 15
    assert len(built["inputs"]) == 76


def test_the_citations_are_the_five_works(built: dict[str, Any]) -> None:
    """Liu and Cheong are labelled by what they supply; the other three are v0.10.0's entries."""
    citations = built["citations"]
    assert sorted(citations) == [
        "cheong_2004",
        "free_energies_quasi_rrho",
        "gfn2_xtb",
        "liu_2013",
        "uma",
    ]
    for key in ("liu_2013", "cheong_2004"):
        assert citations[key].startswith("printed energies, barrier references and selectivities: ")
    assert "10.1021/ja408437u" in citations["liu_2013"]
    assert "10.1021/ja0464746" in citations["cheong_2004"]
    for key in ("free_energies_quasi_rrho", "gfn2_xtb", "uma"):
        assert citations[key] == v0100.CITATIONS[key]


def test_the_record_reads_exactly_the_files_it_names(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Part 3: the repository files the script opens are the keys of ``inputs``."""
    seen: set[str] = set()
    root = REPO.resolve()

    def note(path: Any) -> None:
        try:
            resolved = Path(path).resolve()
        except (OSError, TypeError, ValueError):
            return
        if resolved.is_relative_to(root) and resolved.is_file():
            seen.add(resolved.relative_to(root).as_posix())

    real_open = builtins.open
    real_path_open = Path.open
    real_read_text = Path.read_text
    real_read_bytes = Path.read_bytes

    def fake_open(file: Any, *args: Any, **kwargs: Any) -> Any:
        note(file)
        return real_open(file, *args, **kwargs)

    def fake_path_open(self: Path, *args: Any, **kwargs: Any) -> Any:
        note(self)
        return real_path_open(self, *args, **kwargs)

    def fake_read_text(self: Path, *args: Any, **kwargs: Any) -> str:
        note(self)
        return real_read_text(self, *args, **kwargs)

    def fake_read_bytes(self: Path) -> bytes:
        note(self)
        return real_read_bytes(self)

    monkeypatch.setattr(builtins, "open", fake_open)
    monkeypatch.setattr(Path, "open", fake_path_open)
    monkeypatch.setattr(Path, "read_text", fake_read_text)
    monkeypatch.setattr(Path, "read_bytes", fake_read_bytes)
    record = build_record(REPO)
    monkeypatch.undo()
    assert seen == set(record["inputs"])
    assert seen == set(module._expected_inputs())


def _walk(value: Any, path: str = "") -> Iterator[tuple[str, str, Any]]:
    """Every ``(path, key, value)`` of a JSON value; a list item has an empty key."""
    if isinstance(value, dict):
        for key, item in value.items():
            yield path, key, item
            yield from _walk(item, f"{path}/{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from _walk(item, f"{path}[{index}]")


def test_no_time_is_in_the_record(built: dict[str, Any]) -> None:
    """Part 4: no wall, time or date key, and no ``YYYY-MM-DD`` string."""
    keys = [(p, k) for p, k, _ in _walk(built) if re.search(r"wall|time|date|counted_by", k)]
    assert keys == []
    text = RECORD.read_text(encoding="utf-8")
    assert re.search(r"20\d\d-\d\d-\d\d", text) is None
    assert re.search(r"\b[0-9a-f]{40}\b", text) is None


# --- part 5: refusals, each on a copy of the inputs ----------------------------------------------


@pytest.fixture
def tree(tmp_path: Path) -> Path:
    """A copy of the named inputs, laid out like the repository."""
    root = tmp_path / "repo"
    for relative in module._expected_inputs():
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REPO / relative, target)
    return root


def edit_rows(root: Path, label: str, change: Callable[[dict[str, dict[str, Any]]], None]) -> None:
    """Change the v0.10.7 rows of one tier x engine, by id."""
    path = root / NEW / label / "assertions.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    change({r["id"]: r for r in rows})
    path.write_text(json.dumps(rows), encoding="utf-8")


def test_the_copy_builds_the_same_record(tree: Path, built: dict[str, Any]) -> None:
    """The refusal tests start from a tree that is accepted and equal to the real one."""
    assert build_record(tree) == built


@pytest.mark.parametrize(
    "relative",
    [
        f"{NEW}/t1.gfn2/assertions.json",
        f"{OLD}/t1.uma/assertions.json",
        f"{NEW}/t3.uma/runs/main/ts_review.json",
        f"{NEW}/crest_t5.uma/ts_review.json",
        f"{NEW}/t4.gfn2/runs/pruned/scheduler_run.json",
        f"{STRUCTURES}/TS4a.json",
        f"{STRUCTURES}/cyclopropene.json",
        f"{STRUCTURES}/graft_ts1b_n.uma.json",
        f"{STRUCTURES}/{module.LINK_FILE}",
    ],
)
def test_a_missing_input_is_refused(tree: Path, relative: str) -> None:
    """One file removed from each input class."""
    (tree / relative).unlink()
    with pytest.raises(RecordError, match="missing"):
        build_record(tree)


@pytest.mark.parametrize(
    "stray",
    [f"{STRUCTURES}/extra.json", f"{NEW}/t3.uma/runs/extra/ts_review.json"],
)
def test_an_extra_input_is_refused(tree: Path, stray: str) -> None:
    """A stray structure record and a stray ``runs/X/ts_review.json``."""
    (tree / stray).parent.mkdir(parents=True, exist_ok=True)
    (tree / stray).write_text("[]", encoding="utf-8")
    with pytest.raises(RecordError, match="extra"):
        build_record(tree)


def test_a_status_outside_the_four_is_refused(tree: Path) -> None:
    """``maybe`` is no status."""
    edit_rows(tree, "t1.uma", lambda rows: rows["t1.conformers"].update({"status": "maybe"}))
    with pytest.raises(RecordError, match="status 'maybe'"):
        build_record(tree)


def first_pass_id(root: Path, label: str) -> str:
    """The id of the first ``pass`` row of a tier x engine."""
    rows = json.loads((root / NEW / label / "assertions.json").read_text(encoding="utf-8"))
    return next(r["id"] for r in rows if r["status"] == "pass")


@pytest.mark.parametrize(
    ("label", "row_id"),
    [
        ("t1.uma", None),
        ("t5.uma", "t5.dma_gap_literature"),
        ("t5.gfn2", "t5.dma_O13_ts_gate"),
    ],
)
def test_a_fail_that_is_not_pre_ruled_is_refused(
    tree: Path, label: str, row_id: str | None
) -> None:
    """A pass, a not_computable and the gfn2 twin of a pre-ruled id each fail on the new status."""
    target = row_id or first_pass_id(tree, label)
    edit_rows(tree, label, lambda rows: rows[target].update({"status": "fail"}))
    with pytest.raises(RecordError, match="reads fail and is not pre-ruled"):
        build_record(tree)


def test_a_stale_pre_ruling_is_refused(tree: Path) -> None:
    """A pre-ruled pair that no longer reads fail."""
    edit_rows(
        tree,
        "t5.uma",
        lambda rows: rows["t5.dma_O13_ts_gate"].update({"status": "not_computable"}),
    )
    with pytest.raises(RecordError, match="does not read fail"):
        build_record(tree)


def test_a_row_the_old_side_lacks_is_refused(tree: Path) -> None:
    """A row missing from a v0.10.7 file is ``row_missing`` in ``changed_rows``: refused."""
    path = tree / NEW / "t1.uma" / "assertions.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps(rows[1:]), encoding="utf-8")
    with pytest.raises(RecordError, match="changed_rows: class"):
        build_record(tree)


def test_a_refusal_exits_one_and_writes_nothing(tree: Path, tmp_path: Path) -> None:
    """The command line reports the refusal and leaves no file."""
    (tree / STRUCTURES / "TS4a.json").unlink()
    out = tmp_path / "out.json"
    assert main([str(tree), str(out)]) == 1
    assert not out.exists()
    assert main([str(tree)]) == 2
