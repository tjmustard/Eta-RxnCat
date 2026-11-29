"""Identities, refusals and notes of the energetic span analyzer (mission R12-R14, R34, R37).

Equations checked: Kozuch & Shaik, Acc. Chem. Res. 2011, 44, 101 (DOI 10.1021/ar1000956) eqs 6-9
and 12; Uhe, Kozuch & Shaik, J. Comput. Chem. 2011, 32, 978 (DOI 10.1002/jcc.21669) eqs 1-3, 5;
Kozuch & Martin, ChemPhysChem 2011, 12, 1413 (DOI 10.1002/cphc.201100137) eq 16. Every cycle
below is constructed, not published.
"""

import math
import subprocess
import sys
from collections.abc import Mapping, Sequence
from typing import Final

import pytest
from pydantic import TypeAdapter

from eta_rxncat.core import (
    CycleSpec,
    CycleState,
    EnergeticSpanResult,
    FreeSpecies,
    ThermoConfig,
)
from eta_rxncat.orchestrator.energetic_span import NodeComposition, analyze_cycle
from eta_rxncat.review.run_data import Code
from eta_rxncat.thermo.constants import CAL_J, H_PLANCK, HARTREE_J, K_BOLTZMANN, N_AVOGADRO, R_GAS

HARTREE_KCAL: Final = HARTREE_J * N_AVOGADRO / (1000.0 * CAL_J)
T: Final = 298.15
RT: Final = R_GAS / (1000.0 * CAL_J) * T
LOG_PREFACTOR: Final = math.log(K_BOLTZMANN * T / H_PLANCK)
H1: Final = NodeComposition(("H",), 0)

# I0, T0, I1, T1 (constructed): the TDTS T0 precedes the TDI I1, and that pair dominates.
CONSTRUCTED: Final = [0.0, 40.0, -25.0, -10.0]
CONSTRUCTED_DG_R: Final = -15.0
# A three-step constructed cycle in which several terms matter.
THREE_STEP: Final = [0.0, 12.0, -3.0, 10.5, 1.0, 11.0]
THREE_STEP_DG_R: Final = -4.0


def names(n_states: int) -> list[str]:
    """Return state names ``I0, T0, I1, ...``."""
    return [f"{'IT'[p % 2]}{p // 2}" for p in range(n_states)]


def cycle(
    node_ids: Sequence[str],
    free: Mapping[str, list[FreeSpecies]] | None = None,
    cycle_id: str = "c1",
) -> CycleSpec:
    """Return a cycle of alternating states with overall reaction ``S -> P``."""
    free = free or {}
    return CycleSpec(
        id=cycle_id,
        states=[
            CycleState(
                node_id=node,
                kind="intermediate" if p % 2 == 0 else "transition_state",
                free_species=free.get(node, []),
            )
            for p, node in enumerate(node_ids)
        ],
        overall_reactants=[FreeSpecies(node_id="S", count=1)],
        overall_products=[FreeSpecies(node_id="P", count=1)],
    )


def energies(node_ids: Sequence[str], g_kcal: Sequence[float], dg_r: float) -> dict[str, float]:
    """Return Hartree free energies for the states plus ``S`` (0) and ``P`` (``dg_r``)."""
    found = {node: g / HARTREE_KCAL for node, g in zip(node_ids, g_kcal, strict=True)}
    found["S"] = 0.0
    found["P"] = dg_r / HARTREE_KCAL
    return found


def analyze(
    spec: CycleSpec,
    g_hartree: Mapping[str, float],
    composition: Mapping[str, NodeComposition] | None = None,
    sinks: Sequence[str] = (),
    temperature_k: float = T,
) -> EnergeticSpanResult:
    """Run the analyzer with one atom per node unless ``composition`` says otherwise."""
    if composition is None:
        composition = {node: H1 for node in g_hartree}
    return analyze_cycle(
        spec,
        g_hartree,
        composition_by_node=composition,
        energy_level_id="level",
        temperature_k=temperature_k,
        thermo_config=ThermoConfig(temperature_k=temperature_k),
        sink_node_ids=sinks,
    )


