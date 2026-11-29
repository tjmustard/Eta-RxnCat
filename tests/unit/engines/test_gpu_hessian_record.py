"""R44/R45: the GPU KS analytic-Hessian routing is complete with respect to the committed record.

Default suite, no GPU. The router may choose GPU4PySCF's analytic KS Hessian only for a class
``(scf_type, solvation, ecp, grids_level, cartesian_basis)`` whose rows in
``docs/prd/v0.2.0/evidence/pyscf-gpu-support.json`` are present and each within its limit
(1e-4 Eh/Bohr^2 unless the row carries its own).

There are two Cartesian-d rows, both with 6-31G(d) (Hehre, Ditchfield and Pople, J. Chem. Phys.
1972, 56, 2257, doi:10.1063/1.1677527; Hariharan and Pople, Theor. Chim. Acta 1973, 28, 213,
doi:10.1007/bf00533485) on GPU4PySCF (arXiv:2407.09700; arXiv:2404.09452), and both are eta's own
measurements on one geometry. M06-2X (Zhao and Truhlar, Theor. Chem. Acc. 2008, 120, 215,
doi:10.1007/s00214-007-0310-x): 1.21e-4, approved at a 2e-4 limit by TJ
(qitem-20261129020245-e7ee95b660331544). B3LYP (Becke, J. Chem. Phys. 1993, 98, 5648,
doi:10.1063/1.464913; Lee, Yang and Parr, Phys. Rev. B 1988, 37, 785,
doi:10.1103/physrevb.37.785; Stephens et al., J. Phys. Chem. 1994, 98, 11623,
doi:10.1021/j100096a001): 3.13e-5, within the default 1e-4, asked for by TJ
(qitem-20261129043311-aa53fcfae8eb33c4, "Measure a 2nd functional").
"""

import itertools
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from eta_rxncat.core import MolecularState, Solvation, StageConfig
from eta_rxncat.engines import PySCFEngine
from eta_rxncat.engines.pyscf_gpu_cpu import engine as engine_module
from eta_rxncat.engines.pyscf_gpu_cpu.gpu import (
    GPU_ANALYTIC_KS_HESSIAN_CLASSES,
    HessianClass,
    classes_from_record,
    gpu_ks_hessian_class,
)

RECORD = Path(__file__).resolve().parents[3] / "docs/prd/v0.2.0/evidence/pyscf-gpu-support.json"
LIMIT = 1e-4


def rows() -> list[dict[str, Any]]:
    """The committed record's rows."""
    return list(json.loads(RECORD.read_text(encoding="utf-8"))["rows"])


def completeness_errors(
    classes: frozenset[HessianClass], record_rows: list[dict[str, Any]]
) -> list[str]:
    """Why ``classes`` is not exactly what ``record_rows`` support (empty: complete and sound)."""
    supported = classes_from_record(record_rows, LIMIT)
    errors = [f"routed but unsupported by the record: {k}" for k in sorted(classes - supported)]
    errors += [f"supported by the record but not routed: {k}" for k in sorted(supported - classes)]
    return errors


def row_class(row: dict[str, Any]) -> tuple[Any, ...]:
    """The routing class of one record row (no ``cartesian_basis`` field: spherical)."""
    return (
        row.get("scf_type"),
        row.get("solvation"),
        row.get("ecp_present"),
        row.get("grid"),
        row.get("cartesian_basis", False),
    )


def test_routing_constant_equals_record() -> None:
    """Routed classes, record rows (each within its limit) and the record's list all agree."""
    assert completeness_errors(GPU_ANALYTIC_KS_HESSIAN_CLASSES, rows()) == []
    for klass in GPU_ANALYTIC_KS_HESSIAN_CLASSES:
        of_class = [
            r
            for r in rows()
            if r.get("grid_response") and r.get("xc") != "hf" and row_class(r) == klass
        ]
        assert of_class, klass
        for r in of_class:
            assert r["max_abs_analytic_minus_fd"] <= r.get("limit", LIMIT), klass
    listed = json.loads(RECORD.read_text(encoding="utf-8"))["routing"]["analytic_classes"]
    assert {tuple(c) for c in listed} == GPU_ANALYTIC_KS_HESSIAN_CLASSES


def test_only_the_approved_cartesian_row_has_its_own_limit() -> None:
    """One row has a limit: the M06-2X Cartesian one, at 2e-4, naming TJ's row."""
    limited = [r for r in rows() if "limit" in r]
    assert limited == [r for r in rows() if "approved_by" in r]
    (row,) = limited
    assert row_class(row) == ("RKS", "none", False, 3, True)
    assert (row["xc"], row["basis"], row["grid_response"]) == ("m06-2x", "6-31g*", True)
    assert row["limit"] == 2e-4
    assert row["max_abs_analytic_minus_fd"] == pytest.approx(1.21e-4, abs=5e-7)
    assert "qitem-20261129020245-e7ee95b660331544" in row["approved_by"]
    # Without its approved limit the row fails the default rule.
    bare = {k: v for k, v in row.items() if k != "limit"}
    assert classes_from_record([bare]) == frozenset()


