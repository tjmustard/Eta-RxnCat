"""Export a run from the artifact store, and serialise it canonically (v0.7.0, slice 07).

``export_scheduler_run`` (v0.8.0, mission R61, R63) builds the ``RunRecord`` of a ``SchedulerRun``
in memory, resolves it through the same machinery, and adds the ``network``, ``cycles`` and
``run_summary`` sections.

The exporter resolves each stage key of a ``RunRecord`` to its cached row. It never runs an engine
and never recomputes a result: a row the store does not hold is exported as ``missing``. The two
derivations from a stored Hessian are its normal modes (``thermo.normal_modes``) and a transition
state's identity numbers (``thermo.validate_transition_state``), both with the run's own options,
so they are the gated ones. Only allow-listed fields leave a row; its ``message`` never does
(mission R15).
"""

import hashlib
import json
from collections import Counter
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from functools import partial
from pathlib import Path
from typing import Any, Final

import numpy as np
from pydantic import ValidationError

import eta_rxncat
from eta_rxncat.core import (
    EngineIdentity,
    OptimizationFrame,
    PruningDecision,
    RunPlan,
    SchedulerRun,
    SeedCheckDetail,
    ThermoAnalysisOptions,
    TSEnsemble,
    TSSearchResult,
    TSUnitRecord,
    TSValidationOptions,
)
from eta_rxncat.review.run_data import (
    SCHEMA_VERSION,
    BondMotionOptions,
    Candidate,
    CaseView,
    Clash,
    ConformerMember,
    ConformerSet,
    Convergence,
    CrestSampling,
    CycleResult,
    EndpointDisposition,
    EngineEntry,
    EnsembleCoverage,
    FallbackAttemptCode,
    FormingDistance,
    Frame,
    FrequencyCompleted,
    FrequencyEntry,
    FrequencyFailed,
    FrequencyMissing,
    Gate,
    GraftRefusal,
    ImaginaryMode,
    Member,
    MetalContact,
    Network,
    NetworkEdge,
    NetworkNode,
    NetworkPruning,
    NetworkTier,
    OptimizerEntry,
    PreOptWindow,
    Provenance,
    RecordCandidate,
    RecordEndpoint,
    RecordFrequencyDisposition,
    RecordRun,
    RecordSample,
    RecordSelectivity,
    RecordSpecies,
    RecordUnitRef,
    RunData,
    RunRecord,
    RunSummary,
    SampleDisposition,
    Species,
    StageKeyEntry,
    StallEntry,
    StructureIdentity,
    ThermoOptionsEntry,
    TopologyChange,
    TopologyEntry,
    TrajectoryEntry,
    TrajectoryKind,
    TrajectoryMissing,
    TrajectoryStored,
    TSIdentity,
)
from eta_rxncat.store import KEY_SCHEMA, ArtifactStore, StageKey, grid_coordinate
from eta_rxncat.thermo import normal_modes, validate_transition_state

_SIGNIFICANT_DIGITS: tuple[tuple[str, int], ...] = (
    # (key suffix, significant digits); the first match wins.
    ("_hartree_per_bohr", 8),
    ("_hartree", 12),
    ("_angstrom", 10),
    ("_cm1", 8),
    ("_kcal_mol", 8),
)
_DEFAULT_DIGITS = 12
"""Digits of a float whose key names no unit family (fractions, gate values)."""

_HTML_ESCAPES = (("<", "\\u003c"), (">", "\\u003e"), ("&", "\\u0026"))

_HESSIAN_METHODS_FIELD: Final = "hessian_methods"
"""The key a refined ``ts_opt`` row carries beside the search result (``refine``)."""

_GRAFT_STALL: Final = "graft_pre_relax_stall"
_STALL_CODES: Final = frozenset(
    {"pre_relax_failed:OptimizerStallError", _GRAFT_STALL, "optimizer_worker_died"}
)
"""The codes of an optimization stopped for a stall, which writes no row (mission R57)."""

_NO_CANDIDATE: Final = "plan"
"""The candidate id of the runs of a plan built from no enumerated candidate."""


class ExportError(ValueError):
    """The record and the store do not fit together; nothing is exported."""


class ExportBudgetError(ExportError):
    """Even the coarsest decimation exceeds the trajectory byte budget."""


# --- Canonical serialisation -----------------------------------------------------------------


def _rounded(value: Any, digits: int) -> Any:
    """Return ``value`` with every float rounded; a key's family covers all it contains."""
    if isinstance(value, float):
        rounded = float(f"{value:.{digits}g}")
        return 0.0 if rounded == 0.0 else rounded
    if isinstance(value, list):
        return [_rounded(item, digits) for item in value]
    if isinstance(value, dict):
        return {
            key: _rounded(
                item,
                next((n for s, n in _SIGNIFICANT_DIGITS if key.endswith(s)), _DEFAULT_DIGITS),
            )
            for key, item in value.items()
        }
    return value


def _canonical_bytes(value: Any) -> bytes:
    text = json.dumps(
        _rounded(value, _DEFAULT_DIGITS),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,  # writes U+2028 and U+2029 as   and
        allow_nan=False,
    )
    # These characters occur only inside JSON strings, so replacing them keeps the JSON valid.
    for char, escape in _HTML_ESCAPES:
        text = text.replace(char, escape)
    return text.encode("ascii")


def canonical_run_data_json(run_data: RunData) -> bytes:
    r"""Return the one serialisation of ``run_data`` (mission R14).

    Keys are sorted, separators compact, floats rounded to a fixed number of significant digits
    per unit family and written by ``repr``, and ``<``, ``>``, ``&``, U+2028 and U+2029 written as
    ``\uXXXX`` escapes, so the bytes can be embedded in an HTML ``<script>`` element as they are.
    The same document always gives the same bytes.
    """
    return _canonical_bytes(run_data.model_dump(mode="json"))


# --- Rows ------------------------------------------------------------------------------------


def _engine_id(engine: EngineIdentity) -> str:
    return f"{engine.name}|{engine.version}|{engine.model or 'none'}"


def _thermo_id(options: ThermoAnalysisOptions) -> str:
    return (
        f"thermo:{options.imag_tol_cm1!r}:{options.sym_tol_angstrom!r}:"
        f"{options.linear_tol_angstrom!r}:{options.max_automorphisms}"
    )


def _frequency_id(species_id: str, key: str, analysis: ThermoAnalysisOptions) -> str:
    return f"frequency:{species_id}:{key}:{_thermo_id(analysis)}"


def _unit_id(candidate_id: str, pathway: str, engine: EngineIdentity) -> str:
    return f"{candidate_id}|{pathway}|{_engine_id(engine)}"


class _Rows:
    """Cached rows read from the store, and the stage keys asked for."""

    def __init__(self, store: ArtifactStore) -> None:
        self.store = store
        self.asked: set[tuple[str, str]] = set()

    def get(self, kind: str, key: str) -> dict[str, Any] | None:
        self.asked.add((kind, key))
        # ``ArtifactStore.get`` looks a row up by ``StageKey.key`` alone (the primary key).
        return self.store.get(
            StageKey(
                key_schema=KEY_SCHEMA,
                geometry_hash="",
                stage_hash="",
                key=key,
                stage_kind=kind,
                engine="",
                engine_version="",
            )
        )


def _search_result(row: dict[str, Any]) -> TSSearchResult:
    """Validate a ``ts_opt`` row; a refined row's extra ``hessian_methods`` is not part of it."""
    return TSSearchResult.model_validate(
        {k: v for k, v in row.items() if k != _HESSIAN_METHODS_FIELD}
    )


def _final_coordinates(row: dict[str, Any]) -> list[list[float]] | None:
    """Return the converged geometry of an optimization row, or ``None``."""
    if "failed_reason" in row:
        return None
    if "final_state" in row:
        return list(row["final_state"]["coordinates"])
    return list(row["final_xyz"]) if "final_xyz" in row else None


def _frame(frame: OptimizationFrame) -> Frame:
    return Frame(
        coordinates_angstrom=frame.coordinates_angstrom,
        energy_hartree=frame.energy_hartree,
        max_gradient_hartree_per_bohr=frame.max_gradient_hartree_per_bohr,
        accepted_bool=frame.accepted_bool,
        ladder_step=frame.ladder_step,
    )


