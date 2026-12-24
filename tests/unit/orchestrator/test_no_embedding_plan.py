"""A node that cannot embed is a recorded outcome, never a crash (v0.9.0, slice 09, R32, T17).

Toy plans on ``test_scheduler``'s fake engine. A TS sampler or a species' conformer generation
raises ``EmbeddingFailedError`` for one node; the plan carries on, the node is ``failed`` with the
reason on its attempt list, and ``scheduler_run.json`` is written and loads. A run whose embedding
succeeds is byte-identical to the one the start sha (33e1cd7) wrote.
"""

import copy
import json
import re
from pathlib import Path
from typing import Any

import pytest
from json_close import assert_json_close, first_string_key, scale_first_float, snapshot_bytes
from test_plan_compat_v090 import pop_node_energies
from test_scheduler import (
    etkdg_plan,
    freeze_core_only,
    run,
    stubs,  # noqa: F401  (an autouse fixture)
    toy_plan,
)
from test_ts_ensemble import tag_of

import eta_rxncat
import eta_rxncat.orchestrator.species as species_module
import eta_rxncat.orchestrator.ts_ensemble as ts_module
from eta_rxncat.conformers import EmbeddingFailedError
from eta_rxncat.conformers import pairing as P
from eta_rxncat.core import RunPlan, SchedulerRun
from eta_rxncat.orchestrator.reporting import plan_digest
from eta_rxncat.orchestrator.scheduler import SPECIES_REASONS, canonical_json, result_projection
from eta_rxncat.orchestrator.ts_fallback import falls_through

COUNTS = {"pass1": (0,), "pass2": (0,)}


def written(record: SchedulerRun, tmp_path: Path) -> SchedulerRun:
    """Write the record as the CLI does and read it back."""
    path = tmp_path / "scheduler_run.json"
    path.write_bytes(canonical_json(record.model_dump(mode="json")))
    return SchedulerRun.model_validate_json(path.read_bytes())


def attempts(record: SchedulerRun, node_id: str) -> list[tuple[int, str, str | None]]:
    """The node's fallback attempts as ``(rank, outcome, reason)``."""
    fallback = record.nodes[node_id].fallback
    assert fallback is not None
    return [(a.rank, a.outcome, a.reason) for a in fallback.attempts]


# --- TS nodes (requirements 1 and 2) -------------------------------------------------------------


def no_embedding_for(monkeypatch: pytest.MonkeyPatch, *tags: str) -> None:
    """The TS sampler raises for a seed whose script tag is in ``tags`` and runs otherwise."""
    real = ts_module.search_ts_samples

    def sampler(seed: Any, *args: Any, **kwargs: Any) -> Any:
        if tag_of(seed) in tags:
            raise EmbeddingFailedError({"fragment": (0,)})
        return real(seed, *args, **kwargs)

    monkeypatch.setattr(ts_module, "search_ts_samples", sampler)


def test_the_reason_is_on_the_fall_through_list() -> None:
    """``seed:no_embedding`` is the template's fault, like ``seed:seed_clash``."""
    assert falls_through("seed:no_embedding")
    assert falls_through("seed:seed_clash")
    assert not falls_through("seed:no_such_reason")


