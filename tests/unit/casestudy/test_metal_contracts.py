"""The metal case contracts (v0.10.3, slice 02): a graph minimum (G-A) and a kcal/mol energy (G-B).

All numbers are invented; the synthetic case is the ``formulas`` one of the case-study tests.
"""

import json
from pathlib import Path
from typing import Any

import pytest
from casestudy_helpers import DATA, Manifest, mutated, structure

from eta_rxncat.casestudy import CaseError, check_case, load_case
from eta_rxncat.casestudy.check import perceived_graph_key
from eta_rxncat.casestudy.derive import evaluate
from eta_rxncat.casestudy.models import read_xyz

FORMULAS = DATA / "formulas"
KEY = perceived_graph_key(read_xyz(FORMULAS / "xyz" / "A.xyz"))


def as_graph(manifest: Manifest, **extra: Any) -> dict[str, Any]:
    """Structure A named by its perceived graph instead of its SMILES."""
    item = structure(manifest, "A")
    del item["smiles"]
    item.update({"identity": "perceived_graph", "index_order": "si", "graph_key": KEY} | extra)
    return item


def test_a_perceived_graph_minimum_loads_and_checks(tmp_path: Path) -> None:
    """No SMILES; ``case check`` recomputes the key from the XYZ and agrees."""
    assert KEY.startswith("graph:") and len(KEY) == len("graph:") + 12
    path = mutated(tmp_path, as_graph)
    spec = load_case(path)
    first = spec.structures[0]
    assert (first.identity, first.smiles, first.graph_key) == ("perceived_graph", None, KEY)
    assert check_case(path) == []


def test_a_wrong_graph_key_is_found(tmp_path: Path) -> None:
    """A key that is not the XYZ's is a finding."""
    path = mutated(tmp_path, lambda m: as_graph(m, graph_key="graph:0123456789ab"))
    assert [(f.code, f.subject) for f in check_case(path)] == [("graph_key_mismatch", "A")]


def _on_a_ts(manifest: Manifest) -> None:
    structure(manifest, "T").update(identity="perceived_graph", graph_key=KEY)


def _with_smiles(manifest: Manifest) -> None:
    as_graph(manifest, smiles="O")


def _without_key(manifest: Manifest) -> None:
    del as_graph(manifest)["graph_key"]


def _smiles_order(manifest: Manifest) -> None:
    as_graph(manifest, index_order="smiles")


def _key_on_smiles(manifest: Manifest) -> None:
    structure(manifest, "A")["graph_key"] = KEY


@pytest.mark.parametrize(
    "mutation, message",
    [
        (_on_a_ts, "'T': perceived_graph is for a minimum, not a ts"),
        (_with_smiles, "'A': a perceived_graph minimum has no smiles"),
        (_without_key, "'A': a perceived_graph minimum has graph_key and index_order si"),
        (_smiles_order, "'A': a perceived_graph minimum has graph_key and index_order si"),
        (_key_on_smiles, "'A': graph_key needs identity perceived_graph"),
    ],
)
def test_the_refusals_are_closed(tmp_path: Path, mutation: Any, message: str) -> None:
    """Each wrong shape is refused at load with its own message."""
    with pytest.raises(CaseError, match=message):
        load_case(mutated(tmp_path, mutation))


def kcal_energy(structure_id: str, value: str) -> dict[str, Any]:
    """A relative SI free energy printed in kcal/mol."""
    return {
        "id": f"{structure_id}.g_rel",
        "quantity": "g_opt",
        "level": "synthetic composite",
        "solvent": None,
        "value_kcal_mol": value,
        "quote": f"G = {value} kcal/mol",
        "locator": "S9",
        "transcription": {"method": "text", "sha256_a": "d" * 64, "sha256_b": "d" * 64},
    }


def with_kcal(manifest: Manifest, derived: str = "12.50") -> None:
    """Two kcal/mol SI energies and a literature row derived from their difference."""
    structure(manifest, "A")["si_energies"].append(kcal_energy("A", "-1.25"))
    structure(manifest, "T")["si_energies"].append(kcal_energy("T", "11.25"))
    row = next(r for r in manifest["literature"] if r["id"] == "C2")
    manifest["literature"].append(
        {
            **{k: v for k, v in row.items() if k not in ("check_only_bool", "checks_id")},
            "id": "K9",
            "value": derived,
            "derivation": {"formula": "difference", "inputs": ["A.g_rel", "T.g_rel"]},
        }
    )


def test_a_kcal_si_energy_loads_computes_and_checks(tmp_path: Path) -> None:
    """The operands carry kcal/mol; the hartree plausibility pass skips them."""
    path = mutated(tmp_path, with_kcal)
    spec = load_case(path)
    assert spec.operands()["T.g_rel"].unit == "kcal_mol"
    assert spec.operands()["T.g_opt"].unit == "hartree"
    row = spec.literature_row("K9")
    assert row.derivation is not None
    assert evaluate(row.derivation, row, spec.operands()) == pytest.approx(12.50, abs=1e-12)
    assert check_case(path) == []


def test_a_kcal_value_is_checked_like_any_other(tmp_path: Path) -> None:
    """A wrong derived value and a value missing from its quote are still found."""
    wrong = mutated(tmp_path / "a", lambda m: with_kcal(m, "12.40"))
    assert [f.code for f in check_case(wrong)] == ["derivation_mismatch"]

    def unquoted(manifest: Manifest) -> None:
        with_kcal(manifest)
        structure(manifest, "T")["si_energies"][-1]["quote"] = "G = 11.35 kcal/mol"

    assert [f.code for f in check_case(mutated(tmp_path / "b", unquoted))] == [
        "transcription_unequal"
    ]


@pytest.mark.parametrize("both", [True, False], ids=["both", "neither"])
def test_exactly_one_value_field(tmp_path: Path, both: bool) -> None:
    """Neither two values nor none."""

    def mutate(manifest: Manifest) -> None:
        energy = structure(manifest, "A")["si_energies"][0]
        if both:
            energy["value_kcal_mol"] = "1.0"
        else:
            del energy["value_hartree"]

    with pytest.raises(CaseError, match="exactly one of value_hartree and value_kcal_mol"):
        load_case(mutated(tmp_path, mutate))


def test_a_hartree_difference_with_a_kcal_input_is_refused(tmp_path: Path) -> None:
    """Units are never mixed."""

    def mutate(manifest: Manifest) -> None:
        with_kcal(manifest)
        manifest["literature"][-1]["derivation"]["inputs"] = ["A.g_opt", "T.g_rel"]

    with pytest.raises(CaseError, match="difference needs two energies of one unit"):
        load_case(mutated(tmp_path, mutate))


def test_a_case_without_the_fields_dumps_none_of_them() -> None:
    """The defaults leave no key."""
    dump = json.dumps(load_case(FORMULAS / "case.yaml").model_dump(mode="json"))
    assert not [k for k in ("identity", "graph_key", "value_kcal_mol") if f'"{k}"' in dump]