def _failed_convergence(code: str) -> Convergence:
    return Convergence(
        converged_bool=False,
        failed_code=code,
        n_steps=None,
        n_engine_calls=None,
        final_energy_hartree=None,
        final_max_gradient_hartree_per_bohr=None,
        recovery_steps=[],
    )


def _trajectory_content(
    kind: TrajectoryKind, row: dict[str, Any]
) -> tuple[list[Frame], Convergence]:
    """Return the frames and convergence data of one optimization row."""
    if "failed_reason" in row:
        frames = [_frame(OptimizationFrame.model_validate(f)) for f in row.get("frames", [])]
        return frames, _failed_convergence(str(row["failed_reason"]))
    if kind == "ts_search":
        search = _search_result(row)
        frames = [
            Frame(
                coordinates_angstrom=step.coordinates_angstrom,
                energy_hartree=step.energy_hartree,
                max_gradient_hartree_per_bohr=step.max_gradient_hartree_per_bohr,
                accepted_bool=step.accepted_bool,
                ladder_step=None,
            )
            for step in search.history
            if step.coordinates_angstrom is not None  # absent in rows older than v0.7.0
        ]
        return frames, Convergence(
            converged_bool=True,
            failed_code=None,
            n_steps=search.n_steps,
            n_engine_calls=None,
            final_energy_hartree=search.final_energy_hartree,
            final_max_gradient_hartree_per_bohr=search.final_max_gradient_hartree_per_bohr,
            recovery_steps=[],
        )
    frames = [_frame(OptimizationFrame.model_validate(f)) for f in row.get("frames", [])]
    return frames, Convergence(
        converged_bool=True,
        failed_code=None,
        n_steps=row["n_steps"],
        n_engine_calls=row["n_engine_calls"],
        final_energy_hartree=row["final_energy_hartree"],
        final_max_gradient_hartree_per_bohr=None,
        recovery_steps=list(row["recovery_steps"]),
    )


