"""A deterministic pick between TS ensemble members of near-equal G (ADR-0113, slice 13).

Two members whose free energies differ by less than ``G_TIE_WINDOW_HARTREE`` are the same TS to
within the noise of a GPU engine (the largest run-to-run change of one member's G is 1.9e-7 Eh,
a fiftieth of the window). Which one is the lower is then a coin flip, and the coin decides which
geometry goes on to the next level. Inside the window the lower member index wins, and the seed
is index 0, so the seed is kept first.

This module imports only the standard library, so ``review/`` can use it without an edge to
``orchestrator``. The helpers take key functions because the three member types name their G and
index differently.
"""

from collections.abc import Callable, Iterable
from typing import TypeVar

G_TIE_WINDOW_HARTREE = 1e-5  # 0.0063 kcal/mol; defined once, imported by every site

T = TypeVar("T")


def visit_order(
    items: Iterable[T], *, g: Callable[[T], float], index: Callable[[T], int]
) -> list[T]:
    """Return the items in visit order: lowest G first, ties inside the window by lowest index.

    From the items not yet visited, take the one with the lowest index among those whose G is at
    most ``G_TIE_WINDOW_HARTREE`` above the lowest G not yet visited; repeat until none is left.
    Outside the window this is the order of lower G first. The order does not depend on the order
    of ``items``.
    """
    remaining = list(items)
    ordered: list[T] = []
    while remaining:
        lowest = min(g(item) for item in remaining)
        # by position, never by ``==``: the members hold arrays
        position = min(
            (i for i, item in enumerate(remaining) if g(item) - lowest <= G_TIE_WINDOW_HARTREE),
            key=lambda i: index(remaining[i]),
        )
        ordered.append(remaining.pop(position))
    return ordered


def pick(items: Iterable[T], *, g: Callable[[T], float], index: Callable[[T], int]) -> T:
    """Return the first of ``visit_order(items)``: the member a level keeps and refines.

    Raises:
        ValueError: If ``items`` is empty.
    """
    remaining = list(items)
    if not remaining:
        raise ValueError("pick() of an empty ensemble")
    lowest = min(g(item) for item in remaining)
    return min((item for item in remaining if g(item) - lowest <= G_TIE_WINDOW_HARTREE), key=index)


__all__ = ["G_TIE_WINDOW_HARTREE", "pick", "visit_order"]
