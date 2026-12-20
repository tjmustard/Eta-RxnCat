"""``NodeDifference.energy`` and ``case compare`` on ΔE (v0.10.3 slice 01, ADR-0093)."""

import json
from pathlib import Path
from typing import Any

import pytest
from casestudy_helpers import DATA, Manifest, comparison, fake_run, mutated
from si_data import named, requires_cpa

from eta_rxncat.casestudy import compare_case, load_case, write_comparison
from eta_rxncat.orchestrator.reporting import RunPair, summarize, summary_text

HARTREE = 627.5094740631
TESTS = Path(__file__).resolve().parents[2]
CASES = TESTS / "e2e" / "data" / "cases"
FIXTURES = TESTS / "fixtures" / "v0.10.1"
E_UMA = {"cyclobutene": -154.9, "cyclopentadiene": -193.9, "TS1b_n": -348.78}


def energy_case(tmp_path: Path) -> Path:
    """The formulas case with K1 comparing ΔE."""

    def mutate(m: Manifest) -> None:
        comparison(m, "K1")["selector"]["energy"] = "e"

    return mutated(tmp_path, mutate)


def summary_with_e(tmp_path: Path, case: Path, energies: dict[str, float]) -> Path:
    """The uma run of the case, its nodes also holding ``energies``."""
    pair = fake_run(case.parent / "plans" / "uma.plan.json")
    nodes = {
        node_id: node.model_copy(update={"e_hartree_by_level": {"uma": energies[node_id]}})
        if node_id in energies
        else node
        for node_id, node in pair.run.nodes.items()
    }
    run = pair.run.model_copy(update={"nodes": nodes})
    path = tmp_path / "uma.json"
    summary = summarize([RunPair(run, pair.plan, pair.run_file_sha256)])
    path.write_text(summary_text(summary), encoding="utf-8")
    return path


def k1(case: Path, summary: Path) -> dict[str, Any]:
    """The compared K1 row."""
    return {r.id: r.record() for r in compare_case(case, [summary]).rows}["K1"]


def test_energy_e_computes_the_electronic_energy_difference(tmp_path: Path) -> None:
    """ΔE from ``node_energies``; the same summary still gives ΔG for ``energy: g``."""
    case = energy_case(tmp_path)
    summary = summary_with_e(tmp_path, case, E_UMA)
    expected = (-348.78 - (-154.9 + -193.9)) * HARTREE
    assert k1(case, summary)["eta_value_kcal_mol"] == pytest.approx(expected, abs=1e-7)
    plain = DATA / "formulas" / "case.yaml"
    assert k1(plain, summary)["eta_value_kcal_mol"] == pytest.approx(0.045 * HARTREE, abs=1e-8)


@pytest.mark.parametrize(
    "energies", [{}, {k: v for k, v in E_UMA.items() if k != "TS1b_n"}], ids=["none", "one_absent"]
)
def test_a_missing_e_is_missing_never_zero(tmp_path: Path, energies: dict[str, float]) -> None:
    """The gated row has no value: ``quantity_missing``, not a ΔG and not 0."""
    case = energy_case(tmp_path)
    row = k1(case, summary_with_e(tmp_path, case, energies))
    assert row["eta_value_kcal_mol"] is None
    assert (row["verdict"], row["code"]) == ("fail", "quantity_missing")


def test_the_default_energy_is_left_out_of_a_dump(tmp_path: Path) -> None:
    """``g`` is dropped, ``e`` is kept."""

    def selector(path: Path) -> dict[str, Any]:
        spec = load_case(path)
        found = next(c for c in spec.comparisons if c.id == "K1")
        return found.selector.model_dump(mode="json")

    assert "energy" not in selector(DATA / "formulas" / "case.yaml")
    assert selector(energy_case(tmp_path))["energy"] == "e"


@pytest.mark.parametrize("name", named(["cpa-aza-cope-falcone2021", "nhc-michael-wang2020"]))
def test_a_released_case_dumps_no_energy_key(name: str) -> None:
    """CPA and NHC ``case.yaml`` keep their dumps."""
    body = load_case(CASES / name / "case.yaml").model_dump(mode="json")
    assert '"energy":' not in json.dumps(body)


def tutorial_or_harness(case: Path) -> set[str]:
    """The ids of the case's plans with role ``tutorial`` or ``harness``."""
    return {p.id for p in load_case(case).plans if p.role in ("tutorial", "harness")}


@requires_cpa
@pytest.mark.parametrize("engine", ["uma", "gfn2"])
def test_the_committed_comparison_re_derives_byte_equal(tmp_path: Path, engine: str) -> None:
    """v0.10.1's ``case_comparison.json`` from its summaries, but for ``eta_version``.

    The UMA comparison was made from the UMA summary, the GFN2 one from both.
    """
    folder = FIXTURES / f"cpa-aza-cope-falcone2021.{engine}"
    committed = (folder / "case_comparison.json").read_bytes()
    case = CASES / "cpa-aza-cope-falcone2021" / "case.yaml"
    used = ["uma"] if engine == "uma" else ["gfn2", "uma"]
    summaries = [
        FIXTURES / f"cpa-aza-cope-falcone2021.{e}" / "summary" / "summary.json" for e in used
    ]
    report = compare_case(case, summaries)
    # v0.10.4 slice 05 (pre-ruled): the case gained the ``uma-ens`` plan and its ``K..e`` rows, so
    # its bytes (``case_sha256``) moved and the shipped rows are compared alone
    shipped = {c.id for c in load_case(case).comparisons if c.plan in tutorial_or_harness(case)}
    committed_doc = json.loads(committed)
    report = report.model_copy(
        update={
            "eta_version": committed_doc["eta_version"],
            "case_sha256": committed_doc["case_sha256"],
            "rows": [r for r in report.rows if r.id in shipped],
        }
    )
    write_comparison(report, tmp_path)
    assert (tmp_path / "case_comparison.json").read_bytes() == committed
    assert (tmp_path / "comparison.csv").read_bytes() == (folder / "comparison.csv").read_bytes()
