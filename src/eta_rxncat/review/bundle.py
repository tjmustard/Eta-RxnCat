"""Write the static, offline review bundle from ``RunData`` (v0.7.0, slice 08).

The bundle is a folder opened by double-click: no server, no network (mission G11, G12, R14, R15,
R17, R20). ``index.html`` carries a Python-rendered static summary that needs no JavaScript, and
the same bytes as ``run_data.json`` in a data ``<script>`` element for the view components. With
a ``network`` it also holds the Cytoscape.js asset and static network and cycle tables (v0.8.0).
Every file is a function of ``RunData`` and the vendored assets alone, so two writes of one
document give the same bytes.
"""

import hashlib
from collections.abc import Iterable, Sequence
from html import escape
from pathlib import Path
from urllib.parse import quote

from eta_rxncat.review.export import canonical_run_data_json
from eta_rxncat.review.run_data import (
    Candidate,
    CaseRow,
    CaseView,
    ConformerSet,
    CycleResult,
    EndpointDisposition,
    FrequencyCompleted,
    FrequencyEntry,
    FrequencyFailed,
    Gate,
    MetalContact,
    Network,
    RunData,
    SampleDisposition,
    StructureIdentity,
    TopologyEntry,
    TSIdentity,
)
from eta_rxncat.thermo.near_tie import pick

ASSETS_PATH = Path(__file__).with_name("assets")
"""The asset files shipped with the package (see ``assets/SOURCES.md``)."""

BUNDLE_ASSETS: tuple[str, ...] = ("3Dmol-min.js", "LICENSE-3Dmol.txt", "eta-view.js")
"""The files copied into every bundle's ``assets/`` directory."""

NETWORK_ASSETS: tuple[str, ...] = ("cytoscape.min.js", "LICENSE-cytoscape.txt")
"""The files added when the document has a ``network`` (R66): the view's library and licences."""

ABSENT = "—"
"""The text of a table cell the document holds no value for."""

CONTENT_SECURITY_POLICY = (
    "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; connect-src 'none'"
)
"""The page's policy (mission R14): local scripts only, and no connection of any kind."""

NOT_RECORDED = "disposition not recorded"
"""The label of a row the document says nothing about (an older record or document)."""

BUNDLE_BYTE_LIMIT = 25_000_000
"""The bundle's size ceiling in bytes (mission R18)."""

TRAJECTORY_BYTE_BUDGET = 10_000_000
"""The exporter's trajectory budget behind ``review-bundle``.

The bundle holds the canonical document twice (``run_data.json`` and the embedded copy), so the
trajectories take twice this budget, leaving about 5 MB of ``BUNDLE_BYTE_LIMIT`` for the rest of
the document, the static summary and 3Dmol.
"""

_STYLE = """
body { font-family: system-ui, sans-serif; margin: 1.5em; color: #111; background: #fff; }
table { border-collapse: collapse; margin: 0.5em 0 1em; }
th, td { border: 1px solid #999; padding: 0.25em 0.6em; text-align: left; vertical-align: top; }
section { border-top: 2px solid #333; margin-top: 2em; }
.pass { background: #d9f2d9; }
.fail { background: #ffd6d6; font-weight: bold; }
.badge { display: inline-block; border: 1px solid #666; padding: 0 0.4em; margin: 0 0.2em 0.2em 0; }
.imag { color: #c00000; font-weight: bold; }
h5 { font-size: 1em; margin: 1em 0 0.3em; overflow-wrap: anywhere; }
.notused { border-left: 6px solid #999; padding-left: 0.8em; margin-top: 1.5em; }
.banner { border: 4px solid #c00000; background: #ffd6d6; color: #700000; font-size: 1.2em;
  font-weight: bold; padding: 0.5em 1em; margin: 0.5em 0; }
.warn { border: 2px solid #b36b00; background: #fff0d6; padding: 0.3em 0.8em; margin: 0.5em 0; }
"""


class BundleError(ValueError):
    """The bundle cannot be written where it was asked for; nothing is written."""


def _text(value: object) -> str:
    """Return ``value`` as HTML text (every interpolated string goes through here)."""
    return escape(str(value), quote=True)


def _anchor(candidate_id: str) -> str:
    """Return the ``href`` of a candidate's section (route ``#c/<candidate_id>``)."""
    return f"#c/{quote(candidate_id, safe='=+._:-@,')}"


def _gate_badge(gate: Gate) -> str:
    verdict = "pass" if gate.pass_bool else "fail"
    detail = ""
    if gate.value is not None:
        detail += f" value {gate.value:g}"
    if gate.threshold is not None:
        detail += f" threshold {gate.threshold:g}"
    if gate.unit is not None:
        detail += f" {gate.unit}"
    if gate.detail_code is not None:
        detail += f" [{gate.detail_code}]"
    return (
        f'<span class="badge {verdict}">{_text(gate.gate_id)}: {verdict.upper()}'
        f"{_text(detail)}</span>"
    )


def _gates(gates: Iterable[Gate]) -> str:
    return "".join(_gate_badge(g) for g in gates) or "no gates"


def _atom(symbols: Sequence[str], i: int) -> str:
    """Return an atom's label: its element and 0-based index (the index alone if unknown)."""
    return f"{symbols[i]}{i}" if i < len(symbols) else str(i)


def _pair(symbols: Sequence[str], i: int, j: int) -> str:
    return f"{_atom(symbols, i)}\u2013{_atom(symbols, j)}"


