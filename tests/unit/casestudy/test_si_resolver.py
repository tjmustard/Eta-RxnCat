"""The external-SI resolver (v0.10.4, slice 13): one toy case, in the tree and outside it."""

import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest
import yaml

from eta_rxncat.casestudy.check import load_plan
from eta_rxncat.casestudy.models import CaseError, CaseSIError, load_case
from eta_rxncat.casestudy.si import (
    MANIFEST,
    SI_ENV,
    SIDataError,
    case_dir_of,
    read_manifest,
    resolve_case_file,
    si_state,
)
from eta_rxncat.orchestrator.reporting import plan_digest
from eta_rxncat.orchestrator.run_plan import load_run_plan

DATA = Path(__file__).resolve().parent / "data" / "minimal"
CASE = "toy-external"
EXTERNAL = ("xyz/H2.xyz", "graph/toy.graph.json")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _plan_without_graph(graph_file: str, seed: str | None) -> tuple[dict[str, Any], dict[str, Any]]:
    plan = json.loads((DATA / "plans" / "gfn2.plan.json").read_text(encoding="utf-8"))
    graph = plan.pop("graph")
    plan["graph_path"] = graph_file
    if seed is not None:
        plan["species"][0]["seed_xyz"] = [seed]
    return plan, graph


def _build(root: Path, *, external: bool) -> Path:
    """The toy case at ``root/CASE``; its ``xyz/H2.xyz`` and graph are external iff ``external``.

    Returns the case directory. When external, the files are under ``root/si/CASE`` instead and
    ``si.sha256`` lists them; the case directory holds neither.
    """
    case = root / CASE
    shutil.copytree(DATA, case)
    (case / "plans" / "gfn2.plan.json").unlink()
    plan, graph = _plan_without_graph("../graph/toy.graph.json", None)
    (case / "plans" / "toy.plan.yaml").write_text(
        yaml.safe_dump(plan, sort_keys=True), encoding="utf-8"
    )
    manifest = yaml.safe_load((case / "case.yaml").read_text(encoding="utf-8"))
    manifest["plans"] = [
        {**item, "path": "plans/toy.plan.yaml"} for item in manifest.get("plans", [])
    ]
    (case / "case.yaml").write_text(yaml.safe_dump(manifest, sort_keys=False), encoding="utf-8")
    (case / "graph").mkdir()
    (case / "graph" / "toy.graph.json").write_text(json.dumps(graph, sort_keys=True))
    (case / "SOURCES.md").write_text(
        "# Sources\n\nToy, DOI [`10.1000/toy.2026`](https://doi.org/10.1000/toy.2026).\n"
    )
    if external:
        target = root / "si" / CASE
        for rel in EXTERNAL:
            (target / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(case / rel), str(target / rel))
        (case / "si.sha256").write_text(
            "".join(f"{_sha(target / rel)}  {rel}\n" for rel in EXTERNAL), encoding="utf-8"
        )
        (case / "xyz").rmdir()
        (case / "graph").rmdir()
    return case