def solve(g_kcal: Sequence[float], dg_r: float) -> EnergeticSpanResult:
    """Analyse a cycle given as relative energies in kcal/mol."""
    ids = names(len(g_kcal))
    return analyze(cycle(ids), energies(ids, g_kcal, dg_r))


def tof_pair(result: EnergeticSpanResult) -> tuple[float, float]:
    """Return ``(TOF span, TOF sum over states)``, asserting both exist."""
    assert result.tof_span_per_s is not None and result.tof_sos_per_s is not None
    return result.tof_span_per_s, result.tof_sos_per_s


def test_one_step_cycle_matches_the_analytic_form() -> None:
    """ACR eq 6 with one state pair: TOF = (kT/h) (1 - exp(dG_r/RT)) exp(-T/RT)."""
    barrier, dg_r = 17.0, -3.0
    result = solve([0.0, barrier], dg_r)
    span, sos = tof_pair(result)
    prefactor = math.exp(LOG_PREFACTOR)
    assert result.energetic_span_kcal_mol == pytest.approx(barrier, rel=1e-12)
    assert sos == pytest.approx(
        prefactor * (1.0 - math.exp(dg_r / RT)) * math.exp(-barrier / RT), rel=1e-9
    )
    assert span == pytest.approx(prefactor * math.exp(-barrier / RT), rel=1e-9)
    assert result.x_tof_by_state == pytest.approx({"I0": 1.0, "T0": 1.0}, abs=1e-12)
    assert result.delta_g_rxn_kcal_mol == pytest.approx(dg_r, rel=1e-12)


def test_tdts_before_tdi_sum_over_states_tends_to_the_span() -> None:
    """Constructed cycle: one dominant term, so ln TOF_sos equals ln TOF_span (ACR eq 9b)."""
    result = solve(CONSTRUCTED, CONSTRUCTED_DG_R)
    span, sos = tof_pair(result)
    assert (result.tdts_node_id, result.tdi_node_id) == ("T0", "I1")
    assert result.tdts_before_tdi_bool is True
    assert result.energetic_span_kcal_mol == pytest.approx(40.0 + 25.0 - 15.0, rel=1e-12)
    assert math.log(sos) == pytest.approx(math.log(span), rel=1e-6)


def test_three_step_cycle_matches_kozuch_martin_eq16() -> None:
    """CPC eq 16: with TDTS T1 before TDI I2, TOF = (kT/h) exp((-T1 + I2 - dG_r)/RT)."""
    g = [0.0, 30.0, -20.0, -15.0, -12.0, -8.0]
    dg_r = -10.0
    result = solve(g, dg_r)
    span, _ = tof_pair(result)
    t1, i2 = g[1], g[2]
    assert (result.tdts_node_id, result.tdi_node_id) == ("T0", "I1")
    assert result.energetic_span_kcal_mol == pytest.approx(t1 - i2 + dg_r, rel=1e-12)
    assert math.log(span) == pytest.approx(LOG_PREFACTOR + (-t1 + i2 - dg_r) / RT, rel=1e-12)


def _literal_tof(
    intermediates: Mapping[int, float],
    transition_states: Mapping[int, float],
    dg_r: float,
    follows: object,
) -> float:
    """ACR eq 6 / JCC eq 1 summed with a paper's own literal index condition."""
    assert callable(follows)
    total = math.fsum(
        math.exp((t - i - (dg_r if follows(ti, ii) else 0.0)) / RT)
        for ti, t in transition_states.items()
        for ii, i in intermediates.items()
    )
    return math.exp(LOG_PREFACTOR) * math.expm1(-dg_r / RT) / total


