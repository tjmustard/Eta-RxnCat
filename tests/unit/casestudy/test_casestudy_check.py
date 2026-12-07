"""Formulas, checks and the closed codes (v0.10.1 slice 02, requirements 2 and 3, A1)."""

import copy
import math
from pathlib import Path

import pytest
from casestudy_helpers import (
    DATA,
    Manifest,
    Mutation,
    comparison,
    mutated,
    row,
    structure,
)

from eta_rxncat.casestudy import CODES, check_case, load_case
from eta_rxncat.casestudy.check import half_last_digit, quote_tokens
from eta_rxncat.casestudy.derive import ARITY, evaluate
from eta_rxncat.core import ThermoConfig
from eta_rxncat.orchestrator.reaction import standard_state_shift_kcal_mol

FORMULAS = DATA / "formulas" / "case.yaml"


def value_of(row_id: str) -> float:
    """The recomputed value of a derived row of the formulas case."""
    spec = load_case(FORMULAS)
    item = spec.literature_row(row_id)
    assert item.derivation is not None
    return evaluate(item.derivation, item, spec.operands())


def codes(path: Path) -> list[str]:
    """The distinct codes ``case check`` gives."""
    return sorted({finding.code for finding in check_case(path)})


@pytest.mark.parametrize("case", ["formulas", "minimal"])
def test_the_synthetic_cases_pass(case: str) -> None:
    """No finding on the unmutated cases."""
    assert check_case(DATA / case / "case.yaml") == []


def test_every_formula_recomputes() -> None:
    """The closed set, each against hand arithmetic; the synthetic case uses all of them."""
    spec = load_case(FORMULAS)
    used: set[str] = set()

    def walk(node: object) -> None:
        if not isinstance(node, str):
            used.add(node.formula)  # type: ignore[attr-defined]
            for item in node.inputs:  # type: ignore[attr-defined]
                walk(item)

    for item in spec.literature:
        if item.derivation is not None:
            walk(item.derivation)
    assert used == set(ARITY)
    hartree = 627.5094740631
    # difference(g_sp_plus_corr(A), g_sp_plus_corr(T)): (-76.385) - (-76.43), nested three deep
    assert value_of("V1") == pytest.approx(0.045 * hartree, abs=1e-8)
    # difference(e_opt_from_g(B), A.e_opt): b - a = -76.40 - (-76.42)
    assert value_of("V2") == pytest.approx(0.02 * hartree, abs=1e-8)
    assert value_of("S4") == pytest.approx(41.84 / 4.184, abs=1e-12)
    rt = 8.31446261815324 * 298.15 / 4184.0
    assert value_of("S5") == pytest.approx(rt * math.log(97 / 3), abs=1e-9)
    assert value_of("S5") > 0


def test_standard_state_shift_matches_the_reaction_module_in_both_directions() -> None:
    """1.8943 kcal/mol at 298.15 K; delta_n = -1: 1 atm to 1 M subtracts it, back adds it."""
    shift = standard_state_shift_kcal_mol(ThermoConfig())
    assert shift == pytest.approx(1.8943, abs=5e-5)
    assert value_of("S2") == pytest.approx(10.0 - shift, abs=1e-12)  # 1 atm -> 1 M
    assert value_of("S3") == pytest.approx(10.0 + shift, abs=1e-12)  # 1 M -> 1 atm


def test_standard_state_shift_sign_for_a_positive_delta_n(tmp_path: Path) -> None:
    """delta_n = +1 from 1 atm to 1 M adds the shift."""

    def mutate(m: Manifest) -> None:
        row(m, "S2")["derivation"]["delta_n"] = 1
        row(m, "S2")["value"] = "11.89"

    path = mutated(tmp_path, mutate)
    assert check_case(path) == []


def test_digits_come_from_the_printed_string() -> None:
    """A trailing zero counts; tokens keep two numbers and read U+2212 as a minus."""
    assert half_last_digit("-11.660") == 0.0005
    assert half_last_digit("21.9") == 0.05
    assert half_last_digit("97") == 0.5
    assert quote_tokens("1.21 kcal mol−1 and 1.26 kcal mol−1") == ["1.21", "-1", "1.26", "-1"]
    assert quote_tokens("E = −76.40000000") == ["-76.40000000"]


def _sha(m: Manifest) -> None:
    structure(m, "A")["sha256"] = "0" * 64


def _formula(m: Manifest) -> None:
    structure(m, "A")["formula"] = "H2O2"


def _parity(m: Manifest) -> None:
    structure(m, "A")["multiplicity"] = 2


