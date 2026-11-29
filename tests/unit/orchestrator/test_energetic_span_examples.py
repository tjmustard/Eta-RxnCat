"""Published energetic-span examples, compared under the printed-precision tolerance rule (R34).

Sources (full citations in ``data/energetic_span/SOURCES.md`` and README References):

* Kozuch & Shaik, Acc. Chem. Res. 2011, 44, 101, DOI 10.1021/ar1000956, Figure 1.
* Uhe, Kozuch & Shaik, J. Comput. Chem. 2011, 32, 978, DOI 10.1002/jcc.21669, Tables 1-3.
* Singh & Sunoj, J. Phys. Chem. A 2019, DOI 10.1021/acs.jpca.9b04284, Table 1 path A.

Tolerance rule: for each printed output, the analyzer's output range over the inputs moved by up
to half their last printed digit is found, and the example passes if the printed value, give or
take half of its own last digit, overlaps that range. The range is searched one input at a time
over the values ``-half, 0, +half``, so it never exceeds the true range: a pass is not generous.
"""

import json
from collections.abc import Callable, Mapping
from decimal import Decimal
from pathlib import Path
from typing import Any, Final

import pytest

from eta_rxncat.core import CycleSpec, CycleState, EnergeticSpanResult, FreeSpecies, ThermoConfig
from eta_rxncat.orchestrator.energetic_span import NodeComposition, analyze_cycle
from eta_rxncat.thermo.constants import CAL_J, HARTREE_J, N_AVOGADRO

DATA: Final = Path(__file__).parent / "data" / "energetic_span"
HARTREE_KCAL: Final = HARTREE_J * N_AVOGADRO / (1000.0 * CAL_J)
EXAMPLES: Final = ("jcc2011_table3", "jcc2011_tables1_2", "acr2011_fig1", "singh2019_path_a")
DG_R: Final = "dG_r"


def load(name: str) -> dict[str, Any]:
    """Return one transcribed example."""
    data: dict[str, Any] = json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))
    return data


def value_and_half(printed: str) -> tuple[float, float]:
    """Return a printed number and half of its last printed digit."""
    exponent = Decimal(printed).as_tuple().exponent
    assert isinstance(exponent, int)
    return float(printed), 0.5 * 10.0**exponent


def printed_inputs(data: Mapping[str, Any]) -> dict[str, tuple[float, float]]:
    """Return ``name -> (value, half)`` of every printed input of one cycle."""
    inputs = {s["label"]: value_and_half(s["g"]) for s in data["states"] if "g" in s}
    inputs[DG_R] = value_and_half(data["delta_g_r_kcal_mol"])
    return inputs


def run(
    data: Mapping[str, Any], inputs: Mapping[str, float], temperature_k: float
) -> EnergeticSpanResult:
    """Analyse a transcribed cycle with the given input values (kcal/mol).

    A transition state the source does not give takes the energy of the higher of its two
    neighbouring intermediates (JCC p. 979), after any perturbation of those.
    """
    g = {
        s["label"]: inputs[s["label"]]
        if "g" in s
        else max(inputs[neighbour] for neighbour in s["filled_from"])
        for s in data["states"]
    }
    g_hartree = {label: value / HARTREE_KCAL for label, value in g.items()}
    g_hartree["reactant"] = 0.0
    g_hartree["product"] = inputs[DG_R] / HARTREE_KCAL
    spec = CycleSpec(
        id=str(data.get("id", "companion")),
        states=[
            CycleState(
                node_id=s["label"],
                kind="intermediate" if position % 2 == 0 else "transition_state",
            )
            for position, s in enumerate(data["states"])
        ],
        overall_reactants=[FreeSpecies(node_id="reactant", count=1)],
        overall_products=[FreeSpecies(node_id="product", count=1)],
    )
    composition = {node: NodeComposition(("H",), 0) for node in g_hartree}
    result = analyze_cycle(
        spec,
        g_hartree,
        composition_by_node=composition,
        energy_level_id="published",
        temperature_k=temperature_k,
        thermo_config=ThermoConfig(temperature_k=temperature_k),
    )
    assert result.refused_reason is None, result.refused_reason
    return result


def search_range(
    function: Callable[[Mapping[str, float]], float], inputs: Mapping[str, tuple[float, float]]
) -> tuple[float, float]:
    """Return the least and greatest value found over inputs moved by up to their half digit."""
    found: list[float] = []
    for sign in (-1.0, 1.0):
        current = {name: value for name, (value, _) in inputs.items()}
        best = sign * function(current)
        improved = True
        while improved:
            improved = False
            for name, (value, half) in inputs.items():
                for trial_value in (value - half, value, value + half):
                    trial = {**current, name: trial_value}
                    score = sign * function(trial)
                    if score > best + 1e-12 * abs(best):
                        current, best, improved = trial, score, True
        found.append(sign * best)
    return found[0], found[1]


