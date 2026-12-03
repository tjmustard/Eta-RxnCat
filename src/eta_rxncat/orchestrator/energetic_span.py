"""The Kozuch-Shaik energetic span model of one catalytic cycle (v0.8.0, mission R12-R14, R34, R37).

Pure analysis: standard-library ``math`` only, over the core contracts and the thermo constants.
It runs no engine and reads no store.

Sources, with the equation each part uses (journal pages):

* Kozuch & Shaik, *Acc. Chem. Res.* 2011, 44, 101-110, DOI 10.1021/ar1000956 ("ACR"): eqs 6-7
  (p. 104, sum-over-states TOF and the position rule for dG'), eqs 8-9 (p. 104, the energetic span
  and its TOF; the TDTS and TDI are the pair that maximises the span), eq 12 (p. 106, the degrees
  of TOF control, each set summing to one, p. 105).
* Uhe, Kozuch & Shaik, *J. Comput. Chem.* 2011, 32, 978-985, DOI 10.1002/jcc.21669 ("JCC"):
  eqs 1-2 (p. 978), eqs 3a-3b and 4-5 (p. 980).

Conventions. A ``CycleSpec`` lists ``I0, T0, ..., I(n-1), T(n-1)`` (JCC's order, TS ``T_k``
following ``I_k``). Free energies are relative to ``I0``. ``dG_r`` is negative for an exergonic
cycle. ``dG'(T, I)`` is ``dG_r`` when the TS *follows* the intermediate in the forward cycle and
0 otherwise; this is decided by cycle position, never by an index inequality, because the two
papers index the same rule one step apart (ACR eq 7 prints ``i > j``, JCC eq 2 ``i >= j``).

* ``M = sum over T, I of exp((T - I - dG'(T, I)) / RT)``
* ``TOF = (kT/h) (exp(-dG_r/RT) - 1) / M``, evaluated in log space with no clamping.
* ``dE = T_TDTS - I_TDI`` if the TDTS follows the TDI, else ``T_TDTS - I_TDI + dG_r``; the TDTS
  and TDI are the pair that maximises ``dE``. ``TOF_span = (kT/h) exp(-dE/RT)``.
* ``X_TOF`` of a TS is its share of ``M``, summed over intermediates, and likewise for an
  intermediate, summed over transition states.

Result keys. States are keyed by node id; a node that appears again in the same cycle is keyed
``<node>@<position>``. A refused result carries one ``refused_reason`` code and no analysis;
``delta_g_rxn_kcal_mol`` is then None if it could not be computed.
``not_exergonic`` keeps the state energies and the reaction free energy.
"""

import math
import re
from collections import Counter
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from typing import Final

from eta_rxncat.core import CycleSpec, CycleState, EnergeticSpanResult, FreeSpecies, ThermoConfig
from eta_rxncat.thermo.constants import (
    CAL_J,
    H_PLANCK,
    HARTREE_J,
    K_BOLTZMANN,
    N_AVOGADRO,
    R_GAS,
)

_KCAL_J: Final = 1000.0 * CAL_J
_R_KCAL: Final = R_GAS / _KCAL_J
"""Gas constant (kcal/(mol K))."""
_HARTREE_KCAL: Final = HARTREE_J * N_AVOGADRO / _KCAL_J
"""Hartree per molecule in kcal/mol."""
_NOT_CODE: Final = re.compile(r"[^A-Za-z0-9_.:+=,@-]")


@dataclass(frozen=True)
class NodeComposition:
    """The element multiset and total charge of one graph node.

    Attributes:
        symbols: Element symbol of every atom; order does not matter.
        charge: Total charge.
    """

    symbols: tuple[str, ...]
    charge: int


def _code(*parts: str) -> str:
    """Join ``parts`` into a reason code, replacing characters a code may not carry."""
    return ":".join(_NOT_CODE.sub("_", part) for part in parts)


def _logsumexp(values: Sequence[float]) -> float:
    """Return ``ln(sum(exp(v)))`` without overflow."""
    top = max(values)
    return top + math.log(math.fsum(math.exp(v - top) for v in values))


def _log_expm1(x: float) -> float:
    """Return ``ln(exp(x) - 1)`` for ``x > 0`` without overflow."""
    if x > 1.0:
        return x + math.log1p(-math.exp(-x))
    return math.log(math.expm1(x))


def _state_keys(states: Sequence[CycleState]) -> list[str]:
    """Return one unique key per state: the node id, suffixed ``@<position>`` on a repeat."""
    keys: list[str] = []
    seen: set[str] = set()
    for position, state in enumerate(states):
        key = state.node_id
        if key in seen:
            key = f"{key}@{position}"
        seen.add(state.node_id)
        keys.append(key)
    return keys