def test_the_second_cartesian_row_meets_the_default_limit() -> None:
    """R55: the Cartesian rows are M06-2X and B3LYP; B3LYP passes 1e-4 on its own."""
    cartesian = {r["xc"]: r for r in rows() if "cartesian_basis" in r}
    assert len([r for r in rows() if "cartesian_basis" in r]) == len(cartesian) == 2
    assert set(cartesian) == {"m06-2x", "b3lyp"}
    row = cartesian["b3lyp"]
    assert row_class(row) == ("RKS", "none", False, 3, True)
    assert (row["case"], row["basis"], row["grid_response"]) == ("ts1a_n", "6-31g*", True)
    assert row["max_abs_analytic_minus_fd"] == pytest.approx(3.1336725557e-5, abs=1e-12)
    assert "limit" not in row and "approved_by" not in row
    assert classes_from_record([row], LIMIT) == {("RKS", "none", False, 3, True)}


@pytest.mark.parametrize("method", ["m06-2x", "b3lyp", "pbe0"])
def test_the_cartesian_class_does_not_depend_on_the_functional(
    monkeypatch: pytest.MonkeyPatch, water_states: dict[str, MolecularState], method: str
) -> None:
    """M06-2X, B3LYP and an unrecorded functional resolve to one cart class and route analytic."""
    monkeypatch.setattr(engine_module, "gpu_modules", fake_gpu)
    water = water_states["water"]
    stage = StageConfig(
        kind="frequency",
        engine="pyscf_gpu_cpu",
        method=method,
        basis="6-31g*",
        options={"cartesian_basis": True, "grids_level": 3},
    )
    eng = PySCFEngine.from_stage(stage, device="cuda")
    resolved = eng.resolved_stage_for(water)
    assert resolved.method.lower() == method
    assert gpu_ks_hessian_class(resolved, water) == ("RKS", "none", False, 3, True)
    eng._on_gpu = True
    try:
        assert eng._hessian_method(resolved, water) == "analytic"
    finally:
        eng._on_gpu = False


def test_record_has_the_r44_iefpcm_rows() -> None:
    """IEF-PCM rows for water, HCl, HBr, HI+ECP at grids 3 and 9, RKS and UKS, plus hydroxyl UKS."""
    ief = {(r["case"], r["scf_type"], r["grid"]) for r in rows() if r.get("solvation") == "IEF-PCM"}
    expected = {
        (c, s, g) for c in ("water", "hcl", "hbr", "hi") for s in ("RKS", "UKS") for g in (3, 9)
    }
    expected |= {("hydroxyl", "UKS", g) for g in (3, 9)}
    assert expected <= ief
    assert all(
        r["ecp_present"] for r in rows() if r.get("solvation") == "IEF-PCM" and r["case"] == "hi"
    )


@pytest.mark.parametrize("klass", sorted(GPU_ANALYTIC_KS_HESSIAN_CLASSES))
def test_removing_a_class_rows_fails_completeness(klass: HessianClass) -> None:
    """Dropping a routed class's rows from the record makes the completeness check fail."""
    trimmed = [r for r in rows() if not (r.get("xc") != "hf" and row_class(r) == klass)]
    assert completeness_errors(GPU_ANALYTIC_KS_HESSIAN_CLASSES, trimmed) != []


def test_an_over_limit_row_removes_its_class() -> None:
    """A class with one row over 1e-4 is not analytic-eligible."""
    base = [
        {
            "xc": "b3lyp",
            "grid_response": True,
            "scf_type": "RKS",
            "solvation": "none",
            "ecp_present": False,
            "grid": 3,
            "max_abs_analytic_minus_fd": 1e-5,
        }
    ]
    assert classes_from_record(base) == {("RKS", "none", False, 3, False)}
    assert (
        classes_from_record([*base, {**base[0], "max_abs_analytic_minus_fd": 2e-4}]) == frozenset()
    )


