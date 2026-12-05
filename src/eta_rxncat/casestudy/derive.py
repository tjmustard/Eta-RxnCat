"""The closed formula set of a case study (v0.10.1, mission R7 and amendment A1).

A :class:`~eta_rxncat.casestudy.models.Derivation` is a tree: each input is the id of a stored
number or a nested derivation. :func:`result_unit` checks the arity and the units of a tree (the
A1 formula table); :func:`evaluate` computes it in float64 from the printed strings.
"""

import math
from collections.abc import Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING

from eta_rxncat.core import ThermoConfig
from eta_rxncat.engines.units import HARTREE_KCAL_MOL
from eta_rxncat.orchestrator.reaction import standard_state_shift_kcal_mol
from eta_rxncat.thermo.constants import CAL_J, R_GAS

if TYPE_CHECKING:
    from eta_rxncat.casestudy.models import Derivation, LiteratureValue

ARITY: dict[str, int] = {
    "difference": 2,
    "g_sp_plus_corr": 3,
    "e_opt_from_g": 2,
    "hartree_to_kcal_mol": 1,
    "kj_mol_to_kcal_mol": 1,
    "standard_state_shift": 1,
    "er_to_ddg": 1,
}
"""The closed formula set and the number of inputs of each formula."""

NEEDS_CONSTANTS = frozenset(
    {"hartree_to_kcal_mol", "kj_mol_to_kcal_mol", "standard_state_shift", "er_to_ddg"}
)
"""The formulas that must name their constants in ``constants_source``."""

_STANDARD_STATES = ("1 atm", "1 M")


@dataclass(frozen=True)
class Operand:
    """A stored number a derivation may name.

    Attributes:
        unit: ``hartree`` or ``kcal_mol`` for an SI energy, as it is printed, else the
            literature row's unit.
        value: The printed string.
        standard_state: The row's standard state (``None`` for an SI energy).
        temperature_k: The row's temperature, if it has one.
    """

    unit: str
    value: str
    standard_state: str | None = None
    temperature_k: float | None = None


def ratio_parts(value: str) -> tuple[float, float]:
    """The ``(M, m)`` of a printed ``M:m`` ratio."""
    major, minor = value.split(":")
    return float(major), float(minor)


def result_unit(
    derivation: "Derivation", row: "LiteratureValue", operands: Mapping[str, Operand]
) -> str:
    """The unit of ``derivation``'s result inside ``row``.

    Args:
        derivation: The (possibly nested) derivation.
        row: The literature row that carries it; it supplies the temperature and the target
            standard state.
        operands: The stored numbers by id.

    Returns:
        ``hartree``, ``kcal_mol`` or ``kj_mol``.

    Raises:
        ValueError: A wrong arity or unit, an unknown input, or a missing temperature or
            standard state.
    """
    formula = derivation.formula
    if len(derivation.inputs) != ARITY[formula]:
        raise ValueError(f"{formula} takes {ARITY[formula]} inputs, got {len(derivation.inputs)}")
    units: list[str] = []
    for item in derivation.inputs:
        if isinstance(item, str):
            if item not in operands:
                raise ValueError(f"unknown input '{item}'")
            units.append(operands[item].unit)
        else:
            units.append(result_unit(item, row, operands))

    def need(expected: str) -> None:
        if any(unit != expected for unit in units):
            raise ValueError(f"{formula} needs {expected} inputs, got {units}")

    if formula == "difference":
        if units[0] != units[1] or units[0] not in ("hartree", "kcal_mol", "kj_mol"):
            raise ValueError(f"difference needs two energies of one unit, got {units}")
        return units[0]
    if formula in ("g_sp_plus_corr", "e_opt_from_g"):
        need("hartree")
        return "hartree"
    if formula == "hartree_to_kcal_mol":
        need("hartree")
        return "kcal_mol"
    if formula == "kj_mol_to_kcal_mol":
        need("kj_mol")
        return "kcal_mol"
    # The two remaining formulas read one stored literature row, never a nested derivation.
    item = derivation.inputs[0]
    if not isinstance(item, str):
        raise ValueError(f"{formula} takes the id of a row, not a nested derivation")
    source = operands[item]
    if formula == "standard_state_shift":
        need("kcal_mol")
        states = (source.standard_state, row.standard_state)
        if any(state not in _STANDARD_STATES for state in states) or states[0] == states[1]:
            raise ValueError(f"standard_state_shift needs two different standard states: {states}")
    else:
        need("ratio")
    if row.temperature_k is None or row.temperature_k != source.temperature_k:
        raise ValueError(f"{formula} needs the same printed temperature on the row and '{item}'")
    return "kcal_mol"


def evaluate(
    derivation: "Derivation", row: "LiteratureValue", operands: Mapping[str, Operand]
) -> float:
    """The value of a derivation that :func:`result_unit` accepted.

    Signs follow the A1 formula table: ``difference`` is ``b - a``, ``standard_state_shift`` adds
    ``delta_n RT ln(c RT / p)`` going from 1 atm to 1 M and subtracts it going back, and
    ``er_to_ddg`` is ``RT ln(M/m)``.
    """
    formula = derivation.formula
    if formula == "er_to_ddg":
        major, minor = ratio_parts(operands[str(derivation.inputs[0])].value)
        assert row.temperature_k is not None
        return R_GAS * row.temperature_k * math.log(major / minor) / (CAL_J * 1000.0)
    values = [
        float(operands[item].value) if isinstance(item, str) else evaluate(item, row, operands)
        for item in derivation.inputs
    ]
    if formula == "difference":
        return values[1] - values[0]
    if formula == "g_sp_plus_corr":
        e_sp, e_opt, g_opt = values
        return e_sp + (g_opt - e_opt)
    if formula == "e_opt_from_g":
        return values[0] - values[1]
    if formula == "hartree_to_kcal_mol":
        return values[0] * HARTREE_KCAL_MOL
    if formula == "kj_mol_to_kcal_mol":
        return values[0] / CAL_J
    assert row.temperature_k is not None and derivation.delta_n is not None
    config = ThermoConfig(
        temperature_k=row.temperature_k, pressure_atm=1.0, standard_state_mol_l=1.0
    )
    sign = 1.0 if row.standard_state == "1 M" else -1.0
    return values[0] + sign * derivation.delta_n * standard_state_shift_kcal_mol(config)


__all__ = ["ARITY", "NEEDS_CONSTANTS", "Operand", "evaluate", "ratio_parts", "result_unit"]