def test_a_ts_node_that_cannot_embed_fails_and_the_plan_continues(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The other node is computed; ``run_plan`` returns; the run record is written and loads."""
    no_embedding_for(monkeypatch, "costly")
    record = run(toy_plan(), tmp_path / "s.sqlite")
    failed = record.nodes["TSx"]
    assert (failed.status, failed.reason_code) == ("failed", "all_templates_failed")
    assert attempts(record, "TSx") == [(1, "fell_through", "seed:no_embedding")]
    assert record.nodes["TSn"].status == "computed"
    (unit,) = [u for u in record.ts_units if u.node_id == "TSx"]
    assert unit.ensemble is not None
    assert unit.ensemble.failed_reason == "seed:no_embedding"
    assert unit.ensemble.members == []
    assert written(record, tmp_path) == record


def test_the_second_template_is_tried_after_a_seed_that_cannot_embed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Rank 2 embeds and is chosen."""
    no_embedding_for(monkeypatch, "costly")
    record = run(toy_plan(exo=("costly", "seed")), tmp_path / "s.sqlite")
    node = record.nodes["TSx"]
    assert (node.status, node.template_id_used) == ("computed", "TSx2")
    assert attempts(record, "TSx") == [
        (1, "fell_through", "seed:no_embedding"),
        (2, "chosen", None),
    ]


def test_every_template_failing_to_embed_fails_the_node(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Both templates fall through and the node ends ``all_templates_failed``."""
    no_embedding_for(monkeypatch, "costly")
    record = run(toy_plan(exo=("costly", "costly")), tmp_path / "s.sqlite")
    assert record.nodes["TSx"].reason_code == "all_templates_failed"
    assert attempts(record, "TSx") == [
        (1, "fell_through", "seed:no_embedding"),
        (2, "fell_through", "seed:no_embedding"),
    ]
    assert written(record, tmp_path) == record


# --- Species nodes (requirement 2a) --------------------------------------------------------------


def species_plan(node_id: str, templates: int, failing: int) -> RunPlan:
    """The toy plan with ``templates`` templates on ``node_id``; the first ``failing`` cannot embed.

    A species whose ``n_embed`` is 2 is the one the fake ``generate`` refuses.
    """
    data = toy_plan().model_dump(mode="json")
    node = next(n for n in data["graph"]["nodes"] if n["id"] == node_id)
    first = node["templates"][0]
    for rank in range(2, templates + 1):
        extra = copy.deepcopy(first)
        extra.update(id=f"t{rank}", rank=rank)
        node["templates"].append(extra)
    entry = next(s for s in data["species"] if s["node_id"] == node_id)
    entries = []
    for rank in range(1, templates + 1):
        item = copy.deepcopy(entry)
        item["template_id"] = f"t{rank}"
        item["conformer_options"]["n_embed"] = 2 if rank <= failing else 1
        entries.append(item)
    data["species"] = [s for s in data["species"] if s["node_id"] != node_id] + entries
    return RunPlan.model_validate(data)


def generate_fails_at_two(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    """``generate`` raises for ``n_embed == 2``; return the ``n_embed`` of every call."""
    real = species_module.generate
    calls: list[int] = []

    def generate(*args: Any, **kwargs: Any) -> Any:
        calls.append(kwargs["options"].n_embed)
        if kwargs["options"].n_embed == 2:
            raise EmbeddingFailedError(COUNTS)
        return real(*args, **kwargs)

    monkeypatch.setattr(species_module, "generate", generate)
    return calls


def test_the_species_reason_is_the_templates_fault() -> None:
    """``SPECIES_REASONS["no_embedding"] == "template"``."""
    assert SPECIES_REASONS["no_embedding"] == "template"


def test_a_species_that_cannot_embed_fails_its_node_and_the_plan_continues(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The node is ``failed``; the other nodes run; the run record is written and loads."""
    generate_fails_at_two(monkeypatch)
    record = run(species_plan("Dn", 1, 1), tmp_path / "s.sqlite")
    node = record.nodes["Dn"]
    assert (node.status, node.reason_code) == ("failed", "all_templates_failed")
    assert attempts(record, "Dn") == [(1, "fell_through", "no_embedding")]
    for node_id in ("R", "TSn", "TSx"):
        assert record.nodes[node_id].status == "computed"
    assert [u for u in record.species_units if u.node_id == "Dn"]  # the unit is recorded
    assert written(record, tmp_path) == record


def test_the_second_species_template_is_tried(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Rank 2 embeds and is chosen."""
    calls = generate_fails_at_two(monkeypatch)
    record = run(species_plan("Dn", 2, 1), tmp_path / "s.sqlite")
    node = record.nodes["Dn"]
    assert (node.status, node.template_id_used) == ("computed", "t2")
    assert attempts(record, "Dn") == [(1, "fell_through", "no_embedding"), (2, "chosen", None)]
    assert 2 in calls and 1 in calls


def test_every_species_template_failing_to_embed_fails_the_node(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two templates, neither embeds."""
    generate_fails_at_two(monkeypatch)
    record = run(species_plan("Dn", 2, 2), tmp_path / "s.sqlite")
    assert record.nodes["Dn"].reason_code == "all_templates_failed"
    assert [a[1:] for a in attempts(record, "Dn")] == [
        ("fell_through", "no_embedding"),
        ("fell_through", "no_embedding"),
    ]


# --- A run that embeds is unchanged (requirement 3) ----------------------------------------------

WALL_KEYS = ("phase_a_wall_time_s", "wall_time_s")
PINS = {
    "default": (
        {},
        "835e30d1b26c6bfbeb1313a9173b177c941996cbaa74a8d8d5e42ce5d2c3c6b1",
        "5412d86c6f1acb5474def311f87ac8ac66d37a4780454bb8e6559ef109dade0b",
    ),
    "fallback": (
        {"endo": ("two_imag", "seed")},
        "d3a1d44af6b22b122c3c6d1d7730b3d8ff1509159a1db48bc2e0939428db0621",
        "a918f768187ae8225bce024a81e8049f493f018dda47cf42043064322f641efc",
    ),
}
"""``(plan arguments, scheduler_run.json sha256 with wall times zeroed, projection sha256)``, each
computed at the start sha 33e1cd7 before any edit of this slice. The bytes are the snapshots
``data/no_embedding_<name>_record.json`` and ``..._projection.json``, taken in the extras numpy
fork (2.4.6), where these digests hold. The no-extras fork (2.5.5) moves a float in the last bits
(about 4e-15 relative), so the test compares the live output to the snapshot at ``rel_tol=1e-12``
after checking that each snapshot's sha256 is the unchanged pin."""

DATA = Path(__file__).parent / "data"


def undo_prefilter(monkeypatch: pytest.MonkeyPatch) -> list[tuple[int, int, int]]:
    """Make each pairing record read as if no pair had been pre-filtered (ADR-0108).

    The only movement of these pins that slice OPR.0.10.6.2 pre-rules: a pair the pre-filter skips
    is counted in ``pairs_prefiltered`` and leaves ``pairs_compared``,
    ``starts`` and ``iterations_total`` by exactly its own amounts. Each skipped pair is also paired
    here, aside, and its amounts are added back, so the record must then equal the pin with every
    merge and every other field untouched. Returns, per record that skipped, ``(pairs_prefiltered,
    pairs_compared, starts)`` as the run recorded them.
    """
    real_skips = P.EnsemblePairing._skips
    real_record = P.EnsemblePairing.record
    # Keyed by id(); each entry holds its pairing alive, so a freed pairing's id cannot be reused
    # by a later one and hand it another pairing's skipped pairs.
    aside: dict[int, tuple[P.EnsemblePairing, list[P.PairResult]]] = {}
    moved: list[tuple[int, int, int]] = []

    def skips(self: P.EnsemblePairing, reference_xyz: Any, other_xyz: Any, rmsd_max: float) -> bool:
        skipped = real_skips(self, reference_xyz, other_xyz, rmsd_max)
        if skipped:
            assert self.graph is not None
            entry = aside.setdefault(id(self), (self, []))
            entry[1].append(self.graph.pair(reference_xyz, other_xyz))
        return skipped

    def record(self: P.EnsemblePairing) -> Any:
        rec = real_record(self)
        entry = aside.get(id(self))
        assert entry is None or entry[0] is self
        pairs = [] if entry is None else entry[1]
        assert rec.pairs_prefiltered == len(pairs)
        assert rec.prefilter_moment_tolerance_rel is None
        if not pairs:
            return rec
        moved.append((rec.pairs_prefiltered, rec.pairs_compared, rec.starts))
        return rec.model_copy(
            update={
                "pairs_prefiltered": 0,
                "pairs_compared": rec.pairs_compared + len(pairs),
                "pairs_capped": rec.pairs_capped + sum(int(p.capped) for p in pairs),
                "starts": rec.starts + sum(p.starts for p in pairs),
                "iterations_total": rec.iterations_total + sum(p.steps_total for p in pairs),
                "iterations_max": max(rec.iterations_max, *(p.steps_max for p in pairs)),
            }
        )

    monkeypatch.setattr(P.EnsemblePairing, "_skips", skips)
    monkeypatch.setattr(P.EnsemblePairing, "record", record)
    return moved


def zero_walls(value: Any) -> Any:
    """``value`` with every wall-time field set to 0.0 (the only fields that differ per run)."""
    if isinstance(value, dict):
        return {k: 0.0 if k in WALL_KEYS else zero_walls(v) for k, v in value.items()}
    if isinstance(value, list):
        return [zero_walls(v) for v in value]
    return value


@pytest.mark.parametrize("name", sorted(PINS))
def test_a_run_whose_embedding_succeeds_is_byte_equal_to_the_start_sha(
    tmp_path: Path, name: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The record (wall times zeroed) and projection equal the pins of 33e1cd7 (floats 1e-12).

    The pins predate v0.10.0, so every sampler is ``etkdg`` and only the core is frozen. Those
    plan keys move ``plan_sha256``, and the record now states ``sampler_used``, the sampler option
    and the frozen atoms; each is checked, then set to the pinned form. So is each node's
    electronic energy (ADR-0093), in the record and in the projection.
    """
    freeze_core_only(monkeypatch)
    moved = undo_prefilter(monkeypatch)
    args, record_sha256, projection_sha256 = PINS[name]
    record_snapshot = snapshot_bytes(DATA / f"no_embedding_{name}_record.json", record_sha256)
    projection_snapshot = snapshot_bytes(
        DATA / f"no_embedding_{name}_projection.json", projection_sha256
    )
    plan = etkdg_plan(toy_plan(**args))
    record = run(plan, tmp_path / "s.sqlite")
    dumped = record.model_dump(mode="json")
    assert dumped["plan_sha256"] == plan_digest(plan)
    dumped["plan_sha256"] = plan_digest(toy_plan(**args))
    for conformers in dumped["species_conformers"]:
        assert conformers.pop("sampler_used") == "etkdg"
        # v0.10.5 (ADR-0104): a graph-achiral SMILES species (water) names its mirror method;
        # pre-ruled by slice OPR.0.10.5.4 as the only movement of these pins
        assert conformers.pop("mirror_method") == "pairing"
    for unit in dumped["ts_units"]:
        assert unit.pop("frozen_atoms")["indices"]
    _pop_ts_sampler(dumped)
    pop_node_energies(dumped["nodes"])
    assert_record_matches_start(dumped, json.loads(record_snapshot))
    # ADR-0108: two sampler records of each run skip 5 and 4 pairs; with their amounts added back
    # the records equal the pins unmoved
    # v0.10.7 slice 07 (R30): on our TS1a_n the two records skip 13 and 13 pairs (old 5 and 4; the
    # moment pre-filter reads the geometry); the amounts are (pairs_prefiltered, pairs_compared,
    # starts), old (5, 25, 202) and (4, 26, 210), now (13, 17, 138) twice
    assert moved == [(13, 17, 138), (13, 17, 138)]
    projection = result_projection(record)
    pop_node_energies(projection["nodes"])
    assert_json_close(projection, json.loads(projection_snapshot))


def _pop_ts_sampler(node: Any) -> None:
    """Drop what v0.10.0 adds to every TS ensemble in a dump: the option and ``sampler_used``."""
    if isinstance(node, dict):
        if "sampler_used" in node and "pathway" in node:
            assert node.pop("sampler_used") == "etkdg"
        if "n_perturb" in node:
            assert node.pop("sampler") == "etkdg"
        for value in node.values():
            _pop_ts_sampler(value)
    elif isinstance(node, list):
        for value in node:
            _pop_ts_sampler(value)


def assert_record_matches_start(dumped: dict[str, Any], expected: dict[str, Any]) -> None:
    """``dumped`` equals the start sha's record, but for wall times and ``eta_version``.

    A record names the eta that wrote it, so a release bump is the one expected difference: the
    live value must be this version, and every other field is compared with the snapshot.
    """
    live = zero_walls(dumped)
    assert live["eta_version"] == eta_rxncat.__version__
    assert_json_close(live, expected | {"eta_version": live["eta_version"]})


def test_the_record_comparison_still_catches_a_real_change() -> None:
    """With ``eta_version`` set aside, a moved float or a changed string still fails."""
    _, record_sha256, _ = PINS["default"]
    snapshot = json.loads(snapshot_bytes(DATA / "no_embedding_default_record.json", record_sha256))
    live = snapshot | {"eta_version": eta_rxncat.__version__}
    assert_record_matches_start(live, snapshot)
    with pytest.raises(AssertionError, match="beyond tolerance"):
        assert_record_matches_start(scale_first_float(live, 1 + 1e-9), snapshot)
    changed, path = first_string_key({k: v for k, v in live.items() if k != "eta_version"})
    with pytest.raises(AssertionError, match=re.escape(path)):
        assert_record_matches_start(changed | {"eta_version": live["eta_version"]}, snapshot)
    with pytest.raises(AssertionError):
        assert_record_matches_start(live | {"eta_version": "0.0.0"}, snapshot)


def test_the_start_sha_pins_still_catch_a_real_change() -> None:
    """A float moved by 1e-9 relative, or a changed status string, fails the comparison."""
    _, record_sha256, projection_sha256 = PINS["default"]
    for kind, sha256 in (("record", record_sha256), ("projection", projection_sha256)):
        snapshot = json.loads(snapshot_bytes(DATA / f"no_embedding_default_{kind}.json", sha256))
        with pytest.raises(AssertionError, match="beyond tolerance"):
            assert_json_close(scale_first_float(snapshot, 1 + 1e-9), snapshot)
        changed, path = first_string_key(snapshot)
        with pytest.raises(AssertionError, match=re.escape(path)):
            assert_json_close(changed, snapshot)