class _Export:
    """The entries collected while walking a record's runs.

    A row referred to twice for the same species is one entry, as the first reference reads it
    (its label and, for a frequency, its geometry).
    """

    def __init__(self, record: RunRecord, store: ArtifactStore) -> None:
        self.rows = _Rows(store)
        self.species: dict[str, RecordSpecies] = _index(
            "species_id", ((s.species_id, s) for s in record.species)
        )
        self.frequencies: dict[str, FrequencyEntry] = {}
        self.trajectories: dict[str, TrajectoryEntry] = {}

    def spec(self, species_id: str) -> RecordSpecies:
        if species_id not in self.species:
            raise ExportError(f"the record has no species {species_id!r}")
        return self.species[species_id]

    def trajectory(
        self,
        kind: TrajectoryKind,
        species_id: str,
        label: str,
        key: str,
        missing_reason: str | None = None,
    ) -> str:
        """Add the trajectory of ``key``; ``missing_reason`` says why an absent row is absent."""
        spec = self.spec(species_id)
        stage_kind = {
            "pre_relax": "constrained_preopt",
            "ts_search": "ts_opt",
            "endpoint_opt": "geometry_opt",
        }[kind]
        row = self.rows.get(stage_kind, key)
        trajectory_id = f"{kind}:{species_id}:{key}"
        identity: dict[str, Any] = {
            "trajectory_id": trajectory_id,
            "kind": kind,
            "species_id": species_id,
            "label": label,
            "stage_key": key,
        }
        if row is None:
            entry: TrajectoryEntry = TrajectoryMissing(
                status="missing", missing_reason=missing_reason, **identity
            )
        else:
            frames, convergence = _trajectory_content(kind, row)
            n_atoms = len(spec.state.symbols)
            if any(len(f.coordinates_angstrom) != n_atoms for f in frames):
                raise ExportError(f"row {key} does not have the atoms of species {species_id!r}")
            entry = TrajectoryStored(
                status="stored",
                frames=frames,
                n_frames_total=len(frames),
                decimation_stride=1,
                convergence=convergence,
                **identity,
            )
        known = self.trajectories.get(trajectory_id)
        if known is None or (
            missing_reason is not None
            and isinstance(known, TrajectoryMissing)
            and known.missing_reason is None
        ):
            self.trajectories[trajectory_id] = entry
        return trajectory_id

    def frequency(
        self,
        species_id: str,
        key: str,
        analysis: ThermoAnalysisOptions,
        geometry_rows: Sequence[tuple[str, str]],
    ) -> str:
        """Add the frequency entry of ``key``.

        The modes are taken at the full-precision final geometry of the ``geometry_rows``
        optimization whose grid geometry is the frequency row's; without one, at the grid
        geometry the row itself stores.
        """
        spec = self.spec(species_id)
        row = self.rows.get("frequency", key)
        frequency_id = _frequency_id(species_id, key, analysis)
        identity: dict[str, Any] = {
            "frequency_id": frequency_id,
            "species_id": species_id,
            "stage_key": key,
        }
        entry: FrequencyEntry
        if row is None:
            entry = FrequencyMissing(status="missing", **identity)
        elif "failed_reason" in row:
            entry = FrequencyFailed(
                status="failed", failed_code=str(row["failed_reason"]), **identity
            )
        else:
            geometry = row["geometry"]
            if list(geometry["symbols"]) != list(spec.state.symbols):
                raise ExportError(f"row {key} does not have the atoms of species {species_id!r}")
            grid = [list(r) for r in geometry["coordinates"]]
            coordinates = [[float(x) for x in r] for r in grid]
            for kind, opt_key in geometry_rows:
                opt_row = self.rows.get(kind, opt_key)
                final = None if opt_row is None else _final_coordinates(opt_row)
                if final is not None and [[grid_coordinate(x) for x in r] for r in final] == grid:
                    coordinates = final
                    break
            modes = normal_modes(
                spec.state.symbols,
                coordinates,
                row["hessian_hartree_per_bohr2"],
                analysis=analysis,
            )
            imaginary = []
            for column, frequency in enumerate(modes.frequencies_cm1):
                if frequency < -analysis.imag_tol_cm1:
                    vector = modes.modes_cartesian[:, column]
                    # The eigenvector's sign is arbitrary: fix it, so the bytes are stable.
                    vector = vector * np.sign(vector[np.argmax(np.abs(vector))])
                    imaginary.append(
                        ImaginaryMode(
                            frequency_cm1=frequency,
                            displacements_angstrom=vector.reshape(-1, 3).tolist(),
                        )
                    )
            entry = FrequencyCompleted(
                status="completed",
                coordinates_angstrom=coordinates,
                frequencies_cm1=list(modes.frequencies_cm1),
                n_imaginary=len(imaginary),
                imag_tol_cm1=analysis.imag_tol_cm1,
                imaginary_modes=imaginary,
                **identity,
            )
        self.frequencies.setdefault(frequency_id, entry)
        return frequency_id

    def identity(
        self, run: RecordRun, sample: RecordSample, frequency_id: str
    ) -> TSIdentity | None:
        """Judge one sample's stored Hessian with the validator the run used.

        ``None`` without a completed frequency row and a converged ``ts_opt`` row to read the
        forming bonds from.
        """
        entry = self.frequencies[frequency_id]
        if not isinstance(entry, FrequencyCompleted) or sample.ts_opt_key is None:
            return None
        row = self.rows.get("ts_opt", sample.ts_opt_key)
        if row is None or "failed_reason" in row:
            return None
        search = _search_result(row)
        hessian = self.rows.get("frequency", entry.stage_key)
        assert hessian is not None  # the entry is completed
        motion = run.bond_motion_by_template.get(sample.template_id)  # G-E (v0.10.5)
        verdict = validate_transition_state(
            search.final_state.model_copy(update={"coordinates": entry.coordinates_angstrom}),
            hessian["hessian_hartree_per_bohr2"],
            forming_bonds=[(bond.i, bond.j) for bond in search.forming_bonds],
            options=run.validation_by_template.get(sample.template_id)
            or run.validation
            or TSValidationOptions(),
            analysis=run.analysis,
            breaking_bonds=[] if motion is None else motion.breaking_bonds,
            min_bond_motion_score=None if motion is None else motion.min_bond_motion_score,
        )
        distances = sorted(
            (tuple(int(a) for a in key.split("-")), value)
            for key, value in verdict.forming_distances_angstrom.items()
        )
        threshold: float | None = verdict.options.min_forming_stretch_overlap
        if threshold == TSValidationOptions().min_forming_stretch_overlap:
            threshold = None  # the default is not named, so older exports keep their bytes
        return TSIdentity(
            min_forming_stretch_overlap=threshold,
            max_non_reaction_overlap=verdict.max_non_reaction_overlap,
            n_imaginary=verdict.n_imaginary,
            imaginary_frequency_cm1=verdict.imaginary_frequency_cm1,
            forming_overlap=verdict.forming_stretch_overlap,
            active_core_ke_fraction=verdict.active_core_ke_fraction,
            forming_distances=[
                FormingDistance(i=pair[0], j=pair[1], distance_angstrom=value)
                for pair, value in distances
            ],
            in_phase_bool=verdict.forming_bonds_in_phase_bool,
            passed_bool=verdict.passed_bool,
            reason_codes=list(verdict.reasons),
            bond_motion=verdict.bond_motion,
        )

    def sample_disposition(
        self, run: RecordRun, sample: RecordSample, frequency_id: str | None
    ) -> SampleDisposition:
        """Say whether one sample fed the result, from the record alone (R35).

        A sample the record says nothing about (its chosen ensemble does not list it, or no
        fallback attempt names its template) is ``excluded`` with the reason ``not_recorded``.
        """
        fallback = run.fallback
        found: dict[str, Any] = {"kind": "excluded", "reason_code": "not_recorded"}
        detail: SeedCheckDetail | None = None
        if sample.template_id != fallback.chosen_template_id:
            attempt = next(
                (a for a in fallback.attempts if a.template_id == sample.template_id), None
            )
            if attempt is not None:
                found = {"kind": "fell_through", "reason_code": attempt.reason}
                detail = attempt.detail
        elif run.ensemble is not None:
            index = sample.sample_index
            moved: list[tuple[int, int]] = []
            for member in run.ensemble.members:
                if member.index == index:
                    found = {"kind": "member", "weight_fraction": member.weight}
                    moved = member.h_relabel
            for merge in run.ensemble.merges:
                if merge.merged_index == index:
                    found = {"kind": "merged", "merged_into_index": merge.kept_index}
                    moved = merge.h_relabel
            for excluded in run.ensemble.excluded:
                if excluded.index == index:
                    found = {"kind": "excluded", "reason_code": excluded.reason}
                    detail = excluded.detail
            if index == 0:  # the seed: its acceptance is the seed check's
                moved = run.ensemble.seed_h_relabel or moved
                symbols = self.spec(run.species_id).state.symbols
                chemistry = _structure_identity(
                    lambda i: f"{symbols[i]}{i}" if i < len(symbols) else str(i),
                    h_moved=run.ensemble.seed_h_moved,
                    h_move=run.ensemble.seed_h_move,
                    formed=run.ensemble.seed_metal_contacts_formed,
                    lost=run.ensemble.seed_metal_contacts_lost,
                )
                if chemistry is not None:
                    found["chemistry"] = chemistry
            if moved:
                found["accepted_h_relabel"] = moved
        if detail is not None:
            if detail.pair is not None:
                found["clash"] = Clash(
                    i=detail.pair[0],
                    j=detail.pair[1],
                    distance_angstrom=detail.distance_angstrom,
                    ratio=detail.ratio_to_covalent_sum,
                )
            found["bonds_formed"] = detail.bonds_formed
            found["bonds_broken"] = detail.bonds_broken
        return SampleDisposition(
            template_id=sample.template_id,
            sample_index=sample.sample_index,
            source=sample.source,
            frequency_id=frequency_id,
            identity=None if frequency_id is None else self.identity(run, sample, frequency_id),
            **found,
        )

    def candidate(
        self,
        run: RecordRun,
        candidate: RecordCandidate,
        ddg: float | None,
        entry_id: str,
        stalls: Mapping[tuple[str, int], str],
        *,
        refined: bool = False,
    ) -> Candidate:
        """Resolve one run's rows and return its candidate entry ``entry_id``.

        ``stalls`` gives the stall code of a (template, sample index) whose pre-relaxation was
        stopped; the record's own exclusions and attempts add to it. ``refined`` says the run is
        a plan refine level's (it may have no CREST block, see ``_crest_sampling``).
        """
        state = self.spec(run.species_id).state
        samples: dict[tuple[str, int], tuple[str | None, list[str]]] = {}
        frequency_ids: list[str] = []
        trajectory_ids: list[str] = []
        sample_dispositions: list[SampleDisposition] = []
        for sample in run.samples:
            where = (sample.template_id, sample.sample_index)
            if where in samples:
                raise ExportError(f"duplicate sample {where} in a run")
            label = f"{sample.template_id}:{sample.source}"
            own: list[str] = []
            if sample.pre_relax_key is not None:
                own.append(
                    self.trajectory(
                        "pre_relax",
                        sample.species_id,
                        label,
                        sample.pre_relax_key,
                        stalls.get(where) or _stall_code(run, sample),
                    )
                )
            if sample.ts_opt_key is not None:
                own.append(
                    self.trajectory("ts_search", sample.species_id, label, sample.ts_opt_key)
                )
            frequency_id = None
            if sample.frequency_key is not None:
                geometry = [("ts_opt", sample.ts_opt_key)] if sample.ts_opt_key else []
                frequency_id = self.frequency(
                    sample.species_id, sample.frequency_key, run.analysis, geometry
                )
                frequency_ids.append(frequency_id)
            sample_dispositions.append(self.sample_disposition(run, sample, frequency_id))
            samples[where] = (frequency_id, own)
            trajectory_ids.extend(own)

        endpoint_frequency_ids: list[str] = []
        endpoint_trajectory_ids: list[str] = []
        endpoint_dispositions: dict[str, EndpointDisposition] = {}
        for endpoint in run.endpoints:
            label = self.spec(endpoint.species_id).label
            endpoint_trajectory_ids.extend(
                self.trajectory("endpoint_opt", endpoint.species_id, label, key)
                for key in endpoint.opt_keys
            )
            geometry = [("geometry_opt", key) for key in endpoint.opt_keys]
            ids = {
                key: self.frequency(endpoint.species_id, key, run.analysis, geometry)
                for key in endpoint.frequency_keys
            }
            endpoint_frequency_ids.extend(ids.values())
            for disposition in _endpoint_dispositions(endpoint, ids):
                endpoint_dispositions.setdefault(disposition.frequency_id, disposition)

        fallback = run.fallback
        chosen = fallback.chosen_template_id
        rank = next((a.rank for a in fallback.attempts if a.outcome == "chosen"), None)
        members = []
        for member in run.ensemble.members if run.ensemble else []:
            found = samples.get((chosen or "", member.index))
            if found is None:
                raise ExportError(
                    f"ensemble member {member.index} of template {chosen!r} has no sample"
                )
            members.append(
                Member(
                    member_index=member.index,
                    source=member.source,
                    weight_fraction=member.weight,
                    gibbs_free_energy_hartree=member.G_hartree,
                    degeneracy=member.degeneracy,
                    rmsd_to_seed_angstrom=member.rmsd_to_seed_angstrom,
                    frequency_id=found[0],
                    trajectory_ids=found[1],
                    sigma_provisional_reason=member.sigma_provisional_reason,
                    sampling_energy_rel_kcal_mol=member.sampling_energy_rel_kcal_mol,
                )
            )
        # A grafted template is ``<reference id>__<candidate id>``; records name the reference.
        reference = None if chosen is None else chosen.removesuffix(f"__{candidate.candidate_id}")
        node_records = [r for r in candidate.records if r.node_id == fallback.node_id]
        rmsds = [
            r.alignment_rmsd_angstrom
            for r in node_records
            if r.status == "ok"
            and r.template_id == reference
            and r.alignment_rmsd_angstrom is not None
        ]
        return Candidate(
            candidate_entry_id=entry_id,
            candidate_id=run.candidate_id,
            entry_ids_by_site=candidate.entry_ids_by_site,
            pathway=run.pathway,
            node_id=fallback.node_id,
            engine_id=_engine_id(run.engine),
            thermo_options_id=_thermo_id(run.analysis),
            species_id=run.species_id,
            charge=state.charge,
            spin_multiplicity=state.spin_multiplicity,
            template_rank_used=rank,
            chosen_template_id=chosen,
            stop_reason_code=fallback.stop_reason,
            fallback_attempts=[
                FallbackAttemptCode(
                    template_id=a.template_id,
                    rank=a.rank,
                    outcome=a.outcome,
                    reason_code=a.reason,
                )
                for a in fallback.attempts
            ],
            graft_refusals=[
                GraftRefusal(
                    template_id=r.template_id,
                    site_id=r.site_id,
                    entry_id=r.entry_id,
                    reason_code=str(r.reason),
                )
                for r in node_records
                if r.status == "refused"
            ],
            dG_dagger_kcal_mol=run.dG_dagger_kcal_mol,
            ddG_dagger_kcal_mol=ddg,
            graft_rmsd_angstrom=max(rmsds, default=None),
            stall_cap_reached_bool=run.stall_cap_reached_bool,
            members=members,
            frequency_ids=_distinct(frequency_ids),
            trajectory_ids=_distinct(trajectory_ids),
            endpoint_frequency_ids=_distinct(endpoint_frequency_ids),
            endpoint_trajectory_ids=_distinct(endpoint_trajectory_ids),
            sample_dispositions=sample_dispositions,
            endpoint_dispositions=list(endpoint_dispositions.values()),
            sampler_used=None if run.ensemble is None else run.ensemble.sampler_used,
            sigma_provisional_reason=(
                None if run.ensemble is None else run.ensemble.sigma_provisional_reason
            ),
            sampler_fallback_reason=(
                None if run.ensemble is None else run.ensemble.sampler_fallback_reason
            ),
            frozen_atoms=run.frozen_atoms,
            crest=_crest_sampling(run.ensemble, refined=refined),
            last_frame_identity=_last_frame(
                run.ensemble, state.symbols, run.failed_last_frame_identity
            ),
            coverage=_coverage(run.ensemble),
            window=_window(run.ensemble),
            ensemble_flags=_ensemble_flags(run.ensemble),
        )


