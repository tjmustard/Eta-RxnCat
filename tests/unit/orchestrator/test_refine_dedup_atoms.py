"""A refined ensemble keeps the dedup basis of its source (v0.10.4, slice 04, ADR-0096).

``refine._sampler_record`` copies how the samples were made onto the refined ensemble. A fallback
ensemble that lost ``dedup_atoms`` on refinement would hide the basis change.
"""

from typing import Any

from eta_rxncat.core import TSEnsemble
from eta_rxncat.orchestrator.refine import _failed_ensemble, _sampler_record

BASE: dict[str, Any] = {
    "pathway": "P",
    "temperature_k": 298.15,
    "reactant_key": [["C", 1]],
    "recipe_identity": {"name": "rdkit_ff", "model": "uff", "version": "1"},
}


def test_the_sampler_record_carries_a_fallback_basis() -> None:
    """The refined record holds ``heavy_only_fallback`` when the source had it."""
    source = TSEnsemble.model_validate({**BASE, "dedup_atoms": "heavy_only_fallback"})
    assert _sampler_record(source)["dedup_atoms"] == "heavy_only_fallback"
    refined = TSEnsemble.model_validate({**BASE, **_sampler_record(source)})
    assert refined.dedup_atoms == "heavy_only_fallback"
    assert refined.model_dump()["dedup_atoms"] == "heavy_only_fallback"


def test_the_sampler_record_leaves_the_default_out_of_the_dump() -> None:
    """A source without a fallback gives None, and the dump omits the key (no pin moves)."""
    source = TSEnsemble.model_validate(BASE)
    assert _sampler_record(source)["dedup_atoms"] is None
    refined = TSEnsemble.model_validate({**BASE, **_sampler_record(source)})
    assert "dedup_atoms" not in refined.model_dump()


def test_a_failed_refinement_keeps_the_basis_too() -> None:
    """``_failed_ensemble`` is built from the same record."""
    source = TSEnsemble.model_validate({**BASE, "dedup_atoms": "heavy_only_fallback"})
    job = type("Job", (), {"identity": source.recipe_identity})()
    failed = _failed_ensemble(source, job, "x")  # type: ignore[arg-type]
    assert failed.dedup_atoms == "heavy_only_fallback"
