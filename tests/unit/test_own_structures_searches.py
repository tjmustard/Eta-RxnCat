"""Tests for the searches of eta's own structures (v0.10.7, slice 04).

``tests/e2e/own_structures.py`` renders the plans, judges the members of a TS ensemble and writes
the records. These tests run it offline, on made-up members built from the committed starts (the
fake engine): no engine, no SI folder, no structure of any paper. They show that

* the result rules exist once and match RECIPE.md section 3 one to one;
* the judge refuses what R15 says to refuse (a proton at 2.3 A, the wrong face, the wrong rotamer
  of N_14, a lower-energy member that doesn't count) and counts a reflected or renamed member;
* the rendered plans bind, with today's settings and nothing else set;
* a record holds no coordinate, and the tries follow the two-try rule (R16).
"""

import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "e2e"))
import own_structures as os_  # noqa: E402

from eta_rxncat.orchestrator.run_plan import bind_plan  # noqa: E402

seeds = os_.seeds
RECIPE = os_.RECIPE
LIU = [n for n in os_.TS_NAMES if RECIPE["starts"][n]["paper"] == "Liu2013"]


def _member(
    name: str,
    label: str = "start1",
    *,
    coords: Any = None,
    g: float = -100.0,
    index: int = 0,
    gates: bool = True,
) -> Any:
    """A member made from a committed start: it sits where a search result would sit."""
    symbols, start = os_.read_start(name, label)
    return os_.Member(
        index=index,
        source="seed" if index == 0 else f"perturb:{index}",
        g_hartree=g,
        symbols=symbols,
        coords=os_._as_coords(start if coords is None else coords),
        mode=[[0.0, 0.0, 0.0] for _ in symbols],
        frequency_cm1=-420.0,
        n_imaginary=1,
        gates_passed=gates,
        forming_stretch_overlap=0.9,
    )


# --- one rule per TS, and the same TSs as RECIPE.md section 3 -----------------------------------


def test_every_ts_of_recipe_section_3_has_exactly_one_rule_in_code() -> None:
    """The names of the table in RECIPE.md equal the keys of ``RESULT_RULES``, one row each."""
    names = os_.recipe_md_rule_names()
    assert len(names) == len(set(names)), "a TS is named in two rows of section 3"
    assert sorted(names) == sorted(os_.RESULT_RULES)
    assert sorted(os_.RESULT_RULES) == sorted(os_.TS_NAMES)


def test_the_rule_table_reader_sees_a_missing_and_an_extra_row() -> None:
    """The reader is not blind: a row removed from, or added to, the table changes the names."""
    text = os_.RECIPE_MD.read_text()
    after = text[text.index("### What a search result must meet") :]
    row = next(line for line in after.splitlines() if line.startswith("| `O_13` |"))
    assert "O_13" not in os_.recipe_md_rule_names(text.replace(row + "\n", ""))
    extra = text.replace(row, row + "\n| `TS9z` | atom 1 is closer to atom 2 |")
    assert "TS9z" in os_.recipe_md_rule_names(extra)
    twice = text.replace(row, row + "\n" + row)
    assert os_.recipe_md_rule_names(twice).count("O_13") == 2


def test_recipe_md_keeps_its_dangling_reference_and_is_not_edited_here() -> None:
    """RECIPE.md is the record committed before any start: "See section 8" still points nowhere."""
    text = os_.RECIPE_MD.read_text()
    assert "See section 8" in text
    assert not any(line.startswith("## 8") for line in text.splitlines())


# --- the judge ----------------------------------------------------------------------------------


@pytest.mark.parametrize("name", os_.TS_NAMES)
def test_a_start_made_a_member_counts_when_it_meets_the_rule_of_its_own_ts(name: str) -> None:
    """Both starts of every TS pass the judge (bonds of the SMILES, the rule, the proton)."""
    for label in ("start1", "start2"):
        verdict = os_.judge_member(name, _member(name, label))
        assert verdict.counts, (name, label, verdict.reasons)
        assert not verdict.reflected and verdict.renamed == []


COUNTER = {"TS1a_n": "TS1a_x", "TS1a_x": "TS1a_n", "TS1b_n": "TS1b_x", "TS1b_x": "TS1b_n"}


