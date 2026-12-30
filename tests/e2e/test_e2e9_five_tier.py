r"""The v0.9.0 five-tier E2E (slice 05 writes it; slice 06 runs it): tier x engine, one per command.

One parametrized test per (tier, engine), plus the Tier 5 per-TS-node entry (``test_t5_node``) and
its assembly (``test_t5_assemble``) so GFN2's Tier 5 can run one TS node per command if one command
would exceed 5400 s (T16). Each command runs the committed plans through the v0.8.0 scheduler on a
shared store, writes its files under ``<candidates>/v0.9.0/<tier>.<engine>/`` (layout: the module
docstring of ``five_tier``), runs ``eta-rxncat summary`` on them and asserts every row of the tier
table from the written files.

Run (slice 06, SR-2: one tier x engine per command, host check first, Tier 5 UMA first)::

    ETA_RXNCAT_ACCEPTANCE=1 ETA_RXNCAT_XTB=<xtb> ETA_RXNCAT_V090_STATE=<dir outside the repo> \\
        pytest -m "e2e and (xtb or mlip_uma)" tests/e2e/test_e2e9_five_tier.py -k "t5.uma"

Under ``ETA_RXNCAT_ACCEPTANCE=1`` a skip is a failure (``tests/conftest.py``). The E2E is collected,
never executed, in slice 05 (SR-2). Free energies: Grimme, Chem. Eur. J. 2012, 18, 9955 (DOI
10.1002/chem.201200497); Tiers 1-4: Liu, Paton, Kim, Liang, Houk, J. Am. Chem. Soc. 2013, 135,
15642 (DOI 10.1021/ja408437u); Tier 5: Cheong & Houk, J. Am. Chem. Soc. 2004, 126, 13912 (DOI
10.1021/ja0464746).
"""

import json
from collections.abc import Callable

import five_tier as ft
import pytest
import v080

from eta_rxncat.orchestrator import Recipe

pytestmark = [pytest.mark.e2e, pytest.mark.slow]


def _marks(tier: str, engine: str) -> list[pytest.MarkDecorator]:
    marks = [pytest.mark.xtb if engine == "gfn2" else pytest.mark.mlip_uma]
    if tier == "t2" and engine == "uma":
        marks.append(pytest.mark.xtb)  # the single-point level is xtb GFN2 ALPB(dioxane)
    return marks


TIER_PARAMS = [
    pytest.param(tier, engine, marks=_marks(tier, engine), id=f"{tier}.{engine}")
    for tier in ft.TIERS
    for engine in ft.ENGINES
]
NODE_PARAMS = [
    pytest.param(engine, node, marks=_marks("t5", engine), id=f"t5.{engine}.{node}")
    for engine in ft.ENGINES
    for node in ft.T5_TS_NODES
]


def _need_engines(recipes: Callable[[str], Recipe], tier: str, engine: str) -> None:
    """Build the engines the tier needs; the fixture skips (acceptance fails) if one is missing."""
    recipes(ft.ENGINE_NAMES[engine])
    if tier == "t2":
        recipes("xtb")


def _report(tier: str, engine: str, results: list[ft.RowResult]) -> None:
    for row in results:
        print(
            f"| {row.id} | {engine} | {row.status} | {json.dumps(row.value, default=str)} "
            f"| {json.dumps(row.bound, default=str)} {row.unit} | {row.note} |"
        )


@pytest.mark.parametrize(("tier", "engine"), TIER_PARAMS)
def test_tier(recipes: Callable[[str], Recipe], tier: str, engine: str) -> None:
    """Run the tier's commands on one engine and assert every row of its table."""
    _need_engines(recipes, tier, engine)
    environment = v080.check_environment()
    evidence = ft.run_tier(tier, engine)
    out = ft.tier_dir(tier, engine)
    (out / "environment.json").write_text(
        json.dumps(environment, sort_keys=True, indent=1, default=str) + "\n", encoding="utf-8"
    )
    results = ft.evaluate(ft.case_for(tier), evidence)
    ft.write_assertions(out, results)
    ft.write_tier_delta(out, tier, engine, results)
    _report(tier, engine, results)
    ft.assert_rows(results, engine if tier == "t5" else None)


@pytest.mark.parametrize(("engine", "node"), NODE_PARAMS)
def test_t5_node(recipes: Callable[[str], Recipe], engine: str, node: str) -> None:
    """Run one Tier 5 TS node (one command) and record it; ``test_t5_assemble`` asserts the rows."""
    _need_engines(recipes, "t5", engine)
    v080.check_environment()
    evidence = ft.run_tier("t5", engine, ts_node=node, start_order=ft.T5_TS_NODES.index(node))
    ran = {run.label for run in evidence.runs}
    assert node in ran
    print(f"t5.{engine}: nodes run so far {sorted(ran)}")


@pytest.mark.parametrize(
    "engine",
    [pytest.param(e, marks=_marks("t5", e), id=f"t5.{e}") for e in ft.ENGINES],
)
def test_t5_assemble(engine: str) -> None:
    """After the five per-node commands: summary over all of them, then every Tier 5 row."""
    out = ft.tier_dir("t5", engine)
    present = sorted(p.name for p in (out / "runs").iterdir()) if (out / "runs").is_dir() else []
    assert sorted(present) == sorted(ft.T5_TS_NODES), f"run test_t5_node for every node: {present}"
    evidence = ft.assemble(out, "t5", engine)
    results = ft.evaluate(ft.case_for("t5"), evidence)
    ft.write_assertions(out, results)
    ft.write_tier_delta(out, "t5", engine, results)
    _report("t5", engine, results)
    ft.assert_rows(results, engine)