def _members(state: CycleState) -> list[tuple[str, int]]:
    """Return the ``(node, count)`` terms of a state: the node and its free species (R37)."""
    return [(state.node_id, 1), *((s.node_id, s.count) for s in state.free_species)]


def _side(species: Sequence[FreeSpecies]) -> list[tuple[str, int]]:
    """Return the ``(node, count)`` terms of one side of the overall reaction."""
    return [(s.node_id, s.count) for s in species]


def _composition(
    terms: Sequence[tuple[str, int]], composition_by_node: Mapping[str, NodeComposition]
) -> tuple[Counter[str], int]:
    """Return the summed element multiset and charge of ``terms``."""
    atoms: Counter[str] = Counter()
    charge = 0
    for node, count in terms:
        part = composition_by_node.get(node)
        if part is None:
            raise ValueError(f"no composition for node '{node}'")
        for symbol in part.symbols:
            atoms[symbol] += count
        charge += count * part.charge
    return atoms, charge


def _g_hartree(terms: Sequence[tuple[str, int]], g_hartree_by_node: Mapping[str, float]) -> float:
    """Return ``sum count * G(node)`` (Eh)."""
    return math.fsum(count * g_hartree_by_node[node] for node, count in terms)


def analyze_cycle(
    spec: CycleSpec,
    g_hartree_by_node: Mapping[str, float],
    *,
    composition_by_node: Mapping[str, NodeComposition],
    energy_level_id: str,
    temperature_k: float,
    thermo_config: ThermoConfig,
    sink_node_ids: Sequence[str] = (),
    sigma_provisional_nodes: Collection[str] = (),
) -> EnergeticSpanResult:
    """Analyse one catalytic cycle with the energetic span model.

    Each state's free energy is ``G(node) + sum count * G(free species)``. Every ``G`` must
    already carry its own standard-state correction once, at ``thermo_config``'s temperature.

    Args:
        spec: The cycle.
        g_hartree_by_node: Free energy (Eh) per node, for every state, free species, overall
            species and sink.
        composition_by_node: Elements and charge per node, for the same nodes.
        energy_level_id: The level the energies come from.
        temperature_k: Temperature (K); must equal ``thermo_config.temperature_k``.
        thermo_config: The thermochemistry settings the free energies were computed with.
        sink_node_ids: Off-cycle sink nodes. A sink below the first state adds
            ``off_cycle_sink_below_tdi:<node>`` to ``notes_codes`` (R14); it is not modelled. A
            sink is compared directly when its composition equals the first state's, and with the
            first state's free species added when it equals the first node's alone; otherwise
            ``off_cycle_sink_not_comparable:<node>`` is noted.
        sigma_provisional_nodes: Nodes whose ``G`` rests on a provisional sigma (v0.10.0, R12);
            each one the cycle uses adds ``sigma_provisional:<node>`` to ``notes_codes``.

    Returns:
        The result. ``refused_reason`` is ``missing_state:<node>`` (no ``G``),
        ``non_finite_result:<cycle>``, ``composition_mismatch:<cycle>:<state>`` (a state's
        elements or charge differ from the first state's; ``<state>`` is ``overall`` when the
        overall reaction does not balance) or ``not_exergonic``.

    Raises:
        ValueError: On a temperature that is not positive or not ``thermo_config``'s, or a node
            with a free energy but no composition.
    """
    if not (math.isfinite(temperature_k) and temperature_k > 0):
        raise ValueError(f"temperature_k must be finite and > 0, got {temperature_k!r}")
    if not math.isclose(temperature_k, thermo_config.temperature_k, rel_tol=1e-12):
        raise ValueError(
            f"temperature_k {temperature_k} differs from the thermo_config temperature "
            f"{thermo_config.temperature_k} the free energies were computed at"
        )

    keys = _state_keys(spec.states)
    state_terms = [_members(state) for state in spec.states]
    reactants = _side(spec.overall_reactants)
    products = _side(spec.overall_products)
    notes: list[str] = []

    def result(
        refused: str | None,
        dg_r: float | None = None,
        g_rel: Mapping[str, float] | None = None,
    ) -> EnergeticSpanResult:
        return EnergeticSpanResult(
            cycle_id=spec.id,
            energy_level_id=energy_level_id,
            temperature_k=temperature_k,
            delta_g_rxn_kcal_mol=dg_r,
            g_rel_kcal_mol_by_state=dict(g_rel or {}),
            energetic_span_kcal_mol=None,
            tdi_node_id=None,
            tdts_node_id=None,
            tdts_before_tdi_bool=None,
            tof_span_per_s=None,
            tof_sos_per_s=None,
            x_tof_by_state={},
            refused_reason=refused,
            notes_codes=notes,
        )

    needed = [node for terms in state_terms for node, _ in terms]
    needed += [node for node, _ in (*reactants, *products)]
    needed += list(sink_node_ids)
    notes.extend(
        _code("sigma_provisional", node)
        for node in dict.fromkeys(needed)
        if node in sigma_provisional_nodes
    )
    for node in needed:
        if node not in g_hartree_by_node:
            return result(_code("missing_state", node))
    if not all(math.isfinite(g_hartree_by_node[node]) for node in needed):
        return result(_code("non_finite_result", spec.id))

    dg_r = (
        _g_hartree(products, g_hartree_by_node) - _g_hartree(reactants, g_hartree_by_node)
    ) * _HARTREE_KCAL
    if not math.isfinite(dg_r):
        return result(_code("non_finite_result", spec.id))

    first = _composition(state_terms[0], composition_by_node)
    for key, terms in zip(keys[1:], state_terms[1:], strict=True):
        if _composition(terms, composition_by_node) != first:
            return result(_code("composition_mismatch", spec.id, key), dg_r)
    if _composition(reactants, composition_by_node) != _composition(products, composition_by_node):
        return result(_code("composition_mismatch", spec.id, "overall"), dg_r)

    g_first = _g_hartree(state_terms[0], g_hartree_by_node)
    g_rel = {
        key: (_g_hartree(terms, g_hartree_by_node) - g_first) * _HARTREE_KCAL
        for key, terms in zip(keys, state_terms, strict=True)
    }
    if not all(math.isfinite(g) for g in g_rel.values()):
        return result(_code("non_finite_result", spec.id), dg_r)

    first_node = spec.states[0].node_id
    first_free = _side(spec.states[0].free_species)
    for sink in sink_node_ids:
        own = _composition([(sink, 1)], composition_by_node)
        if own == first:
            sink_terms = [(sink, 1)]
        elif own == _composition([(first_node, 1)], composition_by_node):
            sink_terms = [(sink, 1), *first_free]
        else:
            notes.append(_code("off_cycle_sink_not_comparable", sink))
            continue
        if _g_hartree(sink_terms, g_hartree_by_node) < g_first:
            notes.append(_code("off_cycle_sink_below_tdi", sink))

    if dg_r >= 0.0:
        return result("not_exergonic", dg_r, g_rel)

    rt = _R_KCAL * temperature_k
    energies = list(g_rel.values())
    intermediates = range(0, len(energies), 2)
    transition_states = range(1, len(energies), 2)

    # ln of each M term; the span of a pair is that term's exponent times RT, plus dG_r.
    log_m: dict[tuple[int, int], float] = {}
    best: tuple[float, int, int] | None = None
    for t in transition_states:
        for i in intermediates:
            follows = t > i
            gap = energies[t] - energies[i]
            log_m[t, i] = (gap - (dg_r if follows else 0.0)) / rt
            span = gap if follows else gap + dg_r
            if best is None or span > best[0]:
                best = (span, t, i)
    assert best is not None  # a CycleSpec has at least one I/T pair
    span, tdts, tdi = best

    if not all(math.isfinite(v) for v in log_m.values()):
        return result(_code("non_finite_result", spec.id), dg_r, g_rel)
    log_total = _logsumexp(list(log_m.values()))
    log_prefactor = math.log(K_BOLTZMANN * temperature_k / H_PLANCK)
    try:
        tof_sos = math.exp(log_prefactor + _log_expm1(-dg_r / rt) - log_total)
        tof_span = math.exp(log_prefactor - span / rt)
    except OverflowError:
        return result(_code("non_finite_result", spec.id), dg_r, g_rel)
    if not (math.isfinite(tof_sos) and math.isfinite(tof_span)):
        return result(_code("non_finite_result", spec.id), dg_r, g_rel)

    x_tof: dict[str, float] = {}
    for position, key in enumerate(keys):
        if position % 2:
            row = [log_m[position, i] for i in intermediates]
        else:
            row = [log_m[t, position] for t in transition_states]
        x_tof[key] = math.exp(_logsumexp(row) - log_total)

    return EnergeticSpanResult(
        cycle_id=spec.id,
        energy_level_id=energy_level_id,
        temperature_k=temperature_k,
        delta_g_rxn_kcal_mol=dg_r,
        g_rel_kcal_mol_by_state=g_rel,
        energetic_span_kcal_mol=span,
        tdi_node_id=spec.states[tdi].node_id,
        tdts_node_id=spec.states[tdts].node_id,
        tdts_before_tdi_bool=tdts < tdi,
        tof_span_per_s=tof_span,
        tof_sos_per_s=tof_sos,
        x_tof_by_state=x_tof,
        refused_reason=None,
        notes_codes=notes,
    )