def _unequal(m: Manifest) -> None:
    row(m, "L1")["transcription"]["sha256_b"] = "0" * 64


def _value_not_in_quote(m: Manifest) -> None:
    row(m, "L2")["source"]["quote"] = "was found to be 1.2 kcal mol−1"


def _si_unequal(m: Manifest) -> None:
    structure(m, "B")["si_energies"][0]["transcription"]["sha256_b"] = "0" * 64


def _ratio_not_in_quote(m: Manifest) -> None:
    row(m, "E1")["source"]["quote"] = "3 2j 4j MTBE 75% 97"


def _missing(m: Manifest) -> None:
    del row(m, "L1")["transcription"]


def _missing_quote(m: Manifest) -> None:
    row(m, "L1")["source"]["quote"] = None


def _missing_si(m: Manifest) -> None:
    del structure(m, "B")["si_energies"][0]["transcription"]


def _derivation(m: Manifest) -> None:
    row(m, "V2")["value"] = "12.560"


def _check(m: Manifest) -> None:
    row(m, "S1")["value"] = "27.0"
    row(m, "S1")["source"]["quote"] = "27.0"


def _stale_known_mismatch(m: Manifest) -> None:
    row(m, "L3")["value"] = "28.2"
    row(m, "L3")["source"]["quote"] = "28.2"


def _unconfirmed_mismatch(m: Manifest) -> None:
    row(m, "L3")["confirmation"] = {"status": "unconfirmed"}


def _mismatch_other_value(m: Manifest) -> None:
    row(m, "L3")["recomputed_value"] = "28.24"


def _mismatch_without_check_row(m: Manifest) -> None:
    m["literature"] = [item for item in m["literature"] if item["id"] != "C2"]


def _implausible(m: Manifest) -> None:
    extra = dict(structure(m, "B")["si_energies"][0])
    extra.update(id="B.e_opt", quantity="e_opt", value_hartree="-70.000000", quote="-70.000000")
    structure(m, "B")["si_energies"].append(extra)


def _no_basis(m: Manifest) -> None:
    del comparison(m, "K1")["gate"]["basis"]


def _no_basis_entry(m: Manifest) -> None:
    comparison(m, "K1")["id"] = "K9"


def _basis_sha(m: Manifest) -> None:
    comparison(m, "K1")["gate"]["basis"]["sha256"] = "0" * 64


def _experimental(m: Manifest) -> None:
    row(m, "L1")["class"] = "experimental"


def _gfn2_level(m: Manifest) -> None:
    comparison(m, "K1")["selector"]["level_id"] = "gfn2_x"


def _gfn2_plan(m: Manifest) -> None:
    comparison(m, "K5")["gate"] = dict(comparison(m, "K1")["gate"], window_kcal_mol=[8.0, 12.0])
    comparison(m, "K5")["literature_id"] = "S4"


def _figure(m: Manifest) -> None:
    gated = comparison(m, "K4")
    gated["selector"] = dict(comparison(m, "K1")["selector"])
    gated["gate"] = dict(comparison(m, "K1")["gate"], window_kcal_mol=[-13.0, -9.0])


def _gfn2_cycle(m: Manifest) -> None:
    # The plan names no energy level, so a cycle reads the last refinement (GFN2).
    comparison(m, "K4")["gate"] = dict(comparison(m, "K1")["gate"], window_kcal_mol=[-13.0, -9.0])
    row(m, "F1")["transcription"]["method"] = "text"


def _known_mismatch_gate(m: Manifest) -> None:
    comparison(m, "K1")["literature_id"] = "L3"


def _margin(m: Manifest) -> None:
    comparison(m, "K1")["gate"]["margin_kcal_mol"] = 0.5


def _outside_window(m: Manifest) -> None:
    comparison(m, "K1")["gate"]["window_kcal_mol"] = [27.5, 31.0]


def _sign_basis(m: Manifest) -> None:
    row(m, "L1")["value"] = "-1.26"
    row(m, "L1")["source"]["quote"] = "−1.26"


def _graph_key(m: Manifest) -> None:
    item = next(s for s in m["structures"] if s["role"] == "minimum")
    del item["smiles"]
    item.update(identity="perceived_graph", index_order="si", graph_key="graph:000000000000")


def _doi(m: Manifest) -> None:
    m["citations"][0]["doi"] = "10.1000/not-listed"


def _plan_bonds(m: Manifest) -> None:
    # a second TS structure under the id of the plans' TS node, with bonds the plans do not declare
    twin = copy.deepcopy(structure(m, "T"))
    twin["id"] = "TS1b_n"
    twin["forming_bonds"] = [[0, 2]]
    twin["breaking_bonds"] = []
    for item in twin["si_energies"]:
        item["id"] = item["id"].replace("T.", "TS1b_n.")
    m["structures"].append(twin)


