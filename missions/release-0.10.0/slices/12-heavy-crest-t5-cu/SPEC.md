---
id: OPR.0.10.0.12
slice: 12-heavy-crest-t5-cu
mission: release-0.10.0
status: active
stage: wip
verified: "2026-12-04 against scaffold (hyper_scope slice create)"
created: "2026-12-04"
intent: "Size every CREST heavy job by a CPU measurement of CREST's wall and memory within the 3960 s ceiling, then run Tier 5 and the located Cu TS on UMA with sampler: crest beside the openconf results plus one reported loose-pucker search on proline_N, append one CREST block per TS template to the Phase 3 row, and hand the candidates to the operator with a sha256 manifest."
depends_on: [OPR.0.10.0.11, OPR.0.10.0.5, OPR.0.10.0.9, OPR.0.10.0.6, OPR.0.10.0.13]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: null
parent: null
hacf_touches: ["tests/e2e/data/e2e9/**", "tests/e2e/data/openconf_cu/**", tests/e2e/loose_pucker_diagnostic.py, tests/e2e/acceptance_record_v0100.py, "tests/unit/**", "tests/candidate_outputs/v0.10.0/**", "docs/prd/v0.10.0/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0027]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: CREST heavy runs on UMA (Tier 5, the Cu TS, the loose-pucker diagnostic)

## Intent

Run CREST as the TS sampler on UMA for Tier 5's four TS templates and the located Cu TS, beside slice
05's and slice 09's openconf results, plus one reported loose-pucker search on proline_N. Every heavy
job is first sized by a CPU measurement of CREST's wall and memory and fits the 3960 s ceiling. Report
what CREST adds (possibly nothing), append one CREST block per TS template to slice 06's Phase 3 row,
and hand the candidates to the operator (mission R30, R31, R32; T25, T31, T33; PM15; G9; TJ CREST Q2 A,
Q3 A; lead CREST-Q9, R6-ORDER, R6-M4, R6-M5, R6-M6, R6-H2, R6-CAND; red team M-4, M-5, M-9, L-5).

Context the builder needs:
- **Start gate.** Slice 11 committed; slice 06's Phase 3 row body exists (its proof); slice 09's
  hand-back has landed. Read slice 09's proof for the located Cu UMA TS (two members, m0 and m2; the
  operator committed its candidates at `cfacbb9`) and the path of its kept store. **If slice 09's Cu UMA
  TS is not located or its run failed: the Cu CREST job does not run; stop-and-report to the lead**
  (R6-M4). Tier 5 and R31 may still run if the lead says so.
- **What to expect.** PM13 found 0 new starts on the organic TSs and 17 distinct starts on the GFN2 Cu
  TS. "No new member", "loose pucker not reproduced" and a Cu block with no new member are all
  legitimate reported results. Nothing is gated on "CREST found more".
- **Step 0 (offline, then commit, before any job).** New plan files only, so no committed `plan_sha256`
  moves:
  - `tests/e2e/data/e2e9/t5.crest.uma.plan.yaml` = the committed `t5.uma.plan.yaml` plus
    `ensemble_options.sampler: crest` and the `max_research` PM15 sets;
  - `tests/e2e/data/openconf_cu/cu_ts.crest.uma.plan.yaml` = the committed `cu_ts.uma.plan.yaml` plus
    `sampler: crest`, its `openconf_*` keys removed (`openconf_option_with_crest`), and `max_research`
    from PM15 (start at 4);
  - per-template split files (`t5.crest.<template>.uma.plan.yaml`) only if T25 needs them.
  Pin each new sha256 in `PLAN_SHA256_V0100` (`tests/unit/test_dump_stability.py`) with the measured
  16-hex prefix. The plan files are committed after PM15 sets their values, before the first heavy job.