def outputs(
    published: Mapping[str, Any],
) -> list[tuple[str, str, Callable[[EnergeticSpanResult], float]]]:
    """Return ``(name, printed value, reader)`` for every numeric output a source prints."""
    found: list[tuple[str, str, Callable[[EnergeticSpanResult], float]]] = []
    if "tof_sos_per_h" in published:
        found.append(("TOF (sum over states), 1/h", published["tof_sos_per_h"], _sos_per_h))
    if "tof_span_per_h" in published:
        found.append(("TOF (energetic span), 1/h", published["tof_span_per_h"], _span_per_h))
    if "energetic_span_kcal_mol" in published:
        found.append(
            ("energetic span, kcal/mol", published["energetic_span_kcal_mol"], _span_energy)
        )
    for state, printed in published.get("x_tof", {}).items():
        found.append((f"X_TOF {state}", printed, lambda r, s=state: r.x_tof_by_state[s]))
    return found


def _sos_per_h(result: EnergeticSpanResult) -> float:
    assert result.tof_sos_per_s is not None
    return result.tof_sos_per_s * 3600.0


def _span_per_h(result: EnergeticSpanResult) -> float:
    assert result.tof_span_per_s is not None
    return result.tof_span_per_s * 3600.0


def _span_energy(result: EnergeticSpanResult) -> float:
    assert result.energetic_span_kcal_mol is not None
    return result.energetic_span_kcal_mol


def compare(data: Mapping[str, Any], temperature_k: float) -> list[tuple[str, str, float, float]]:
    """Return ``(output, printed, low, high)`` for every numeric output of one cycle."""
    inputs = printed_inputs(data)
    rows = []
    for name, printed, read in outputs(data["published"]):
        low, high = search_range(
            lambda values, read=read: read(run(data, values, temperature_k)), inputs
        )
        rows.append((name, printed, low, high))
    return rows


def ratio_rows(data: Mapping[str, Any]) -> tuple[str, str, float, float]:
    """Return the printed ACR TOF ratio n = 3 / n = 6 and its range.

    The start (0.0) and the end label (the reaction free energy) are shared by both profiles in
    Figure 1, so each is one input.
    """
    temperature_k = data["temperature_k"]
    companion = data["companion_n3"]
    shared = {"I0", DG_R}
    inputs = printed_inputs(data)
    for name, entry in printed_inputs(companion).items():
        if name not in shared:
            inputs[f"n3:{name}"] = entry

    def ratio(values: Mapping[str, float]) -> float:
        n3 = {
            name: values[name if name in shared else f"n3:{name}"]
            for name in printed_inputs(companion)
        }
        return _sos_per_h(run(companion, n3, temperature_k)) / _sos_per_h(
            run(data, values, temperature_k)
        )

    low, high = search_range(ratio, inputs)
    return ("TOF(n=3)/TOF(n=6)", data["published"]["tof_sos_ratio_n3_over_n6"], low, high)


def overlaps(printed: str, low: float, high: float) -> bool:
    """Whether the printed value, give or take half its last digit, meets ``[low, high]``."""
    value, half = value_and_half(printed)
    return value - half <= high and value + half >= low


@pytest.mark.parametrize("name", EXAMPLES)
def test_published_numbers_are_reproduced_within_printed_precision(name: str) -> None:
    """Every printed TOF, span and degree of TOF control meets its computed range (R34)."""
    data = load(name)
    rows = compare(data, data["temperature_k"])
    assert rows
    failed = [row for row in rows if not overlaps(row[1], row[2], row[3])]
    assert not failed, failed


def test_the_acr_tof_ratio_is_reproduced_within_printed_precision() -> None:
    """ACR p. 104: TOF(n=3)/TOF(n=6) = 1.45 from the sum over states (DOI 10.1021/ar1000956)."""
    row = ratio_rows(load("acr2011_fig1"))
    assert overlaps(row[1], row[2], row[3]), row


@pytest.mark.parametrize(
    ("name", "key"),
    [(name, "") for name in EXAMPLES] + [("acr2011_fig1", "companion_n3")],
)
def test_published_determining_states(name: str, key: str) -> None:
    """The printed TDI, TDTS and eq 9a/9b case match at the printed inputs."""
    data = load(name)
    cycle = data[key] if key else data
    values = {n: v for n, (v, _) in printed_inputs(cycle).items()}
    result = run(cycle, values, data["temperature_k"])
    published = cycle["published"]
    assert result.tdi_node_id == published["tdi"]
    assert result.tdts_node_id == published["tdts"]
    assert result.tdts_before_tdi_bool is published["tdts_before_tdi"]


def test_the_acr_companion_span_tof_is_reproduced() -> None:
    """ACR p. 104: n = 3 gives the same printed span TOF, by eq 9a (DOI 10.1021/ar1000956)."""
    data = load("acr2011_fig1")
    rows = compare(data["companion_n3"], data["temperature_k"])
    assert rows
    assert all(overlaps(row[1], row[2], row[3]) for row in rows), rows


def test_the_range_search_can_fail() -> None:
    """A printed value outside the range is rejected, so the rule is not vacuous."""
    data = load("jcc2011_table3")
    low, high = search_range(
        lambda values: _sos_per_h(run(data, values, data["temperature_k"])),
        printed_inputs(data),
    )
    assert overlaps("1.6", low, high)
    assert not overlaps("16", low, high)
    assert not overlaps("0.16", low, high)