def _h_relabel_text(pairs: Sequence[tuple[int, int]], symbols: Sequence[str]) -> str:
    """Return ``H relabel (label←found, …)`` for the pairs a sample was accepted with."""
    moved = ", ".join(f"{_atom(symbols, label)}←{_atom(symbols, found)}" for label, found in pairs)
    return f"H relabel ({moved})"


def _chemistry_text(chemistry: StructureIdentity | None) -> str:
    """Return the moved H, declared move and metal contacts of one structure (v0.10.4).

    Empty when the structure has none, else a leading ``, `` so it follows a label.
    """
    if chemistry is None:
        return ""

    def contacts(verb: str, found: Sequence[MetalContact]) -> str:
        listed = ", ".join(
            f"{'–'.join(c.atoms)} {c.distance_reference_angstrom:.3f}→"
            f"{c.distance_found_angstrom:.3f} Å"
            for c in found
        )
        return f"metal contacts {verb} {listed}"

    parts = [
        f"{label} {', '.join(f'{m[0]} {m[1]}→{m[2]}' for m in moves)}"
        for label, moves in (("moved H", chemistry.h_moved), ("declared H move", chemistry.h_move))
        if moves
    ]
    parts += [
        contacts(verb, found)
        for verb, found in (
            ("formed", chemistry.metal_contacts_formed),
            ("lost", chemistry.metal_contacts_lost),
        )
        if found
    ]
    return f", {'; '.join(parts)}" if parts else ""


def _sample_label(disposition: SampleDisposition, symbols: Sequence[str]) -> str:
    """Return what became of a transition-state sample, as its block heading names it."""
    pairs = disposition.accepted_h_relabel
    relabel = f", {_h_relabel_text(pairs, symbols)}" if pairs else ""
    relabel += _chemistry_text(disposition.chemistry)
    if disposition.kind == "member":
        weight = disposition.weight_fraction
        return ("member" if weight is None else f"member (weight {weight:.3f})") + relabel
    if disposition.kind == "merged":
        return f"merged into sample {disposition.merged_into_index}{relabel}"
    prefix = "excluded" if disposition.kind == "excluded" else "fell through"
    reason = disposition.reason_code or "no reason recorded"
    clash = disposition.clash
    if clash is not None:
        reason += f" {_pair(symbols, clash.i, clash.j)} {clash.distance_angstrom:.3f} \u00c5"
    changes = [
        f"{verb} {', '.join(_pair(symbols, *bond) for bond in bonds)}"
        for verb, bonds in (
            ("formed", disposition.bonds_formed),
            ("broken", disposition.bonds_broken),
        )
        if bonds
    ]
    if changes:
        reason += f" ({'; '.join(changes)})"
    return f"{prefix}: {reason}{_chemistry_text(disposition.chemistry)}"


def _endpoint_label(disposition: EndpointDisposition) -> str:
    """Return what became of a minimum's row, as its block heading names it."""
    if disposition.kind == "kept":
        return "kept"
    if disposition.kind == "superseded_by_push":
        pushed = disposition.superseded_by_frequency_id
        return "superseded by push" + ("" if pushed is None else f" \u2192 {pushed}")
    if disposition.kind == "dropped":
        return f"dropped: {disposition.reason_code or 'no reason recorded'}"
    return NOT_RECORDED


def _ts_rows(candidate: Candidate) -> list[tuple[bool, str | None, SampleDisposition | None]]:
    """Return ``(used, frequency_id, disposition)`` per TS sample, used ones first.

    A frequency id no disposition names (an older document) follows without one; it counts as
    used only when it is a member's.
    """
    rows: list[tuple[bool, str | None, SampleDisposition | None]] = [
        (d.kind == "member", d.frequency_id, d) for d in candidate.sample_dispositions
    ]
    named = {d.frequency_id for d in candidate.sample_dispositions}
    members = {m.frequency_id for m in candidate.members}
    rows += [(f in members, f, None) for f in candidate.frequency_ids if f not in named]
    return sorted(rows, key=lambda row: not row[0])


def _endpoint_rows(candidate: Candidate) -> list[tuple[bool, str, EndpointDisposition | None]]:
    """Return ``(used, frequency_id, disposition)`` per minimum row, used (``kept``) first."""
    rows: list[tuple[bool, str, EndpointDisposition | None]] = [
        (d.kind == "kept", d.frequency_id, d) for d in candidate.endpoint_dispositions
    ]
    named = {d.frequency_id for d in candidate.endpoint_dispositions}
    rows += [(False, f, None) for f in candidate.endpoint_frequency_ids if f not in named]
    return sorted(rows, key=lambda row: not row[0])


def _short_kind(used: bool, disposition: SampleDisposition | None) -> str:
    if disposition is not None:
        return disposition.kind.replace("_", " ")
    return "member" if used else "not recorded"


def _n_imaginary(candidate: Candidate, frequencies: dict[str, FrequencyEntry]) -> str:
    """Return the index cell of a unit's TS imaginary-mode counts, each with its disposition."""
    cells = []
    for used, frequency_id, disposition in _ts_rows(candidate):
        if frequency_id is None:
            continue
        entry = frequencies[frequency_id]
        kind = _text(_short_kind(used, disposition))
        if isinstance(entry, FrequencyCompleted):
            identity = None if disposition is None else disposition.identity
            failed = identity is not None and not identity.passed_bool
            bad = ' class="fail"' if entry.n_imaginary != 1 or failed else ""
            cells.append(f"<span{bad}>{entry.n_imaginary}</span> ({kind})")
        else:
            cells.append(f'<span class="warn">{entry.status}</span> ({kind})')
    return ", ".join(cells) or "none"