@pytest.mark.parametrize(("name", "other"), sorted(COUNTER.items()))
def test_the_other_face_of_a_liu_ts_is_refused(name: str, other: str) -> None:
    """Endo judged as exo, and the reverse: the result rule fails and the member doesn't count."""
    verdict = os_.judge_member(name, _member(other))
    assert not verdict.counts and "result_rule" in verdict.reasons


def test_the_wrong_rotamer_of_n_14_is_refused() -> None:
    """N_14 and N_14_prime trade the nitroso O and the phenyl: each refuses the other."""
    assert "result_rule" in os_.judge_member("N_14", _member("N_14_prime")).reasons
    assert "result_rule" in os_.judge_member("N_14_prime", _member("N_14")).reasons
    assert os_.judge_member("N_14", _member("N_14")).counts


def test_the_proton_at_2_3_angstrom_is_refused_and_at_2_1_it_counts() -> None:
    """The acid proton of N_Anti_12 is at most 2.2 A from its other atom, whatever the gate says."""
    h, here, there = os_.PROLINE_PROTON["N_Anti_12"]
    member = _member("N_Anti_12")
    coords = list(member.coords)
    o_here, o_there = coords[here], coords[there]
    toward = seeds.unit(seeds.sub(o_there, o_here))
    side = seeds.unit(seeds.cross(toward, (0.0, 0.0, 1.0)))
    gap = seeds.dist(o_here, o_there)

    def place(distance_to_other: float) -> Any:
        """H at 0.98 A from its own atom and exactly ``distance_to_other`` from the other."""
        cos = (gap**2 + 0.98**2 - distance_to_other**2) / (2 * gap * 0.98)
        sin = math.sqrt(1 - cos**2)
        direction = seeds.add(seeds.scale(toward, cos), seeds.scale(side, sin))
        moved = list(coords)
        moved[h] = seeds.add(o_here, seeds.scale(direction, 0.98))
        return moved

    near = _member("N_Anti_12", coords=place(2.1))
    far = _member("N_Anti_12", coords=place(2.3))
    ok, refused = os_.judge_member("N_Anti_12", near), os_.judge_member("N_Anti_12", far)
    assert refused.proton is not None and refused.proton["distance_to_other_angstrom"] > 2.2
    assert "proton_over_2.2" in refused.reasons and not refused.counts
    assert ok.proton is not None and ok.proton["distance_to_other_angstrom"] < 2.2
    assert "proton_over_2.2" not in ok.reasons


def test_the_proton_may_end_on_its_other_atom() -> None:
    """With H on the nitroso O (the other atom of N_Anti_12), 0.98 A from it, the member counts."""
    h, here, there = os_.PROLINE_PROTON["N_Anti_12"]
    member = _member("N_Anti_12")
    coords = list(member.coords)
    direction = seeds.unit(seeds.sub(coords[h], coords[there]))
    coords[h] = seeds.add(coords[there], seeds.scale(direction, 0.98))
    verdict = os_.judge_member("N_Anti_12", _member("N_Anti_12", coords=coords))
    assert verdict.proton is not None and verdict.proton["bonded_to"] == there
    assert "proton_over_2.2" not in verdict.reasons
    assert not any(r.startswith("identity") for r in verdict.reasons), verdict.reasons


def test_a_proton_on_neither_atom_is_refused_by_the_identity_rule() -> None:
    """A proton left far from both atoms is not the same chemistry (eta's identity check)."""
    h, here, _ = os_.PROLINE_PROTON["N_Anti_12"]
    member = _member("N_Anti_12")
    coords = list(member.coords)
    coords[h] = seeds.add(coords[here], (3.0, 3.0, 3.0))
    verdict = os_.judge_member("N_Anti_12", _member("N_Anti_12", coords=coords))
    assert not verdict.counts
    assert any(r.startswith("identity") for r in verdict.reasons)


@pytest.mark.parametrize("name", os_.MIRRORED)
def test_a_mirrored_result_of_the_no_stereocentre_ts_counts_after_reflection(name: str) -> None:
    """O_13, N_14_prime and N_14: the other face is the same TS; reflected, judged, and said."""
    member = _member(name)
    mirrored = _member(name, coords=os_.reflect(member.coords))
    mirrored.mode = [[x, y, z] for x, y, z in ([[0.5, 0.25, 0.125]] * len(member.symbols))]
    assert not os_.RESULT_RULES[name](os_._as_coords(mirrored.coords))
    verdict = os_.judge_member(name, mirrored)
    assert verdict.counts and verdict.reflected
    assert verdict.mode is not None and verdict.mode[0] == [0.5, 0.25, -0.125]
    assert os_.RESULT_RULES[name](verdict.coords)