@pytest.mark.parametrize(
    ("error", "own_limit", "eligible"),
    [
        (1.21e-4, None, False),
        (1.21e-4, 2e-4, True),
        (2e-4, 2e-4, True),
        (2.01e-4, 2e-4, False),
        (8e-5, 5e-5, False),
        (1e-4, None, True),
    ],
)
def test_a_row_is_judged_by_its_own_limit_else_the_default(
    error: float, own_limit: float | None, eligible: bool
) -> None:
    """A row's ``limit`` replaces 1e-4 for that row only; without one, 1e-4 applies."""
    row: dict[str, Any] = {
        "xc": "m06-2x",
        "grid_response": True,
        "scf_type": "RKS",
        "solvation": "none",
        "ecp_present": False,
        "grid": 3,
        "cartesian_basis": True,
        "max_abs_analytic_minus_fd": error,
    }
    if own_limit is not None:
        row["limit"] = own_limit
    assert classes_from_record([row]) == (
        frozenset({("RKS", "none", False, 3, True)}) if eligible else frozenset()
    )


def test_one_rows_limit_does_not_cover_another_row_or_class() -> None:
    """A raised limit on one row leaves its class's other rows, and other classes, at 1e-4."""
    raised = {
        "xc": "m06-2x",
        "grid_response": True,
        "scf_type": "RKS",
        "solvation": "none",
        "ecp_present": False,
        "grid": 3,
        "cartesian_basis": True,
        "max_abs_analytic_minus_fd": 1.5e-4,
        "limit": 2e-4,
    }
    other = {k: v for k, v in raised.items() if k != "limit"}
    assert classes_from_record([raised, other]) == frozenset()
    spherical = {**other, "cartesian_basis": False}
    assert classes_from_record([raised, spherical]) == {("RKS", "none", False, 3, True)}


def fake_gpu() -> SimpleNamespace:
    """Just enough of gpu_modules() for construction (budget from memGetInfo)."""
    runtime = SimpleNamespace(memGetInfo=lambda: (7_000_000_000, 8_073_248_768))
    return SimpleNamespace(
        cupy=SimpleNamespace(cuda=SimpleNamespace(runtime=runtime)), version="fake"
    )


@pytest.fixture
def water_states() -> dict[str, MolecularState]:
    """Water, and the hydroxyl radical, for routing classes."""
    return {
        "water": MolecularState(
            symbols=["O", "H", "H"],
            coordinates=[[0, 0, 0.1173], [0, 0.7572, -0.4692], [0, -0.7572, -0.4692]],
            charge=0,
            spin_multiplicity=1,
        ),
        "hydroxyl": MolecularState(
            symbols=["O", "H"], coordinates=[[0, 0, 0], [0, 0, 0.97]], charge=0, spin_multiplicity=2
        ),
    }


def route(
    monkeypatch: pytest.MonkeyPatch,
    classes: frozenset[HessianClass],
    state: MolecularState,
    pcm: str | None,
) -> str:
    """The method the GPU router picks for a B3LYP/def2-SVP stage under ``classes``."""
    monkeypatch.setattr(engine_module, "gpu_modules", fake_gpu)
    monkeypatch.setattr(engine_module, "GPU_ANALYTIC_KS_HESSIAN_CLASSES", classes)
    kwargs: dict[str, Any] = {}
    if pcm:
        kwargs = {
            "solvation": Solvation(model="pcm", solvent="water"),
            "options": {"pcm_method": pcm},
        }
    eng = PySCFEngine.from_stage(
        StageConfig(
            kind="frequency", engine="pyscf_gpu_cpu", method="b3lyp", basis="def2-svp", **kwargs
        ),
        device="cuda",
    )
    stage = eng.resolved_stage_for(state)
    eng._on_gpu = True
    try:
        return eng._hessian_method(stage, state)
    finally:
        eng._on_gpu = False


def test_synthetic_record_without_iefpcm_routes_fd(
    monkeypatch: pytest.MonkeyPatch, water_states: dict[str, MolecularState]
) -> None:
    """A record missing the IEF-PCM class makes the router choose FD for IEF-PCM."""
    water = water_states["water"]
    no_ief = classes_from_record([r for r in rows() if r.get("solvation") != "IEF-PCM"])
    assert route(monkeypatch, no_ief, water, "IEF-PCM") == "finite_difference"
    full = classes_from_record(rows())
    klass = ("RKS", "IEF-PCM", False, 3, False)
    assert route(monkeypatch, full, water, "IEF-PCM") == (
        "analytic" if klass in full else "finite_difference"
    )


def test_router_uses_the_state_class(
    monkeypatch: pytest.MonkeyPatch, water_states: dict[str, MolecularState]
) -> None:
    """The class is computed per state: a doublet is UKS; an unrecorded grid level is FD."""
    hydroxyl = water_states["hydroxyl"]
    stage = StageConfig(
        kind="frequency",
        engine="pyscf_gpu_cpu",
        method="b3lyp",
        basis="def2-svp",
        options={"ecp": "none", "grids_level": 3},
    )
    assert gpu_ks_hessian_class(stage, hydroxyl) == ("UKS", "none", False, 3, False)
    only_rks = frozenset({("RKS", "none", False, 3, False)})
    assert route(monkeypatch, only_rks, hydroxyl, None) == "finite_difference"
    assert route(monkeypatch, only_rks, water_states["water"], None) == "analytic"