def _coverage(ensemble: TSEnsemble | None) -> EnsembleCoverage | None:
    """The coverage record of an ensemble that wrote one (v0.10.4, R17), or ``None``."""
    if ensemble is None or ensemble.coverage is None:
        return None
    return EnsembleCoverage.model_validate(ensemble.coverage.model_dump(mode="json"))


def _window(ensemble: TSEnsemble | None) -> PreOptWindow | None:
    """The pre-optimisation window record of an ensemble that wrote one (v0.10.4, R18)."""
    if ensemble is None or ensemble.window is None:
        return None
    return PreOptWindow.model_validate(ensemble.window.model_dump(mode="json"))


def _ensemble_flags(ensemble: TSEnsemble | None) -> list[Any]:
    """The flags an ensemble's coverage raises (v0.10.4, RT-10); none without a coverage record.

    ``kept_members_le_1``: the merge left one member or none, so the value is one conformer's.
    ``identity_loss_over_half``: more than half the searched starts were lost to the identity rule.
    ``max_research_reached``: ``max_research`` cut the distinct starts.
    """
    found = None if ensemble is None else ensemble.coverage
    if found is None:
        return []
    flags: list[Any] = []
    if found.members_kept <= 1:
        flags.append("kept_members_le_1")
    lost = sum(n for r, n in found.excluded_by_reason.items() if r.startswith("identity_changed:"))
    if found.starts_searched and 2 * lost > found.starts_searched:
        flags.append("identity_loss_over_half")
    if found.max_research_reached_bool:
        flags.append("max_research_reached")
    return flags


def _last_frame(
    ensemble: TSEnsemble | None,
    symbols: Sequence[str],
    fallback: Any = None,
) -> StructureIdentity | None:
    """A failed seed search's last frame against its SI graph (v0.10.4, RT-03), or ``None``.

    ``fallback`` is the first-ranked failed unit's frame when no template was chosen (R20b).
    """
    found = fallback if ensemble is None else ensemble.last_frame_identity
    if found is None:
        return None
    return _structure_identity(
        lambda i: f"{symbols[i]}{i}" if i < len(symbols) else str(i),
        reason=found.reason,
        h_moved=found.h_moved,
    )


def _crest_sampling(ensemble: TSEnsemble | None, *, refined: bool = False) -> CrestSampling | None:
    """The CREST block of a ``crest`` ensemble's candidate (v0.10.0, R29).

    ``refined`` marks an ensemble of a plan refine level. That level re-sums the opt level's
    members and ran no CREST itself (``orchestrator/refine.py`` copies ``sampler_used`` but not
    the ``crest_*`` block), so a ``crest`` ensemble with no block at all is the record's truth and
    its candidate has none: the block is on the opt level's candidate. Anything else without a
    whole block (an opt-level ensemble, or a partial block) is a bad record and raises.
    """
    if ensemble is None or ensemble.sampler_used != "crest":
        return None
    block = {name: getattr(ensemble, name) for name in CrestSampling.model_fields}
    if refined and all(value is None for value in block.values()):
        return None
    return CrestSampling.model_validate(block)


def _stall_code(run: RecordRun, sample: RecordSample) -> str | None:
    """The stall code the record gives for a sample's pre-relaxation, if it stalled (R57).

    A sample of the chosen template takes its ensemble exclusion; a sample of another template
    takes that template's attempt.
    """
    fallback = run.fallback
    reason: str | None = None
    if sample.template_id != fallback.chosen_template_id:
        reason = next(
            (a.reason for a in fallback.attempts if a.template_id == sample.template_id), None
        )
    elif run.ensemble is not None:
        reason = next(
            (e.reason for e in run.ensemble.excluded if e.index == sample.sample_index), None
        )
    return reason if reason in _STALL_CODES else None


def _endpoint_dispositions(
    endpoint: RecordEndpoint, ids: dict[str, str]
) -> list[EndpointDisposition]:
    """Return one disposition per frequency row of ``endpoint`` (``ids``: key -> frequency id).

    A row the record says nothing about is ``not_recorded``; it is never guessed.

    Raises:
        ExportError: A disposition names a row the endpoint does not list, or one row twice.
    """
    recorded = _index(
        "frequency disposition",
        ((d.frequency_key, d) for d in endpoint.frequency_dispositions or []),
    )
    superseding = (d.superseded_by_key for d in recorded.values() if d.superseded_by_key)
    unknown = sorted({*recorded, *superseding} - set(ids))
    if unknown:
        raise ExportError(
            f"species {endpoint.species_id!r} lists no frequency row(s) {unknown} that its "
            "dispositions name"
        )
    result = []
    for key, frequency_id in ids.items():
        found = recorded.get(key)
        result.append(
            EndpointDisposition(frequency_id=frequency_id, kind="not_recorded")
            if found is None
            else EndpointDisposition(
                frequency_id=frequency_id,
                kind=found.kind,
                reason_code=found.reason,
                superseded_by_frequency_id=ids.get(found.superseded_by_key or ""),
            )
        )
    return result


def _distinct(ids: Iterable[str]) -> list[str]:
    return list(dict.fromkeys(ids))


def _index(name: str, items: Iterable[tuple[Any, Any]]) -> dict[Any, Any]:
    result: dict[Any, Any] = {}
    for key, value in items:
        if key in result:
            raise ExportError(f"duplicate {name} {key!r} in the record")
        result[key] = value
    return result


# --- Decimation ------------------------------------------------------------------------------


def _kept(n_frames: int, stride: int) -> list[int]:
    """Return every ``stride``-th frame index, and the last."""
    return sorted({*range(0, n_frames, stride), n_frames - 1}) if n_frames else []


def _thin(entry: TrajectoryEntry, stride: int) -> TrajectoryEntry:
    if isinstance(entry, TrajectoryMissing):
        return entry
    kept = _kept(len(entry.frames), stride)
    if len(kept) == len(entry.frames):
        return entry
    return entry.model_copy(
        update={"frames": [entry.frames[i] for i in kept], "decimation_stride": stride}
    )


def _size(entries: Sequence[TrajectoryEntry]) -> int:
    return len(_canonical_bytes([e.model_dump(mode="json") for e in entries]))


def _decimate(entries: list[TrajectoryEntry], budget: int) -> list[TrajectoryEntry]:
    """Return ``entries`` at the smallest common stride whose canonical bytes fit ``budget``.

    Raises:
        ExportBudgetError: Keeping only each trajectory's first and last frame still exceeds it.
    """
    stored = [e for e in entries if isinstance(e, TrajectoryStored)]
    longest = max((len(e.frames) for e in stored), default=0)
    # Each frame's bytes, measured once, rule out hopeless strides cheaply.
    sizes = [[len(_canonical_bytes(f.model_dump(mode="json"))) for f in e.frames] for e in stored]
    fixed = _size(
        [
            e.model_copy(update={"frames": []}) if isinstance(e, TrajectoryStored) else e
            for e in entries
        ]
    )
    for stride in range(1, max(longest, 2)):
        estimate = fixed + sum(
            sum(s[i] + 1 for i in _kept(len(s), stride)) - bool(s) for s in sizes
        )
        if estimate > budget + len(str(stride)) * len(stored):
            continue
        thinned = [_thin(e, stride) for e in entries]
        if _size(thinned) <= budget:
            return thinned
    raise ExportBudgetError(
        f"the trajectories do not fit {budget} bytes even with only first and last frames"
    )


