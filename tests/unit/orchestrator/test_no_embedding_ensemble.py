"""A TS sampler that cannot embed is a recorded ensemble failure (v0.9.0, slice 09, R32, T17).

``run_ts_ensemble_detailed`` returns the failed ensemble ``seed:no_embedding`` when
``sample_ts_conformers`` raises ``EmbeddingFailedError``; every other sampler error still raises.
The stub surface is ``test_ts_ensemble``'s TS1a_n.
"""

from pathlib import Path
from typing import Any

import pytest
from test_ts_ensemble import TagRelax
from test_ts_ensemble_guards import run, tag_engine  # noqa: F401  (an autouse fixture)

import eta_rxncat.orchestrator.ts_ensemble as module
from eta_rxncat.conformers import ConformerInputError, EmbeddingFailedError


def _raising(error: Exception) -> Any:
    def sampler(*args: object, **kwargs: object) -> Any:
        raise error

    return sampler


def test_an_unembeddable_fragment_fails_the_ensemble_with_the_seed_kept(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Requirement 1: ``seed:no_embedding``, no members, the seed's keys and result."""
    monkeypatch.setattr(
        module, "sample_ts_conformers", _raising(EmbeddingFailedError({"fragment": (0,)}))
    )
    relax = TagRelax()
    result = run(tmp_path / "s.sqlite", relax)
    assert result.ensemble.failed_reason == "seed:no_embedding"
    assert result.ensemble.members == []
    assert result.ensemble.G_pathway_hartree is None
    assert result.seed_result is not None and result.seed_result.record is not None
    (seed_keys,) = result.samples
    assert (seed_keys.index, seed_keys.source) == (0, "seed")
    assert seed_keys.ts_opt_key is not None and seed_keys.frequency_key is not None
    assert relax.calls == 0  # nothing was pre-relaxed


@pytest.mark.parametrize("error", [ConformerInputError("no anchor"), ValueError("other")])
def test_every_other_sampler_error_still_raises(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, error: Exception
) -> None:
    """T17: only ``EmbeddingFailedError`` is caught."""
    monkeypatch.setattr(module, "sample_ts_conformers", _raising(error))
    with pytest.raises(type(error)):
        run(tmp_path / "s.sqlite", TagRelax())
