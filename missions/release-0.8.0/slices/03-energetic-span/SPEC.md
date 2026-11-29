---
id: OPR.0.8.0.3
slice: 03-energetic-span
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Build a pure energetic-span analyzer (delta E, TDI, TDTS, sum-over-states TOF, X_TOF) under the conventions transcribed from the primary Kozuch-Shaik papers, validated on their worked examples within printed precision."
depends_on: [OPR.0.8.0.2]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_energetic_span
parent: null
hacf_touches: [src/eta_rxncat/orchestrator/energetic_span.py, "tests/unit/orchestrator/test_energetic_span*.py", "tests/unit/orchestrator/data/energetic_span/**", README.md, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Energetic span analyzer and transcribed worked examples

## Intent

Build `eta_rxncat.orchestrator.energetic_span.analyze_cycle`, a pure analyzer that computes δE,
TDI, TDTS, the sum-over-states TOF and the degrees of TOF control for one `CycleSpec`, validated on
worked examples transcribed from the primary Kozuch–Shaik papers TJ supplied (mission R12–R14, R34,
R37; G7; US-009; TJ Q-B2 A, Q-PM6 A).

Context the builder needs:
- **Sources (read, never recalled):** resolve's transcription
  `~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/pm6/PRIMARY.md` (equations verbatim with page and
  equation numbers, the worked examples, the arithmetic check `pm6/check_primary.py`, excerpts in
  `pm6/primary-excerpts/`). The PDFs are in `~/Documents/Project-Planning/ETA/`
  (`Kozuch_Shaik_2011_AccChemRes_44_101.pdf`, `Uhe_Kozuch_Shaik_2011_JComputChem_AUTOF.pdf`,
  `Kozuch_Martin_2011_ChemPhysChem_12_1413_XTOF.pdf`); open them to confirm any value you
  transcribe. They are copyrighted: never copy them into the repo, no figures, no long passages.
  The PDFs were present at compile (advisor, 03:27Z 11-28); if they are missing, **stop and tell the
  lead** — never build from a secondary text.
- **Conventions (mission R34, binding):** ΔG_r < 0 is exergonic. δG′ = ΔG_r for every (T, I) pair
  where the TS **follows** the intermediate in the forward cycle, else 0 — assigned by cycle
  position, never by a bare index test (ACR eq 6–7 prints `i > j` with step i = I₍ᵢ₋₁₎ → Tᵢ → Iᵢ;
  JCC eq 2 prints `i ≥ j` with steps paired (Iᵢ, Tᵢ); `CycleSpec` order is JCC's I₀, T₀, I₁, T₁, …).
  δE = T_TDTS − I_TDI if the TDTS follows the TDI, else T_TDTS − I_TDI + ΔG_r (ACR eq 9, JCC eq 5).
  TOF_span = (k_BT/h)·exp(−δE/RT). X_TOF for TSs and intermediates per ACR eq 12 / JCC eqs 3a–3b;
  each set sums to 1 (ACR p. 105, JCC p. 980). Kozuch & Martin is used only for its eq 16 check.
- **Numerics (F22):** pure `math`, no numpy. TOF_sos in log space:
  `log TOF = log(k_BT/h) + log(expm1(−ΔG_r/RT)) − logsumexp(terms)`; no clamping; a non-finite
  result refuses. Constants (k_B, h, R) from `eta_rxncat.thermo` (ADR-0026); check the names there.
- **Inputs:** `analyze_cycle(spec: CycleSpec, g_hartree_by_node: Mapping[str, float], *,
  temperature_k, thermo_config) -> EnergeticSpanResult` (both models from core, slice 02). G_state
  (R37) = G(node) + Σ countₖ·G(free speciesₖ) at the energy level, each G already carrying its own
  standard-state correction once; G relative to I₀ in kcal/mol. Mass balance (R13): each state's
  element multiset and total charge equals I₀'s, else `refused_reason =
  composition_mismatch:<cycle>:<state>` — the composition data (symbols, charge per node) come in
  through a small typed argument you define (e.g. `composition_by_node`), never inferred from G.
  `missing_state:<node>` when a G is absent; `not_exergonic` when ΔG_r ≥ 0 (no TOF, reported).
  Off-cycle sinks (R14): nodes passed as sinks below I₀ add `off_cycle_sink_below_tdi:<node>` to
  `notes_codes`. Every code matches RunData `Code` (no `/`).
- **Transcribed inputs** in `tests/unit/orchestrator/data/energetic_span/` as JSON (one file per
  example: states in cycle order with G and units as printed, ΔG_r, T, the published outputs with
  their printed precision, the page/table/figure) plus `SOURCES.md` (full citation, DOI, what was
  taken, page refs, `(to check)` marks). Examples (mission R34): (1) JCC Table 3 (8 steps; T = 323 K
  assumed from Table 1, marked `(to check)`); (2) JCC Tables 1–2 (5 steps, 323 K, ΔG_r −6.5,
  TOF 530 h⁻¹, X_TOF 2 dp); (3) ACR Figure 1 n = 6 (TDTS **before** TDI; figure labels; E+ZPE;
  298.15 K `(to check)`); (4) Singh & Sunoj JPCA 2019 Table 1 path A δE 15.5 (TDI 2, TDTS [2-3]‡) as
  a δE cross-check, naming and excluding its two SI S2 entries that contradict its own equations.
  These are TJ's Phase 3 confirmation items (slice 16 lists them).
- **Tolerance rule (measured, mission R34):** for each printed output the test computes the
  analyzer's output range over inputs perturbed by ± half their last printed digit and passes if the
  printed value ± half its own last digit overlaps that range. No hand-picked tolerance.
- **Identity tests:** a one-step cycle against its analytic form; a constructed TDTS-before-TDI cycle
  (labelled "constructed") where one term dominates: `ln TOF_sos → ln TOF_span` within 1e-6
  relative; the same cycle written in ACR numbering and in JCC numbering gives equal results; cycle
  rotation (restarting at another intermediate) leaves δE and TOF unchanged; ΣX_TOF = 1 per set
  within 1e-12; finite output for |ΔG_r| from 1e-6 to 100 kcal/mol; DV-04 (the starter's `1 −
  exp(−ΔG_r/RT)` then `max(…, 0)` gives 0 for an exergonic cycle; eta's is positive on the same
  input) and DV-05 (no `min(x, 500)` clamp) on the constructed cycle; one test per refusal code.
- **Citations (R49):** the four papers are in README References from slice 01; the module docstring
  and `SOURCES.md` cite them by DOI.
- **Ledger:** `eta_rxncat_energetic_span` (slice 01) ≤ 1500.
- **Seat rules (every slice):**
  - Set `TMPDIR=/home/tjmustard/.cache/eta-rxncat-tmp` (never /tmp). Run every framework script with
    `python3`.
  - Task 1 is `python3 .agents/scripts/hyper_codegraph.py index`, which must print `index: ok`.
  - Run `hypergraph_updater.py --from-diff <Start> --apply` **once** after the commit, re-indexing
    first. A rerun needs `git restore spec/compiled/architecture.yml` first and a disclosure.
  - Never edit `spec/compiled/architecture.yml` by hand. Never read `spec/archive/` or
    `tests/candidate_outputs/` (slices 14–16 write candidates there; they never read other seats'
    candidates).
  - The ruff format oracle is only
    `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`.
  - Commit under this machine's git identity, ending with exactly
    `Agentic-Assistant: OpenRig (Claude Code harness) · model <model-id>` and
    `Agentic-Framework: HACF v<version> (OpenRig)`, the version read from
    `.agents/hacf-manifest.json` at commit time. No co-author trailer, never `--no-verify`.
  - Stage named files only. No push, tag or promote. Never touch `missions/release-0.7.1/`, older
    missions or `PRDs/`. Plain literal `rm -f` only, and never `rm -rf` on a computed path.
  - Ledger caps (mission R21): a description word in a node above 1700 chars is compressed for
    first, with the before and after counts in the proof. `apply-review` refuses over 2000.
  - Citations (mission R49): a paper this slice relies on for a number, equation or oracle that is
    not yet in README `### References` is added in this slice, and `tests/unit/test_references.py`
    stays green (from slice 01 on).
- **Clean room (hard rule):** never open, clone, fetch or search Eta_Scripts or nMAP. Read no
  TS-optimizer or conformer-search source (the installed `geometric` package, Sella, pysisyphus).
  geomeTRIC runs only as a black box through eta's own wrapper, making only the calls eta makes
  today (ADR-0024).
- **Licence:** no new Python or JS dependency (Cytoscape.js 3.35.0 is a vendored output asset, slice
  12); the core stays MIT/BSD.

## 1. The Confidence Mandate

**Score: 9/10.** The conventions were settled from the primary papers at resolve, with a stdlib
arithmetic check that reproduces the printed values within label rounding. Residual: two assumed
temperatures (marked `(to check)`, TJ confirms at Phase 3) and ACR Figure 1's label rounding, which
the tolerance rule absorbs by construction.

## Mini-requirements

1. `analyze_cycle` returns an `EnergeticSpanResult` with δE, TDI, TDTS, `tdts_before_tdi_bool`,
   TOF_span, TOF_sos and X_TOF per state, computed under the R34 conventions.
2. Every transcribed example passes under the tolerance rule; the inputs and `SOURCES.md` cite page
   and table.
3. Each identity test passes, including TDTS-before-TDI, both numberings and rotation.
4. Each refusal code has a test; every code matches RunData `Code`.
5. The module imports no numpy, engine or store code; the default suite is green.

## 3. Implementation Plan (Task List)

- [x] Index. Confirm the PDFs are present (else stop and report).
- [x] Transcribe the four examples from PRIMARY.md, checking each value against the PDF; write the
  JSON inputs and `SOURCES.md`.
- [x] `orchestrator/energetic_span.py`.
- [x] Example tests with the tolerance rule; identity and refusal tests.
- [ ] Required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** write any formula or number from memory; every one traces to a page in PRIMARY.md or
  the PDF.
- **DO NOT** assign δG′ by index comparison alone, or clamp an exponent.
- **DO NOT** commit a PDF, a figure, or a passage longer than a short equation.
- **DO NOT** import numpy or any engine/store module.

## Proof contract

- [ ] The example test results with each printed value, the computed range and the verdict
  (requirements 1–2).
- [ ] The identity and refusal test ids (requirements 3–4).
- [ ] An import check of the module and the required checks exit 0 (requirement 5).

## Source material

- Mission R12–R14, R34, R37, DV-03…DV-06; `~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/pm6/`;
  the three PDFs; Singh & Sunoj, J. Phys. Chem. A 2019 (local copy under
  `~/Documents/Project-Planning/ETA/v0.10-papers/`).

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.8.0.2 (`CycleSpec`, `EnergeticSpanResult`).
