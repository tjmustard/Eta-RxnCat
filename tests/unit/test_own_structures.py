"""Tests for eta's own start structures (v0.10.7, slice 03).

The 35 starts of ``tests/e2e/data/structures/`` come from a SMILES and a table of round numbers
(``RECIPE.md``, ``recipe.json``, ``seeds.py``). These tests need no SI folder and open no file of
any paper. Three things are checked:

* the committed files against ``starts.sha256``, and against every rule of the table (distances,
  rules, bonds, stereochemistry, contacts);
* the same rules on a rebuild with the recorded seeds. A rebuilt coordinate is never compared with
  a committed one: another type of processor can give a start that looks different in its numbers
  and is the same structure (F21). ``seeds.py --check`` does that comparison, by hand;
* that the checks can fail: the wrong form is refused by each result rule of the recipe, and one
  changed sign or one swapped H in the table makes the start fail.
"""

import copy
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

STRUCTURES = Path(__file__).parents[1] / "e2e" / "data" / "structures"
DOI = {"Liu2013": "10.1021/ja408437u", "Cheong2004": "10.1021/ja0464746"}


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("own_structure_seeds", STRUCTURES / "seeds.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


seeds = _load()
RECIPE: dict[str, Any] = json.loads((STRUCTURES / "recipe.json").read_text())
STARTS = [
    (name, label, which)
    for name, entry in RECIPE["starts"].items()
    for label, which in seeds.variants(entry)
]
IDS = [f"{name}-{label}" for name, label, _ in STARTS]


def _committed(name: str, label: str) -> tuple[list[str], list[tuple[float, float, float]]]:
    return seeds.read_xyz(STRUCTURES / "starts" / seeds.file_of(name, label))


def _symbols(name: str) -> list[str]:
    return [a.GetSymbol() for a in seeds.parse(RECIPE["starts"][name]["smiles"]).GetAtoms()]


# --- the result rules of the recipe ("What a search result must meet") -----------------------


def _closer(
    c: list[tuple[float, float, float]], atoms: list[int], near: list[int], far: list[int]
) -> bool:
    here = seeds.centroid(c, atoms)
    return bool(
        seeds.dist(here, seeds.centroid(c, near)) < seeds.dist(here, seeds.centroid(c, far))
    )


def _t(c: list[tuple[float, float, float]], *atoms: int) -> float:
    return float(seeds.torsion(c, *atoms))


RESULT_RULES = {
    "TS1a_n": lambda c: _closer(c, [7], [0, 4], [6]),
    "TS1a_x": lambda c: _closer(c, [7], [6], [0, 4]),
    "TS1b_n": lambda c: _closer(c, [7, 8], [0, 4], [6]),
    "TS1b_x": lambda c: _closer(c, [7, 8], [6], [0, 4]),
    "TS3a": lambda c: _closer(c, [8], [4, 5], [1, 2]),
    "TS4a": lambda c: _closer(c, [8], [4, 5], [1, 2]),
    "O_13": lambda c: _t(c, 0, 9, 11, 13) > 0,
    "N_14_prime": lambda c: (
        _t(c, 0, 1, 2, 4) > 0 and abs(_t(c, 1, 2, 4, 5)) < abs(_t(c, 1, 2, 4, 11))
    ),
    "N_14": lambda c: _t(c, 0, 1, 2, 4) > 0 and abs(_t(c, 1, 2, 4, 5)) > abs(_t(c, 1, 2, 4, 11)),
    "N_Anti_12": lambda c: abs(_t(c, 0, 6, 7, 8)) > 90 and _t(c, 6, 7, 8, 10) < 0,
    "O_Anti_10": lambda c: abs(_t(c, 4, 3, 2, 1)) > 90 and _t(c, 3, 2, 1, 19) < 0,
    "O_Syn_11": lambda c: abs(_t(c, 7, 3, 2, 1)) < 90 and _t(c, 3, 2, 1, 18) > 0,
}
COUNTERPARTS = [
    ("TS1a_n", "TS1a_x"),
    ("TS1a_x", "TS1a_n"),
    ("TS1b_n", "TS1b_x"),
    ("TS1b_x", "TS1b_n"),
    ("N_14", "N_14_prime"),
    ("N_14_prime", "N_14"),
]


# --- the files ---------------------------------------------------------------------------------


def test_there_are_35_starts_and_nothing_else() -> None:
    """12 transition states twice and 11 molecules once, and no other file in ``starts/``."""
    assert len(STARTS) == 35
    on_disk = sorted(p.name for p in (STRUCTURES / "starts").iterdir())
    assert on_disk == sorted(seeds.file_of(name, label) for name, label, _ in STARTS)


def test_the_starts_match_their_sha256_list() -> None:
    """``starts.sha256`` lists the 35 files in ``sha256sum`` format, and each hash is right."""
    rows = [
        line.split("  ", 1)
        for line in (STRUCTURES / "starts.sha256").read_text().splitlines()
        if line
    ]
    assert sorted(path for _, path in rows) == sorted(f"starts/{p}" for p in _names())
    for digest, path in rows:
        assert re.fullmatch(r"[0-9a-f]{64}", digest)
        assert hashlib.sha256((STRUCTURES / path).read_bytes()).hexdigest() == digest, path


def _names() -> list[str]:
    return [seeds.file_of(name, label) for name, label, _ in STARTS]


def test_every_start_has_a_recorded_seed_within_the_limit() -> None:
    """The seed that passed is in ``recipe.json``, between 1 and 60."""
    for name, label, _ in STARTS:
        assert 1 <= RECIPE["seeds"][name][label] <= seeds.MAX_SEED, (name, label)


@pytest.mark.parametrize(("name", "label", "which"), STARTS, ids=IDS)
def test_the_comment_line_names_the_start_and_the_paper_and_holds_no_energy(
    name: str, label: str, which: int | None
) -> None:
    """Name, DOI and "start made by seeds.py"; no energy."""
    text = (STRUCTURES / "starts" / seeds.file_of(name, label)).read_text()
    comment = text.splitlines()[1]
    assert comment == seeds.comment_of(RECIPE, name, label)
    assert DOI[RECIPE["starts"][name]["paper"]] in comment
    assert "start made by seeds.py" in comment
    assert not re.search(r"energy|hartree|kcal|eh\b|=", comment, re.I)


# --- the rules, on the committed files and on a rebuild ----------------------------------------


@pytest.mark.parametrize(("name", "label", "which"), STARTS, ids=IDS)
def test_a_committed_start_meets_every_rule(name: str, label: str, which: int | None) -> None:
    """Elements, start distances, every rule of the table, bonds, stereochemistry, contacts."""
    entry = RECIPE["starts"][name]
    symbols, coords = _committed(name, label)
    assert symbols == _symbols(name)
    assert seeds.start_problems(seeds.parse(entry["smiles"]), entry, which, coords) == []


@pytest.mark.parametrize(("name", "label", "which"), STARTS, ids=IDS)
def test_a_rebuild_with_the_recorded_seed_meets_every_rule(
    name: str, label: str, which: int | None
) -> None:
    """The same rules on a start rebuilt here. No coordinate is compared with a committed one."""
    entry = RECIPE["starts"][name]
    coords, why = seeds.build(name, entry, which, RECIPE["seeds"][name][label])
    assert coords is not None, why
    assert seeds.start_problems(seeds.parse(entry["smiles"]), entry, which, coords) == []
    _assert_in_frame(name, coords)


def _assert_in_frame(name: str, coords: list[tuple[float, float, float]]) -> None:
    """First atom at the origin, second on +x, third in the xy plane with positive y."""
    a, b, c = RECIPE["starts"][name]["frame"]
    assert coords[a] == pytest.approx((0.0, 0.0, 0.0), abs=1e-6)
    assert coords[b][1] == pytest.approx(0.0, abs=1e-6)
    assert coords[b][2] == pytest.approx(0.0, abs=1e-6)
    assert coords[b][0] > 0
    assert coords[c][2] == pytest.approx(0.0, abs=1e-6) and coords[c][1] > 0


@pytest.mark.parametrize(("name", "label", "which"), STARTS, ids=IDS)
def test_a_start_is_in_its_frame(name: str, label: str, which: int | None) -> None:
    """The committed file is in its frame."""
    _, coords = _committed(name, label)
    _assert_in_frame(name, coords)


TS_STARTS = [s for s in STARTS if s[0] in RESULT_RULES]


@pytest.mark.parametrize(
    ("name", "label", "which"), TS_STARTS, ids=[f"{n}-{label}" for n, label, _ in TS_STARTS]
)
def test_a_transition_state_start_meets_its_own_result_rule(
    name: str, label: str, which: int | None
) -> None:
    """A start is on the side of its own result rule (molecules have none)."""
    assert RESULT_RULES[name](_committed(name, label)[1])


# --- the checks can fail -----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("rule_of", "start_of"), COUNTERPARTS, ids=[f"{a}-rule-on-{b}" for a, b in COUNTERPARTS]
)
def test_wrong_form_each_result_rule_refuses_its_counterpart(rule_of: str, start_of: str) -> None:
    """TS1a endo on exo and the reverse, the same for TS1b, N_14 and N_14_prime."""
    for label in ("start1", "start2"):
        _, coords = _committed(start_of, label)
        assert not RESULT_RULES[rule_of](coords), (rule_of, start_of, label)
        _, own = _committed(rule_of, label)
        assert RESULT_RULES[rule_of](own), (rule_of, label)


