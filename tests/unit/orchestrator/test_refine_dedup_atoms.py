"""A refined ensemble keeps the sampler's dedup record and sets its own (slice 09, ADR-0098).

``refine._sampler_record`` copies how the samples were made onto the refined ensemble, the
sampler's pairing record included. ``_summed`` adds the refinement's own pairing and sets
``dedup_atoms`` to ``pairing`` only when that merge compared something.
"""

from typing import Any

from eta_rxncat.core import TSEnsemble
from eta_rxncat.core.selectivity_models import DedupPairingRecord, DedupRunRecord
from eta_rxncat.orchestrator.refine import _failed_ensemble, _sampler_record

BASE: dict[str, Any] = {
    "pathway": "P",
    "temperature_k": 298.15,
    "reactant_key": [["C", 1]],
    "recipe_identity": {"name": "rdkit_ff", "model": "uff", "version": "1"},
}
SAMPLER = DedupRunRecord(
    pairing=DedupPairingRecord(
        displacement_max_angstrom=0.781,
        guard_B_angstrom=0.3063,
        guard_B_H_angstrom=0.2487,
        n_classes=4,
        largest_class=3,
    )
)


def test_the_sampler_record_carries_the_pairing_basis_and_the_samplers_record() -> None:
    """The refined record holds ``pairing`` and the sampler's run record, as the source had."""
    source = TSEnsemble.model_validate(
        {**BASE, "dedup_atoms": "pairing", "sampler_dedup": SAMPLER.model_dump()}
    )
    record = _sampler_record(source)
    assert record["dedup_atoms"] == "pairing" and record["sampler_dedup"] == SAMPLER
    refined = TSEnsemble.model_validate({**BASE, **record})
    assert refined.dedup_atoms == "pairing" and refined.sampler_dedup == SAMPLER
    assert refined.model_dump()["dedup_atoms"] == "pairing"


def test_the_sampler_record_leaves_the_default_out_of_the_dump() -> None:
    """A source that compared nothing gives None, and the dump omits the keys (no pin moves)."""
    source = TSEnsemble.model_validate(BASE)
    record = _sampler_record(source)
    assert record["dedup_atoms"] is None and record["sampler_dedup"] is None
    refined = TSEnsemble.model_validate({**BASE, **record})
    dump = refined.model_dump()
    assert "dedup_atoms" not in dump and "sampler_dedup" not in dump


def test_a_failed_refinement_keeps_the_basis_too() -> None:
    """``_failed_ensemble`` is built from the same record."""
    source = TSEnsemble.model_validate({**BASE, "dedup_atoms": "pairing"})
    job = type("Job", (), {"identity": source.recipe_identity})()
    failed = _failed_ensemble(source, job, "x")  # type: ignore[arg-type]
    assert failed.dedup_atoms == "pairing"