def test_acr_and_jcc_numbering_give_the_same_results() -> None:
    """ACR eq 7 (i > j, T_i after I_(i-1)) and JCC eq 2 (i >= j, T_i after I_i) agree here."""
    g, dg_r = THREE_STEP, THREE_STEP_DG_R
    acr_ids = ["I0", "T1", "I1", "T2", "I2", "T3"]
    jcc_ids = ["I1", "T1", "I2", "T2", "I3", "T3"]
    acr = analyze(cycle(acr_ids), energies(acr_ids, g, dg_r))
    jcc = analyze(cycle(jcc_ids), energies(jcc_ids, g, dg_r))

    assert acr.energetic_span_kcal_mol == jcc.energetic_span_kcal_mol
    assert tof_pair(acr) == tof_pair(jcc)
    assert list(acr.x_tof_by_state.values()) == list(jcc.x_tof_by_state.values())
    # ACR sums I_1..I_N with I_N = I_0 + dG_r; JCC sums I_1..I_N with its own step pairs.
    acr_literal = _literal_tof(
        {1: g[2], 2: g[4], 3: g[0] + dg_r},
        {1: g[1], 2: g[3], 3: g[5]},
        dg_r,
        lambda i, j: i > j,
    )
    jcc_literal = _literal_tof(
        {1: g[0], 2: g[2], 3: g[4]},
        {1: g[1], 2: g[3], 3: g[5]},
        dg_r,
        lambda i, j: i >= j,
    )
    assert tof_pair(acr)[1] == pytest.approx(acr_literal, rel=1e-9)
    assert tof_pair(jcc)[1] == pytest.approx(jcc_literal, rel=1e-9)
    wrong = _literal_tof(
        {1: g[0], 2: g[2], 3: g[4]},
        {1: g[1], 2: g[3], 3: g[5]},
        dg_r,
        lambda i, j: i > j,
    )
    assert tof_pair(jcc)[1] != pytest.approx(wrong, rel=1e-3)


@pytest.mark.parametrize(
    ("g", "dg_r"), [(CONSTRUCTED, CONSTRUCTED_DG_R), (THREE_STEP, THREE_STEP_DG_R)]
)
def test_rotating_the_cycle_changes_nothing(g: list[float], dg_r: float) -> None:
    """Restarting at another intermediate (wrapped states + dG_r) keeps dE and TOF (ACR p. 108)."""
    ids = names(len(g))
    base = analyze(cycle(ids), energies(ids, g, dg_r))
    for start in range(2, len(g), 2):
        rotated_ids = ids[start:] + ids[:start]
        rotated_g = g[start:] + [value + dg_r for value in g[:start]]
        rotated = analyze(cycle(rotated_ids), energies(rotated_ids, rotated_g, dg_r))
        assert rotated.energetic_span_kcal_mol == pytest.approx(
            base.energetic_span_kcal_mol, rel=1e-9
        )
        assert tof_pair(rotated) == pytest.approx(tof_pair(base), rel=1e-9)
        assert (rotated.tdi_node_id, rotated.tdts_node_id) == (
            base.tdi_node_id,
            base.tdts_node_id,
        )
        assert rotated.x_tof_by_state == pytest.approx(base.x_tof_by_state, abs=1e-9)


@pytest.mark.parametrize(
    ("g", "dg_r"),
    [
        (CONSTRUCTED, CONSTRUCTED_DG_R),
        (THREE_STEP, THREE_STEP_DG_R),
        ([0.0, 5.0, 5.0, 5.0, 5.0, 5.0], -1.0),
        ([0.0, 90.0, -80.0, 70.0], -100.0),
    ],
)
def test_each_set_of_degrees_of_tof_control_sums_to_one(g: list[float], dg_r: float) -> None:
    """ACR p. 105 and JCC p. 980: the X_TOF of the TSs and of the intermediates each sum to 1."""
    x = solve(g, dg_r).x_tof_by_state
    for prefix in ("I", "T"):
        assert math.fsum(v for k, v in x.items() if k.startswith(prefix)) == pytest.approx(
            1.0, abs=1e-12
        )


@pytest.mark.parametrize("magnitude", [1e-6, 1e-3, 1.0, 30.0, 100.0])
def test_output_is_finite_across_the_driving_force_range(magnitude: float) -> None:
    """Every output is finite for |dG_r| from 1e-6 to 100 kcal/mol (F22)."""
    result = solve(THREE_STEP, -magnitude)
    span, sos = tof_pair(result)
    assert result.refused_reason is None
    assert math.isfinite(span) and math.isfinite(sos) and sos > 0.0
    assert all(math.isfinite(v) for v in result.x_tof_by_state.values())
    uphill = solve(THREE_STEP, magnitude)
    assert uphill.refused_reason == "not_exergonic"