def _changed(name: str, edit: Any) -> dict[str, Any]:
    entry = copy.deepcopy(RECIPE["starts"][name])
    edit(entry)
    return entry


def _flip_sign(index: int) -> Any:
    def edit(entry: dict[str, Any]) -> None:
        entry["rules"][index][2] = -entry["rules"][index][2]

    return edit


def _swap_pair(index: int) -> Any:
    """Swap the two H of a ``nearer`` rule: ``nearer(a ; b ; P)`` becomes ``nearer(b ; a ; P)``."""

    def edit(entry: dict[str, Any]) -> None:
        rule = entry["rules"][index]
        assert rule[0] == "nearer"
        rule[1], rule[2] = rule[2], rule[1]

    return edit


def _swap_in_sign(index: int) -> Any:
    """Swap the last two atoms (two H) of a ``sign`` rule."""

    def edit(entry: dict[str, Any]) -> None:
        rule = entry["rules"][index]
        assert rule[0] == "sign"
        rule[1][2], rule[1][3] = rule[1][3], rule[1][2]

    return edit


def _flip_torsion(index: int) -> Any:
    def edit(entry: dict[str, Any]) -> None:
        entry["rules"][index][2] = -entry["rules"][index][2]

    return edit


WRONG_RULES = [
    ("TS1a_n", _flip_sign(2)),
    ("TS1a_n", _flip_sign(3)),
    ("TS1a_x", _flip_sign(2)),
    ("TS1b_x", _flip_sign(1)),
    ("TS3a", _flip_sign(1)),
    ("cyclopentadiene", _flip_sign(0)),
    ("cyclopropene", _flip_sign(0)),
    ("cyclobutene", _flip_sign(0)),
    ("P1a_n", _flip_sign(1)),
    ("TS1a_n", _swap_pair(1)),
    ("TS1b_n", _swap_pair(2)),
    ("TS3a", _swap_pair(2)),
    ("P1a_n", _swap_pair(2)),
    ("TS1a_n", _swap_in_sign(3)),
    ("TS1b_n", _swap_in_sign(4)),
    ("N_14", _flip_torsion(2)),
    ("N_Anti_12", _flip_torsion(2)),
    ("O_Syn_11", _flip_torsion(2)),
    ("O_13", _flip_torsion(3)),
]