def _mirror(m: Manifest, *, differs: bool) -> None:
    """``K3e`` on a plan of role ``ensemble``, a copy of ``K3`` (changed when ``differs``)."""
    plan = copy.deepcopy(next(p for p in m["plans"] if p["id"] == "uma"))
    plan["id"], plan["role"] = "uma-ens", "ensemble"
    m["plans"].append(plan)
    copy_of = copy.deepcopy(comparison(m, "K3"))
    copy_of["id"], copy_of["plan"] = "K3e", "uma-ens"
    if differs:
        copy_of["literature_id"] = comparison(m, "K4")["literature_id"]
    m["comparisons"].append(copy_of)


def _mirrored_differs(m: Manifest) -> None:
    _mirror(m, differs=True)


MUTATIONS: list[tuple[str, Mutation]] = [
    ("mirrored_gate_differs", _mirrored_differs),
    ("sha256_mismatch", _sha),
    ("formula_mismatch", _formula),
    ("parity_invalid", _parity),
    ("graph_key_mismatch", _graph_key),
    ("transcription_unequal", _unequal),
    ("transcription_unequal", _value_not_in_quote),
    ("transcription_unequal", _si_unequal),
    ("transcription_unequal", _ratio_not_in_quote),
    ("transcription_missing", _missing),
    ("transcription_missing", _missing_quote),
    ("transcription_missing", _missing_si),
    ("derivation_mismatch", _derivation),
    ("check_mismatch", _check),
    ("check_mismatch", _stale_known_mismatch),
    ("known_mismatch_unconfirmed", _unconfirmed_mismatch),
    ("known_mismatch_unconfirmed", _mismatch_other_value),
    ("known_mismatch_unconfirmed", _mismatch_without_check_row),
    ("implausible_energy", _implausible),
    ("gate_without_basis", _no_basis),
    ("gate_without_basis", _no_basis_entry),
    ("sha256_mismatch", _basis_sha),
    ("gate_on_experimental", _experimental),
    ("gate_on_gfn2", _gfn2_level),
    ("gate_on_gfn2", _gfn2_plan),
    ("gate_on_gfn2", _gfn2_cycle),
    ("gate_on_figure", _figure),
    ("gate_on_known_mismatch", _known_mismatch_gate),
    ("margin_below_1", _margin),
    ("basis_outside_window", _outside_window),
    ("basis_outside_window", _sign_basis),
    ("doi_not_in_readme", _doi),
    ("plan_bonds_differ", _plan_bonds),
]


@pytest.mark.parametrize(
    "code, mutation", MUTATIONS, ids=[f"{c}-{f.__name__.lstrip('_')}" for c, f in MUTATIONS]
)
def test_one_mutation_gives_exactly_its_code(tmp_path: Path, code: str, mutation: Mutation) -> None:
    """Each check-time code from one mutated manifest, and no other code with it."""
    assert codes(mutated(tmp_path, mutation)) == [code]


def test_the_codes_are_closed_and_all_but_the_compare_ones_are_exercised() -> None:
    """Every check code has a mutation; ``manifest_invalid`` is in the loader tests."""
    compare_only = {"unconfirmed_not_gated", "quantity_missing", "plan_run_missing"}
    assert {c for c, _ in MUTATIONS} == set(CODES) - compare_only - {"manifest_invalid"}


def test_an_unconfirmed_gate_passes_check(tmp_path: Path) -> None:
    """``case check`` does not require confirmation; ``case compare`` downgrades."""

    def mutate(m: Manifest) -> None:
        row(m, "V1")["confirmation"] = {"status": "unconfirmed"}

    assert check_case(mutated(tmp_path, mutate)) == []


def test_a_faithful_mirror_is_clean_and_a_removed_mirror_is_found(tmp_path: Path) -> None:
    """R20: ``K3e`` copying ``K3`` is clean; with no ``K3`` to mirror it is a finding.

    Mutation: removing the mirror lookup (or the ``e`` suffix test) fails the second half.
    """
    assert "mirrored_gate_differs" not in codes(
        mutated(tmp_path / "a", lambda m: _mirror(m, differs=False))
    )

    def orphan(m: Manifest) -> None:
        _mirror(m, differs=False)
        m["comparisons"] = [c for c in m["comparisons"] if c["id"] != "K3"]

    assert "mirrored_gate_differs" in codes(mutated(tmp_path / "b", orphan))