@pytest.fixture
def pair(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    """(the same case in the tree, the same case external); ``SI_ENV`` points at the latter's SI."""
    in_tree = _build(tmp_path / "tree", external=False)
    outside = _build(tmp_path / "ext", external=True)
    monkeypatch.setenv(SI_ENV, str(tmp_path / "ext" / "si"))
    return in_tree, outside


def test_same_case_in_tree_and_external_gives_the_same_dump_and_digest(
    pair: tuple[Path, Path],
) -> None:
    """The same toy case in the tree and external: one ``load_case`` dump and one plan digest."""
    in_tree, outside = pair
    assert (
        load_case(in_tree / "case.yaml").model_dump()
        == load_case(outside / "case.yaml").model_dump()
    )
    left = load_run_plan(in_tree / "plans" / "toy.plan.yaml")
    right = load_run_plan(outside / "plans" / "toy.plan.yaml")
    assert plan_digest(left) == plan_digest(right)
    assert left.model_dump() == right.model_dump()


def test_a_case_without_a_manifest_resolves_to_its_own_path(tmp_path: Path) -> None:
    """A case with no ``si.sha256`` resolves exactly as before."""
    case = _build(tmp_path, external=False)
    assert case_dir_of(case / "xyz" / "H2.xyz") is None
    assert resolve_case_file(case / "xyz" / "H2.xyz") == case / "xyz" / "H2.xyz"
    assert si_state(case).status == "in_tree"


def test_a_listed_file_is_read_only_from_the_external_directory(
    pair: tuple[Path, Path], tmp_path: Path
) -> None:
    """A listed file is never read from the case directory, even when a decoy sits there."""
    _, outside = pair
    # A decoy with the right name in the case directory must never be read.
    (outside / "xyz").mkdir()
    (outside / "xyz" / "H2.xyz").write_text("2\ndecoy\nH 0 0 0\nH 9 0 0\n")
    got = resolve_case_file(outside / "plans" / ".." / "xyz" / "H2.xyz")
    assert got == tmp_path / "ext" / "si" / CASE / "xyz" / "H2.xyz"
    assert load_case(outside / "case.yaml").structures[0].sha256 == _sha(got)


def test_a_path_the_manifest_does_not_list_stays_in_the_tree(pair: tuple[Path, Path]) -> None:
    """Only the listed paths go outside; the plan file itself is read in place."""
    _, outside = pair
    plan = outside / "plans" / "toy.plan.yaml"
    assert resolve_case_file(plan) == plan


def test_unset_variable_raises_a_typed_error_naming_the_variable_source_and_doi(
    pair: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    """An unset variable is a ``CaseError`` that says what to set and where the DOI is."""
    _, outside = pair
    monkeypatch.delenv(SI_ENV)
    with pytest.raises(CaseSIError) as raised:
        load_case(outside / "case.yaml")
    text = str(raised.value)
    assert isinstance(raised.value, CaseError)
    assert raised.value.code == "si_not_supplied"
    assert SI_ENV in text and "SOURCES.md" in text and "10.1000/toy.2026" in text
    assert "xyz/H2.xyz" in text
    with pytest.raises(SIDataError):
        load_run_plan(outside / "plans" / "toy.plan.yaml")
    state = si_state(outside)
    assert state.status == "absent"
    assert state.reason == f"{CASE}: SI not supplied (set {SI_ENV}; see SOURCES.md)"


def test_a_missing_file_names_the_expected_path(pair: tuple[Path, Path], tmp_path: Path) -> None:
    """A file absent from a supplied directory is named with its expected location."""
    _, outside = pair
    (tmp_path / "ext" / "si" / CASE / "xyz" / "H2.xyz").unlink()
    with pytest.raises(CaseSIError) as raised:
        load_case(outside / "case.yaml")
    assert raised.value.code == "si_file_missing"
    assert str(tmp_path / "ext" / "si" / CASE / "xyz" / "H2.xyz") in str(raised.value)
    assert si_state(outside).status == "incomplete"


def test_a_missing_graph_alone_gives_the_graph_not_built_reason(
    pair: tuple[Path, Path], tmp_path: Path
) -> None:
    """With the xyz present and only the graph absent, the skip reason says to build it."""
    _, outside = pair
    (tmp_path / "ext" / "si" / CASE / "graph" / "toy.graph.json").unlink()
    state = si_state(outside)
    assert state.status == "incomplete"
    assert state.reason == f"{CASE}: graph not built (run tests/e2e/build_case_graph.py)"


def test_a_sha256_mismatch_names_the_file_and_both_digests(
    pair: tuple[Path, Path], tmp_path: Path
) -> None:
    """An edited file is refused for both a structure and a graph, naming expected and found."""
    _, outside = pair
    target = tmp_path / "ext" / "si" / CASE / "xyz" / "H2.xyz"
    expected = _sha(target)
    target.write_text("2\nchanged\nH 0 0 0\nH 1 0 0\n")
    with pytest.raises(CaseSIError) as raised:
        load_case(outside / "case.yaml")
    text = str(raised.value)
    assert raised.value.code == "si_sha256_mismatch"
    assert "xyz/H2.xyz" in text and expected in text and _sha(target) in text
    graph = tmp_path / "ext" / "si" / CASE / "graph" / "toy.graph.json"
    graph.write_text(graph.read_text(encoding="utf-8") + "\n")
    with pytest.raises(SIDataError) as plan_error:
        load_run_plan(outside / "plans" / "toy.plan.yaml")
    assert plan_error.value.code == "si_sha256_mismatch"


def test_load_plan_wraps_an_si_error_as_a_case_si_error(
    pair: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    """``case check``'s plan loader keeps the typed error of a missing SI."""
    _, outside = pair
    spec = load_case(outside / "case.yaml")
    monkeypatch.delenv(SI_ENV)
    with pytest.raises(CaseSIError, match="toy"):
        load_plan(outside, spec.plans[0])


def test_no_file_listed_in_any_si_manifest_is_tracked() -> None:
    """The guard against re-committing: every external path stays out of ``git ls-files``."""
    root = Path(__file__).resolve().parents[3]
    listing = subprocess.run(
        ["git", "ls-files", "-z"], cwd=root, capture_output=True, check=True
    ).stdout.decode()
    tracked = {name for name in listing.split("\0") if name}
    manifests = sorted(name for name in tracked if name.endswith(f"/{MANIFEST}"))
    assert manifests, "no case has a si.sha256 (the NHC case must)"
    for manifest in manifests:
        case = Path(manifest).parent
        for rel in read_manifest(root / case):
            assert (case / rel).as_posix() not in tracked, f"{case / rel} is tracked"


@pytest.mark.parametrize(
    "line",
    ["nothexa  xyz/a.xyz", "0" * 64 + " xyz/a.xyz", "0" * 64 + "  /abs.xyz", "0" * 64 + "  ../a"],
)
def test_a_malformed_manifest_line_is_refused(tmp_path: Path, line: str) -> None:
    """A line that is not ``<sha256>  <path>``, or a path that leaves the case, is refused."""
    (tmp_path / "si.sha256").write_text(line + "\n")
    with pytest.raises(SIDataError) as raised:
        read_manifest(tmp_path)
    assert raised.value.code == "si_manifest_invalid"


def test_a_repeated_path_in_a_manifest_is_refused(tmp_path: Path) -> None:
    """A path listed twice is refused."""
    (tmp_path / "si.sha256").write_text(("0" * 64 + "  xyz/a.xyz\n") * 2)
    with pytest.raises(SIDataError):
        read_manifest(tmp_path)