def _identity_cell(candidate: Candidate, symbols: Sequence[str]) -> str:
    """Return the samples of a unit accepted with relabelled hydrogens, else ``exact``."""
    cells = [
        _text(f"sample {d.sample_index}: {_h_relabel_text(d.accepted_h_relabel, symbols)}")
        for d in candidate.sample_dispositions
        if d.accepted_h_relabel
    ]
    return "<br>".join(cells) or "exact"


def _index_table(run_data: RunData) -> str:
    frequencies = {f.frequency_id: f for f in run_data.frequencies}
    species = {s.species_id: s for s in run_data.species}
    # the identity column appears only when some sample was accepted by relabelling (v0.10.0),
    # so a document without one renders as before
    relabelled_bool = any(
        d.accepted_h_relabel for c in run_data.candidates for d in c.sample_dispositions
    )
    rows = []
    for candidate in run_data.candidates:
        gates = [g for g in run_data.gates if g.candidate_entry_id == candidate.candidate_entry_id]
        identity = (
            f"<td>{_identity_cell(candidate, species[candidate.species_id].symbols)}</td>"
            if relabelled_bool
            else ""
        )
        rows.append(
            "<tr>"
            f'<td><a href="{_text(_anchor(candidate.candidate_id))}">'
            f"{_text(candidate.candidate_id)}</a></td>"
            f"<td>{_text(candidate.pathway)}</td>"
            f"<td>{_text(candidate.engine_id)}</td>"
            f"<td>{_n_imaginary(candidate, frequencies)}</td>"
            f"{identity}"
            f"<td>{_gates(gates)}</td>"
            "</tr>"
        )
    run_gates = [g for g in run_data.gates if g.candidate_entry_id is None]
    return (
        "<table><thead><tr><th>Candidate</th><th>Pathway</th><th>Engine</th>"
        "<th>TS imaginary modes</th>"
        f"{'<th>TS identity</th>' if relabelled_bool else ''}<th>Gates</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table>"
        f"<p>Gates over the whole record: {_gates(run_gates)}</p>"
    )


def _identity_text(identity: TSIdentity, symbols: Sequence[str]) -> str:
    """Return the identity numbers of a transition state as a paragraph."""

    def number(value: float | None, digits: int) -> str:
        return "none" if value is None else f"{value:.{digits}f}"

    distances = ", ".join(
        f"{_pair(symbols, d.i, d.j)} {d.distance_angstrom:.3f} \u00c5"
        for d in identity.forming_distances
    )
    phase = {True: "yes", False: "no", None: "not evaluated"}[identity.in_phase_bool]
    verdict = "pass" if identity.passed_bool else f"FAIL ({', '.join(identity.reason_codes)})"
    text = (
        f"Identity: imaginary frequency "
        f"{number(identity.imaginary_frequency_cm1, 1)} cm\u207b\u00b9; "
        f"forming-bond overlap {number(identity.forming_overlap, 3)}; "
        f"active-core KE fraction {number(identity.active_core_ke_fraction, 3)}; "
        f"forming distances {distances}; in phase {phase}; {verdict}"
    )
    if identity.min_forming_stretch_overlap is not None:
        text += (
            f"; per-TS overlap threshold {number(identity.min_forming_stretch_overlap, 3)}, "
            "highest non-reaction overlap "
            f"{number(identity.max_non_reaction_overlap, 3)}"
        )
    return f"<p>{_text(text)}</p>"


def _frequency_block(
    entry: FrequencyEntry,
    *,
    role: str,
    expected: int,
    name: str,
    species: str,
    label: str,
    identity: TSIdentity | None = None,
    symbols: Sequence[str] = (),
) -> str:
    """Return one frequency entry, headed by its disposition.

    The banner is raised by a mode count other than ``expected`` or a failed identity.
    """
    title = f"<h5>{_text(role)}: {_text(species)} ({_text(name)}) \u2014 {_text(label)}</h5>"
    if isinstance(entry, FrequencyFailed):
        return (
            f'{title}<p class="warn">Frequencies failed: {_text(entry.failed_code)}. '
            "The imaginary-mode count is unknown.</p>"
        )
    if not isinstance(entry, FrequencyCompleted):
        return (
            f'{title}<p class="warn">Frequencies missing from the store. '
            "The imaginary-mode count is unknown.</p>"
        )
    problems = []
    if entry.n_imaginary != expected:
        problems.append(f"{role} has {entry.n_imaginary} imaginary mode(s); expected {expected}.")
    if identity is not None and not identity.passed_bool:
        problems.append(f"{role} identity check failed: {', '.join(identity.reason_codes)}.")
    banner = ""
    if problems:
        banner = f'<div class="banner">WARNING: {_text(" ".join(problems))}</div>'
    values = ", ".join(
        f'<span class="imag">{f:.1f}</span>' if f < -entry.imag_tol_cm1 else f"{f:.1f}"
        for f in entry.frequencies_cm1
    )
    checks = ""
    if identity is not None:
        checks = _identity_text(identity, symbols)
    elif expected == 1:
        checks = "<p>Identity numbers not available.</p>"
    return (
        f"{title}{banner}{checks}"
        f"<p>n_imaginary = {entry.n_imaginary} (below -{entry.imag_tol_cm1:g} cm<sup>-1</sup>)</p>"
        f"<p>Frequencies / cm<sup>-1</sup>: {values}</p>"
    )