# --- The exporter ----------------------------------------------------------------------------


def export_run_data(
    record: RunRecord, store: ArtifactStore, *, trajectory_byte_budget: int | None = None
) -> RunData:
    """Resolve ``record``'s cached rows into one self-contained ``RunData``.

    No engine is called and nothing is written. Entries are ordered by id, so the same record and
    store give the same document.

    Args:
        record: What ran, with the stage keys of its rows.
        store: The store holding the rows; only its file name is exported.
        trajectory_byte_budget: Largest size in bytes of the canonical ``trajectories`` array.
            Above it every trajectory keeps each ``decimation_stride``-th frame and its last,
            with the smallest common stride that fits. ``None`` keeps every frame.

    Returns:
        The document; a row the store lacks is a ``missing`` entry.

    Raises:
        ExportError: The record refers to something it does not declare, declares it twice, or
            a row does not fit its species.
        ExportBudgetError: No decimation fits the budget.
        ValueError: A value the contract refuses (``pydantic.ValidationError``), such as a reason
            that is not a code.
    """
    candidates_by_id = _index("candidate_id", ((c.candidate_id, c) for c in record.candidates))
    return _resolve(
        record,
        store,
        trajectory_byte_budget,
        candidates_by_id,
        unit_ids=[_unit_id(r.candidate_id, r.pathway, r.engine) for r in record.runs],
        stalls=[{} for _ in record.runs],
        sections={},
    )


def _resolve(
    record: RunRecord,
    store: ArtifactStore,
    trajectory_byte_budget: int | None,
    candidates_by_id: Mapping[str, RecordCandidate],
    *,
    unit_ids: Sequence[str],
    stalls: Sequence[Mapping[tuple[str, int], str]],
    sections: Mapping[str, Any],
    gap_unit_ids: Collection[str] | None = None,
    refined_unit_ids: Collection[str] = (),
    extra_frequencies: Sequence[tuple[str, str, Sequence[tuple[str, str]]]] = (),
) -> RunData:
    """Resolve ``record``'s rows; ``unit_ids`` and ``stalls`` are aligned with its runs.

    ``sections`` are the optional ``RunData`` sections to add. With ``gap_unit_ids``, only those
    units carry the selectivity gap (R65). ``extra_frequencies`` are frequency rows to hold beside
    the record's own: ``(species id, stage key, geometry rows)``, read at the default analysis
    options (T15: the lowest conformer of a species the record's runs do not list as an endpoint).
    ``refined_unit_ids`` are the units of the plan's refine levels (``_crest_sampling``).
    """
    export = _Export(record, store)
    for species_id, key, geometry_rows in extra_frequencies:
        export.frequency(species_id, key, ThermoAnalysisOptions(), geometry_rows)
    gaps: dict[tuple[str, str, str], float] = {}
    for scored in record.selectivity:
        for pathway in scored.result.per_pathway:
            where = (scored.candidate_id, pathway, _engine_id(scored.engine))
            if where in gaps:
                raise ExportError(f"two selectivity results cover {where}")
            gaps[where] = scored.result.ddG_dagger_kcal_mol

    candidates: dict[str, Candidate] = {}
    for run, unit, stalled in zip(record.runs, unit_ids, stalls, strict=True):
        if unit in candidates:
            raise ExportError(f"duplicate run {unit!r} in the record")
        if run.candidate_id not in candidates_by_id:
            raise ExportError(f"the record has no candidate {run.candidate_id!r}")
        ddg = gaps.get((run.candidate_id, run.pathway, _engine_id(run.engine)))
        if gap_unit_ids is not None and unit not in gap_unit_ids:
            ddg = None
        candidates[unit] = export.candidate(
            run,
            candidates_by_id[run.candidate_id],
            ddg,
            unit,
            stalled,
            refined=unit in refined_unit_ids,
        )

    def unit_of(ref: RecordUnitRef | None) -> str | None:
        return None if ref is None else _unit_id(ref.candidate_id, ref.pathway, ref.engine)

    gates = _index(
        "gate",
        (
            (
                (unit_of(g.unit_ref) or "", g.gate_id),
                Gate(
                    gate_id=g.gate_id,
                    candidate_entry_id=unit_of(g.unit_ref),
                    pass_bool=g.pass_bool,
                    value=g.value,
                    unit=g.unit,
                    threshold=g.threshold,
                    detail_code=g.detail_code,
                ),
            )
            for g in record.gates
        ),
    )

    trajectories = [export.trajectories[k] for k in sorted(export.trajectories)]
    if trajectory_byte_budget is not None:
        trajectories = _decimate(trajectories, trajectory_byte_budget)

    engines = {_engine_id(r.engine): r.engine for r in record.runs}
    optimizers = {(o.name, o.version) for r in record.runs for o in r.optimizers}
    thermo = {_thermo_id(r.analysis): r.analysis for r in record.runs}
    return RunData(
        schema_version=SCHEMA_VERSION,
        provenance=Provenance(
            eta_version=eta_rxncat.__version__,
            store_file_name=Path(store.path).name,
            engines=[
                EngineEntry(engine_id=i, name=e.name, version=e.version, model=e.model)
                for i, e in sorted(engines.items())
            ],
            optimizers=[OptimizerEntry(name=n, version=v) for n, v in sorted(optimizers)],
            thermo_options=[
                ThermoOptionsEntry(thermo_options_id=i, **o.model_dump())
                for i, o in sorted(thermo.items())
            ],
            stage_keys=[
                StageKeyEntry.model_validate({"stage_kind": kind, "stage_key": key})
                for kind, key in sorted(export.rows.asked)
            ],
        ),
        species=[
            Species(
                species_id=s.species_id,
                label=s.label,
                symbols=s.state.symbols,
                coordinates_angstrom=s.state.coordinates,
                charge=s.state.charge,
                spin_multiplicity=s.state.spin_multiplicity,
                active_atom_indices=s.state.active_atom_indices,
            )
            for _, s in sorted(export.species.items())
        ],
        frequencies=[export.frequencies[k] for k in sorted(export.frequencies)],
        trajectories=trajectories,
        candidates=[candidates[k] for k in sorted(candidates)],
        gates=[gates[k] for k in sorted(gates)],
        **sections,
    )


# --- The scheduler exporter (v0.8.0) ---------------------------------------------------------

_Slot = tuple[str, str, int | None]
"""A species of a plan: node, template, and component index (``None`` for a TS template)."""


def _plan_species(plan: RunPlan) -> tuple[dict[_Slot, str], list[RecordSpecies]]:
    """Return each plan species' record id, and the record's species (R63).

    An id used with one label and state everywhere is kept and emitted once. Otherwise every use is
    qualified, a species as ``<id>@<node>.<template>.<component>`` and a transition state as
    ``<ts_id>@<node>``. The rule reads the plan only.
    """
    from eta_rxncat.orchestrator.run_plan import bind_plan

    bound = bind_plan(plan)
    nodes = {node.id: node for node in plan.graph.nodes}
    uses: dict[str, list[tuple[_Slot, str, RecordSpecies]]] = {}
    for node_id, items in bound.species.items():
        templates = {t.id: t for t in nodes[node_id].templates}
        for item in items:
            species_id = item.spec.species_id
            state = templates[item.template_id].components[item.component_index].state
            uses.setdefault(species_id, []).append(
                (
                    (node_id, item.template_id, item.component_index),
                    f"{species_id}@{node_id}.{item.template_id}.{item.component_index}",
                    RecordSpecies(species_id=species_id, label=species_id, state=state),
                )
            )
    for node_id, ts in bound.ts.items():
        for template in ts.templates:
            ts_id = template.spec.ts_id
            uses.setdefault(ts_id, []).append(
                (
                    (node_id, template.template_id, None),
                    f"{ts_id}@{node_id}",
                    RecordSpecies(species_id=ts_id, label=ts_id, state=template.spec.start),
                )
            )
    ids: dict[_Slot, str] = {}
    species: list[RecordSpecies] = []
    for species_id, entries in uses.items():
        first = entries[0][2]
        if all(e[2] == first for e in entries):
            species.append(first)
            ids.update({slot: species_id for slot, _, _ in entries})
            continue
        for slot, qualified, entry in entries:
            ids[slot] = qualified
            species.append(entry.model_copy(update={"species_id": qualified}))
    return ids, sorted(species, key=lambda s: s.species_id)


