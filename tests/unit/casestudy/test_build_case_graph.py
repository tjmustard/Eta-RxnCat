"""``tests/e2e/build_case_graph.py``: the ``stretch`` rule, on a made-up case (v0.10.6 slice 06).

The case is a few atoms with invented positions. The last test renders NHC's committed skeleton and
needs its SI files.
"""

import hashlib
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml

TESTS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TESTS))
sys.path.insert(0, str(TESTS / "e2e"))

import build_case_graph  # noqa: E402
from si_data import NHC_CASE, requires_nhc  # noqa: E402

from eta_rxncat.casestudy.si import read_manifest  # noqa: E402

XYZ = "4\nmade up\nC 0.0 0.0 0.0\nH 0.6 0.8 0.0\nH -1.0 0.0 0.0\nO 0.0 0.0 1.2\n"
ORDER = [3, 0, 1, 2]
"""Template atom ``i`` takes row ``ORDER[i]``, so ``from`` and ``move`` are template indices."""
PLAIN = [[0.0, 0.0, 1.2], [0.0, 0.0, 0.0], [0.6, 0.8, 0.0], [-1.0, 0.0, 0.0]]
PLAIN_SHA256 = "64db89cab63f193aee9075f26e8b281f830f7bfc3b46c911968a30b69fbad220"
"""Of the text the builder of c3fd23d, before ``stretch``, rendered for the plain skeleton."""


def skeleton(stretch: Any) -> str:
    """A one-template skeleton, with ``stretch`` unless it is ``None``."""
    source: dict[str, Any] = {"file": "xyz/a.xyz", "order": ORDER}
    if stretch is not None:
        source["stretch"] = stretch
    state = {"symbols": ["O", "C", "H", "H"], "si_source": source, "charge": 0}
    node = {"id": "N", "templates": [{"components": [{"state": state}]}]}
    return "# made up\n" + yaml.safe_dump({"nodes": [node]}, sort_keys=False)


def make_case(root: Path, stretch: Any) -> Path:
    """A case directory whose xyz is in the tree (no ``si.sha256`` entry for it)."""
    (root / "xyz").mkdir(parents=True)
    (root / "graph").mkdir()
    (root / "xyz" / "a.xyz").write_text(XYZ, encoding="utf-8")
    path = root / "graph" / "a.graph.skeleton.yaml"
    path.write_text(skeleton(stretch), encoding="utf-8")
    return path


def coordinates(root: Path, stretch: Any) -> list[list[float]]:
    """The template's coordinates as the builder renders them."""
    text = build_case_graph.render(root, make_case(root, stretch))
    (node,) = yaml.safe_load(text)["nodes"]
    state = node["templates"][0]["components"][0]["state"]
    assert "si_source" not in state and "stretch" not in state
    return state["coordinates"]  # type: ignore[no-any-return]


def test_only_the_named_atom_moves_to_the_distance(tmp_path: Path) -> None:
    """Atom 2 goes to 2.0 from atom 1 on the line through it; the rest stay."""
    moved = coordinates(tmp_path, {"from": 1, "move": 2, "angstrom": 2.0})
    assert moved == [PLAIN[0], PLAIN[1], [1.2, 1.6, 0.0], PLAIN[3]]


def test_the_moved_atom_is_rounded_to_6_decimals(tmp_path: Path) -> None:
    """A third of an angstrom comes out at 6 decimals."""
    moved = coordinates(tmp_path, {"from": 0, "move": 1, "angstrom": 1.0 / 3.0})
    assert moved[1] == [0.0, 0.0, 0.866667]


def test_without_stretch_the_rows_are_the_files(tmp_path: Path) -> None:
    """The same text as before ``stretch`` existed."""
    assert coordinates(tmp_path / "a", None) == PLAIN
    text = build_case_graph.render(
        tmp_path / "a", tmp_path / "a" / "graph" / "a.graph.skeleton.yaml"
    )
    assert hashlib.sha256(text.encode()).hexdigest() == PLAIN_SHA256


@pytest.mark.parametrize(
    "stretch",
    [
        {"from": 1, "move": 1, "angstrom": 1.0},
        {"from": 4, "move": 1, "angstrom": 1.0},
        {"from": 1, "move": -1, "angstrom": 1.0},
        {"from": 1.0, "move": 2, "angstrom": 1.0},
        {"from": True, "move": 2, "angstrom": 1.0},
        {"from": 1, "move": 2, "angstrom": 0.0},
        {"from": 1, "move": 2, "angstrom": -1.0},
        {"from": 1, "move": 2, "angstrom": float("inf")},
        {"from": 1, "move": 2, "angstrom": float("nan")},
        {"from": 1, "move": 2, "angstrom": "1.0"},
        {"from": 1, "move": 2},
        {"from": 1, "move": 2, "angstrom": 1.0, "to": 3},
        [1, 2, 1.0],
    ],
)
def test_a_bad_stretch_exits_2_and_writes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stretch: Any
) -> None:
    """A bad skeleton: exit 2, no output directory."""
    case_dir = tmp_path / "case"
    make_case(case_dir, stretch)
    (case_dir / "si.sha256").write_text(f"{'0' * 64}  graph/a.graph.yaml\n", encoding="utf-8")
    monkeypatch.setenv("ETA_RXNCAT_SI_DIR", str(tmp_path / "si"))
    assert build_case_graph.main([str(case_dir)]) == 2
    assert not (tmp_path / "si").exists()


def test_two_atoms_at_one_place_are_refused(tmp_path: Path) -> None:
    """No line to move along."""
    skeleton_path = make_case(tmp_path, {"from": 1, "move": 2, "angstrom": 1.0})
    (tmp_path / "xyz" / "a.xyz").write_text(XYZ.replace("H 0.6 0.8", "H 0.0 0.0"), encoding="utf-8")
    with pytest.raises(ValueError, match="same place"):
        build_case_graph.render(tmp_path, skeleton_path)


@requires_nhc
def test_nhcs_graph_still_renders_to_its_pin() -> None:
    """A skeleton without ``stretch``: not a byte changes."""
    (graph,) = [rel for rel in read_manifest(NHC_CASE) if rel.endswith(".graph.yaml")]
    path = NHC_CASE / (graph[: -len(".yaml")] + ".skeleton.yaml")
    text = build_case_graph.render(NHC_CASE, path)
    assert hashlib.sha256(text.encode("utf-8")).hexdigest() == read_manifest(NHC_CASE)[graph]