def _unit_summary(run_data: RunData, candidate: Candidate) -> str:
    frequencies = {f.frequency_id: f for f in run_data.frequencies}
    species = {s.species_id: s for s in run_data.species}
    members = {m.frequency_id: m.member_index for m in candidate.members if m.frequency_id}
    gates = [g for g in run_data.gates if g.candidate_entry_id == candidate.candidate_entry_id]
    blocks: dict[bool, list[str]] = {True: [], False: []}
    for used, frequency_id, sample in _ts_rows(candidate):
        if frequency_id is None:
            assert sample is not None  # only a disposition lacks a frequency row
            symbols = species.get(sample.template_id, species[candidate.species_id]).symbols
            line = (
                f"Sample {sample.sample_index} ({sample.source}, template "
                f"{sample.template_id}): {_sample_label(sample, symbols)}"
            )
            blocks[used].append(f"<p>{_text(line)}</p>")
            continue
        entry = frequencies[frequency_id]
        unit_species = species[entry.species_id]
        index = members.get(frequency_id) if sample is None else sample.sample_index
        key = entry.stage_key[:12]
        if index is None:
            name = f"sample {key}"
        else:
            name = f"member {index}, sample {key}" if used else f"sample {index}, {key}"
        if sample is not None:
            label = _sample_label(sample, unit_species.symbols)
        else:
            label = "member" if used else NOT_RECORDED
        blocks[used].append(
            _frequency_block(
                entry,
                role="Transition state",
                expected=1,
                name=name,
                species=unit_species.label,
                label=label,
                identity=None if sample is None else sample.identity,
                symbols=unit_species.symbols,
            )
        )
    if not candidate.frequency_ids:
        reason = candidate.stop_reason_code or "no reason recorded"
        blocks[False].append(
            f'<p class="warn">No transition-state frequencies for this run: {_text(reason)}</p>'
        )
    for used, frequency_id, endpoint in _endpoint_rows(candidate):
        entry = frequencies[frequency_id]
        blocks[used].append(
            _frequency_block(
                entry,
                role="Minimum",
                expected=0,
                name=f"sample {entry.stage_key[:12]}",
                species=species[entry.species_id].label,
                label=NOT_RECORDED if endpoint is None else _endpoint_label(endpoint),
            )
        )
    groups = "".join(
        f'<div class="{css}"><h4>{title}</h4>{"".join(blocks[used]) or "<p>none</p>"}</div>'
        for used, css, title in (
            (True, "used", "Used in the result"),
            (False, "notused", "Not used (rejected, merged or superseded)"),
        )
    )
    return (
        f"<h3>Pathway {_text(candidate.pathway)}, engine {_text(candidate.engine_id)}</h3>"
        f"<p>Charge {candidate.charge}, multiplicity {candidate.spin_multiplicity}</p>"
        f"<p>Gates: {_gates(gates)}</p>"
        f"{_sampling_table(candidate, species[candidate.species_id].symbols)}{groups}"
    )


def _sampling_table(candidate: Candidate, symbols: Sequence[str]) -> str:
    """Return the unit's sampler and frozen atoms (v0.10.0), or nothing for an older document."""
    if candidate.sampler_used is None and candidate.frozen_atoms is None:
        return _ensemble_records(candidate)
    frozen = candidate.frozen_atoms
    atoms = (
        ABSENT
        if frozen is None
        else "<br>".join(
            _text(f"{symbols[i] if i < len(symbols) else ''}{i}: {', '.join(frozen.reasons[i])}")
            for i in frozen.indices
        )
    )
    row = [
        _optional(candidate.chosen_template_id),
        _optional(candidate.sampler_used),
        _optional(candidate.sampler_fallback_reason),
        atoms,
    ]
    header = ["Template used", "Sampler", "Fallback reason", "Frozen atoms (reasons)"]
    crest = ""
    found = candidate.crest
    if found is not None:
        runtime = found.crest_runtime
        cap = "none" if runtime.memory_max_mb is None else f"{runtime.memory_max_mb} MB"
        values = [
            ("CREST version", found.crest_version),
            ("CREST binary sha256", found.crest_binary_sha256),
            ("Method", found.crest_method),
            ("Conformers", str(found.n_crest_conformers)),
            ("Search wall / s", f"{found.crest_wall_s:.1f}"),
            ("Cache hit", "yes" if found.crest_cache_hit else "no"),
            ("Largest frozen drift / \u00c5", f"{found.crest_frozen_drift_max_angstrom:.3f}"),
            ("Dropped: bonds changed", str(found.crest_excluded_bond_changed)),
            *(
                [("Dropped: identity changed", str(found.crest_excluded_identity_changed))]
                if found.crest_excluded_identity_changed is not None
                else []
            ),
            *(
                [("Dropped: frozen drift", str(found.crest_excluded_frozen_drift))]
                if found.crest_excluded_frozen_drift is not None
                else []
            ),
            ("Dropped: clash", str(found.crest_excluded_clash)),
            ("Fit", "translation only" if found.crest_translation_only_fit else "rotation"),
            ("Runtime", f"{runtime.threads} threads, {runtime.timeout_s:g} s, cap {cap}"),
        ]
        members = [
            [str(m.member_index), _text(m.source), f"{m.weight_fraction:.3f}"]
            for m in candidate.members
        ]
        crest = _table(["CREST", "Value"], [[_text(k), _text(v)] for k, v in values])
        crest += _table(["Member", "Source", "Weight"], members)
    return f"<h4>Transition-state sampling</h4>{_table(header, [row])}{crest}" + _ensemble_records(
        candidate
    )


