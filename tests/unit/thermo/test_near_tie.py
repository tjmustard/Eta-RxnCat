"""The near-tie visit order and pick (OPR.0.10.7.13, ADR-0113).

Expected orders are written by hand from the rule, never from the helper. ``W`` is the window.
Mutations (both fail here):

* the helper back to ``sorted(key=(G, index))`` -> the inside-window tests;
* a window of 1 Eh -> ``test_a_pair_outside_the_window_is_ordered_by_g``.
"""

import itertools
from types import SimpleNamespace

import pytest

from eta_rxncat.thermo import near_tie
from eta_rxncat.thermo.near_tie import G_TIE_WINDOW_HARTREE, pick, visit_order

W = G_TIE_WINDOW_HARTREE


def member(index: int, g: float) -> SimpleNamespace:
    """A member under any of the three type's names: ``index`` and ``g``."""
    return SimpleNamespace(index=index, g=g)


def order(items: list[SimpleNamespace]) -> list[int]:
    """The visit order as indices."""
    return [m.index for m in visit_order(items, g=lambda m: m.g, index=lambda m: m.index)]


def chosen(items: list[SimpleNamespace]) -> int:
    """The pick as an index."""
    return pick(items, g=lambda m: m.g, index=lambda m: m.index).index


def test_the_window_is_one_named_constant() -> None:
    """1e-5 Eh, 0.0063 kcal/mol (ADR-0113); the module defines it once."""
    assert W == 1e-5
    assert near_tie.__all__ == ["G_TIE_WINDOW_HARTREE", "pick", "visit_order"]


@pytest.mark.parametrize("lower_first", [True, False], ids=["lower_g_first", "lower_g_second"])
def test_two_members_inside_the_window_go_by_index(lower_first: bool) -> None:
    """Whichever has the lower G and whichever comes first in the input: index 0, then 1."""
    seed, sample = member(0, -1.0), member(1, -1.0 - 0.4 * W)  # the sample is lower by 0.4 W
    inputs = [seed, sample] if lower_first else [sample, seed]
    assert order(inputs) == [0, 1] and chosen(inputs) == 0
    inverted = [member(0, -1.0 - 0.4 * W), member(1, -1.0)]  # the seed is the lower one
    assert order(inverted) == [0, 1] and chosen(inverted) == 0


def test_the_input_order_does_not_matter() -> None:
    """Every permutation of a mixed set gives one visit order."""
    items = [member(0, 0.0), member(1, -0.7 * W), member(2, 0.2 * W), member(3, 2.5 * W)]
    expected = [0, 1, 2, 3]
    for permuted in itertools.permutations(items):
        assert order(list(permuted)) == expected
        assert chosen(list(permuted)) == 0


def test_a_pair_outside_the_window_is_ordered_by_g() -> None:
    """At 1.5 times the window the lower G goes first, whatever its index."""
    items = [member(0, -1.0), member(1, -1.0 - 1.5 * W)]
    assert order(items) == [1, 0] and chosen(items) == 1
    assert order(items[::-1]) == [1, 0]


def test_a_member_just_outside_and_just_inside_the_edge() -> None:
    """Exactly on the edge is inside (at most W above); a hair over is outside."""
    inside = [member(1, 0.0), member(0, W)]  # 0 is at most W above 1's G
    assert chosen(inside) == 0
    assert order(inside) == [0, 1] and order(inside[::-1]) == [0, 1]
    outside = [member(1, 0.0), member(0, W * 1.0001)]
    assert chosen(outside) == 1
    assert order(outside) == [1, 0] and order(outside[::-1]) == [1, 0]


def test_a_chain_is_judged_from_the_lowest_not_link_by_link() -> None:
    """Members at 0, 0.8 W and 1.6 W: the window opens above the lowest G not yet visited.

    Index 2 is the lowest G. Index 1 is inside its window, index 0 (1.6 W above) is not. The
    visit takes index 1 first (the lowest index inside the window), and then the window reopens
    above index 2 again: index 0 is still outside, so index 2 goes before it.
    """
    items = [member(0, 1.6 * W), member(1, 0.8 * W), member(2, 0.0)]
    assert order(items) == [1, 2, 0]
    assert chosen(items) == 1


def test_the_three_member_case_of_the_spec() -> None:
    """Index 3 at 0 merges into index 2 at 0.5 W; a distinct index 1 sits at 1.4 W.

    The merge visits index 2 first (the lowest index inside W of the lowest G). Once index 3 has
    merged away, the kept set is {2, 1}: the lowest G is 0.5 W, index 1 at 1.4 W is inside the
    window above it, and the pick is index 1.
    """
    candidates = [member(1, 1.4 * W), member(2, 0.5 * W), member(3, 0.0)]
    assert order(candidates)[0] == 2
    kept = [m for m in candidates if m.index != 3]
    assert chosen(kept) == 1
    # over the unmerged set the pick differs, which is why every site reads the record
    assert chosen(candidates) == 2


def test_one_member_and_an_empty_set() -> None:
    """A single member is its own pick; an empty set raises like ``min``."""
    only = [member(5, -3.0)]
    assert order(only) == [5] and chosen(only) == 5
    assert order([]) == []
    with pytest.raises(ValueError, match="empty"):
        chosen([])


def test_the_helper_never_compares_members() -> None:
    """Members hold arrays: removal must go by position, never by ``==``."""

    class Eq:
        def __init__(self, index: int, g: float) -> None:
            self.index, self.g = index, g

        def __eq__(self, other: object) -> bool:
            raise AssertionError("members must not be compared")

        __hash__ = None  # type: ignore[assignment]

    items = [Eq(1, 0.0), Eq(0, 0.5 * W), Eq(2, 5 * W)]
    got = visit_order(items, g=lambda m: m.g, index=lambda m: m.index)
    assert [m.index for m in got] == [0, 1, 2]
