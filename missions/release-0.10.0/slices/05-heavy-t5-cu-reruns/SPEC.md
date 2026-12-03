---
id: OPR.0.10.0.5
slice: 05-heavy-t5-cu-reruns
mission: release-0.10.0
status: active
stage: wip
verified: "2026-12-03 against scaffold (hyper_scope slice create)"
created: "2026-12-03"
intent: "Run Tier 5 on GFN2 then UMA with the proline_N row sent to the lead at once, then re-locate the Cu TS on GFN2 and UMA and compute the Cu minimum on UMA, committing each candidate set alone with its tier delta, walls and acceptance rows."
depends_on: [OPR.0.10.0.4, OPR.0.10.0.8]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: null
parent: null
hacf_touches: ["tests/candidate_outputs/v0.10.0/**", tests/e2e/acceptance_record_v0100.py, "tests/e2e/data/openconf_cu/**", "docs/prd/v0.10.0/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Heavy run 1 — Tier 5 with the proline_N check, the Cu TS re-location and the Cu minimum

## Intent

Run, through the shared host line, Tier 5 on GFN2 then UMA (reporting the proline_N row to the lead as
soon as it exists), then the Cu TS re-location and ensemble on GFN2 then UMA (PM4b), then the Cu minimum
relaxed downhill from the UMA TS (R14b), committing each candidate set alone with its
`tier_delta.json`, walls and acceptance rows (mission R15 (1)–(3), R16, R17, part of R18; G5; US-2,
US-3; TJ Q-O4 B, Q-O6 C, Q-R1 B, Q-T2 B, Q-T3 B; lead rulings H-D, M-e, M-f).

Context the builder needs:
- **Order (R15).** (1) `t5` GFN2, then `t5` UMA (the five-tier harness, every TS node); (2) `cu_ts` GFN2,
  then `cu_ts` UMA; (3) the Cu minimum recipe on UMA from the UMA-located TS, then its openconf species
  search on UMA. Every command runs its plan's `openconf_max_out` as slice 04/PM5 left it and PM5's
  `timeout` (mission NOTES; the walls count openconf's second seeded search, mission T19). Nothing is
  descoped (TJ Q-T3 B). The Cu TS plans carry TJ's named forming bonds (mission T15), and R14b's
  reactant side is the end where H79–C81 is longer.
- **Acceptance record (mission R15).** Write `tests/e2e/acceptance_record_v0100.py` (as v0.9.0's
  `acceptance_record_v090.py`), producing `docs/prd/v0.10.0/ACCEPTANCE_RESULT.json` fail-closed with
  this slice's rows; slice 06 extends it. Derive the acceptance rows and this slice's Phase 3 row part
  from your own scratch outputs **before** each candidates-only commit (SR-3).
- **proline_N (R17, H-D).** From the Tier 5 records on UMA and GFN2: (a) `openconf:` samples; (b)
  **distinct, unmerged** `openconf:` members that pass the unchanged gates on the seed's face; (b′) the
  merged count, separately; (c) whether the proline O/N gap becomes computable; (d) slice 03's PM1
  per-preset counts; (e) (replan 2, mission R22/T20, TJ Q-C10 B) (b) and (b′) each split by
  `identity_rule` (`exact` / `h_relabel`), and every exclusion's closed identity reason, per engine.
  Slice 08's rule can only admit samples. A relabelled duplicate merges (b′); a distinct relabelled
  sample counts in (b). `ACCEPTANCE_RESULT.json` row `proline_n_openconf` = `handled` iff (b) ≥ 1 on
  UMA (unchanged; (e) is reported beside it). Send the row to the lead the moment UMA Tier 5 finishes
  (before the Cu runs), by queue.
- **Gates (R16).** Each Tier 5 row exactly as v0.9.0 defines it on the new default; a pass that becomes a
  fail is a finding for TJ, never a tuned window. The Cu TS must re-locate on UMA with one imaginary mode
  and pass the TS gates; else stop and report (PM4b). The Cu minimum: 0 imaginary modes and the
  graph check of R14b; else stop and report.
- **Reported:** every v0.9.0 → v0.10.0 change in `tier_delta.json`, walls per command and node, member
  counts by origin, `sampler_used`, TS ensemble sizes per template (Q-T2 B: expect 1–5), the Cu TS
  frozen atoms per atom with reasons, the Cu ensemble, `dedup_capped` / `provisional` if they occur.
- **Candidates (SR-3, ADR-0027).** Each run's candidate directory committed alone (`git show --stat`
  checked); never read other candidates; only TJ promotes. Write this slice's part of the Phase 3 row
  body (Tier 5 deltas, proline_N, the Cu TS and Cu minimum candidates) into the slice proof; slice 06
  assembles the one TJ row.
- **TS confirm/reject lines (mission R13b/T16, TJ Q-C8 A).** After each of the four runs `t5` GFN2,
  `t5` UMA, `cu_ts` GFN2 and `cu_ts` UMA, and before that run's candidates commit, run slice 04's
  `ts_review` step on the run's record and store (CPU only, no new heavy job). Its `ts_review.json` and
  per-TS `<ts_id>.xyz` / `<ts_id>.mode.json` go into that run's candidate directory and are committed
  with it. Keep each run's store until its `ts_review` has run. Copy every row (id, imaginary frequency,
  the pair distances, the file paths, empty TJ verdict) into this slice's Phase 3 part in the proof:
  slice 06 takes them from there, never from candidates. A `mode_unavailable` row is reported as it
  stands.