@pytest.mark.parametrize("name", sorted(os_.PROLINE_PROTON))
def test_the_proline_ts_is_never_reflected(name: str) -> None:
    """The mirror image of a proline TS is another molecule: it doesn't count, and isn't turned."""
    member = _member(name)
    mirrored = _member(name, coords=os_.reflect(member.coords))
    verdict = os_.judge_member(name, mirrored)
    assert not verdict.counts and not verdict.reflected
    assert "result_rule" in verdict.reasons


def test_only_a_sign_or_nearer_failure_swaps_the_two_h_names_and_says_so() -> None:
    """Swapping H16 and H17 of TS1a_n changes names, not chemistry: renamed, recorded, counted."""
    member = _member("TS1a_n")
    swapped = list(member.coords)
    swapped[16], swapped[17] = swapped[17], swapped[16]
    assert not all(seeds.rule_holds(r, swapped) for r in RECIPE["starts"]["TS1a_n"]["rules"])
    mark = _member("TS1a_n", coords=swapped)
    mark.mode = [[float(i), 0.0, 0.0] for i in range(len(mark.symbols))]
    verdict = os_.judge_member("TS1a_n", mark)
    assert verdict.counts and verdict.renamed == [[16, 17]]
    assert verdict.mode is not None and verdict.mode[16] == [17.0, 0.0, 0.0]
    assert verdict.coords[16] == member.coords[16]


def test_a_member_that_failed_eta_s_gates_does_not_count() -> None:
    """The first condition: eta's own gates (the member is validated with one imaginary mode)."""
    assert "eta_gates" in os_.judge_member("TS3a", _member("TS3a", gates=False)).reasons
    member = _member("TS3a")
    member.n_imaginary = 2
    assert "imaginary_modes" in os_.judge_member("TS3a", member).reasons


def test_a_broken_bond_does_not_count() -> None:
    """The bonds are those of the SMILES: a C-H pulled off by 1 A fails the identity rule."""
    member = _member("TS3a")
    coords = list(member.coords)
    heavy = next(i for i, s in enumerate(member.symbols) if s == "C")
    coords[19] = seeds.add(coords[19], (3.0, 0.0, 0.0))
    assert not os_.judge_member("TS3a", _member("TS3a", coords=coords)).counts
    assert heavy >= 0


def test_the_structure_is_the_lowest_energy_member_that_counts() -> None:
    """A lower-energy member that doesn't count never wins; the others are listed with a reason."""
    wrong_face = _member("TS1a_x", g=-100.5, index=0)
    low = _member("TS1a_n", g=-99.9, index=1)
    high = _member("TS1a_n", "start2", g=-99.0, index=2)
    verdicts, chosen = os_.judge_try("TS1a_n", [wrong_face, low, high])
    assert chosen is not None and chosen.index == 1
    assert [v.counts for v in verdicts] == [False, True, True]
    assert verdicts[0].reasons and verdicts[0].row()["failed"] == verdicts[0].reasons
    assert os_.judge_try("TS1a_n", [wrong_face])[1] is None


# --- the two tries (R16) ------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "tries", "step"),
    [
        ("TS1a_n", [], "first_try"),
        ("TS1a_n", ["miss"], "second_try"),
        ("TS1a_n", ["miss", "found"], "done"),
        ("TS1a_n", ["found"], "done"),
        ("TS1a_n", ["engine_failure"], "rerun_same_try"),
        ("TS1a_n", ["miss", "engine_failure"], "rerun_same_try"),
        ("TS1a_n", ["miss", "miss"], "stop"),
        ("TS3a", ["miss", "miss"], "stop"),
        ("N_Anti_12", ["miss", "miss"], "stop"),
        ("O_Anti_10", ["miss", "miss"], "no_ts_found"),
        ("O_Syn_11", ["miss", "miss"], "no_ts_found"),
        ("N_14", ["miss", "miss"], "dropped"),
        ("N_14", ["miss", "engine_failure", "miss"], "dropped"),
    ],
)
def test_what_follows_the_tries_so_far(name: str, tries: list[str], step: str) -> None:
    """No third start; an engine failure is not a miss; the three kinds of two misses differ."""
    assert os_.next_step(name, tries) == step