def test_dv04_exergonic_cycle_has_a_positive_tof_where_the_starter_gives_zero() -> None:
    """DV-04: the starter's ``1 - exp(-dG_r/RT)`` clipped at 0 is 0 for an exergonic cycle."""
    result = solve(CONSTRUCTED, CONSTRUCTED_DG_R)
    _, sos = tof_pair(result)
    starter_numerator = 1.0 - math.exp(-CONSTRUCTED_DG_R / RT)
    assert starter_numerator < 0.0
    assert max(starter_numerator, 0.0) == 0.0
    assert sos > 0.0


def test_dv05_a_huge_span_is_not_capped() -> None:
    """DV-05: no ``min(x, 500)`` clamp; a span above 500 RT still sets the TOF exactly."""
    g = [0.0, 400.0, -25.0, -10.0]
    result = solve(g, CONSTRUCTED_DG_R)
    span, sos = tof_pair(result)
    assert result.energetic_span_kcal_mol is not None
    exponent = result.energetic_span_kcal_mol / RT
    assert exponent > 500.0
    assert math.log(span) == pytest.approx(LOG_PREFACTOR - exponent, rel=1e-12)
    assert span < math.exp(LOG_PREFACTOR - 500.0)
    assert math.log(sos) == pytest.approx(math.log(span), rel=1e-6)


def test_state_energy_counts_each_free_species_once() -> None:
    """R37: G_state = G(node) + sum count * G(free); S and P here have distinct prime values."""
    spec = cycle(
        ["cat", "ts"],
        free={"cat": [FreeSpecies(node_id="S", count=1)], "ts": []},
    )
    g_kcal = {"cat": -2.0, "ts": 31.0, "S": 7.0, "P": -13.0}
    composition = {
        "cat": NodeComposition(("Pd",), 0),
        "S": NodeComposition(("C", "H"), 0),
        "ts": NodeComposition(("H", "C", "Pd"), 0),
        "P": NodeComposition(("H", "C"), 0),
    }
    result = analyze(
        spec, {k: v / HARTREE_KCAL for k, v in g_kcal.items()}, composition=composition
    )
    assert result.refused_reason is None
    assert result.g_rel_kcal_mol_by_state == pytest.approx({"cat": 0.0, "ts": 31.0 - 5.0})
    assert result.delta_g_rxn_kcal_mol == pytest.approx(-20.0)
    assert result.energetic_span_kcal_mol == pytest.approx(26.0)


def test_a_repeated_node_gets_its_own_key() -> None:
    """A node used twice in one cycle is keyed by position the second time."""
    ids = ["I0", "T0", "I0", "T1"]
    result = analyze(cycle(ids), energies(["I0", "T0", "T1"], [0.0, 10.0, 12.0], -2.0))
    assert list(result.g_rel_kcal_mol_by_state) == ["I0", "T0", "I0@2", "T1"]
    assert list(result.x_tof_by_state) == ["I0", "T0", "I0@2", "T1"]


@pytest.mark.parametrize("node", ["T1", "S", "P", "sink"])
def test_refusal_missing_state(node: str) -> None:
    """A node with no free energy refuses with ``missing_state:<node>``."""
    ids = names(4)
    g = energies(ids, THREE_STEP[:4], -4.0)
    g["sink"] = 0.0
    del g[node]
    result = analyze(
        cycle(ids), g, composition={k: H1 for k in [*ids, "S", "P", "sink"]}, sinks=["sink"]
    )
    assert result.refused_reason == f"missing_state:{node}"
    assert result.delta_g_rxn_kcal_mol is None
    assert result.tof_sos_per_s is None and result.x_tof_by_state == {}


def test_refusal_missing_free_species() -> None:
    """A free species with no free energy is a missing state too."""
    ids = names(2)
    spec = cycle(ids, free={"T0": [FreeSpecies(node_id="X", count=1)]})
    result = analyze(spec, energies(ids, [0.0, 3.0], -1.0), composition={})
    assert result.refused_reason == "missing_state:X"