def _ensemble_records(candidate: Candidate) -> str:
    """The unit's coverage, window and flags (v0.10.4, R17, R18, RT-10); nothing without them."""
    rows: list[list[str]] = []
    found = candidate.coverage
    if found is not None:
        for key, value in (
            ("CREST conformers", found.crest_conformers),
            ("Distinct starts", found.distinct_starts),
            ("Starts searched", found.starts_searched),
            ("max_research reached", "yes" if found.max_research_reached_bool else "no"),
            (
                "Refused starts",
                ", ".join(f"{k} {v}" for k, v in found.refused_starts_by_reason.items()),
            ),
            (
                "Excluded samples",
                ", ".join(f"{k} {v}" for k, v in found.excluded_by_reason.items()),
            ),
            ("Members kept", found.members_kept),
            ("Members in the energy window", found.members_in_window),
            ("Lowest member is the seed", "yes" if found.lowest_is_seed_bool else "no"),
            ("Automorphisms (table)", found.automorphism_count),
            ("Dedup basis", found.dedup_basis),
        ):
            if value not in (None, ""):
                rows.append([_text(key), _text(str(value))])
    window = candidate.window
    if window is not None:
        window_rows: tuple[tuple[str, float | str | None], ...] = (
            ("Pre-optimisation window / kcal/mol", window.pre_opt_window_kcal_mol),
            ("Window basis (largest re-ranking) / kcal/mol", window.pre_opt_window_basis_kcal_mol),
            ("Window margin / kcal/mol", window.pre_opt_window_margin_kcal_mol),
            ("Sampling level", window.sampling_level),
            ("Gated level", window.gated_level),
        )
        for window_key, number in window_rows:
            if number is not None:
                rows.append([_text(window_key), _text(str(number))])
    for flag in candidate.ensemble_flags:
        rows.append(['<span class="fail">FLAG</span>', _text(flag)])
    if not rows:
        return ""
    return "<h4>Ensemble coverage and window</h4>" + _table(["Record", "Value"], rows)


def _candidate_sections(run_data: RunData) -> str:
    """Return one section per candidate id, each with its static summary above its panels."""
    units: dict[str, list[Candidate]] = {}
    for candidate in run_data.candidates:
        units.setdefault(candidate.candidate_id, []).append(candidate)
    return "".join(
        f'<section id="c/{_text(candidate_id)}"><h2>Candidate {_text(candidate_id)}</h2>'
        f"{''.join(_unit_summary(run_data, c) for c in group)}"
        f'<div class="eta-panels" data-candidate="{_text(candidate_id)}"></div></section>'
        for candidate_id, group in units.items()
    )


def _table(headers: Sequence[str], rows: Iterable[Sequence[str]]) -> str:
    """Return a table of plain header texts and ready-escaped cells."""
    head = "".join(f"<th>{_text(h)}</th>" for h in headers)
    body = "".join(f"<tr>{''.join(f'<td>{c}</td>' for c in row)}</tr>" for row in rows)
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def _optional(value: object) -> str:
    return ABSENT if value is None else _text(value)


def _network_table(network: Network) -> str:
    """Return the network as a table; energies are absolute, one column per level (R61)."""
    levels = sorted({level for n in network.nodes for level in n.g_hartree_by_level})
    headers = ["Node", "Kind", "Tier", "Pathway", "Status", "Template used"]
    headers += [f"G / Eh ({level})" for level in levels]
    rows = []
    for node in network.nodes:
        row = [
            _text(node.id),
            _text(node.kind),
            _text(node.tier),
            _optional(node.pathway),
            _text(node.status),
            _optional(node.template_id_used),
        ]
        for level in levels:
            g = node.g_hartree_by_level.get(level)
            row.append(ABSENT if g is None else f"{g:.8f}")
        rows.append(row)
    return _table(headers, rows)


def _by_state(states: Sequence[str], values: dict[str, float], spec: str) -> str:
    """Return one ``state value`` line per state, ``—`` where it has none."""
    return (
        "<br>".join(
            f"{_text(s)} {format(values[s], spec) if s in values else ABSENT}" for s in states
        )
        or ABSENT
    )


def _cycle_table(cycles: Sequence[CycleResult]) -> str:
    """Return the energetic-span results, one row per cycle, states in the plan's order (R66).

    A document without ``state_keys`` lists the relative energies' keys as stored.
    """
    headers = [
        "Cycle",
        "States (G_rel / kcal mol-1)",
        "δE / kcal mol-1",
        "TDI",
        "TDTS",
        "TOF_span / s-1",
        "TOF_sos / s-1",
        "X_TOF",
        "Refused",
    ]
    rows = []
    for c in cycles:
        states = list(c.g_rel_kcal_mol_by_state) if c.state_keys is None else list(c.state_keys)
        span = c.energetic_span_kcal_mol
        rows.append(
            [
                f"{_text(c.cycle_id)} ({_text(c.energy_level_id)}, {c.temperature_k:g} K)",
                _by_state(states, c.g_rel_kcal_mol_by_state, ".2f"),
                ABSENT if span is None else f"{span:.2f}",
                _optional(c.tdi_node_id),
                _optional(c.tdts_node_id),
                ABSENT if c.tof_span_per_s is None else f"{c.tof_span_per_s:.3g}",
                ABSENT if c.tof_sos_per_s is None else f"{c.tof_sos_per_s:.3g}",
                _by_state(states, c.x_tof_by_state, ".3f") if c.x_tof_by_state else ABSENT,
                _optional(c.refused_reason),
            ]
        )
    return _table(headers, rows)


def _network_section(run_data: RunData) -> str:
    """Return the network view's mount point and the static tables, or nothing without them."""
    parts = []
    if run_data.network is not None:
        parts.append(
            '<h2>Reaction network</h2><div id="eta-network"></div>'
            f"{_network_table(run_data.network)}"
        )
    if run_data.cycles is not None:
        parts.append(f"<h2>Catalytic cycles</h2>{_cycle_table(run_data.cycles)}")
    return f'<div class="eta-network-static">{"".join(parts)}</div>\n' if parts else ""