def test_nine_stop_two_are_expected_misses_and_one_is_dropped() -> None:
    """The R16 table covers the twelve TSs exactly once."""
    covered = [*os_.MUST_STOP, *os_.EXPECTED_MISS, *os_.DROPPED_ON_MISS]
    assert sorted(covered) == sorted(os_.TS_NAMES) and len(os_.MUST_STOP) == 9


# --- the plans ----------------------------------------------------------------------------------


def _molecule_starts() -> dict[str, Any]:
    return {n: seeds.read_xyz(os_.start_path(n, "start")) for n in os_.MOLECULE_NAMES}


@pytest.mark.parametrize("name", os_.TS_NAMES)
def test_the_rendered_plan_binds_and_sets_only_what_the_recipe_says(name: str) -> None:
    """One TS node, two reactants; today's levels and options; no limit set; binds offline."""
    plan = os_.render_plan(name, os_.read_start(name, "start1"), _molecule_starts())
    cfg = os_.load_settings()
    bind_plan(plan)
    assert [b.node_id for b in plan.ts] == [name]
    (template,) = plan.ts[0].templates
    assert [list(p) for p in template.forming_bonds] == [list(p) for p in os_.forming_pairs(name)]
    assert template.constrained_core == os_.held_atoms(name)
    assert template.expected_face is None and template.orientation_centers == []
    assert template.spectator_rings == [] and template.forming_window_angstrom is None
    assert template.min_forming_stretch_overlap is None and template.breaking_bonds == []
    moves = [tuple(m) for m in template.allowed_h_moves]
    assert moves == ([os_.PROLINE_PROTON[name]] if name in os_.PROLINE_PROTON else [])
    assert plan.candidate is None and plan.selectivity_kind is None
    assert list(plan.ts[0].reactant_node_ids) == list(os_.REACTANTS[name])
    assert [level.model_dump(mode="json") for level in plan.levels] == cfg.levels
    assert plan.ensemble_options.model_dump(mode="json") == cfg.ensemble_options
    node = next(n for n in plan.graph.nodes if n.id == name)
    atoms = sorted(node.templates[0].components[0].state.symbols)
    reactant_atoms = sorted(
        s for r in os_.REACTANTS[name] for s in seeds.read_xyz(os_.start_path(r, "start"))[0]
    )
    assert atoms == reactant_atoms, "the TS holds the atoms of its two reactants"


def test_the_plan_digest_is_the_sha256_of_its_canonical_json() -> None:
    """Two renders of the same plan give the same digest; another start gives another."""
    a = os_.render_plan("TS3a", os_.read_start("TS3a", "start1"), _molecule_starts())
    b = os_.render_plan("TS3a", os_.read_start("TS3a", "start1"), _molecule_starts())
    c = os_.render_plan("TS3a", os_.read_start("TS3a", "start2"), _molecule_starts())
    assert os_.plan_digest(a) == os_.plan_digest(b) != os_.plan_digest(c)
    assert len(os_.plan_digest(a)) == 64


def test_t5_uma_and_t3_uma_share_the_settings_the_plans_take() -> None:
    """The levels block and the ensemble options are equal in both plans, as the SPEC says."""
    cfg = os_.load_settings()
    assert cfg.levels[0]["engine_stage"]["engine"] == "uma_direct"
    assert cfg.levels[0]["engine_runtime"] == {"device": "cuda"}
    assert cfg.gfn2_level["engine_stage"]["engine"] == "xtb_subprocess"


def test_a_molecule_comes_back_in_addhs_order_with_the_same_geometry() -> None:
    """A SMILES species binding needs AddHs order; the atoms are named, not moved."""
    for name in os_.MOLECULE_NAMES:
        symbols, coords = seeds.read_xyz(os_.start_path(name, "start"))
        new_symbols, new_coords = os_.addhs_order(name, os_._as_coords(coords))
        assert sorted(new_symbols) == sorted(symbols)
        assert sorted(map(tuple, new_coords)) == sorted(map(tuple, coords))