@pytest.mark.parametrize(
    "other",
    [NodeComposition(("H", "H"), 0), NodeComposition(("He",), 0), NodeComposition(("H",), 1)],
)
def test_refusal_state_composition_mismatch(other: NodeComposition) -> None:
    """A state with another element multiset or charge than I0 refuses (R13)."""
    ids = names(4)
    composition = {node: H1 for node in [*ids, "S", "P"]}
    composition["I1"] = other
    result = analyze(cycle(ids), energies(ids, THREE_STEP[:4], -4.0), composition=composition)
    assert result.refused_reason == "composition_mismatch:c1:I1"
    assert result.delta_g_rxn_kcal_mol == pytest.approx(-4.0)
    assert result.energetic_span_kcal_mol is None


def test_refusal_overall_reaction_does_not_balance() -> None:
    """An unbalanced overall reaction refuses as ``composition_mismatch:<cycle>:overall``."""
    ids = names(2)
    composition = {node: H1 for node in [*ids, "S", "P"]}
    composition["P"] = NodeComposition(("H", "H"), 0)
    result = analyze(cycle(ids), energies(ids, [0.0, 3.0], -1.0), composition=composition)
    assert result.refused_reason == "composition_mismatch:c1:overall"


@pytest.mark.parametrize("dg_r", [0.0, 2.5])
def test_refusal_not_exergonic(dg_r: float) -> None:
    """dG_r >= 0 reports the energies and the reaction free energy but no TOF."""
    result = solve(THREE_STEP, dg_r)
    assert result.refused_reason == "not_exergonic"
    assert result.delta_g_rxn_kcal_mol == pytest.approx(dg_r)
    assert len(result.g_rel_kcal_mol_by_state) == len(THREE_STEP)
    assert result.tof_sos_per_s is None and result.tof_span_per_s is None
    assert result.energetic_span_kcal_mol is None and result.x_tof_by_state == {}


@pytest.mark.parametrize("bad", [math.nan, math.inf])
def test_refusal_non_finite_input(bad: float) -> None:
    """A non-finite free energy refuses."""
    ids = names(2)
    g = energies(ids, [0.0, 3.0], -1.0)
    g["T0"] = bad
    result = analyze(cycle(ids), g)
    assert result.refused_reason == "non_finite_result:c1"
    assert result.delta_g_rxn_kcal_mol is None


def test_refusal_non_finite_reaction_free_energy() -> None:
    """Finite inputs whose reaction free energy overflows refuse with no value (R53)."""
    ids = names(2)
    g = energies(ids, [0.0, 3.0], -1.0)
    g["S"], g["P"] = -1.7e308, 1.7e308
    result = analyze(cycle(ids), g)
    assert result.refused_reason == "non_finite_result:c1"
    assert result.delta_g_rxn_kcal_mol is None


def test_refusal_non_finite_result() -> None:
    """A TOF too large for a float refuses instead of being clamped."""
    result = solve([0.0, -1000.0], -1.0)
    assert result.refused_reason == "non_finite_result:c1"
    assert result.tof_sos_per_s is None


def test_off_cycle_sink_below_the_first_state_is_noted() -> None:
    """R14: a sink below I0 is noted and not modelled; one above I0 is not."""
    ids = names(4)
    g = energies(ids, THREE_STEP[:4], -4.0)
    g["low"] = -9.0 / HARTREE_KCAL
    g["high"] = 9.0 / HARTREE_KCAL
    result = analyze(cycle(ids), g, sinks=["low", "high"])
    assert result.notes_codes == ["off_cycle_sink_below_tdi:low"]
    assert result.tof_sos_per_s == analyze(cycle(ids), g).tof_sos_per_s
    uphill = analyze(cycle(ids), {**g, "P": 1.0}, sinks=["low"])
    assert uphill.refused_reason == "not_exergonic"
    assert uphill.notes_codes == ["off_cycle_sink_below_tdi:low"]