GRIMME_2012 = "Grimme 2012, DOI 10.1002/chem.201200497"
"""The citation of the quasi-RRHO free energies the conformer view shows (SR-6)."""


def _structure_label(entry: TopologyEntry) -> str:
    """Return the text naming the audited structure."""
    where = entry.node_id if entry.template_id is None else f"{entry.node_id}/{entry.template_id}"
    if entry.component_index is not None:
        where += f"/component {entry.component_index}"
    return f"{where} ({entry.level_id}, {entry.role} {entry.member_index}, {entry.check})"


def _topology_view(entries: Sequence[TopologyEntry]) -> str:
    """Return the topology view: a table of every changed structure, one line per intact one.

    A change is named by its atoms' symbol and index, with its kind and its start and end
    distances; an allowed change (a transition state's forming bond) is marked ``allowed``.
    """
    rows = []
    intact = []
    for e in entries:
        if e.intact_bool:
            allowed = sum(c.allowed_bool for c in e.changes)
            note = f", {allowed} allowed change(s)" if allowed else ""
            intact.append(
                f"<li>{_text(_structure_label(e))}: intact, {e.n_bonds_end} of "
                f"{e.n_bonds_reference} bonds, {e.fragments_end} fragment(s){_text(note)}</li>"
            )
            continue
        for c in e.changes:
            start = (
                ABSENT if c.distance_start_angstrom is None else f"{c.distance_start_angstrom:.3f}"
            )
            rows.append(
                [
                    _text(_structure_label(e)),
                    _text(e.disposition + ("" if e.reason_code is None else f" [{e.reason_code}]")),
                    _text("–".join(c.atoms)),
                    _text(c.kind),
                    "allowed" if c.allowed_bool else '<span class="fail">changed</span>',
                    start,
                    f"{c.distance_end_angstrom:.3f}",
                ]
            )
    changed = _table(
        [
            "Structure",
            "Disposition",
            "Bond",
            "Kind",
            "Change",
            "Start distance / Å",
            "End distance / Å",
        ],
        rows,
    )
    identity = [
        [
            _text(_structure_label(e)),
            _text(e.disposition + ("" if e.reason_code is None else f" [{e.reason_code}]")),
            _text(e.chemistry.reason_code or "same chemistry"),
            _text(_chemistry_text(e.chemistry).removeprefix(", ")),
        ]
        for e in entries
        if e.chemistry is not None
    ]
    chemistry = (
        "<h3>Structure identity</h3>"
        + _table(["Structure", "Disposition", "Identity", "Moved H and metal contacts"], identity)
        if identity
        else ""
    )
    return (
        "<h2>Topology</h2>"
        f"{changed if rows else '<p>No structure changed its covalent topology.</p>'}"
        f"<h3>Intact structures</h3><ul>{''.join(intact) or '<li>none</li>'}</ul>"
        f"{chemistry}"
    )


def _conformer_view(sets: Sequence[ConformerSet], labels: dict[str, str]) -> str:
    """Return the conformer view: one table per species and level.

    The free energies are quasi-RRHO (Grimme 2012), so the section and each table cite it. A set
    the run did not record weights for says so and lists only its members' dispositions. A set
    that states its sampler (v0.10.0) adds the columns ``Sampler`` and ``Fallback reason``; a
    document written before has none and renders as it did.
    """
    parts = [
        "<h2>Conformers</h2>"
        f"<p>Relative free energies and Boltzmann weights are quasi-RRHO ({GRIMME_2012}).</p>"
    ]
    for c in sets:
        title = f"{labels.get(c.species_id, c.species_id)}, level {c.level_id}"
        if not c.weights_recorded_bool:
            caption = f"{title}: weights not recorded (the run predates stored ensembles)."
        else:
            caption = f"{title}, {c.temperature_k:g} K (quasi-RRHO, {GRIMME_2012})"
        rows = [
            [
                ABSENT if m.member_index is None else str(m.member_index),
                ABSENT if m.g_rel_kcal_mol is None else f"{m.g_rel_kcal_mol:.2f}",
                ABSENT if m.boltzmann_weight is None else f"{m.boltzmann_weight:.4f}",
                _text(m.disposition),
            ]
            for m in c.members
        ]
        header = ["Member", "G_rel / kcal mol-1", "Boltzmann weight", "Disposition"]
        if c.sampler_used is not None:
            header += ["Sampler", "Fallback reason"]
            reason = c.sampler_fallback_reason
            sampler = [_text(c.sampler_used), ABSENT if reason is None else _text(reason)]
            rows = [row + sampler for row in rows]
        parts.append(f"<h3>{_text(caption)}</h3>" + _table(header, rows))
    return "".join(parts)