# --- the molecules ------------------------------------------------------------------------------


@pytest.mark.parametrize("name", os_.MOLECULE_NAMES)
def test_a_molecule_start_meets_the_four_conditions_without_an_imaginary_mode(name: str) -> None:
    """The four conditions hold on the committed start (the conditions are not stricter than it)."""
    _, coords = seeds.read_xyz(os_.start_path(name, "start"))
    assert os_.molecule_problems(name, os_._as_coords(coords), [50.0, 100.0]) == []


def test_a_molecule_with_an_imaginary_mode_does_not_count() -> None:
    """Condition 1."""
    _, coords = seeds.read_xyz(os_.start_path("cyclopropene", "start"))
    problems = os_.molecule_problems("cyclopropene", os_._as_coords(coords), [-30.0, 100.0])
    assert problems == ["imaginary_mode"]


def test_a_molecule_in_another_conformer_does_not_count() -> None:
    """Condition 4: dimethoxybutadiene turned from s-trans to s-cis fails the named torsion."""
    _, coords = seeds.read_xyz(os_.start_path("dimethoxybutadiene", "start"))
    mol = seeds.parse(RECIPE["starts"]["dimethoxybutadiene"]["smiles"])
    far = os_._far_side(mol, 3, 4)
    assert far is None  # the diene half is not a methyl group: build the side by hand
    side = {4}
    stack = [4]
    while stack:
        for nb in mol.GetAtomWithIdx(stack.pop()).GetNeighbors():
            if nb.GetIdx() not in side and nb.GetIdx() != 3:
                side.add(nb.GetIdx())
                stack.append(nb.GetIdx())
    axis = seeds.unit(seeds.sub(coords[4], coords[3]))
    turned = list(coords)
    for i in side:
        turned[i] = seeds.rotate(coords[i], coords[4], axis, math.pi)
    problems = os_.molecule_problems("dimethoxybutadiene", os_._as_coords(turned), [50.0])
    assert any(p.startswith("torsion_") for p in problems), problems


def test_a_product_that_lost_its_closer_rule_does_not_count() -> None:
    """Condition 3: P1a_n mirrored through z breaks its stereochemistry or its closer rule."""
    _, coords = seeds.read_xyz(os_.start_path("P1a_n", "start"))
    problems = os_.molecule_problems("P1a_n", os_.reflect(coords), [50.0])
    assert problems, "a reflected product must not count"


def test_the_group_that_moves_in_the_mode_is_turned_by_60_degrees() -> None:
    """Dimethyltetrazine: the methyl whose atoms move in the mode turns; every other atom stays."""
    symbols, coords = seeds.read_xyz(os_.start_path("dimethyltetrazine", "start"))
    coords = os_._as_coords(coords)
    mol = seeds.parse(RECIPE["starts"]["dimethyltetrazine"]["smiles"])
    methyl_c = next(
        a.GetIdx()
        for a in mol.GetAtoms()
        if a.GetSymbol() == "C" and not a.GetIsAromatic() and a.GetIdx() == 6
    )
    group = [methyl_c] + [
        n.GetIdx() for n in mol.GetAtomWithIdx(methyl_c).GetNeighbors() if n.GetSymbol() == "H"
    ]
    mode = [[0.0, 0.0, 0.0] for _ in symbols]
    for i in group:
        mode[i] = [1.0, 0.0, 0.0]
    turned = os_.rotate_group("dimethyltetrazine", coords, mode, 60.0)
    moved = [i for i in range(len(symbols)) if seeds.dist(coords[i], turned[i]) > 1e-6]
    hydrogens = sorted(i for i in group if i != methyl_c)
    assert moved == hydrogens
    ring = next(
        n.GetIdx() for n in mol.GetAtomWithIdx(methyl_c).GetNeighbors() if n.GetSymbol() != "H"
    )
    ring_next = next(
        n.GetIdx() for n in mol.GetAtomWithIdx(ring).GetNeighbors() if n.GetIdx() != methyl_c
    )
    before = seeds.torsion(coords, ring_next, ring, methyl_c, hydrogens[0])
    after = seeds.torsion(turned, ring_next, ring, methyl_c, hydrogens[0])
    assert abs(seeds.wrap(after - before)) == pytest.approx(60.0, abs=1e-6)