def _window_options(window: tuple[float, float]) -> TSValidationOptions:
    """The default thresholds with ``window`` as the forming-distance window (R24).

    The substitution of ``orchestrator.ts.with_forming_window``: only the two default bounds
    change, so an element-pair table entry still wins for its pair.
    """
    return TSValidationOptions.model_validate(
        {
            **TSValidationOptions().model_dump(),
            "forming_distance_min_angstrom": window[0],
            "forming_distance_max_angstrom": window[1],
        }
    )


def _validation(
    units: Sequence[TSUnitRecord],
    windows: Mapping[str, tuple[float, float] | None],
    overlaps: Mapping[str, float | None] | None = None,
) -> tuple[TSValidationOptions | None, dict[str, TSValidationOptions]]:
    """The thresholds of a node's units: ``(shared by all, per template)``.

    ``windows`` is each bound template's forming window and ``overlaps`` its overlap threshold
    (v0.10.3). When every unit's template has the same options they are the run's
    ``validation``; otherwise each template with either has its own entry.
    """
    own: dict[str, TSValidationOptions] = {}
    for unit in units:
        window = windows.get(unit.template_id)
        options = None if window is None else _window_options(window)
        overlap = (overlaps or {}).get(unit.template_id)
        if overlap is not None:
            base = options or TSValidationOptions()
            options = TSValidationOptions.model_validate(
                {**base.model_dump(), "min_forming_stretch_overlap": overlap}
            )
        if options is not None:
            own[unit.template_id] = options
    first = next(iter(own.values()), None)
    templates = {unit.template_id for unit in units}
    if set(own) == templates and all(options == first for options in own.values()):
        return first, {}
    return None, own


def _shared_run(
    plan: RunPlan,
    run: SchedulerRun,
    node_id: str,
    level_id: str,
    units: Sequence[TSUnitRecord],
    ids: Mapping[_Slot, str],
    candidate_id: str,
    windows: Mapping[str, tuple[float, float] | None],
    overlaps: Mapping[str, float | None] | None = None,
) -> RecordRun:
    """One ``RecordRun`` for a TS node at a level, merging its units (R63, Q1 A).

    ``windows`` and ``overlaps`` are the forming window and the overlap threshold of each
    template the node binds.
    """
    fallback = units[0].fallback
    engine = units[0].engine
    if any(u.engine != engine for u in units):
        raise ExportError(f"the units of node {node_id!r} at {level_id!r} disagree on the engine")
    if any(u.fallback != fallback for u in units):
        raise ExportError(f"the units of node {node_id!r} at {level_id!r} disagree on the fallback")
    ranks = {a.template_id: a.rank for a in fallback.attempts}
    missing = sorted(u.template_id for u in units if u.template_id not in ranks)
    if missing:
        raise ExportError(f"node {node_id!r}: the fallback has no attempt for {missing}")
    ordered = sorted(units, key=lambda u: ranks[u.template_id])
    chosen_id = fallback.chosen_template_id
    chosen = next((u for u in ordered if u.template_id == chosen_id), None)
    first = chosen_id or min(fallback.attempts, key=lambda a: a.rank).template_id
    optimizers = {(o.name, o.version): o for u in units for o in u.optimizers}
    samples = [
        RecordSample(
            template_id=unit.template_id,
            sample_index=s.index,
            source=s.source,
            species_id=ids[(node_id, unit.template_id, None)],
            pre_relax_key=s.pre_relax_key,
            ts_opt_key=s.ts_opt_key,
            frequency_key=s.frequency_key,
        )
        for unit in ordered
        for s in sorted(unit.samples, key=lambda s: s.index)
    ]
    node = next(n for n in plan.graph.nodes if n.id == node_id)
    binding = next(t for t in plan.ts if t.node_id == node_id)
    endpoints = [
        RecordEndpoint(
            species_id=ids[(u.node_id, u.template_id, u.component_index)],
            opt_keys=u.stage_keys.get("geometry_opt", []),
            frequency_keys=u.stage_keys.get("frequency", []),
            frequency_dispositions=[
                RecordFrequencyDisposition.model_validate(d.model_dump())
                for d in u.frequency_dispositions
            ],
        )
        for reactant in dict.fromkeys(binding.reactant_node_ids)
        for u in run.species_units
        if u.node_id == reactant and u.level_id == level_id
    ]
    validation, validation_by_template = _validation(units, windows, overlaps)
    unit_templates = {u.template_id for u in units}
    bond_motion_by_template = {
        t.template_id: BondMotionOptions(
            breaking_bonds=sorted((min(i, j), max(i, j)) for i, j in t.breaking_bonds),
            min_bond_motion_score=t.min_bond_motion_score,
        )
        for t in binding.templates
        if t.template_id in unit_templates and t.min_bond_motion_score is not None
    }
    return RecordRun(
        candidate_id=candidate_id,
        pathway=node.pathway or node.id,
        engine=engine,
        optimizers=[optimizers[k] for k in sorted(optimizers)],
        species_id=ids[(node_id, first, None)],
        # the scheduler's recipes leave the analysis options at their defaults, and their
        # validation options too, except for a template's forming window (v0.10.1, R24)
        analysis=ThermoAnalysisOptions(),
        validation=validation,
        validation_by_template=validation_by_template,
        bond_motion_by_template=bond_motion_by_template,
        fallback=fallback,
        ensemble=None if chosen is None else chosen.ensemble,
        failed_last_frame_identity=_failed_last_frame(chosen, ordered, first),
        stall_cap_reached_bool=(
            any(u.stall_cap_reached_bool for u in units)
            if chosen is None
            else chosen.stall_cap_reached_bool
        ),
        samples=samples,
        endpoints=endpoints,
        # a refined level samples nothing: the template's set is on its opt-level unit
        frozen_atoms=(chosen or ordered[0]).frozen_atoms if ordered else None,
    )


def _failed_last_frame(
    chosen: TSUnitRecord | None, ordered: Sequence[TSUnitRecord], first: str
) -> Any:
    """The first-ranked failed unit's last frame when no template was chosen (v0.10.4, R20b).

    Only that field is taken; the run keeps ``ensemble=None``. ``None`` when a template was chosen
    or the unit recorded none, so every older document is unchanged.
    """
    if chosen is not None:
        return None
    unit = next((u for u in ordered if u.template_id == first), None)
    if unit is None or unit.ensemble is None:
        return None
    return unit.ensemble.last_frame_identity


def _pruning_code(decision: PruningDecision) -> str:
    """The reason of a pruning decision as a code (its numbers are in its own fields).

    The code follows the decision's own branch, the gap against the threshold (R65); "above" may
    prune nothing, which ``pruned_node_ids`` says.
    """
    if decision.reason.startswith("no_valid_member:"):
        return decision.reason
    gap = decision.ddG_dagger_kcal_mol
    if gap is not None and gap > decision.threshold_kcal_mol:
        return "ddG_dagger_above_threshold"
    return "ddG_dagger_not_above_threshold"