def _mode_sources(run_data: RunData) -> list[tuple[str, str, FrequencyCompleted, str]]:
    """Return ``(structure, note, frequency row, candidate id)`` for the mode table.

    One row per species and level (the lowest member's minimum) and per candidate unit (its
    lowest-G transition-state member). A species whose conformer set recorded weights has its row
    named by the set's lowest member, ``ConformerMember.frequency_id``, which the exporter chose
    by the member's recorded ``frequency_key`` (T15); nothing is paired by order or position. A
    species of a record that stored no weights shows its first kept endpoint row, labelled
    "weights not recorded", where a transition state lists it as an endpoint.
    """
    frequencies = {f.frequency_id: f for f in run_data.frequencies}
    labels = {s.species_id: s.label for s in run_data.species}
    anchors: dict[str, str] = {}
    for cand in run_data.candidates:
        for frequency_id in cand.endpoint_frequency_ids:
            anchors.setdefault(frequency_id, cand.candidate_id)
    out: list[tuple[str, str, FrequencyCompleted, str]] = []
    recorded: set[str] = set()
    for c in run_data.conformers or []:
        if not c.weights_recorded_bool:
            continue
        recorded.add(c.species_id)
        for m in c.members:
            entry = frequencies.get(m.frequency_id or "")
            if isinstance(entry, FrequencyCompleted):
                label = f"{labels.get(c.species_id, c.species_id)}, {c.level_id}, minimum"
                out.append((label, "lowest member", entry, anchors.get(entry.frequency_id, "")))
    kept: dict[str, tuple[FrequencyCompleted, str]] = {}
    for cand in run_data.candidates:
        for d in cand.endpoint_dispositions:
            entry = frequencies.get(d.frequency_id)
            if d.kind == "kept" and isinstance(entry, FrequencyCompleted):
                kept.setdefault(entry.species_id, (entry, cand.candidate_id))
    for species_id in sorted(kept):
        if species_id not in recorded:
            entry, candidate_id = kept[species_id]
            label = f"{labels.get(species_id, species_id)}, minimum"
            out.append((label, "weights not recorded; first kept row shown", entry, candidate_id))
    for cand in run_data.candidates:
        ts = [m for m in cand.members if m.frequency_id in frequencies]
        if not ts:
            continue
        best = pick(ts, g=lambda m: m.gibbs_free_energy_hartree, index=lambda m: m.member_index)
        entry = frequencies[best.frequency_id or ""]
        if isinstance(entry, FrequencyCompleted):
            label = f"{cand.candidate_id}, pathway {cand.pathway}, transition state"
            out.append((label, f"lowest-G member {best.member_index}", entry, cand.candidate_id))
    return out


def _mode_table(run_data: RunData) -> str:
    """Return the frequency mode table: index, frequency, imaginary yes/no and an animation link.

    Only the lowest member of each species and the chosen transition states appear. Modes are
    numbered from 1 in ascending frequency. Only an imaginary mode has an animation (the existing
    viewer in the candidate's section, ``eta-view.js``); no spectrum is drawn and no intensity is
    shown.
    """
    parts = ["<h2>Frequency modes</h2>"]
    for index, (structure, note, entry, candidate_id) in enumerate(_mode_sources(run_data)):
        # the case section links to a table by its position; without a case there is no link
        anchor = "" if run_data.case is None else f' id="view-modes-{index}"'
        link = f'<a href="{_text(_anchor(candidate_id))}">animate</a>' if candidate_id else ABSENT
        rows = [
            [
                str(i),
                f"{f:.1f}",
                "yes" if f < -entry.imag_tol_cm1 else "no",
                link if f < -entry.imag_tol_cm1 else ABSENT,
            ]
            for i, f in enumerate(entry.frequencies_cm1, start=1)
        ]
        parts.append(
            f"<h3{anchor}>{_text(structure)} ({_text(note)}; {entry.n_imaginary} imaginary)</h3>"
            + _table(["Mode", "Frequency / cm-1", "Imaginary", "Animation"], rows)
        )
    if len(parts) == 1:
        parts.append("<p>No frequency rows to list.</p>")
    return "".join(parts)


def _views_section(run_data: RunData) -> str:
    """Return the topology, conformer and mode tables the document holds data for (v0.9.0)."""
    if run_data.topology is None and run_data.conformers is None:
        return ""  # a v0.7.0 or v0.8.0 document renders byte-equal to what it did
    labels = {s.species_id: s.label for s in run_data.species}
    parts = []
    if run_data.topology is not None:
        topology = _topology_view(run_data.topology)
        if run_data.case is not None:
            topology = f'<div id="view-topology">{topology}</div>'
        parts.append(topology)
    if run_data.conformers is not None:
        parts.append(_conformer_view(run_data.conformers, labels))
    if run_data.candidates and _mode_sources(run_data):
        parts.append(_mode_table(run_data))
    return f'<div class="eta-views-static">{"".join(parts)}</div>\n' if parts else ""


def _node_links(run_data: RunData, node_id: str) -> list[str]:
    """Return links to the views the document holds for one network node, and no others."""
    units = [c for c in run_data.candidates if c.node_id == node_id]
    links = [
        f'<a href="{_text(_anchor(candidate_id))}">structure</a>'
        for candidate_id in dict.fromkeys(c.candidate_id for c in units)
    ]
    # the mode tables exist exactly when _views_section writes them
    shown = run_data.topology is not None or run_data.conformers is not None
    if shown and run_data.candidates:
        ts_frequencies = {i for c in units for i in c.frequency_ids}
        for index, (_, _, entry, _) in enumerate(_mode_sources(run_data)):
            # a species id is its node id, or names the node (``_plan_species``)
            species = entry.species_id
            if (
                entry.frequency_id in ts_frequencies
                or species == node_id
                or species.startswith(f"{node_id}.")
                or f"@{node_id}." in species
            ):
                links.append(f'<a href="#view-modes-{index}">frequencies</a>')
    if any(e.node_id == node_id for e in run_data.topology or []):
        links.append('<a href="#view-topology">topology</a>')
    return links


def _case_quantity(row: CaseRow) -> str:
    """Return the quantity cell: the row, and for a free energy its citation (SR-6)."""
    text = _text(f"{row.id}: {row.quantity} ({row.engine_scope})")
    if row.quantity.startswith(("dG", "ddG")):
        text += f"<br><small>quasi-RRHO free energy, {_text(GRIMME_2012)}</small>"
    return text