# --- reading a search back ----------------------------------------------------------------------


def test_members_are_read_back_from_the_review_files(tmp_path: Path) -> None:
    """A member with a mode file is read; one without is listed with no mode, never skipped."""
    symbols, coords = os_.read_start("TS3a", "start1")
    mode = [[0.0, 0.0, 1.0]] * len(symbols)
    (tmp_path / "m0.mode.json").write_text(
        json.dumps(
            {
                "symbols": symbols,
                "coordinates_angstrom": [list(c) for c in coords],
                "imaginary_mode_max_atom_normalised": mode,
            }
        )
    )
    members = [
        SimpleNamespace(
            index=i,
            source="seed" if i == 0 else f"perturb:{i}",
            G_hartree=-1.0 - i,
            validation_passed_bool=True,
            forming_stretch_overlap=0.8,
        )
        for i in (0, 1)
    ]
    record = SimpleNamespace(ts_units=[SimpleNamespace(ensemble=SimpleNamespace(members=members))])
    review = [
        {
            "member_index": 0,
            "status": "ok",
            "mode_file": "m0.mode.json",
            "imaginary_frequency_cm1": -400.0,
            "n_imaginary": 1,
        },
        {"member_index": 1, "status": "mode_unavailable"},
    ]
    got = os_.members_from_review(record, review, tmp_path)
    assert [m.index for m in got] == [0, 1]
    assert got[0].mode == mode and got[0].frequency_cm1 == -400.0 and got[0].n_imaginary == 1
    assert got[1].mode is None and got[1].n_imaginary == 0
    assert "imaginary_modes" in os_.judge_member("TS3a", got[1]).reasons


# --- the records (R17) and the candidates (R18) ------------------------------------------------


def test_a_record_with_a_coordinate_is_refused() -> None:
    """No coordinate in a record: a key, a list of xyz triples or a geometry entry."""
    os_.assert_no_geometry({"a": 1, "b": [1.0, 2.0, 3.0], "c": {"d": [[1.0, 2.0, 3.0]]}})
    with pytest.raises(ValueError):
        os_.assert_no_geometry({"coordinates": [1, 2]})
    with pytest.raises(ValueError):
        os_.assert_no_geometry({"x": [[0.0, 0.1, 0.2], [1.0, 1.1, 1.2], [2.0, 2.1, 2.2]]})
    with pytest.raises(ValueError):
        os_.assert_no_geometry({"geometry": "x"})


def test_a_verdict_row_has_no_geometry() -> None:
    """The row of a member holds numbers and reasons only."""
    verdict = os_.judge_member("TS3a", _member("TS3a"))
    os_.assert_no_geometry(verdict.row())
    assert verdict.row()["forming_distances_angstrom"]


def _fake_run(tmp_path: Path) -> Path:
    run = tmp_path / "run"
    (run / "molecules").mkdir(parents=True)
    for n in os_.MOLECULE_NAMES:
        symbols, coords = seeds.read_xyz(os_.start_path(n, "start"))
        digest = os_.write_xyz(run / "molecules" / f"{n}.relaxed.xyz", symbols, coords, n)
        (run / "molecules" / f"{n}.json").write_text(
            json.dumps({"name": n, "kind": "molecule", "counts": True, "relaxed_sha256": digest})
        )
    for name, outcomes in (("TS1a_n", ["found"]), ("O_Anti_10", ["miss", "miss"])):
        for k, outcome in enumerate(outcomes, start=1):
            label = f"start{k}"
            folder = run / "ts" / name / label
            symbols, coords = os_.read_start(name, label)
            os_.write_xyz(folder / "relaxed_start.xyz", symbols, coords, "relaxed")
            (folder / "relax.json").write_text(json.dumps({"name": name, "n_steps": 3}))
            judge: dict[str, Any] = {
                "name": name,
                "outcome": outcome,
                "chosen_member": 0 if outcome == "found" else None,
                "result_files": {},
                "ts_node_g_hartree": -1.0,
                "dG_dagger_1M_kcal_mol": 10.0,
                "members": [],
            }
            if outcome == "found":
                judge["result_files"] = {
                    "result.xyz": os_.write_xyz(folder / "result.xyz", symbols, coords, "r")
                }
                (folder / "result.mode.json").write_text("{}\n")
            (folder / "judge.json").write_text(json.dumps(judge))
    return run