SPHERICAL_V071: frozenset[tuple[str, str, bool, int]] = frozenset(
    {
        ("RKS", "C-PCM", False, 3),
        ("RKS", "IEF-PCM", False, 3),
        ("RKS", "IEF-PCM", False, 9),
        ("RKS", "IEF-PCM", True, 3),
        ("RKS", "IEF-PCM", True, 9),
        ("RKS", "none", False, 3),
        ("RKS", "none", False, 9),
        ("RKS", "none", True, 3),
        ("RKS", "none", True, 9),
        ("UKS", "IEF-PCM", True, 3),
        ("UKS", "IEF-PCM", True, 9),
        ("UKS", "none", False, 3),
    }
)
"""The v0.7.1 table, frozen here: every ``cartesian_basis=False`` route must stay as it was."""

EVERY_COMBINATION = list(
    itertools.product(("RKS", "UKS"), ("none", "C-PCM", "IEF-PCM"), (False, True), (3, 9))
)


def class_stage(klass: tuple[str, str, bool, int], cart: bool | None) -> tuple[Any, MolecularState]:
    """A real GPU stage and state of ``klass``; ``cart`` None leaves the option unset."""
    scf_type, solvation, ecp, grid = klass
    doublet = scf_type == "UKS"
    if ecp:
        state = MolecularState(
            symbols=["I", "H"],
            coordinates=[[0, 0, 0], [0, 0, 1.61]],
            charge=1 if doublet else 0,
            spin_multiplicity=2 if doublet else 1,
        )
    else:
        symbols = ["O", "H"] if doublet else ["H", "H"]
        state = MolecularState(
            symbols=symbols,
            coordinates=[[0, 0, 0], [0, 0, 0.97]],
            charge=0,
            spin_multiplicity=2 if doublet else 1,
        )
    options: dict[str, Any] = {"grids_level": grid}
    if cart is not None:
        options["cartesian_basis"] = cart
    kwargs: dict[str, Any] = {}
    if solvation != "none":
        options["pcm_method"] = solvation
        kwargs["solvation"] = Solvation(model="pcm", solvent="water")
    stage = StageConfig(
        kind="frequency",
        engine="pyscf_gpu_cpu",
        method="b3lyp",
        basis="def2-svp",
        options=options,
        **kwargs,
    )
    return stage, state


def route_class(
    monkeypatch: pytest.MonkeyPatch, klass: tuple[str, str, bool, int], cart: bool | None
) -> tuple[HessianClass, str]:
    """The resolved class and the method the router picks under the real table."""
    monkeypatch.setattr(engine_module, "gpu_modules", fake_gpu)
    stage, state = class_stage(klass, cart)
    eng = PySCFEngine.from_stage(stage, device="cuda")
    resolved = eng.resolved_stage_for(state)
    eng._on_gpu = True
    try:
        return gpu_ks_hessian_class(resolved, state), eng._hessian_method(resolved, state)
    finally:
        eng._on_gpu = False


@pytest.mark.parametrize("klass", EVERY_COMBINATION)
@pytest.mark.parametrize("cart", [None, False])
def test_every_spherical_route_is_unchanged(
    monkeypatch: pytest.MonkeyPatch, klass: tuple[str, str, bool, int], cart: bool | None
) -> None:
    """Spherical (unset or False): the 5-tuple ends in False and routes as v0.7.1 did."""
    resolved_class, method = route_class(monkeypatch, klass, cart)
    assert resolved_class == (*klass, False)
    assert method == ("analytic" if klass in SPHERICAL_V071 else "finite_difference")


def test_the_spherical_table_is_the_v071_table() -> None:
    """Dropping the fifth field from the spherical classes gives exactly the v0.7.1 table."""
    assert {k[:4] for k in GPU_ANALYTIC_KS_HESSIAN_CLASSES if not k[4]} == SPHERICAL_V071


@pytest.mark.parametrize("klass", EVERY_COMBINATION)
def test_a_cartesian_stage_is_analytic_only_for_the_recorded_class(
    monkeypatch: pytest.MonkeyPatch, klass: tuple[str, str, bool, int]
) -> None:
    """``cartesian_basis=True`` is analytic for RKS gas no-ECP grid 3 only.

    Every other combination is FD, including classes that are analytic when spherical.
    """
    resolved_class, method = route_class(monkeypatch, klass, True)
    assert resolved_class == (*klass, True)
    assert method == ("analytic" if klass == ("RKS", "none", False, 3) else "finite_difference")