def _case_value(row: CaseRow) -> str:
    """Return eta's value, saying in words when a signed selectivity favours the minor TS."""
    if row.eta_value_kcal_mol is None:
        return ABSENT
    text = f"{row.eta_value_kcal_mol:.2f} kcal/mol"
    if row.quantity.startswith("dd") and row.eta_value_kcal_mol < 0:
        text += "<br>eta favours the minor TS"
    return text


def _case_gate(row: CaseRow) -> str:
    """Return the gate cell; a window is on eta's value and bounds its reproducibility only."""
    if row.gate_kind is None:
        return "none (reported)"
    if row.window_kcal_mol is None:
        return _text(row.gate_kind)
    low, high = row.window_kcal_mol
    return _text(
        f"window [{low:g}, {high:g}] kcal/mol on eta's value: "
        "UMA reproducibility at the paper's structures"
    )


def _case_verdict(row: CaseRow) -> str:
    text = row.verdict if row.code is None else f"{row.verdict} [{row.code}]"
    if "value_moved_over_margin" in row.flags:
        text += f" [FLAG: moved over its {row.margin_kcal_mol:g} kcal/mol margin]"
    if row.verdict in ("pass", "fail"):
        return f'<span class="{row.verdict}">{_text(text)}</span>'
    return _text(text)


def _case_section(run_data: RunData) -> str:
    """Return the "Case study" section (v0.10.1, R17), or nothing without a case."""
    case: CaseView | None = run_data.case
    if case is None:
        return ""
    rows = []
    for row in case.rows:
        views = [
            f"{_text(node_id)}: {', '.join(links)}"
            for node_id in row.node_ids
            if (links := _node_links(run_data, node_id))
        ]
        delta = ABSENT if row.delta_kcal_mol is None else f"{row.delta_kcal_mol:+.2f} kcal/mol"
        rows.append(
            [
                _case_quantity(row),
                _case_value(row),
                _text(f"{row.literature_value} {row.literature_unit.replace('_', '/')}"),
                delta,
                _text(row.value_class),
                _text(row.locator),
                _case_gate(row),
                _case_verdict(row),
                "<br>".join(views) or ABSENT,
            ]
        )
    headers = [
        "Quantity",
        "eta value",
        "Literature value",
        "eta − literature",
        "Class",
        "Locator",
        "Gate",
        "Verdict",
        "Views",
    ]
    citations = "".join(f"<li>{_text(c.citation)} DOI {_text(c.doi)}</li>" for c in case.citations)
    return (
        f'<section id="case"><h2>Case study</h2><p>{_text(case.title)} '
        f"({_text(case.case_id)})</p>{_table(headers, rows)}"
        f"<h3>Citations</h3><ul>{citations}</ul>"
        f"<h3>Licence</h3><p>{_text(case.licence_note)}</p></section>\n"
    )


def _index_html(run_data: RunData, data: bytes) -> bytes:
    provenance = run_data.provenance
    network_script = () if run_data.network is None else ("assets/cytoscape.min.js",)
    scripts = ("assets/3Dmol-min.js", *network_script, "assets/eta-view.js")
    page = (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        f'<meta http-equiv="Content-Security-Policy" content="{CONTENT_SECURITY_POLICY}">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>eta-rxncat review bundle</title>\n<style>{_STYLE}</style>\n</head>\n<body>\n"
        "<h1>eta-rxncat review bundle</h1>\n"
        f"<p>eta {_text(provenance.eta_version)}, store "
        f"{_text(provenance.store_file_name)}, run-data schema "
        f"{run_data.schema_version}</p>\n"
        f"{_index_table(run_data)}\n"
        f"{_case_section(run_data)}"
        f"{_network_section(run_data)}"
        f"{_views_section(run_data)}"
        f"{_candidate_sections(run_data)}\n"
        # The canonical bytes escape <, > and &, so they cannot end this element.
        f'<script type="application/json" id="run-data">{data.decode("ascii")}</script>\n'
        + "".join(f'<script src="{src}"></script>\n' for src in scripts)
        + "</body>\n</html>\n"
    )
    return page.encode("utf-8")


def write_review_bundle(run_data: RunData, out_dir: str | Path) -> Path:
    """Write the review bundle of ``run_data`` into ``out_dir`` and return that directory.

    The bundle is ``index.html``, ``run_data.json``, ``assets/`` and ``MANIFEST.sha256`` (one
    ``<sha256>  <path>`` line per other file, sorted by path, as ``sha256sum -c`` reads it).

    Args:
        run_data: The document to render.
        out_dir: A directory that does not exist yet, or is empty.

    Raises:
        BundleError: ``out_dir`` is a file or a directory with something in it.
        OSError: The files cannot be written.
    """
    out = Path(out_dir)
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise BundleError(f"the output directory is not empty: {out}")
    data = canonical_run_data_json(run_data)
    assets = BUNDLE_ASSETS if run_data.network is None else (*BUNDLE_ASSETS, *NETWORK_ASSETS)
    files = {
        "index.html": _index_html(run_data, data),
        "run_data.json": data,
        **{f"assets/{name}": (ASSETS_PATH / name).read_bytes() for name in assets},
    }
    manifest = "".join(
        f"{hashlib.sha256(content).hexdigest()}  {name}\n"
        for name, content in sorted(files.items())
    )
    (out / "assets").mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (out / name).write_bytes(content)
    (out / "MANIFEST.sha256").write_bytes(manifest.encode("ascii"))
    return out