- **PM15 (CPU, through the host line, `--ram-mb 4096` inside a `MemoryMax` scope, before any heavy
  job; T25, T31).** On each located UMA seed (Tier 5's four TS templates from slice 05's kept Tier 5 UMA
  store; the Cu TS `seed_final` from slice 09's kept Cu UMA store), run eta's CREST stage
  (`_CrestSearch` + `place_and_reset` + the post-reset check + pre-dedup) under `/usr/bin/time -v` and
  record per seed: CREST wall, peak RSS, raw count, starts kept by T32, excluded counts, eta-distinct
  starts. Then:
  - memory cap = ⌈1.25 × the largest peak RSS⌉ rounded up to 256 MiB; each UMA job's `--ram-mb` = 6144 +
    cap (never lower);
  - per job, projected wall = Σ over its templates of (CREST wall + min(eta-distinct, `max_research`) ×
    the per-sample UMA wall from slice 05's or slice 09's records) + any seed or minima work the copied
    store will not serve; timeout = 2 × projected, **≤ 3960 s** (lead R6-M5). Choose `max_research` (≥
    1) so it fits; if one Tier 5 job cannot fit at `max_research` 1, split it per template; **if no
    setting fits: stop-and-report to the lead. Do not raise the ceiling.**
  - Report the table, the cap and every timeout to the lead; **the lead confirms before the first heavy
    job.** PM15's CREST rows are scratch and never seed a heavy run's store.
- **Heavy jobs (SR-2).** Each: `python3 <hacf-host.py> job run --job <name> --rig eta-rxncat-hacf
  --ram-mb <6144 + cap> -- bash -c '<host check> && timeout <s> <command>'` with `ETA_RXNCAT_CREST`,
  `ETA_RXNCAT_CREST_MEMORY_MAX_MB=<cap>`, `TMPDIR` on disk (under the eta temp root, never `/tmp`) and
  `PYTHONFAULTHANDLER=1` set; runtime threads ≤ 8; UMA on `device: cuda` with **no `--gpu` flag**. Each
  job runs on a **copy** of its comparison store (T33): slice 05's kept Tier 5 UMA store for (1) and (3),
  slice 09's kept Cu UMA store for (2), each matched by sha and recorded; if a store is gone, a fresh
  store, and PM15 counts the seed work.
  1. Tier 5 UMA with CREST (`t5.crest.uma.plan.yaml`, or its splits).
  2. The Cu TS UMA with CREST (`cu_ts.crest.uma.plan.yaml`).
  3. R31, the loose-pucker diagnostic.
  After (1) and (2), run `ts_review` and `crest_vs_openconf` (CPU) against slice 05's Tier 5 UMA record
  and slice 09's Cu UMA record, taken from those slices' scratch outputs or proofs, never from
  candidates. A cap kill, a timeout or a `seed:crest_failed:*` stop is **stop-and-report**; never retry
  larger without a lead ruling. Exit 75 = resubmit. A host-check refusal (exit 3) is reported, not
  looped on.
- **Gated (R30):**
  - every kept CREST start's frozen atoms are byte-equal to the seed after the reset, its face is the
    seed's, and its graph is the seed's (T32);
  - each TS gate is unchanged from v0.10.0: a pass that becomes a fail is a finding for TJ, never tuned;
  - the Cu CREST run's seed equals slice 09's located seed (a cache hit on the copied store), or
    re-locates on a fresh store.
- **Reported, never gated:** CREST raw counts, kept starts, excluded counts, eta-distinct starts,
  members by origin, new distinct members after P-RFO (may be 0), walls against PM15, cache hit or miss,
  maximum drift, peak RSS, and, for the Cu TS on the UMA seed, the count of raw CREST starts that keep
  the seed's `perceive_bonds` graph before and after placement + reset (the claim lead R6-M6 moved out of
  the unit tests).