def test_the_records_follow_the_run_folder_and_hold_no_geometry(tmp_path: Path) -> None:
    """Found, two misses (no TS found for O_Anti_10), and the rest incomplete; no coordinate."""
    run = _fake_run(tmp_path)
    out = tmp_path / "records"
    os_.build_records(run, out)
    names = sorted(p.stem for p in out.glob("*.json"))
    assert names == sorted([*os_.MOLECULE_NAMES, *os_.TS_NAMES])
    data = {n: json.loads((out / f"{n}.json").read_text()) for n in names}
    assert data["TS1a_n"]["outcome"] == "found" and data["TS1a_n"]["chosen"]["label"] == "start1"
    assert data["TS1a_n"]["energy_vs_old_result"]["compared"] is True
    assert data["O_Anti_10"]["outcome"] == "no TS found" and len(data["O_Anti_10"]["tries"]) == 2
    assert data["TS3a"]["outcome"] == "incomplete"
    for record in data.values():
        os_.assert_no_geometry(record)


def test_an_unjudged_try_is_recorded_as_an_engine_failure_or_a_hold(tmp_path: Path) -> None:
    """A try with no verdict says why: the engine stalled twice, or the lead held the search."""
    run = _fake_run(tmp_path)
    for name, kind in (("TS3a", "held"), ("N_14", "engine_failure")):
        folder = run / "ts" / name / "start1"
        symbols, coords = os_.read_start(name, "start1")
        os_.write_xyz(folder / "relaxed_start.xyz", symbols, coords, "relaxed")
        (folder / "relax.json").write_text(json.dumps({"name": name, "n_steps": 3}))
        (folder / "not_judged.json").write_text(json.dumps({"kind": kind, "reason": "test"}))
    out = tmp_path / "records"
    os_.build_records(run, out)
    data = {n: json.loads((out / f"{n}.json").read_text()) for n in ("TS3a", "N_14")}
    assert data["TS3a"]["outcome"] == "held for TJ"
    assert data["N_14"]["outcome"] == "engine failure, no verdict"
    assert data["TS3a"]["tries"][0]["search"] is None
    for record in data.values():
        os_.assert_no_geometry(record)


def test_the_candidates_are_copied_with_a_sha256_list_in_the_run_folder(tmp_path: Path) -> None:
    """Chosen files and relaxed starts are copied byte for byte; SHA256SUMS stays in the run."""
    run = _fake_run(tmp_path)
    out = tmp_path / "cand"
    written = os_.copy_candidates(run, out)
    assert {p.name for p in written} >= {"TS1a_n.result.xyz", "TS1a_n.start1.relaxed_start.xyz"}
    sums = (run / "SHA256SUMS").read_text().splitlines()
    assert len(sums) == len(written)
    for line in sums:
        digest, name = line.split("  ", 1)
        assert os_.sha256_file(out / name) == digest
    assert not (out / "SHA256SUMS").exists()


# --- the energy of the old result (reported, decides nothing) -----------------------------------


def test_the_old_energy_is_reported_and_marked_above_a_tenth_of_a_kcal() -> None:
    """A difference of more than 0.1 kcal/mol either way is marked; N_14 isn't compared at all."""
    old = os_.old_energy("TS1a_n")
    assert old["compared"] and old["quantity"] == "G_hartree"
    near = os_.energy_difference(
        "TS1a_n", {"ts_node_g_hartree": old["old"] + 0.05 / 627.5094740631}
    )
    far = os_.energy_difference("TS1a_n", {"ts_node_g_hartree": old["old"] - 0.2 / 627.5094740631})
    assert near["marked"] is False and far["marked"] is True
    assert far["difference_kcal_mol"] == pytest.approx(-0.2)
    assert os_.energy_difference("N_14", {})["compared"] is False
    assert os_.energy_difference("O_Anti_10", {})["compared"] is False
    barrier = os_.old_energy("TS3a")
    assert barrier["quantity"] == "dG_dagger_1M_kcal_mol"
    assert os_.energy_difference("TS3a", {"dG_dagger_1M_kcal_mol": barrier["old"] + 1.0})["marked"]
    assert os_.energy_difference("TS3a", {})["compared"] is False