@pytest.mark.parametrize(
    ("name", "edit"), WRONG_RULES, ids=[f"{n}-{i}" for i, (n, _) in enumerate(WRONG_RULES)]
)
def test_wrong_rule_one_changed_sign_or_swapped_h_makes_the_start_fail(
    name: str, edit: Any
) -> None:
    """The unchanged table accepts the start; one changed sign or one swapped H refuses it."""
    smiles = RECIPE["starts"][name]["smiles"]
    mol = seeds.parse(smiles)
    changed = _changed(name, edit)
    assert changed["rules"] != RECIPE["starts"][name]["rules"], "the edit changed nothing"
    for label, which in seeds.variants(RECIPE["starts"][name]):
        _, coords = _committed(name, label)
        assert seeds.start_problems(mol, RECIPE["starts"][name], which, coords) == []
        problems = seeds.start_problems(mol, changed, which, coords)
        assert any(p.startswith("rule") for p in problems), (name, label, problems)


def test_the_mirror_image_of_a_proline_transition_state_fails_the_stereochemistry() -> None:
    """The three proline TSs are never reflected: their mirror image is another molecule."""
    for name in ("N_Anti_12", "O_Anti_10", "O_Syn_11"):
        entry = RECIPE["starts"][name]
        mol = seeds.parse(entry["smiles"])
        _, coords = _committed(name, "start1")
        assert seeds.stereo_problems(mol, coords) == []
        mirrored = [(x, y, -z) for x, y, z in coords]
        assert seeds.stereo_problems(mol, mirrored), name