- **R31, the loose-pucker diagnostic (TJ CREST Q2 A; reported only).** `tests/e2e/loose_pucker_diagnostic.py`:
  1. Seed: proline_N `N_Anti_12`'s located UMA seed from job (1)'s store.
  2. CREST (GFN-FF) with frozen = the forming-bond atoms ∪ the face closure only (R2 parts
     1-without-core and 2; probe indices 7–12, 0-based), cached under its own key.
  3. `place_and_reset` and the post-reset check on that set (slice 11's functions, not a copy).
  4. Eta pre-dedup; classify each distinct start's pyrrolidine pucker by the **signs of the 2nd and 3rd**
     ring torsions the probe used (seed +23°/−39°; other pucker −22°/+16°; the first torsion, +2° on the
     seed, is not used); take the start with the largest heavy-atom RMSD to the seed **among the
     other-pucker starts**. None → report "not reproduced" and stop; that is not a slice failure (L-5).
  5. Pre-relax with that loose set frozen, then the plan's UMA P-RFO and the unchanged TS gates.
  6. Report: located or not; gate results; `same_chemistry` vs the seed TS; face; heavy-atom RMSD to the
     seed TS; the three ring torsions; the H4···O11 distance; the ΔG‡ difference to the seed TS (Grimme
     2012, DOI 10.1002/chem.201200497).
  It never enters the Tier 5 ensemble, the selectivity or any gate; ADR-0078 is untouched. The selection
  is unit-tested offline on slice 10's loose fixture (`641a85b5…`): 5 distinct starts, 2 in the other
  pucker, the largest at 0.51 Å heavy-atom.
- **Candidates (SR-3, ADR-0027; lead R6-CAND; slices 05/09's route).** Seats are denied on
  `tests/candidate_outputs/`. Every run writes to disk scratch. Derive the acceptance rows and the Phase
  3 blocks from scratch before the hand-over. The hand-back to the lead gives the operator: copy commands
  from scratch into `tests/candidate_outputs/v0.10.0/crest_t5.uma/`,
  `tests/candidate_outputs/v0.10.0/crest_cu_ts.uma/` and
  `tests/candidate_outputs/v0.10.0/crest_loose_pucker.uma/` (each with its `crest_vs_openconf.json` and
  `ts_review.json`); a `MANIFEST.sha256`; the candidates-only commit message. After the operator's
  commit, verify it: `git show --stat` shows only those paths and every blob's sha256 matches the
  MANIFEST. Never open or read the candidate files.
- **Acceptance record.** Copy the latest scratch accroot (slice 13's, which carries slices 05, 06, 09
  and 13's re-judged Tier 3/4 sets; replan 7)
  to this slice's scratch; add the three rows; re-run `tests/e2e/acceptance_record_v0100.py`
  fail-closed into `docs/prd/v0.10.0/ACCEPTANCE_RESULT.json`. Rows `crest_t5_uma`, `crest_cu_ts_uma`,
  `crest_loose_pucker_diagnostic` (reported). The diff may add only those rows and their `inputs`
  entries; every other row stays byte-identical. If the accroot is gone, stop and ask the lead.
- **Phase 3 (R32; lead CREST-Q9, R6-ORDER).** Append to slice 06's Phase 3 row body (write it in this
  slice's proof; the lead appends it to the row) one block per TS template (proline_N, dma_O, dma_N,
  dma_N14, the Cu TS): openconf members vs CREST members on UMA; each member's ΔG‡ (Grimme 2012 cited)
  and heavy-atom RMSD to the seed; its `ts_review` line (T16) with an empty TJ verdict; the
  Boltzmann-weighted selectivity change; CREST's raw, kept and distinct counts. R31's row sits under
  proline_N's block. The advisor's page goes to TJ after this append.
- **Audit route (M-9).** This slice's audit replays from the builder's kept stores, copied and matched
  by sha: every template reports `crest_cache_hit: true` and no CREST search runs. Keep the stores until
  the audit closes and name their paths and shas in the proof.
- **Heavy-run rules (SR-2, normative):** the command form above; the host check first inside the slot
  and blocking, counting a long-lived `crest` as heavy; `--wait-s` ≤ 3600; never lower a floor; record
  each `job run` line and exit; a background run ends with a wake to the lead (never to the builder's own
  seat); the 60% weekly usage ceiling stands (Q-T3 B).
- **Other seat rules (SR-1, SR-4…SR-7):** scrub exit 0 and placeholders; `uv run --no-sync` in the main
  checkout; index first; updater once after the last commit; named files; no push; the two footer lines,
  no co-author trailer; any ΔG/ΔG‡/ΔΔG‡ shown cites Grimme 2012; CREST cited as R33 names; clean room.

## 1. The Confidence Mandate

**Score: 9/10.**
- Every step runs code slices 10–11 built and tested; the plans differ from committed ones by one key
  (and `max_research`).
- Walls and memory are measured by PM15 before any heavy job, and the lead confirms them; anything that
  cannot fit 3960 s is stop-and-report, not a guess.
- The comparison seeds come from the kept stores, so both samplers start from the same saddle.
- Residual: CREST's result on the UMA seeds is unmeasured (that is what the slice reports), and the
  kept stores may be gone (then fresh stores, counted by PM15).

## Mini-requirements

1. PM15's table (wall, peak RSS, kept and distinct starts per seed) is recorded; the cap, `max_research`
   and every timeout (≤ 3960 s) are set from it and confirmed by the lead before the first heavy job.
2. The new CREST plan files are committed and pinned before the first heavy job; no committed plan sha
   moves.
3. Tier 5 and the Cu TS run on UMA with CREST and exit 0, with R30's gates holding; or a stop-and-report.
4. R31 is reported (located or not, or "not reproduced").
5. `crest_vs_openconf.json` and `ts_review.json` exist for both runs; the reported numbers include the
   Cu graph-kept counts on the UMA seed.
6. The candidate hand-over reaches the lead; the operator's commit is verified by sha256;
   `ACCEPTANCE_RESULT.json` gains exactly the three CREST rows.
7. The five Phase 3 CREST blocks (with R31 under proline_N) are in the proof for the lead to append to
   slice 06's row.

## 3. Implementation Plan (Task List)

- [x] `python3 .agents/scripts/hyper_codegraph.py index`; read slice 09's and slice 06's proofs; record the
      kept stores' paths and shas.
- [x] PM15 through the line; the table to the lead; wait for the confirmation.
- [x] Step 0: write and pin the CREST plan files; the R31 script and its offline selection test; five
      oracles; commit.
- [x] Job (1) Tier 5; `ts_review`, `crest_vs_openconf`.
- [x] Job (2) the Cu TS; `ts_review`, `crest_vs_openconf`.
- [x] Job (3) R31.
- [x] Acceptance rows; Phase 3 blocks; candidate hand-over; verify the operator's commit by sha256.
- [x] Records commit (named files); scrub; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** raise the 3960 s ceiling, lower a memory floor, retry larger after a cap kill, or pass
  `--gpu`.
- **DO NOT** start a heavy job before PM15 is confirmed by the lead and step 0 is committed.
- **DO NOT** run GFN2 CREST heavy jobs or Tier 1–4 CREST reruns; do not rerun slice 05's or slice 09's
  openconf runs.
- **DO NOT** edit a committed plan file, a TS gate, `constrained_core` or the frozen-atom definition;
  R31 changes no rule.
- **DO NOT** let R31's result enter the Tier 5 ensemble, the selectivity or any gate.
- **DO NOT** read, write or list `tests/candidate_outputs/`, or read `spec/archive/`; only TJ promotes.
- **DO NOT** put CREST's scratch on `/tmp`.

## Proof contract

- [ ] PM15: the commands, exits, the per-seed table, the cap, `max_research`, the timeouts and the lead's
      confirmation (requirement 1).
- [ ] Step 0: the plan files' shas and pins, the step 0 commit sha before the first job line
      (requirement 2).
- [ ] Each heavy job's `job run` line, exit, wall against PM15, store copy sha, gates, and the reported
      numbers (requirements 3, 5).
- [ ] R31's report (requirement 4).
- [ ] The candidate hand-over, the operator's commit `git show --stat`, the sha256 check, and the
      `ACCEPTANCE_RESULT.json` diff (requirement 6).
- [ ] The Phase 3 CREST blocks (requirement 7).
- [ ] The kept stores' paths and shas for the audit's replay.

## Source material

- Mission §5 R30–R32, T25, T31, T33, PM13, PM15, SR-2, SR-3, SR-4; lead rulings R6-ORDER, R6-M4, R6-M5,
  R6-M6, R6-H2, R6-CAND; replan 6 dispositions M-9, L-5.
- Slice 05 proofs (Tier 5 UMA record, walls, kept store), slice 09's proof (the located Cu UMA TS, kept
  store), slice 06's proof (the Phase 3 row body), slice 13's proof (the accroot, its Phase 3 block).
- ADR-0027, ADR-0078 and PROPOSED ADR-0087, ADR-0088.
- `tests/e2e/data/e2e9/t5.uma.plan.yaml`, `tests/e2e/data/openconf_cu/cu_ts.uma.plan.yaml`,
  `tests/e2e/acceptance_record_v0100.py`, `tests/e2e/five_tier.py`, `tests/unit/test_dump_stability.py`.

## Intent visual

N/A (TJ's page is built by the advisor from slice 06's Phase 3 row and this slice's blocks).

## Status

- compiled

## Dependencies

- OPR.0.10.0.11 (the wiring, placement, check and `crest_vs_openconf`), OPR.0.10.0.5 (Tier 5 UMA record
  and kept store), OPR.0.10.0.9 (the located Cu UMA TS and kept store), OPR.0.10.0.6 (its Phase 3 row
  body; the lead's order), OPR.0.10.0.13 (replan 7: the latest accroot, with the re-judged Tier 3/4
  sets and the seed-only companion row).