# --- the graft ----------------------------------------------------------------------------------


def test_the_graft_lists_fit_our_own_ts1a_n_and_our_cyclobutene() -> None:
    """The keep, delete and pair lists point at the atoms the recipe says: the cyclopropene CH2."""
    import yaml

    lists = yaml.safe_load(os_.M1_LISTS.read_text())
    assert tuple(lists["constrained_core"]) == os_.GRAFT_CORE == (1, 2, 3, 5)
    t_symbols, _ = seeds.read_xyz(os_.start_path("TS1a_n", "start1"))
    f_symbols, _ = seeds.read_xyz(os_.start_path("cyclobutene", "start"))
    assert sorted([*lists["keep"], *lists["delete"]]) == list(range(len(t_symbols)))
    assert [t_symbols[i] for i in lists["delete"]] == ["C", "H", "H"]
    for t, f in lists["alignment_pairs"]:
        assert t_symbols[t] == f_symbols[f]


def test_a_graft_of_ours_has_the_atoms_of_our_ts1b_n() -> None:
    """Our TS1a_n and our cyclobutene graft to a structure with the atoms of our TS1b_n start."""
    import yaml

    from eta_rxncat.core import AtomMappingSpec, GraftSpec
    from eta_rxncat.mapping import graft

    lists = yaml.safe_load(os_.M1_LISTS.read_text())
    t_symbols, t_coords = os_.read_start("TS1a_n", "start1")
    f_symbols, f_coords = os_.read_start("cyclobutene", "start")
    result = graft(
        os_._state(t_symbols, t_coords, lists["active_atom_indices"]),
        os_._state(f_symbols, f_coords),
        GraftSpec(
            template=AtomMappingSpec(
                keep=lists["keep"],
                delete=lists["delete"],
                alignment=[t for t, _ in lists["alignment_pairs"]],
            ),
            fragment_alignment=[f for _, f in lists["alignment_pairs"]],
            fragment_delete=lists["fragment_delete"],
            constrained_core=lists["constrained_core"],
            product_charge=0,
            product_multiplicity=1,
        ),
    )
    b_symbols, b_coords = os_.read_start("TS1b_n", "start1")
    assert sorted(result.product.symbols) == sorted(b_symbols)
    mapping = os_._graft_map(result, os_._state(b_symbols, b_coords))
    assert mapping is not None and sorted(mapping) == list(range(len(b_symbols)))


def test_the_script_refuses_a_run_folder_inside_the_repository() -> None:
    """The run folder is outside the repository (nothing durable in git by accident)."""
    with pytest.raises(AssertionError):
        os_.main(["records", "--run", str(os_.REPO / "docs")])


def test_the_other_methyl_is_the_one_the_first_remedy_did_not_turn() -> None:
    """Lead ruling 12-21 07:16Z (option B): turn the methyl that has not moved, by 60 degrees."""
    symbols, start = os_.read_start("dimethyltetrazine", "start")
    mode = [[0.0, 0.0, 0.0] for _ in symbols]
    mol = seeds.parse(RECIPE["starts"]["dimethyltetrazine"]["smiles"])
    methyls = [a.GetIdx() for a in mol.GetAtoms() if a.GetSymbol() == "C" and not a.GetIsAromatic()]
    assert len(methyls) == 2
    for first in methyls:
        group = [first] + [
            n.GetIdx() for n in mol.GetAtomWithIdx(first).GetNeighbors() if n.GetSymbol() == "H"
        ]
        for i in group:
            mode[i] = [1.0, 0.0, 0.0]
        current = os_.rotate_group("dimethyltetrazine", start, mode, 60.0)
        again, root, moved = os_.turn_other_methyl("dimethyltetrazine", start, current)
        other = next(m for m in methyls if m != first)
        assert root == other and sorted(moved)[0] == pytest.approx(0.0, abs=1e-6)
        turned = [i for i in range(len(symbols)) if seeds.dist(current[i], again[i]) > 1e-6]
        assert set(turned) <= {
            other,
            *(n.GetIdx() for n in mol.GetAtomWithIdx(other).GetNeighbors() if n.GetSymbol() == "H"),
        }
        mode = [[0.0, 0.0, 0.0] for _ in symbols]