def test_a_broken_bond_and_a_close_contact_are_refused() -> None:
    """The bond check sees a bond pulled apart, the contact check an atom pushed into another."""
    entry = RECIPE["starts"]["cyclopentadiene"]
    mol = seeds.parse(entry["smiles"])
    _, coords = _committed("cyclopentadiene", "start")
    assert seeds.perceived_bond_problems(mol, coords, []) == []
    apart = list(coords)
    apart[1] = (apart[1][0] + 1.0, apart[1][1], apart[1][2])
    assert seeds.perceived_bond_problems(mol, apart, [])
    close = list(coords)
    close[10] = close[0]
    assert seeds.contact_problems(mol, close, [])


def test_the_rule_kinds_mean_what_the_recipe_says() -> None:
    """``closer``, ``nearer``, ``sign`` and ``sameside`` on a small made-up set of points."""
    points = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (3.0, 0.0, 0.0)]
    assert seeds.rule_holds(["closer", [0], [1], [4]], points)
    assert not seeds.rule_holds(["closer", [4], [0], [1]], points)
    assert seeds.rule_holds(["nearer", 1, 4, [0]], points)
    assert not seeds.rule_holds(["nearer", 4, 1, [0]], points)
    assert seeds.rule_holds(["sign", [0, 1, 2, 3], 1], points)
    assert not seeds.rule_holds(["sign", [0, 1, 2, 3], -1], points)
    flat = [*points[:3], (0.0, 0.0, 2.0), (0.0, 0.0, 3.0)]
    assert seeds.rule_holds(["sameside", [0, 1, 2], 3, 4], flat)
    assert not seeds.rule_holds(
        ["sameside", [0, 1, 2], 3, 4], [*points[:3], (0.0, 0.0, 2.0), (0.0, 0.0, -3.0)]
    )
    turn = seeds.torsion(points, 1, 0, 2, 3)
    assert abs(turn) == pytest.approx(90.0)
    assert seeds.rule_holds(["torsion", [1, 0, 2, 3], turn, 5], points)
    assert not seeds.rule_holds(["torsion", [1, 0, 2, 3], -turn, 5], points)