def test_off_cycle_sink_is_compared_on_the_first_states_composition() -> None:
    """A sink with the first node's composition carries the first state's free species."""
    spec = cycle(["cat", "ts"], free={"cat": [FreeSpecies(node_id="S", count=1)]})
    g_kcal = {"cat": 0.0, "S": 5.0, "ts": 20.0, "P": -1.0, "sink": -1.0, "odd": -100.0}
    composition = {
        "cat": NodeComposition(("Pd",), 0),
        "sink": NodeComposition(("Pd",), 0),
        "S": NodeComposition(("H",), 0),
        "P": NodeComposition(("H",), 0),
        "ts": NodeComposition(("Pd", "H"), 0),
        "odd": NodeComposition(("Pd", "Pd"), 0),
    }
    result = analyze(
        spec,
        {k: v / HARTREE_KCAL for k, v in g_kcal.items()},
        composition=composition,
        sinks=["sink", "odd"],
    )
    # sink + S = 4 < I0 = 5; the dimer "odd" has no like-for-like comparison.
    assert result.notes_codes == [
        "off_cycle_sink_below_tdi:sink",
        "off_cycle_sink_not_comparable:odd",
    ]


def test_every_code_matches_the_run_data_code_pattern() -> None:
    """Node and cycle ids with spaces or slashes still make RunData codes."""
    spec = cycle(["a/b", "t s"], cycle_id="cy/c le")
    g = energies(["a/b", "t s"], [0.0, 3.0], -1.0)
    composition = {node: H1 for node in g}
    composition["t s"] = NodeComposition(("He",), 0)
    g["s i/nk"] = -1.0
    composition["s i/nk"] = NodeComposition(("Xe",), 0)
    mismatch = analyze(spec, g, composition=composition, sinks=["s i/nk"])
    composition["t s"] = H1
    noted = analyze(spec, g, composition=composition, sinks=["s i/nk"])
    del g["a/b"]
    missing = analyze(spec, g, composition=composition)
    codes = [mismatch.refused_reason, missing.refused_reason, *noted.notes_codes]
    assert codes == [
        "composition_mismatch:cy_c_le:t_s",
        "missing_state:a_b",
        "off_cycle_sink_not_comparable:s_i_nk",
    ]
    adapter: TypeAdapter[str] = TypeAdapter(Code)
    assert [adapter.validate_python(code) for code in codes] == codes


@pytest.mark.parametrize("temperature_k", [0.0, -1.0, math.nan])
def test_a_bad_temperature_raises(temperature_k: float) -> None:
    """A temperature that is not positive and finite is a caller error."""
    ids = names(2)
    with pytest.raises(ValueError, match="temperature_k"):
        analyze_cycle(
            cycle(ids),
            energies(ids, [0.0, 3.0], -1.0),
            composition_by_node={},
            energy_level_id="level",
            temperature_k=temperature_k,
            thermo_config=ThermoConfig(),
        )


def test_a_temperature_other_than_the_thermochemistrys_raises() -> None:
    """The free energies and the exponentials must use one temperature."""
    ids = names(2)
    with pytest.raises(ValueError, match="differs"):
        analyze_cycle(
            cycle(ids),
            energies(ids, [0.0, 3.0], -1.0),
            composition_by_node={},
            energy_level_id="level",
            temperature_k=323.0,
            thermo_config=ThermoConfig(),
        )


def test_a_node_without_a_composition_raises() -> None:
    """Composition is never inferred, so a missing one is a caller error."""
    ids = names(2)
    with pytest.raises(ValueError, match="no composition for node"):
        analyze(cycle(ids), energies(ids, [0.0, 3.0], -1.0), composition={})


def test_the_module_imports_no_numpy_engine_or_store() -> None:
    """Importing the analyzer loads no numpy, RDKit, engine, store or optimizer module."""
    script = (
        "import sys, eta_rxncat.orchestrator.energetic_span\n"
        "bad = [m for m in sys.modules if m.split('.')[0] in "
        "('numpy', 'rdkit', 'torch', 'pyscf', 'geometric', 'sqlite3')\n"
        "       or m.startswith(('eta_rxncat.engines', 'eta_rxncat.store', "
        "'eta_rxncat.optimize'))]\n"
        "print(bad)"
    )
    out = subprocess.run(
        [sys.executable, "-c", script], check=True, capture_output=True, text=True, timeout=120
    ).stdout
    assert out.strip() == "[]"