def _network(plan: RunPlan, run: SchedulerRun) -> Network:
    from eta_rxncat.orchestrator.run_plan import bind_plan, node_charge_state

    priority = {n.id: n.priority for n in plan.graph.nodes}
    # charge and multiplicity only off 0 and 1, so a neutral closed-shell node keeps its bytes
    charged = {n.id: state for n in plan.graph.nodes if (state := node_charge_state(n)) != (0, 1)}
    return Network(
        nodes=[
            NetworkNode(
                id=n.id,
                kind=n.kind,
                tier=n.priority,
                pathway=n.pathway,
                status=run.nodes[n.id].status,
                template_id_used=run.nodes[n.id].template_id_used,
                g_hartree_by_level=run.nodes[n.id].g_hartree_by_level,
                sigma_provisional_reason=run.nodes[n.id].sigma_provisional_reason,
                charge=charged[n.id][0] if n.id in charged else None,
                spin_multiplicity=charged[n.id][1] if n.id in charged else None,
            )
            for n in sorted(plan.graph.nodes, key=lambda n: n.id)
        ],
        edges=[NetworkEdge(source=e.source, target=e.target) for e in plan.graph.edges],
        tiers=[
            NetworkTier(tier=priority[node_ids[0]], node_ids=list(node_ids))
            for node_ids in bind_plan(plan).tiers
        ],
        pruning=[
            NetworkPruning(
                rule_id=d.rule_id,
                pathways=list(d.pathways),
                ddG_dagger_kcal_mol=d.ddG_dagger_kcal_mol,
                signed_ddG_dagger_kcal_mol=d.signed_ddG_dagger_kcal_mol,
                threshold_kcal_mol=d.threshold_kcal_mol,
                pruned_node_ids=d.pruned_node_ids,
                reason_code=_pruning_code(d),
                sigma_provisional_reason=d.sigma_provisional_reason,
            )
            for d in run.pruning
        ],
    )


def _cycles(plan: RunPlan, run: SchedulerRun) -> list[CycleResult]:
    """Each cycle's result with its states in the plan's order, refused or not (R66)."""
    from eta_rxncat.orchestrator.energetic_span import _state_keys

    states = {c.id: c.states for c in plan.cycles}
    return [
        CycleResult.model_validate({**r.model_dump(), "state_keys": _state_keys(states[cycle_id])})
        for cycle_id, r in sorted(run.cycles.items())
    ]


def _run_summary(run: SchedulerRun) -> RunSummary:
    counts = Counter(t.status for t in run.tasks)
    stalls = [StallEntry.model_validate(s.model_dump(exclude={"wall_time_s"})) for s in run.stalls]
    # A graft stall leaves no stall record, only its fallback attempt's code.
    stalls += [
        StallEntry(
            node_id=u.node_id,
            template_id=u.template_id,
            level_id=u.level_id,
            stage_kind="constrained_preopt",
            sample_index=None,
            code=_GRAFT_STALL,
            budget_kind=None,
            budget_s=None,
            last_gap_s=None,
        )
        for u in run.ts_units
        if any(
            a.template_id == u.template_id and a.reason == _GRAFT_STALL for a in u.fallback.attempts
        )
    ]
    return RunSummary(
        task_counts={status: counts[status] for status in sorted(counts)},
        rows_created=sum(t.rows_created for t in run.tasks),
        cache_hits=sum(len(t.stage_keys) for t in run.tasks if t.status == "cached"),
        engine_calls=sum(t.engine_calls for t in run.tasks),
        inert_pruning_rule_ids=run.inert_pruning_rule_ids,
        stalls=sorted(
            stalls,
            key=lambda s: (
                s.node_id,
                s.level_id,
                s.stage_kind,
                -1 if s.sample_index is None else s.sample_index,
                s.template_id or "",
            ),
        ),
    )


def _structure_identity(
    name: Callable[[int], str],
    *,
    reason: str | None = None,
    h_moved: Iterable[Sequence[int]] = (),
    h_move: Iterable[Sequence[int]] = (),
    formed: Iterable[Sequence[float]] = (),
    lost: Iterable[Sequence[float]] = (),
) -> StructureIdentity | None:
    """The identity block of one structure, atoms named by ``name``; ``None`` while empty."""

    def contact(item: Sequence[float]) -> MetalContact:
        return MetalContact(
            atoms=[name(int(item[0])), name(int(item[1]))],
            distance_reference_angstrom=item[2],
            distance_found_angstrom=item[3],
        )

    block = StructureIdentity(
        reason_code=reason,
        h_moved=[[name(a) for a in item] for item in h_moved],
        h_move=[[name(a) for a in item] for item in h_move],
        metal_contacts_formed=[contact(item) for item in formed],
        metal_contacts_lost=[contact(item) for item in lost],
    )
    return block if block.model_dump() else None


def _topology(
    run: SchedulerRun, ids: Mapping[_Slot, str], species: Sequence[RecordSpecies]
) -> list[TopologyEntry]:
    """The run's topology audits as RunData entries, atoms named symbol + index (R11).

    The symbols are those of the audited species or TS start; an audit whose slot the plan does not
    bind names its atoms by index alone.
    """
    symbols = {s.species_id: s.state.symbols for s in species}

    def named(slot: _Slot, i: int) -> str:
        known = symbols.get(ids.get(slot, ""), ())
        return f"{known[i]}{i}" if i < len(known) else str(i)

    entries = []
    for a in run.topology_audits:
        slot = (a.node_id, a.template_id or "", a.component_index)
        allowed = set(a.audit.allowed_changes)
        entries.append(
            TopologyEntry(
                node_id=a.node_id,
                template_id=a.template_id,
                component_index=a.component_index,
                level_id=a.level_id,
                stage_kind=a.stage_kind,
                member_index=a.member_index,
                check=a.check,
                role=a.role,
                start_matches_declared_bool=a.start_matches_declared_bool,
                intact_bool=a.audit.intact_bool,
                n_bonds_reference=a.audit.n_bonds_reference,
                n_bonds_end=a.audit.n_bonds_end,
                fragments_reference=a.audit.fragments_reference,
                fragments_end=a.audit.fragments_end,
                changes=[
                    TopologyChange(
                        atoms=[named(slot, i) for i in c.atoms],
                        kind=c.kind,
                        distance_start_angstrom=c.distance_start_angstrom,
                        distance_end_angstrom=c.distance_end_angstrom,
                        allowed_bool=c.atoms in allowed,
                    )
                    for c in a.audit.changes
                ],
                allowed_changes=[
                    [named(slot, i) for i in pair] for pair in a.audit.allowed_changes
                ],
                disposition=a.disposition,
                reason_code=a.reason_code,
                chemistry=_structure_identity(
                    partial(named, slot),
                    reason=a.identity_reason,
                    h_moved=a.h_moved,
                    h_move=a.h_move,
                    formed=a.metal_contacts_formed,
                    lost=a.metal_contacts_lost,
                ),
            )
        )
    return entries


def _conformers(
    run: SchedulerRun, ids: Mapping[_Slot, str]
) -> tuple[list[ConformerSet], list[tuple[str, str, list[tuple[str, str]]]]]:
    """The run's conformer sets, one per species and level (R11, T12), and the rows they name.

    A set comes **only** from ``SchedulerRun.species_conformers``: nothing is re-derived. A run
    that holds none (written before v0.9.0) gets one set per species unit from the frequency
    dispositions, with no energy, weight or temperature and ``weights_recorded_bool`` false. Two
    units of one species and level (equal state, so equal run) give one set, the first in order.

    The lowest member of a set that recorded a ``frequency_key`` names its frequency row by id
    (``ConformerMember.frequency_id``), chosen by that key and by nothing else (T15); the second
    result lists those rows as ``(species id, stage key, geometry rows)`` for the exporter to hold
    in ``frequencies``, whether or not a transition state lists the species as an endpoint.
    """
    sets: dict[tuple[str, str], ConformerSet] = {}
    rows: dict[tuple[str, str], tuple[str, str, list[tuple[str, str]]]] = {}
    optimized = {
        (u.node_id, u.template_id, u.component_index, u.level_id): u.stage_keys.get(
            "geometry_opt", []
        )
        for u in run.species_units
    }
    for c in run.species_conformers:
        species_id = ids[(c.node_id, c.template_id, c.component_index)]
        if (species_id, c.level_id) in sets:
            continue
        lowest_key = c.members[c.lowest_index].frequency_key
        if lowest_key:
            geometry = optimized.get((c.node_id, c.template_id, c.component_index, c.level_id), [])
            rows[(species_id, c.level_id)] = (
                species_id,
                lowest_key,
                [("geometry_opt", k) for k in geometry],
            )
        members = [
            ConformerMember(
                member_index=m.member_index,
                g_rel_kcal_mol=m.g_rel_kcal_mol,
                boltzmann_weight=m.boltzmann_weight,
                disposition="kept",
                frequency_id=(
                    _frequency_id(species_id, m.frequency_key, ThermoAnalysisOptions())
                    if m.frequency_key and m.member_index == c.lowest_index
                    else None
                ),
            )
            for m in c.members
        ] + [
            ConformerMember(
                member_index=None,
                g_rel_kcal_mol=None,
                boltzmann_weight=None,
                disposition=d.reason_code,
            )
            for d in c.dropped
        ]
        sets.setdefault(
            (species_id, c.level_id),
            ConformerSet(
                species_id=species_id,
                level_id=c.level_id,
                temperature_k=c.temperature_k,
                weights_recorded_bool=True,
                members=members,
                sampler_used=c.sampler,
                sampler_fallback_reason=c.sampler_fallback_reason,
                sigma_provisional_reason=c.sigma_provisional_reason,
            ),
        )
    if not run.species_conformers:
        for u in run.species_units:
            species_id = ids[(u.node_id, u.template_id, u.component_index)]
            members = [
                ConformerMember(
                    member_index=index,
                    g_rel_kcal_mol=None,
                    boltzmann_weight=None,
                    disposition=(d.reason or "dropped") if d.kind == "dropped" else d.kind,
                )
                for index, d in enumerate(u.frequency_dispositions)
            ]
            if members:
                sets.setdefault(
                    (species_id, u.level_id),
                    ConformerSet(
                        species_id=species_id,
                        level_id=u.level_id,
                        temperature_k=None,
                        weights_recorded_bool=False,
                        members=members,
                        sampler_used="etkdg",  # a run without ensembles predates openconf
                    ),
                )
    return [sets[k] for k in sorted(sets)], [rows[k] for k in sorted(rows)]


