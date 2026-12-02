"""A refinement level whose species cannot embed fails its node (v0.9.0, slice 09, R32, T17).

The refinement runner records ``no_embedding`` beside ``scf_convergence`` and
``optimizer_worker_died``; the node keeps its opt-level energy and the plan carries on. The toy plan
and fake engine are ``test_refine_scheduler``'s.
"""

from pathlib import Path
from typing import Any

import pytest
from test_refine_scheduler import (  # noqa: F401  (``reference_stubs`` and ``stubs`` are autouse)
    _failed_node,
    reference_stubs,
    refine_plan,
    run,
    stubs,
)

import eta_rxncat.orchestrator.refine as refine_module
from eta_rxncat.conformers import EmbeddingFailedError


@pytest.mark.parametrize("kind", ["single_point", "reoptimize"])
def test_a_species_that_cannot_embed_at_a_refinement_level_records_no_embedding(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str
) -> None:
    """Every species node fails ``no_embedding`` at ``high``, keeping its opt-level energy."""

    def raising(*args: Any, **kwargs: Any) -> Any:
        raise EmbeddingFailedError({"pass1": (0,), "pass2": (0,)})

    monkeypatch.setattr(refine_module, "run_species", raising)
    record = run(refine_plan(kind), tmp_path / "s.sqlite")
    for node_id in ("R", "Dn", "Dx"):
        _failed_node(record, node_id, "no_embedding")  # also checks the node keeps only ``low``
