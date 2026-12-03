---
id: OPR.0.10.0.2
slice: 02-minima-openconf-default
mission: release-0.10.0
status: active
stage: wip
verified: "2026-12-03 against scaffold (hyper_scope slice create)"
created: "2026-12-03"
intent: "Make openconf the dump-stable minima default with ETKDG as a keyed option whose stage options stay v0.9.0's, a recorded automatic ETKDG fallback for organic species, and sampler_used in every record, the bundle and the summary."
depends_on: [OPR.0.10.0.1]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: null
parent: null
hacf_touches: ["src/eta_rxncat/conformers/**", src/eta_rxncat/orchestrator/species.py, src/eta_rxncat/orchestrator/reporting.py, src/eta_rxncat/core/run_plan_models.py, "src/eta_rxncat/review/**", "tests/unit/**", "tests/integration/**", tests/e2e/test_e2e5_tier1_dimethoxybutadiene.py, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: openconf-only minima default, recorded ETKDG fallback and `sampler_used`

## Intent

Make openconf the minima default (TJ Q-N2 B) with dump-stable flat keys and the keyed `diene_v1`
torsion supplement that restores s-cis dienes (TJ Q-T1b A), keep ETKDG as the keyed
`sampler: etkdg` option with v0.9.0's exact stage options, fall back to ETKDG automatically and
recorded for organic species when openconf fails (TJ Q-R2), and make every conformer record, the
bundle and the summary state which sampler ran (mission R4, R4c, R5, R6, R10b, T1–T4, T7; G3; US-6,
US-7; red team H-1, H-2, H-C, M-a, M-b, L-6).

Context the builder needs:
- **Keys (R4).** `ConformerOptions` (`conformers/options.py`) gains `sampler: Literal["openconf",
  "etkdg"] = "openconf"`, `openconf_preset = "ensemble"`, `openconf_max_out`, `openconf_pool_max`,
  `openconf_n_steps`, `openconf_energy_window_kcal_mol` (None = the preset's),
  `openconf_torsion_supplement = "diene_v1"` (below). Each omitted from every
  dump at its default. Validation: `openconf_option_with_etkdg`, `openconf_seed_not_positive`,
  `openconf_max_out_exceeds_pool`.
- **Stage options (M-a).** `as_stage_options()` today returns every field (`options.py:33-35`). New
  rule: `sampler` never appears; the ETKDG path returns exactly v0.9.0's dict (test: byte-equal to a
  literal of v0.9.0's); the openconf path returns v0.9.0's dict ∪ the effective `openconf_*` values
  (the supplement included) ∪ `openconf_torsion_supplement_sha256` ∪ `openconf_version` (rdkit is
  already keyed at `species.py:654`).
- **Pool (R5).** `openconf`: seeds first (never removed), openconf members (`origin="openconf"`), eta's
  pre-dedup; ETKDG not run. `etkdg`: v0.9.0 exactly. Stage key (L-6): `species.py:658` picks the first
  `etkdg` member; under `openconf` it picks the first `openconf` member (the named code change).
- **`sampler_used` (R4c, H-C).** `SpeciesConformerRecord` (`core/run_plan_models.py`) and the
  `conformer_search` payload gain `sampler_used` (`etkdg` | `openconf` | `etkdg_fallback`) and
  `sampler_fallback_reason`, omitted when None. New results always set `sampler_used`; a loaded record
  without it reads as `etkdg` (test on a committed v0.9.0 fixture). RunData v1 conformer section +
  JSON schema (additive, ADR-0049); the bundle conformer view shows both; `eta-rxncat summary` gains a
  `samplers` table (`plan_sha256,node_id,level_id,kind,sampler_used,sampler_fallback_reason`) and the
  `summary.json` key. Existing CSV tables unchanged.
- **Fallback (R10b, T7).** Trigger codes only (T7's closed list). Organic species (no atom with Z in
  21–30, 39–48, 57–80, 89–112): v0.9.0's two-pass ETKDG with the same options, `etkdg_fallback` +
  reason. Metal-containing: the node fails `openconf_failed:<code>`. `openconf_version_mismatch` and
  validation codes never trigger it.
- **Dump stability (R4, H-1).** New unit test: every committed plan and fixture (YAML and JSON) under
  `tests/fixtures/` and `tests/e2e/data/` re-dumps byte-equal (slice 03 extends it to TS options).
- **Diene torsion supplement (mission R5a, T14; TJ Q-T1b A "A: Restore via supplement (Rec)").** In
  `conformers/openconf_sampler.py`: `DIENE_V1` = `openconf.TorsionLibrary()` (public; default rules)
  with the rule named `crystalff_205` (SMARTS `[CX3H2:1]=[CX3:2]!@;-[CX3:3]=[C:4]`) replaced by an
  `openconf.TorsionRule` with the same SMARTS and name, `angles_deg=[180.0, 40.0, -40.0]`,
  `weights=[1.0, 1.0, 1.0]`; every other rule unchanged and in order. No rule of that name and SMARTS →
  `openconf_torsion_supplement_mismatch`. sha256 over the canonical JSON of the replacement rule. New key
  `openconf_torsion_supplement: Literal["diene_v1","none"] = "diene_v1"` (omitted at default; refused
  with `sampler: etkdg`); passed through `torsion_library=` of both adapter calls; keyed on the openconf
  path with its sha256; recorded as `torsion_supplement` + `torsion_supplement_sha256` beside
  `sampler_used`. No fork, no vendoring, no private import.
  - **Tests (PM10's measured numbers, seed 42, one thread):** `C=C(/C=C/OC)OC` and butadiene give ≥ 1
    s-cis member (|φ(0-1-2-3)| < 90°) with `diene_v1` and 0 with `none` (PM10: `ensemble` 8/10 vs 0/2,
    `rapid` 4/5 vs 0/5); exact counts recorded in the proof under both numpy forks; `etkdg` still > 0;
    the mismatch guard fires on a library without the rule.
  - **Coverage audit:** for every Tier 1–5 species, record which torsion rule each conjugated rotor
    matches (`TorsionLibrary.match_rotor`), so the docs can say what `diene_v1` does and does not cover
    (mission R5a).
  - Tier 1's both-classes gate is restored on the openconf default (mission R13); an upstream openconf
    issue is TJ's later call (mission Polish list), not this slice.
- **PM7 (minima).** Run the CPU suite after the flip (host line, `--ram-mb 4096`); classify each
  failure: (a) tests ETKDG itself → `sampler: etkdg`; (b) a historical per-release E2E record →
  `sampler: etkdg` test-side; (c) default behaviour → re-pin, listed for TJ's Phase 3 row. The table
  goes in the proof.
- **Seat rules (mission §5 Slice rules SR-1…SR-7 are normative):** SR-1 scrub exit 0, placeholders,
  clean commit messages; SR-2 no heavy runs, CPU suite via the host line with the in-slot check, exit 75
  = resubmit; SR-3 never read `spec/archive/` or `tests/candidate_outputs/`; SR-4 seed ≥ 1 under
  openconf, one thread, both numpy forks for float pins; SR-5 `uv run --no-sync`, index first, updater
  once, Write/Edit, named files, no push, the two footer lines, no co-author trailer; SR-6 citations
  verified; SR-7 clean room.

## 1. The Confidence Mandate

**Score: 9/10.** The insertion points are located at `2f7b09c` (`options.py:33`, `species.py:654,
658`), the dump-omission precedent exists (`_omit_default_rings`), TJ's Q-N2 B / Q-R2 / Q-T1b A fix
the behaviour, and PM10 measured the supplement through openconf's public API. Residual: PM7's re-pin
count is unknown until the suite runs.

## Mini-requirements

1. A plan without new keys runs openconf for minima; every committed plan and fixture re-dumps byte-equal.
2. `sampler: etkdg` produces v0.9.0's stage options byte for byte; `sampler` is never keyed.
3. Every conformer record, the RunData conformer section, the bundle view and the summary `samplers`
   table state the sampler; a loaded v0.9.0 record reads `etkdg`.
4. An openconf failure on an organic species falls back to ETKDG and records the reason; on a metal
   species the node fails `openconf_failed:<code>`.
5. `diene_v1` recovers s-cis on Tier 1's species and butadiene (0 without it), is recorded by name and
   sha256 in every openconf result, and its guard fires on a mismatched library; the coverage audit is
   recorded; the CPU suite is green with PM7's classified re-pins.

## 3. Implementation Plan (Task List)

- [ ] `python3 .agents/scripts/hyper_codegraph.py index`.
- [ ] Options keys, validation codes, serializer omission, stage-option rule + tests.
- [ ] Pool under `openconf`; stage-key change at `species.py:658`; fake-engine species tests.
- [ ] `sampler_used` in records, payload, RunData + schema, bundle view, summary table.
- [ ] Fallback path + tests (organic falls back; metal fails clearly).
- [ ] `DIENE_V1` supplement, key, guard, recording; s-cis recovery tests; coverage audit.
- [ ] Byte-equality test.
- [ ] PM7: CPU suite, classify, re-pin, table in the proof.
- [ ] Required checks; scrub; commit named files; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** key `sampler` in stage options or change ETKDG-path stage options.
- **DO NOT** fall back silently, for a metal-containing input, or on a code outside T7's list.
- **DO NOT** change existing summary CSV columns; add the `samplers` table only.
- **DO NOT** touch the TS path (slice 03) or add `perceived_graph` (slice 04).
- **DO NOT** re-pin a test without classifying it in the PM7 table.

## Proof contract

- [ ] The byte-equality test output and file count (requirement 1).
- [ ] ETKDG stage options vs the v0.9.0 literal (requirement 2).
- [ ] A fake-engine run's record, RunData section, bundle view and `samplers.csv` showing
      `sampler_used`; the legacy-load test (requirement 3).
- [ ] Fallback and metal-failure tests (requirement 4).
- [ ] The s-cis test and the PM7 table with every re-pin's class (requirement 5).

## Source material

- Mission §5 R4–R6, R10b, T1–T4, T7, PM10; ADR-0025 (proposed supersede), ADR-0041 (exception
  widened), ADR-0049; `conformers/options.py`, `conformers/generate.py`, `orchestrator/species.py`,
  `orchestrator/reporting.py`, `review/run_data.py`.

## Intent visual

N/A (non-visual slice; the bundle view gains two table columns).

## Status

- compiled

## Dependencies

- OPR.0.10.0.1 (the adapter). Independent of OPR.0.10.0.3; one may build while the other is audited.
