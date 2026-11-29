"""``result_projection`` holds no measured time, even after a TS fallback (v0.8.0, R62).

Slice 10's toy harness is imported, not edited. ``TSn``'s rank-1 template is given the
``"two_imag"`` seed tag, as the slice 10 audit's probe did, so ``TSn`` falls through to rank 2.
"""

import functools
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
import test_resume_toy
from test_resume_toy import install, resume_plan, run
from test_scheduler import toy_plan

from eta_rxncat.core import SchedulerRun
from eta_rxncat.orchestrator.scheduler import canonical_json, result_projection


@pytest.fixture(autouse=True)
def stubs(monkeypatch: pytest.MonkeyPatch) -> None:
    """The harness's patches, with ``TSn``'s rank-1 seed made to fail validation."""

    def patch(target: Any, name: str, value: Any) -> None:
        if isinstance(target, dict):
            monkeypatch.setitem(target, name, value)
        else:
            monkeypatch.setattr(target, name, value)

    install(patch)
    monkeypatch.setattr(
        test_resume_toy, "toy_plan", functools.partial(toy_plan, endo=("two_imag", "seed"))
    )


def runs(tmp_path: Path) -> tuple[SchedulerRun, SchedulerRun]:
    """The fallback plan in two separate stores."""
    first = run(resume_plan(), tmp_path / "a.sqlite")
    second = run(resume_plan(), tmp_path / "b.sqlite")
    return first, second


def keys(value: Any) -> Iterator[str]:
    """Every mapping key of a JSON-ready value."""
    if isinstance(value, dict):
        for name, item in value.items():
            yield name
            yield from keys(item)
    elif isinstance(value, list):
        for item in value:
            yield from keys(item)


def timed(names: Iterator[str]) -> list[str]:
    """The names that carry a measured wall time."""
    return [n for n in names if n == "wall_time_s" or n.endswith("_wall_time_s")]


def with_times(projection: dict[str, Any], record: SchedulerRun) -> dict[str, Any]:
    """A copy of ``projection`` with the record's attempt wall times put back."""
    copy = result_projection(record)
    assert canonical_json(copy) == canonical_json(projection)
    for node_id, node in record.nodes.items():
        if node.fallback is None:
            continue
        for projected, attempt in zip(
            copy["nodes"][node_id]["fallback"]["attempts"], node.fallback.attempts, strict=True
        ):
            projected["wall_time_s"] = attempt.wall_time_s
    return copy


def test_two_stores_give_byte_equal_projections(tmp_path: Path) -> None:
    """Both records time at least two attempts at ``TSn``; the projections are equal."""
    first, second = runs(tmp_path)
    for record in (first, second):
        fallback = record.nodes["TSn"].fallback
        assert fallback is not None and len(fallback.attempts) >= 2
        assert all("wall_time_s" in a.model_dump() for a in fallback.attempts)
    one, two = result_projection(first), result_projection(second)
    assert canonical_json(one) == canonical_json(two)

    differ = [
        node_id
        for node_id, node in first.nodes.items()
        if node.fallback is not None
        and second.nodes[node_id].fallback is not None
        and [a.wall_time_s for a in node.fallback.attempts]
        != [a.wall_time_s for a in second.nodes[node_id].fallback.attempts]  # type: ignore[union-attr]
    ]
    print(f"nodes whose attempt wall times differ between the stores: {differ}")
    if differ:  # negative control: with the times back, the two projections are unequal
        assert canonical_json(with_times(one, first)) != canonical_json(with_times(two, second))


def test_the_projection_holds_no_wall_time(tmp_path: Path) -> None:
    """Guard: no key, at any depth, is a wall time; the record keeps them all."""
    first, _ = runs(tmp_path)
    assert timed(keys(result_projection(first))) == []
    assert timed(keys(first.model_dump(mode="json")))  # the record is unchanged


def test_the_projection_keeps_the_other_attempt_fields(tmp_path: Path) -> None:
    """Each attempt keeps its template, rank, outcome, reason and any detail."""
    first, _ = runs(tmp_path)
    projected = result_projection(first)["nodes"]
    fallbacks = {n: r.fallback for n, r in first.nodes.items() if r.fallback is not None}
    assert "TSn" in fallbacks
    for node_id, fallback in fallbacks.items():
        expected = [a.model_dump(mode="json", exclude={"wall_time_s"}) for a in fallback.attempts]
        assert projected[node_id]["fallback"]["attempts"] == expected
    attempts = projected["TSn"]["fallback"]["attempts"]
    assert [(a["outcome"], a["reason"]) for a in attempts] == [
        ("fell_through", "seed:ts_validation_failed"),
        ("chosen", None),
    ]
