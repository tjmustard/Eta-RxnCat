"""Conformer generation, dedup, degeneracy and ensembles (v0.3.0); TS sampler (v0.6.0).

The openconf adapter and metal-molecule builder (v0.10.0), and the external CREST runner (v0.10.0).

RDKit, numpy and openconf are imported here; geomeTRIC, torch, PySCF and fairchem are not.
"""

from eta_rxncat.conformers.crest_sampler import (
    CrestBinary,
    CrestOutput,
    CrestRunError,
    CrestRuntime,
    check_crest,
    run_crest,
    write_cinp,
)
from eta_rxncat.conformers.dedup import Kept, dedup, dedup_with_record, energy_window
from eta_rxncat.conformers.degeneracy import (
    assign_degeneracy,
    conformer_chiral,
    drop_mirror_partners,
    graph_achiral,
)
from eta_rxncat.conformers.ensemble import build_ensemble
from eta_rxncat.conformers.errors import (
    ConformerError,
    ConformerInputError,
    DedupCappedError,
    EmbeddingFailedError,
    EnsembleEmptyError,
    OpenconfFailedError,
)
from eta_rxncat.conformers.generate import (
    ConformerPool,
    PoolMember,
    SamplerUsed,
    generate,
    generate_graph,
    seed_geometries_sha256,
)
from eta_rxncat.conformers.geometry import dihedral_deg
from eta_rxncat.conformers.openconf_sampler import (
    OpenconfConformer,
    OpenconfError,
    OpenconfSearch,
    OpenconfSettings,
    build_openconf_mol,
    search_from_pose,
    search_minimum,
)
from eta_rxncat.conformers.options import ConformerOptions
from eta_rxncat.conformers.species_graph import graph_key, match_graph
from eta_rxncat.conformers.ts_sampler import (
    CrestStartCheck,
    FaceDescriptorError,
    TSSample,
    TSSampling,
    forming_bond_configuration,
    frozen_atoms,
    place_and_reset,
    sample_ts_conformers,
    search_ts_samples,
    ts_crest_settings,
    ts_openconf_settings,
)

__all__ = [
    "ConformerError",
    "ConformerInputError",
    "ConformerOptions",
    "ConformerPool",
    "CrestBinary",
    "CrestOutput",
    "CrestRunError",
    "CrestRuntime",
    "CrestStartCheck",
    "DedupCappedError",
    "EmbeddingFailedError",
    "EnsembleEmptyError",
    "FaceDescriptorError",
    "Kept",
    "OpenconfConformer",
    "OpenconfError",
    "OpenconfFailedError",
    "OpenconfSearch",
    "OpenconfSettings",
    "PoolMember",
    "SamplerUsed",
    "TSSample",
    "TSSampling",
    "assign_degeneracy",
    "build_ensemble",
    "build_openconf_mol",
    "check_crest",
    "conformer_chiral",
    "dedup",
    "dedup_with_record",
    "dihedral_deg",
    "drop_mirror_partners",
    "energy_window",
    "forming_bond_configuration",
    "frozen_atoms",
    "generate",
    "generate_graph",
    "graph_achiral",
    "graph_key",
    "match_graph",
    "place_and_reset",
    "run_crest",
    "sample_ts_conformers",
    "search_from_pose",
    "search_minimum",
    "search_ts_samples",
    "seed_geometries_sha256",
    "ts_crest_settings",
    "ts_openconf_settings",
    "write_cinp",
]