def _case_row(row: Mapping[str, Any]) -> dict[str, Any]:
    """One comparison row for ``CaseRow``, flagged when its value moved past its margin.

    A row may carry ``shipped_eta_value_kcal_mol`` (the mirrored shipped row's value) and
    ``margin_kcal_mol``; with both and a value, a move larger than the margin is flagged
    ``value_moved_over_margin`` (v0.10.4, RT-10). The caller supplies both; nothing is inferred.
    """
    data: dict[str, Any] = {"node_ids": [], **row}
    value = data.get("eta_value_kcal_mol")
    shipped = data.get("shipped_eta_value_kcal_mol")
    margin = data.get("margin_kcal_mol")
    if value is not None and shipped is not None and margin is not None:
        if abs(float(value) - float(shipped)) > float(margin):
            data["flags"] = ["value_moved_over_margin"]
    return data


def _case_view(comparison: Mapping[str, Any]) -> CaseView:
    """The ``case`` section of a comparison mapping (v0.10.1, R16).

    ``review`` never imports ``casestudy`` (L-3): the caller passes plain data.
    """
    try:
        if comparison["schema_version"] != 1:
            raise ExportError("case_comparison: unsupported schema_version")
        return CaseView.model_validate(
            {
                "case_id": comparison["case_id"],
                "title": comparison["title"],
                "citations": comparison["references"],
                "licence_note": comparison["licence_note"],
                "rows": [_case_row(row) for row in comparison["rows"]],
            }
        )
    except KeyError as exc:
        raise ExportError(f"case_comparison has no {exc} key") from exc
    except (TypeError, ValidationError) as exc:
        raise ExportError("case_comparison is not a case comparison") from exc


def export_scheduler_run(
    run: SchedulerRun,
    plan: RunPlan,
    store: ArtifactStore,
    *,
    trajectory_byte_budget: int | None = None,
    case_comparison: Mapping[str, Any] | None = None,
) -> RunData:
    """Export a scheduler run: v0.7.0's per-node content and the network, cycles and summary.

    A ``RunRecord`` is built from ``run`` and ``plan`` and resolved from ``store`` as
    ``export_run_data`` resolves one (mission R61). It holds one run per transition-state node and
    level (R63). Its id is the usual unit id, followed by ``|<node_id>`` when the pathway has more
    than one such node and by ``|<level_id>`` when the node has units at more than one level.

    Args:
        run: The scheduler's record.
        plan: The plan it ran.
        store: The store holding the rows.
        trajectory_byte_budget: As ``export_run_data``.
        case_comparison: A case study's comparison of this run (v0.10.1, R16): the content of
            ``case_comparison.json`` plus the case's ``title`` and ``licence_note``, each row
            optionally with the ``node_ids`` it reads. ``None`` adds no ``case`` section.

    Returns:
        The document, with the ``network``, ``cycles`` and ``run_summary`` sections.

    Raises:
        ExportError: ``plan`` is not the plan ``run`` ran, the units of a node disagree on the
            engine or fallback, or ``case_comparison`` is not such a mapping; otherwise as
            ``export_run_data``.
        ExportBudgetError: No decimation fits the budget.
        PlanBindingError: The plan does not bind.
    """
    from eta_rxncat.orchestrator.run_plan import bind_plan
    from eta_rxncat.orchestrator.scheduler import canonical_json

    digest = hashlib.sha256(canonical_json(plan.model_dump(mode="json"))).hexdigest()
    if digest != run.plan_sha256:
        raise ExportError("the plan is not the one the run ran (plan_sha256 differs)")
    case = None if case_comparison is None else _case_view(case_comparison)
    ids, species = _plan_species(plan)
    candidate = plan.candidate
    candidate_id = _NO_CANDIDATE if candidate is None else candidate.candidate_id
    record_candidate = RecordCandidate(
        candidate_id=candidate_id,
        entry_ids_by_site={} if candidate is None else candidate.entry_ids_by_site,
        records=[] if candidate is None else candidate.records,
    )

    grouped: dict[tuple[str, str], list[TSUnitRecord]] = {}
    for unit in run.ts_units:
        grouped.setdefault((unit.node_id, unit.level_id), []).append(unit)
    bound = bind_plan(plan)
    records = {
        key: _shared_run(
            plan,
            run,
            *key,
            units,
            ids,
            candidate_id,
            {t.template_id: t.forming_window_angstrom for t in bound.ts[key[0]].templates},
            {
                t.template_id: t.min_forming_stretch_overlap
                for binding in plan.ts
                if binding.node_id == key[0]
                for t in binding.templates
            },
        )
        for key, units in sorted(grouped.items())
    }
    nodes_of: dict[str, set[str]] = {}
    levels_of: dict[str, set[str]] = {}
    for (node_id, level_id), record_run in records.items():
        nodes_of.setdefault(record_run.pathway, set()).add(node_id)
        levels_of.setdefault(node_id, set()).add(level_id)
    unit_ids = []
    for (node_id, level_id), record_run in records.items():
        unit_id = _unit_id(candidate_id, record_run.pathway, record_run.engine)
        if len(nodes_of[record_run.pathway]) > 1:
            unit_id += f"|{node_id}"
        if len(levels_of[node_id]) > 1:
            unit_id += f"|{level_id}"
        unit_ids.append(unit_id)
    stalls = [
        {
            (s.template_id or "", s.sample_index): s.code
            for s in run.stalls
            if (s.node_id, s.level_id, s.stage_kind) == (*key, "constrained_preopt")
            and s.sample_index is not None
        }
        for key in records
    ]

    energy = plan.energy_level_id or (
        plan.refine_levels[-1].level_id if plan.refine_levels else plan.opt_level_ids[-1]
    )
    selectivity = []
    if run.selectivity is not None:
        engine = next((u.engine for u in run.ts_units if u.level_id == energy), None)
        if engine is not None:
            result = run.selectivity
            if result.pruning is not None:
                pruning = result.pruning.model_copy(
                    update={"reason": _pruning_code(result.pruning)}
                )
                result = result.model_copy(update={"pruning": pruning})
            selectivity.append(
                RecordSelectivity(candidate_id=candidate_id, engine=engine, result=result)
            )

    record = RunRecord(
        species=species,
        candidates=[] if candidate is None else [record_candidate],
        runs=list(records.values()),
        selectivity=selectivity,
    )
    conformer_sets, conformer_rows = _conformers(run, ids)
    return _resolve(
        record,
        store,
        trajectory_byte_budget,
        {candidate_id: record_candidate},
        unit_ids=unit_ids,
        stalls=stalls,
        sections={
            "network": _network(plan, run),
            "cycles": _cycles(plan, run),
            "run_summary": _run_summary(run),
            "topology": _topology(run, ids, species) or None,
            "conformers": conformer_sets or None,
            "case": case,
        },
        gap_unit_ids={
            unit_id
            for (_, level_id), unit_id in zip(records, unit_ids, strict=True)
            if level_id == energy
        },
        refined_unit_ids={
            unit_id
            for (_, level_id), unit_id in zip(records, unit_ids, strict=True)
            if level_id in {r.level_id for r in plan.refine_levels}
        },
        extra_frequencies=conformer_rows,
    )