- **Heavy-run rules (SR-2, normative):**
  `python3 <hacf-host.py> job run --job <name> --rig eta-rxncat-hacf --ram-mb <N> -- bash -c
  '<host check> && timeout <s> <command>'`. UMA `--ram-mb 6144`; GFN2 `--ram-mb 4096` inside
  `systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0`. **No `--gpu` flag (lead ruling
  M-e): UMA runs on `device: cuda` as the plans say; the in-slot host check does the GPU check.** The
  host check runs first inside the slot and blocks; a refusal is reported, not looped. Exit 75 =
  resubmit, never a verdict; `--wait-s` ≤ 3600. A cap kill or timeout is stop-and-report; never lower a
  floor or retry larger. `TMPDIR` on disk, `PYTHONFAULTHANDLER=1` for UMA, `ETA_RXNCAT_XTB` set. Record
  each `job run` line and exit. A background run ends with a wake to the lead. The 60% weekly usage
  ceiling stands (Q-T3 B): if the meter forces a pause mid-slice, the running job finishes, no new job
  starts, and the builder asks the lead.
- **Other seat rules (mission §5 SR-1, SR-4…SR-7):** scrub exit 0 and placeholders; determinism; `uv run
  --no-sync` in the main checkout; index first; updater once after the last commit; named files; no
  push; the two footer lines, no co-author trailer; any ΔG/ΔG‡/ΔΔG‡ shown cites Grimme 2012
  (10.1002/chem.201200497); the Cu TS cites no paper; clean room.

## 1. The Confidence Mandate

**Score: 9/10.** The harness, plans and recipe exist and are offline-proven by slices 04 and earlier;
the run order puts the decisive and cheapest runs first. Residual: walls with openconf members (PM5
budgets them), and the Cu TS on eta's engines (a stop-and-report, by design).

## Mini-requirements

1. Tier 5 runs on GFN2 and UMA with every row evaluated and `tier_delta.json` written; the
   `proline_n_openconf` row reaches the lead before the Cu runs.
2. The Cu TS re-locates on UMA (one imaginary mode, gates pass) and on GFN2 (reported), with frozen
   atoms and ensemble recorded.
3. The Cu minimum is computed on UMA by R14b (0 imaginary modes, graph check) and searched by openconf.
4. Every candidate set is committed alone; walls and job lines are in the proof.
5. Every gated TS of the Tier 5 and Cu TS runs has a `ts_review` row and xyz/mode files in its
   candidate directory, and the rows are in this slice's Phase 3 part of the proof (TJ Q-C8 A).

## 3. Implementation Plan (Task List)

- [ ] `python3 .agents/scripts/hyper_codegraph.py index`; read PM5's `openconf_max_out` from NOTES.
- [ ] `t5` GFN2 → commit candidates; `t5` UMA → commit candidates; proline_N row to the lead.
- [ ] `cu_ts` GFN2 → commit; `cu_ts` UMA → commit (stop-and-report on a failed re-location).
- [ ] Cu minimum on UMA → commit (stop-and-report on a failed check).
- [ ] `ts_review` after each Tier 5 and Cu TS run, before its candidates commit (CPU only).
- [ ] Acceptance rows; this slice's Phase 3 row part in the proof, with the TS confirm/reject rows.
- [ ] Required checks; scrub; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** pass `--gpu`, lower a floor, retry larger after a cap kill, or run outside the host line.
- **DO NOT** tune a window, gate or preset to turn a fail into a pass.
- **DO NOT** promote, read other candidates, or read `spec/archive/`.
- **DO NOT** run Tiers 1–4 (slice 06).

## Proof contract

- [ ] Tier 5 job lines, exits, walls, `tier_delta.json` per engine (requirement 1).
- [ ] The `proline_n_openconf` row with (a), (b), (b′), (c), (d), (e) and when it was sent (requirement 1).
- [ ] Cu TS re-location records on both engines, frozen atoms, ensemble (requirement 2).
- [ ] Cu minimum record, frequencies, graph check, openconf search (requirement 3).
- [ ] `git show --stat` of each candidate commit (requirement 4).
- [ ] The `ts_review` rows per run (Tier 5 × 2, Cu TS × 2) in the Phase 3 part (requirement 5).

## Source material

- Mission §5 R13b, R14, R14b, R15–R18, T15, T16, T19, PM4b, PM5; TJ Q-C8; `tests/e2e/five_tier.py`; `tests/e2e/data/e2e9/t5.*`;
  `tests/e2e/data/openconf_cu/`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.0.4 (plans, recipe, delta step, PM5) and everything before it, including OPR.0.10.0.8
  (replan 2: the H-relabel identity rule these reruns use). Slice 06 runs after this
  slice's runs finish; this slice's audit may run in parallel with 06.
