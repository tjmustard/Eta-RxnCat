---
id: OPR.0.10.4.6
slice: 06-ensemble-e2e-phase3
mission: release-0.10.4
status: active
stage: wip
verified: "2026-12-06 against scaffold (hyper_scope slice create)"
created: "2026-12-06"
intent: "Run the Ru, NHC and CPA CREST ensemble plans through the host line one job per case, write each member's start-to-end record before any junit, re-check every kept member's identity offline, apply ADR-0094's stop rule to every searched Ru member (Q-I3 B), measure each case's GFN-FF-to-UMA re-ranking against the 6.72 basis, commit the candidates alone, and write TJ's one Phase 3 body."
depends_on: [OPR.0.10.4.9, OPR.0.10.4.12, OPR.0.10.4.13, OPR.0.10.4.14, OPR.0.10.4.15]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: audit_failed
node_id: eta_rxncat_integration
parent: null
hacf_touches: ["tests/candidate_outputs/v0.10.4/**", "docs/prd/v0.10.4/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Heavy ensemble E2E, the offline checks, and TJ's one Phase 3 batch (the record slice for part 2)

## Intent

Run the three CREST ensemble plans (Ru, CPA, NHC) through the host line, one job per case. Read each member's start → end record before any junit, then:
- re-check every kept member's identity offline with an independent script;
- apply ADR-0094's stop rule to every searched Ru member (TJ Q-I3 B);
- measure each case's GFN-FF→UMA re-ranking against the 6.72 basis (TJ Q-I8 A, T7).

Commit the candidates alone, and write the version's one Phase 3 body for TJ: structures first, three values side by side, member lists to confirm or reject, the window and coverage records. Mission R23–R26; G3; RT-09 and RT-10; ADR-0027. Heavy.

**Read "Resuming after the NHC history purge" at the end first** (replan 12-08, TJ's Q-L1 and NHC (i)). It amends the NHC job, the NHC before job, the NHC identity record, the candidates, the bundles, the Phase 3 body and Q-I3, and it says how to translate every commit sha in this SPEC. Then read "Resuming CPA and NHC after slice 14" (replan 12-09; TJ b and A), which governs CPA and NHC from there, and "Rerunning CPA after slice 15" (replan 12-09; TJ C), which governs CPA after that.

**Context the builder needs:**

- **Jobs (SR-2).** One job per case. `ETA_RXNCAT_CREST` set to the CREST 3.0.2 binary, `ETA_RXNCAT_CREST_TIMEOUT_S=3600` and `ETA_RXNCAT_CREST_MEMORY_MAX_MB=256` (lead 12-06; T4), `ETA_RXNCAT_XTB` set (the GFN2 single-point refine), `PYTHONFAULTHANDLER=1`, `TMPDIR` on disk.
  - Command: `ETA_RXNCAT_ACCEPTANCE=1 timeout --signal=ABRT --kill-after=30 <T> uv run --no-sync pytest tests/e2e/test_case_studies.py -m e2e -k "<case> and ensemble" -v -rs -p no:cacheprovider --basetemp=<scratch>/<job>-basetemp --junitxml=<scratch>/<job>-junit.xml` (slice 05's parametrization), under `/usr/bin/time -v`.
  - Line: `python3 <rig spec>/bin/hacf-host.py job run --job v0104-s06-<case>-ens --rig eta-rxncat-hacf --ram-mb <N> -- bash -c '<host check> && <command>'`, no `--gpu`.

  | Case | `--ram-mb` | Projection (recompute from slice 04/05 numbers; write it in the proof) | `<T>` = 2 × projection |
  |---|---|---|---|
  | Ru | 7936 (M-4 job peak 6,798 MiB + 1 GiB) | CREST 2 × ~1,000 s + 20 member searches × ~170 s (measured 66–530 s) + int4atrans openconf (~9 opt + Hessian) ~1,600 s + seed work 768 s ≈ 7,800 s | ≈ 15,600 s |
  | NHC | 7936 (6,798 + 1 GiB) | CREST 2 × ~750 s + 20 × ~360 s (unmeasured: the draft's estimate) + minima (11 + 7) × ~120 s + 1,031 s ≈ 11,900 s | ≈ 23,800 s |
  | CPA | 7936 (amended 12-07: the pairing's pre-dedup no longer dominates; slice 08 measures its cost on CPA's block. A slice 08 CPA peak above 6,912 MiB is stop-and-report before this job) | CREST 2 × ~400 s + pre-dedup 2 × (slice 08's measured wall) + 20 × ~180 s + 498 s | 2 × that |
  | NHC **before** (dedup) | 7936 | as NHC | as NHC |

  - Order: Ru, then the Ru dedup replay (a Ru before job only if the replay calls for one; see below), NHC, NHC before, CPA. One at a time.
  - A peak above the reservation, a timeout, a cap kill or an OOM is stop-and-report. Exit 75 or 3 means re-submit (3 also wakes the lead). A background chain ends with a wake to the lead.
  - **A CREST timeout inside a run is a recorded node outcome, not a re-run reason** (resolve saw one Ru CREST run time out at 1500 s and finish in 988 s on a rerun; the plan cap is now 3600 s).
- **The order (v0.10.2's slip).**
  1. After each job, read only its exit, wall and peak RSS.
  2. Then, from a copy of the kept store, write per TS node a timestamped start → end record:
     - CREST conformers;
     - exclusions by reason (`frozen_drift` with the drifts, `identity_changed:*`, `clash`);
     - distinct starts, starts searched, `max_research_reached`;
     - per member: `sampling_energy_rel_kcal_mol`, identity verdict, face, forming distance, reaction overlap, threshold, highest non-reaction overlap, ν, G, whether it is in the window, whether it is kept.

     Per minimum: pool, survivors, members.
  3. Only then read the junit, the summary and the comparison.
- **Offline checks (each an independent scratch script, recorded with its sha256, command and exit):**
  1. **Identity re-check (mission §3.7 of the draft; R24).** Apply `identity_check` (and, independently, `same_chemistry` with the mission R1 pair filtering re-implemented in the script) to every kept member's final geometry from the store and from the bundle. Expect **0 failures**; a failure is stop-and-report (it means the in-run check was bypassed).
  2. **Q-I3 B (T5).** For Ru TS_cis and TS_trans, every **searched** member (kept or not, at every gated level): reaction overlap ≥ 0.40 and highest non-reaction overlap ≤ 0.32 (threshold 0.35; ADR-0094 item 2, CANON). A break is stop-and-report, with every number. CPA and NHC use the global 0.50 and set no per-TS threshold, so the rule does not apply to them (TJ's reading, recorded at Phase A).
     - **The measured Ru break is ruled: TJ Q-I3-R, 12-08 15:06Z, "B: report with a note"** (T14). It supersedes the lead's 14:12Z withhold ruling.
       - The break: 6 excluded TS_cis UMA members, highest non-reaction overlap 0.334–0.338 > 0.32.
       - **The Ru ensemble rows are reported** in the acceptance records and the verdict, with the 6-row Q-I3 table beside them and this note: "the old rule's positive-mode margin flagged 6 excluded TS_cis members on one wrong-face saddle at ν ≈ −495 cm⁻¹, which the face check had already excluded; TJ replaces the rule in v0.11.0."
       - For v0.10.4 only, this relaxes ADR-0094 item 2's "kept or not" wording on TJ's word. Record it in the proof, the ledger description and the Phase 3 body. **Do not edit the ADR.**
       - Ru candidates may be committed (CC BY).
       - A break in any other member or TS is still stop-and-report.
  3. **Window basis (T7, Q-I8).** For each case's TS nodes, by resolve's M-7 method:
     - xtb 6.8.0 `--gfnff --opt` with `$fix` on the node's frozen set, run on the seed and on every searched start;
     - each start's relative energy vs the seed, against its member's UMA G vs the seed;
     - re-ranking = ΔG(UMA) − ΔE(GFN-FF).

     The per-case largest |re-ranking| goes to `docs/prd/v0.10.4/measurements/window_gap.json`, committed with the script's sha (GFN-FF jobs through the line at `--ram-mb 4096`, MemoryMax 3G).
     - **A case gap above 6.72 kcal/mol is stop-and-report** (TJ Q-I8: its window changes only on TJ's word).
     - Resolve's Ru basis, for comparison: TS_cis +6.72/+6.72/+6.60, TS_trans +5.94/+5.59/+6.25; the excluded openconf start was +103 at GFN-FF.
- **Stop-and-report** (R25; lesson d; never re-tune, never re-run for a better number):
  - an ensemble row fails where its single-conformer row passed;
  - a gated value moves by more than its margin vs the shipped value (CPA 1.5 kcal/mol; sign rows: a flip);
  - a kept member fails the re-check;
  - a Q-I3 break;
  - a gated node with ≤ 1 kept member (RT-10);
  - a case gap > 6.72;
  - a sampler failure on a metal (int4atrans openconf);
  - a timeout, cap kill or OOM;
  - **(dedup, amended 12-07):**
    - any `in_gap` merge, meaning a displacement above the lower end of 0.507 Å (TJ Q-RT3; D = 0.781 Å, Q-D6 A; amended 12-08, TJ b′: the lower end under the rotor rule, ADR-0098 decision 8);
    - an after pathway G more than RT ln 2 above the before's;
    - a before job that fails where the after passes, or the reverse, for a reason other than dedup;
    - CPA's replayed old and new dedups keeping different starts.

  Each goes to the lead with the numbers. A singleton-class event is recorded and shown, not a stop.

  Under Q-I6 A an ensemble row that fails its gate does **not** block the release. It is reported, and the verdict states it plainly.
- **Candidates (SR-3).** `tests/candidate_outputs/v0.10.4/<case>.uma-ens/` with `ts_review/`, junit `hostname` replaced, committed **alone**, verified by sha. Make one bundle per case with the case page, the identity panel and the coverage/window panel, and verify each manifest. Acceptance records go to `docs/prd/v0.10.4/ensemble/`, with the ensemble block recording verdicts: `tests/e2e/acceptance_record_case.py --case <case> --version 0.10.4 --plans uma-ens --bundle-plan uma-ens` (slice 05's R20a).
- **The deferred identity records (amended by the lead's ruling, 12-07 ~03:15Z).**
  - Slice 03 wrote Ru's identity record. CPA's and NHC's were **deferred, not waived**, because the recorder could not read slice 03's layout (slice 05 R20a fixes it).
  - Write them from slice 03's **committed** candidates, with **no re-run**, to `docs/prd/v0.10.4/identity/ACCEPTANCE_RESULT.<case>.json`:
    - CPA: `--plans uma`;
    - NHC: `--plans uma-gate`;
    - each with `--bundle-plan <that id>` if slice 03's proof puts the case's bundle in `<case>.<id>/review/`, else without it. Take the bundle location from slice 03's proof, not by reading the candidate directory.
  - **The manifest changed after slice 03 ran (amended by the lead's ruling, 12-07 ~12:20Z).**
    - **Hazard.** The recorder requires each `case_comparison.json`'s `case_sha256` to equal the current `case.yaml`'s sha (`comparison_rows`, `tests/e2e/acceptance_record_case.py` ~168). Slice 05 changed all three `case.yaml` files (R19/R20: plan `uma-ens` and the `K..e` rows). So slice 03's committed comparisons are refused with "the comparison is of another case manifest".
    - **A re-compare alone is not enough.** Resolve probed this offline (12-07; `compare_case` with no summaries on the current manifests; no engine, no candidates read). It adds every un-run `K..e` row as `missing`/`plan_run_missing` (CPA K1e, K2e; NHC K1e; Ru K1e–K6e). With no ensemble selected, the recorder refuses rows outside the run plans' set.
    - **Route: slice 05's recorder change R20c** (lead ruling, 12-07 ~12:25Z, both parts; built in slice 05's fix round; recorded in the mission NOTES):
      - the recorder skips the rows of un-run plans (`superseded`, `gate_rerun`, `ensemble`) when no ensemble is selected;
      - an optional `--rederived-from <committed candidates root>` makes the record state the re-derivation.

      Before starting, confirm R20c is in the tree (the flag in `--help`, and its tests). If it is not, stop and report. Use the flag name as built if the fix round named it differently.
    - **Steps, CPU only, no engine, in slice 06's scratch (`<scratch>/identity-root/`):**
      1. Copy slice 03's committed dirs for the plan (`<case>.uma/` for CPA, `<case>.uma-gate/` for NHC) by the paths slice 03's proof names (`missions/release-0.10.4/slices/03-identity-e2e/proof/01-execute.md`, candidates commit `b8880ad`). Check each copied file's sha256 against `git ls-tree`/`git cat-file` blob ids of that commit, not by reading the candidate directory. Copy the bundle to where `--bundle-plan` (or the root `review/`) expects it.
      2. Re-derive the comparison: `uv run --no-sync eta-rxncat case compare` with the current `tests/e2e/data/cases/<case>/case.yaml` and the copied `summary/summary.json`. Write it to `case_comparison.json` and `comparison.csv` in the copied dir, replacing the committed pair in scratch only. Record the command and exit; exit 1 is expected only if a row the record judges fails.
      3. Record: `uv run --no-sync python tests/e2e/acceptance_record_case.py --case <case> --version 0.10.4 --plans <uma|uma-gate> [--bundle-plan <id>] --rederived-from tests/candidate_outputs/v0.10.4 <scratch>/identity-root docs/prd/v0.10.4/identity/ACCEPTANCE_RESULT.<case>.json`.
    - **How the record says so.** Each re-derived plan key carries `comparison_rederived` with:
      - the committed `case_comparison.json` sha256 and the `case_sha256` it was of (slice 03's manifest);
      - the `summary_sha256s` it read, which must equal the committed `summary.json`'s sha256, or the recorder refuses;
      - the current `case_sha256`;
      - the reason ("case.yaml changed after the run: v0.10.4 slice 05 R19/R20").

      The proof shows the committed and re-derived rows side by side. The judged rows must have the same values and verdicts; a difference is stop-and-report.
  - The recorder is fail-closed. A refusal is stop-and-report to the lead, with its message; never edit a committed candidate to make it pass.
  - Ru's record stays as slice 03 committed it (written before slice 05 changed the manifest). It is **not rewritten**. If it ever must be, the same route applies.
  - **The mission's push gate is unchanged:** all three identity records (Ru, CPA, NHC) exist before release.
- **Dedup before/after (amended 12-07; ADR-0098, slices 08–09).** The **after** is this slice's own ensemble jobs, run on slice 09's code with the ADR CANON. The **before** is the code at slice 09's Start sha (ADR-0096 heavy-only for NHC, ADR-0083 heavy-only for Ru). TJ already approved the ADR on slice 08's offline before/after; these are the real runs.
  - **NHC: a real before job** (`v0104-s06-nhc-ens-before`). Slice 08 showed that the searched starts change. Under the rotor rule (slice 11, TJ b′) NHC TS5RR keeps 51 on the stored block, against 45 heavy-only; it was 76 without the rule.
    - Run it in a throwaway worktree at slice 09's Start sha, with `<main>/.venv/bin/python -m pytest` and `PYTHONPATH=<worktree>/src`. **Never run `uv` in a worktree.**
    - Use the same plan, env, `--ram-mb` and timeout as NHC's after job.
    - Point it at a **fresh store root** and record that root's path. A shared store can serve entries keyed before slice 09's `dedup.rule: 2`.
    - Remove the worktree by its literal path afterwards.
  - **Ru: an offline replay first.** In the slice-09-Start worktree's code, with no engine, replay the old pre-dedup on the **after** run's stored CREST block. The block is a store stage (`ts_ensemble.py` ~702-714); the run record carries its key (slice 09).
    - If the replay keeps the same starts the after searched, the before's starts are those. Record the replay as Ru's before.
    - Otherwise run a real Ru before job (`v0104-s06-ru-ens-before`, ≈ 7,800 s) the same way as NHC's.
  - **CPA: no before job.** Today's all-H automorphism dedup is under the cap. Replay it offline on CPA's stored block and show that the two dedups keep the same distinct starts (17 = 17 on resolve's block). A difference is stop-and-report.
  - **Per TS (NHC TS5RR/TS5SS; Ru TS_cis/TS_trans), before vs after,** from the records and an offline script on store copies (sha256 recorded). The header shows the D each run recorded: 0.781 Å (TJ Q-D6 A). Any other recorded value is stop-and-report. The header also lists the free-rotor H left out and any refused rotor with its reason, as recorded (ADR-0098 decision 8, amended 12-08).
    - CREST conformers, distinct starts, starts searched, members kept;
    - every pre-dedup and ensemble merge, with RMSD, largest displacement, the moved atom, `displacement_margin`, `in_gap` and (ensemble) ΔG;
    - the merges that differ only in a non-equivalent H;
    - ADR-0044's > 0.05 kcal/mol flags. These are the merges an energy gate at 0.05 kcal/mol would have refused. The page says so in one sentence and counts them per site (amended 12-07, for v0.10.5's pre-filter question). At the sampler pre-dedup, which has no ADR-0044 ΔG, the page gives each merge's CREST energy difference if the block records one, and otherwise says that it does not;
    - every singleton-class (guard) event, with its pair, distance and RT ln k bound;
    - pathway G per TS, NHC ΔΔG(RR − SS), and the barrier against the minima;
    - the largest merged group n and RT ln n (298.15 K);
    - dedup runtime and peak memory, with dedup's share of the job's wall time as a percentage (amended 12-07: v0.10.5's scaling line applies only above about 10 %);
    - the released value beside each. The released Ru TS_cis (v0.10.3) is seeds-only and does not move; the ensemble values are new numbers, not a change to a released one.
  - **Oracle comparison on the real runs (TJ's DO 12-07 ~13:00Z).** This uses slice 08's harness, its `oracle` marker and its pinned binaries (spyrmsd; iRMSD and molalign by env var, CLI only). It is evidence, not a gate.
    - **Inputs:** every after-run ensemble's pre-dedup and ensemble pairs, taken offline from store copies. Heavy runs go through the line.
    - **Per set (NHC, Ru) and per oracle:**
      - RMSD agreement and disagreement;
      - merge/keep agreement and disagreement;
      - every disagreement, with its cause as far as outputs show;
      - each case an oracle cannot run (metals, size, crash).
    - A crash is recorded and skipped, never debugged.
    - **Stop rule:** if an oracle cannot be run usefully on these sets, stop and report to the lead with the evidence. Never work around it by reading code.
- **Phase 3 body (R26).** `docs/prd/v0.10.4/PHASE3_BODY.md`, from this slice's own scratch outputs and slice 03's. TJ sees structures on a page first; the advisor builds the page from this body. Contents:
  1. Slice 03's identity panel: NHC TS5RR `h_move`, the Ru GFN2 int4atrans exclusion with the H79 distances, both Ru GFN2 TSs' `last_frame_identity`, the Ru TS_cis metal contacts.
     - **The Ru GFN2 last frames come from slice 03, not a re-run** (lead ruling, 12-07 ~03:20Z). Slice 03's candidates were exported before slice 05's R20b, so their bundle lacks the field. Their source is slice 03's run record (`ts_units[*].ensemble.last_frame_identity`), as tabulated in `missions/release-0.10.4/slices/03-identity-e2e/proof/01-execute.md` under "Ru GFN2 last_frame_identity": TS_cis (`mode_lost`) and TS_trans (`max_steps`), each `h_count_differs` with H79 moved N75 → Ru0.
     - The Phase 3 body cites them **in section 1, in a "Ru GFN2 last frames" table**. It names that proof file and heading as the source and says the slice 03 page predates the export fix.
     - Slice 06's own bundles (built after R20b) show any new failed TS's last frame on the page directly.
  2. Per gated row (Ru K1/K2/K5, CPA K1/K2, NHC K1): shipped, v0.10.4 re-run and ensemble values, each verdict, members behind the ensemble value, `lowest_is_seed_bool`, and the page flags.
  3. For every gated TS: its member list (ν, reaction overlap vs threshold, highest non-reaction overlap, metal contacts, `h_move`, re-ranking, G, in/out of the window), with a confirm/reject per member (Q-C8).
  4. The window records (8.7 = 6.72 + 2) and the measured gap per case; coverage per node; the drift refusals.
  5. Promotion options A/B/C as v0.10.3's.
  6. **Dedup before/after (amended 12-07):**
     - the per-TS table above;
     - NHC TS5RR's kept starts against 45 under ADR-0096, shown prominently (TJ). Slice 11's stored-block figure is 45 → 51, not 76;
     - the merges that differ only in a non-equivalent H, with structures;
     - the singleton-class events;
     - D = 0.781 Å (TJ, Q-D6 A, kept by b′) with both ends under the rotor rule (0.507 and 1.026 Å) and the frame construction (slices 10 and 11); the rotor rule in one sentence; slice 08's B and B_H;
     - the oracle agreement/disagreement table on the real runs, beside slice 08's;
     - slice 09's regression inventory summary;
     - one plain sentence on released numbers.

  Every ΔG cites Grimme 2012 (SR-6). Nothing is promoted by a seat.
- **Ledger.** Node `eta_rxncat_integration`. `architecture.yml` is not in touches.
- **Seat rules.** Mission §5 SR-1…SR-8 are normative.

## 1. The Confidence Mandate

**Score: 9/10.**
- Every component ran on these structures before compile: CREST on all three cases (M-1, M-6), eight UMA member searches on Ru with RSS (M-4), the pre-dedup (M-6, chunked in slice 04), and the level gap (M-7).
- The walls are projections from measured parts.

Residual: NHC member searches have never run sampled (wall unknown, ~6 min estimated). It has a stated stop rule. CPA's pre-dedup is now the pairing (slice 08 measures it in seconds).

## Mini-requirements

1. **Three ensemble jobs through the line,** each with line, exit, wall and peak RSS recorded; no peak above its reservation.
2. **Start → end records,** written before the junit reads, per TS node and minimum.
3. **Offline checks:** 0 identity re-check failures; the Q-I3 check on Ru (pass, or a stop-and-report with numbers); the per-case window gap file (≤ 6.72, or a stop-and-report).
4. **Candidates** committed alone, verified by sha; bundles with the coverage/window panel; acceptance records with the ensemble block.
4a. **CPA's and NHC's identity records** written from slice 03's committed candidates (no re-run, fail-closed), with the comparison re-derived against the current manifest and stated as such (`comparison_rederived`, summary matched by sha), so all three identity records exist.
5. **The Phase 3 body** with sections 1–6, three columns per gated row, and confirm/reject per member.
6. **The dedup before/after:**
   - the NHC before job;
   - the Ru replay (a Ru before job if the replay calls for one);
   - the CPA replay check;
   - the per-TS before/after table, with no `in_gap` merge or a stop-and-report;
   - the oracle table on the real runs (evidence, not a gate).

## 3. Implementation Plan (Task List)

- [ ] Index. Set progress to `executing`. Sweep the host. Compute the three projections and timeouts from slice 04/05 numbers.
- [ ] Ru job → records → reads → Ru replay (and a Ru before job only if the replay calls for one); NHC job → records → reads → NHC before job (worktree, fresh store); CPA job → records → reads → CPA replay check.
- [ ] The three offline checks (GFN-FF jobs through the line).
- [ ] The deferred CPA and NHC identity records (from slice 03's committed candidates; comparison re-derived in scratch against the current manifest; no engine, CPU only).
- [ ] Candidates (alone), bundles, acceptance records, the Phase 3 body, the proof.
- [ ] Commit the records/body/proof; run the updater once. Hand back to the lead for TJ's batch.

## 4. The Negative Space (Constraints)

- **DO NOT** change src, a plan, the 8.7 window, the 0.50 drift ceiling, 0.35/0.40/0.32, or any gate. This slice only runs, checks and records.
- **DO NOT** open any iRMSD or molalign file other than through `--help` and program output, and **DO NOT** debug an oracle crash. **DO NOT** gate on an oracle.
- **DO NOT** re-run a plan for a better number, raise a reservation without the lead, or run two heavy jobs at once.
- **DO NOT** promote, and **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`. No `--gpu`, syncing `uv run`, or `--wait-s` above 3600.
- **DO NOT** report a CREST or openconf energy as a chemistry result. On the page they are labelled sampling-level provenance.

## Proof contract

- [ ] Each job's `job run` line, exit, wall, peak RSS, projection and timeout; the host-check evidence.
- [ ] The start → end records' paths, timestamps and sha256s, written before the junit read times.
- [ ] Offline checks: scripts' sha256, commands, exits; identity 0/N; the Q-I3 table for every searched Ru member; the window gap per case vs 6.72.
- [ ] The three-column table for every gated row; candidate shas; bundle manifests; acceptance exits (ensemble and the two identity records, each with its command line); the Phase 3 body path.
- [ ] Dedup before/after (amended 12-07):
  - the before job's worktree sha, store root and `job run` line;
  - the Ru and CPA replay scripts' sha256, commands and exits;
  - the per-TS table;
  - `in_gap` count (0, or a stop-and-report);
  - the singleton-class events;
  - the oracle run's commands, exits and binary sha256s;
  - the agreement table;
  - any crash recorded and skipped.
- [ ] ruff check, the ruff format oracle, mypy, full pytest (CPU, through the line) and the scrub, each with its command and exit.

## Source material

- The mission SPEC (§5 R23–R26, T4, T5, T7, the dispositions, the resolve measurements); ADR-0044, ADR-0087, ADR-0094 (CANON); slice 03's proof.
- `tests/e2e/{test_case_studies,case_ts_review,acceptance_record_case}.py`; the three case directories; resolve's M-7 method (mission "Resolve measurements").

## Intent visual

N/A (non-visual slice; the page is the advisor's, from this body).

## Status

- compiled

## Resuming Ru after slice 12 (replan, 12-08)

- **What stopped.** Ru's job `v0104-s06-ru-ens` ran 7,799 s and wrote its record. The `--out` export then raised, so the job exited 1. The cause is a product defect, fixed by slice 12: the gate-level (refined) CREST ensembles carry no CREST block of their own, and the export required one. The record itself is truthful and does not change.
- **Ru is re-exported, not re-run.** No full re-run (~7,800 s) is needed.
  - **Source:** the job's kept `scheduler_run.json` (sha256 `c2b62e83…`) and store (`e27c70a8…`), in `<home>/.cache/eta-rxncat-tmp/s06/ru-after-copy/`. Work on a copy.
  - **With slice 12's code, run its item 5 chain:**
    - export → `run_data.json`;
    - the bundle;
    - `eta-rxncat summary`;
    - `eta-rxncat case compare`.

    Record each command, its exit, and the script's sha256.
  - **Condition.** This route holds only if `git diff --name-only 3499742 <slice 12 commit> -- src/` lists nothing outside `src/eta_rxncat/review/`. If it lists anything else, Ru re-runs in full at the R23 line.
- **What Ru's acceptance record and proof attest.**
  - The computation is job `v0104-s06-ru-ens`'s (code at `3499742`): its line, wall and peak RSS as recorded (exit 1, export defect). Its `scheduler_run.json` is byte-identical.
  - Only the export, bundle, summary and compare ran at slice 12's commit.
  - The proof states this in one sentence beside Ru's job row. The candidates carry the job's junit as written (red), with that sentence.
- **Order.** Ru's start → end records were already written (11:46:42Z) before any junit read, so the order rule holds. Next come the Ru reads, the Ru replay, and then NHC and CPA as planned. NHC and CPA run on slice 12's code; they hit the same path, so their jobs need the fix.

## Resuming after the NHC history purge (replan 12-08; TJ Q-L1 "c: purge history" + Plan B, NHC (i), Q-I3-R B, memory 15:50Z)

This section governs wherever it differs from the text above.

- **Precondition.** The lead has cut the working repo over to the rewritten history (`<home>/.cache/eta-rxncat-tmp/nhc-purge/REPORT.md` §5), and slice 13 (`13-nhc-si-outside-repo`) is audited. Slice 06 resumes on the rewritten branch.
- **Every commit sha in this SPEC predates the cutover** (`3499742`, `0b472df`, `b8880ad`, `9cb76da`, `6688523` and others). Translate each one through `docs/history-rewrite-2026-12-08.md` (slice 13) before using it in a git command, and record both forms in the proof.
  - Examples from the dry run: `0b472df` → `a8513add8c1c4ec75de292a0a4c946238e4e9a30`; `b8880ad` → `2317c42f36ec523f04bc8d2c73b35cf6dc60c022`.
  - If the doc's value differs from these, the doc wins.
  - File sha256s (`c2b62e83…`, `e27c70a8…`) are not commits and do not change.
  - The Ru re-export condition becomes `git diff --name-only <new 3499742> <new slice 12 commit> -- src/`.
- **The NHC SI is outside the repo** (T9). Every NHC job and offline step sets `ETA_RXNCAT_SI_DIR` to the user's SI directory.
  - The host-check chain also runs `sha256sum -c` of `tests/e2e/data/cases/nhc-michael-wang2020/si.sha256` inside `$ETA_RXNCAT_SI_DIR/nhc-michael-wang2020/` and blocks the command on failure.
  - **A skipped NHC E2E is a failed job, not a pass:** the job's junit must show `test_the_case_ensemble_plan[nhc-michael-wang2020.uma-ens]` run, not skipped. A skip is stop-and-report (the same silent-skip trap as an unset `ETA_RXNCAT_XTB`).
- **NHC before job** (`v0104-s06-nhc-ens-before`). Its worktree is at the translated slice-09 Start sha (`a8513add…` in the dry run), not `0b472df`.
  - That code predates slice 13's resolver, and the rewritten tree has no NHC SI files. Copy the four SI xyz files and the built graph from `$ETA_RXNCAT_SI_DIR/nhc-michael-wang2020/` into the throwaway worktree's case directory, sha-checked against `si.sha256`. **The worktree is never committed from.** Remove it by its literal path afterwards, as before.
  - The memory patch (below) is applied to the worktree too.
  - The worktree the lead re-points at cutover (`<home>/.cache/eta-rxncat-tmp/s06/wt-0b472df`) is used only if its HEAD is the translated sha.
- **NHC is (i): numeric only** (TJ 12-08, T16).
  - **Committed NHC files:** only numeric files under `tests/candidate_outputs/v0.10.4/nhc-michael-wang2020.uma-ens/`. These are `summary/*` (CSV and `summary.json`), `case_comparison.json`, `comparison.csv`, `ts_review.json`, `scheduler_run.json`, `tutorial_blocks.json` and the junit with `hostname` replaced.
    - **Before staging, every NHC file is scanned in scratch** with a coordinate-fingerprint scan (`nhc-purge/scan_coords.py` copied to scratch, sha256 recorded). The fingerprint is built from the SI xyz files and every geometry in the NHC after and before stores (member, seed, start and final frames).
    - A file with ≥ 3 shared triples is not committed. It is listed in the proof by name and hit count, never by content.
    - If a listed numeric file hits (for example, `scheduler_run.json` carries geometry), stop and report to the lead.
  - **Never committed for NHC:** any `ts_review/*.xyz`, `*.mode.json`, `review/` bundle, ensemble member xyz, or store.
  - **The NHC review bundle** is built in scratch, with the case page, identity panel and coverage/window panel, and its manifest verified. It is handed to the advisor by its scratch path for TJ's private page. It is never staged.
  - **NHC's ensemble acceptance record** (`docs/prd/v0.10.4/ensemble/ACCEPTANCE_RESULT.nhc-michael-wang2020.json`) is written by the recorder from the **scratch** candidate root that holds the local bundle (`--bundle-plan uma-ens`). The committed record is numeric. It must pass the same fingerprint scan before it is staged.
  - Ru and CPA are unchanged (CC BY): candidates with `ts_review/` and bundles, as above.
- **The NHC identity record (amends "The deferred identity records", step 1).**
  - The recorder needs the bundle files. With `--bundle-plan uma-gate` it refuses without `index.html`, `run_data.json` and the manifest (`acceptance_record_case.py` ~258–290). The purge removes those, and the `ts_review` geometry, from slice 03's committed `nhc-michael-wang2020.uma-gate/`.
  - So the local copy is read from the **backup bundle** (`<home>/Backups/eta-rxncat/eta-rxncat-full-20261208.bundle`, sha256 `5e962479…`): a scratch `git clone --mirror` of it with `origin` removed, from the blobs of the pre-purge `b8880ad`. This copy is used locally only.
  - The record was already written on 12-08, before the pause, from those same blobs (the 60-file copy `identity_copy.py`, exit 0, every blob id verified), and it is numeric (the purge scan: 0 hits).
    - **Keep it.** Re-verify the scratch copy's blob ids against the backup bundle's `b8880ad` tree, and the record's sha256 against the proof.
    - Re-record only if a check fails, by the same route.
    - Its sha fields cite pre-purge commits: leave them, because the history-rewrite doc maps them.
  - CPA's record is unaffected.
  - **The push gate is unchanged:** all three identity records (Ru, CPA, NHC) exist, all numeric.
- **Q-I3-R B** (T14) is in offline check 2 above. The Ru rows are reported with the 6-row table and TJ's note, and the Ru candidates are committed. Phase 3 body section 2 carries the note beside the Ru rows. Section 3 carries the 6-row table under Ru TS_cis.
- **Phase 3 body.** `docs/prd/v0.10.4/PHASE3_BODY.md` is committed and holds no NHC coordinates: it has tables and numbers only, and the fingerprint scan gives 0 hits before it is staged. NHC structures (members, the non-equivalent-H merges, the TS5RR `h_move`) are shown only on the advisor's private page, from the local NHC bundle.
- **Memory (TJ 15:50Z, T15; overrides the lead's 11:50Z tree-peak ruling).** "Fix the over-budget memory declaration (v0104-s06-nhc-ens peaked at 15.1 GB against 7.9 GB declared) before rerunning that job."
  - **What the line's tree peak measures.** `hacf-host.py` (`_tree_rss_mb`, `_rss_mb`; 1 s samples) sums each process's resident pages (`/proc/<pid>/statm`) over the job's whole tree. A page mapped by two processes is counted twice. `/usr/bin/time -v`'s maximum RSS is the largest **single** process.
  - **What the tree holds** (from the code):
    - the `eta-rxncat run` process (time -v: Ru 5,290 MiB, NHC 5,258 MiB);
    - **the pytest process with its own UMA model:** the E2E builds every plan engine as an availability probe (`test_case_studies.py` ~52 and ~96–98), and `UMADirectEngine` loads its predict unit in `__init__` (`_fairchem_bridge.py` ~151);
    - the geomeTRIC worker child (light: it imports no engine);
    - CREST, in its own `systemd-run` scope with `MemoryMax=256M` (`crest_sampler.py` ~360–368). CREST's threads are not the cause, and capping them would not move the peak.
  - **The double count.** CREST is launched with `preexec_fn=_raise_stack_limit` (`crest_sampler.py` ~446), which forces a full `fork()` of the 5 GB run process. Until `exec`, the child's `statm` shows the parent's whole image.
    - Resolve's probe (`<scratch>/resolve-0104-nhc/fork_rss_probe.py`, sha256 `efcd2d6f…`, exit 0, no engine): a 541 MB parent's child showed 529 MB during `preexec_fn`, and 8 MB without it.
  - **Fit to the logs.** The logs have no per-process samples, so this split is inference: consistent, not proven.
    - Ru: tree 11,586 MB at 09:51Z, in the CREST phase ≈ 2 × 5,547 MB + ~0.5 GB.
    - Ru attempt 1: 4,062 MB in 9.7 s, failing at the CREST launch.
    - NHC: tree 15,091 MB, in its first hour (CREST phase) ≈ 2 × 5,513 MB + ~4.1 GB (the probe's UMA, the worker and CREST).
  - **Host.** MemTotal 31.7 GB. MemAvailable is 10–12 GB (14.1 GB at resolve's read, 12-08 ~16Z). Admission needs MemAvailable ≥ max(6144, N + 2048).
    - Declaring the measured 15,091 MB (`--ram-mb` ≥ 16,384, so MemAvailable ≥ 18,432) **cannot fit this host**.
    - Neither can 11,586 (`--ram-mb` 12,288, so ≥ 14,336, rarely).
  - **Decision: remove both inflations in code (slice 13 Mini-requirement 8) and keep `--ram-mb 7936`** (admission at MemAvailable ≥ 9,984: fits).
    - Projected tree after the fix: the run process (≤ 5,547 MB measured) + the worker + CREST (≤ 256 MB) + pytest without a model ≈ 6.0–6.8 GB.
    - Each job also records the physical peak: the inner command runs in `systemd-run --user --scope -p MemoryAccounting=yes` and prints its own cgroup's `memory.peak` before it exits. CREST's nested scope is outside it, and is capped at 256 MB.
  - **New stop rule:** a line tree peak above the declared `--ram-mb` (the line's `over-budget`) is **stop-and-report**, not a disclosure. Report both peaks and `memory.peak` for every job.
    - If the first job after the fix (the NHC rerun) is over budget, nothing else runs until the lead rules.
    - Never raise a reservation without the lead.
  - **The before jobs** run old code, which still has the `preexec_fn` launch and the in-pytest probe. Apply slice 13's memory patch (only its `crest_sampler.py` launch hunk and the E2E probe hunk) to the throwaway worktree, and record the patch's sha256. It touches no dedup code.
    - If it does not apply cleanly, stop and report.
  - The GFN-FF gap jobs (xtb, no `preexec_fn`) are unchanged at `--ram-mb 4096`.
- **Mini-requirements 1, 4 and 4a and the proof contract, amended.**
  - Each job row adds `memory.peak` and the over-budget check.
  - The candidates row adds the NHC fingerprint-scan table: file, hits, committed yes/no.
  - The identity row adds the backup-bundle blob re-verification.
  - The proof states that the NHC bundle and geometry are local only, by TJ's (i).
- **Negative space, added.**
  - **DO NOT** commit any NHC geometry, review bundle, `mode.json` or member xyz, or any file that hits the fingerprint scan.
  - **DO NOT** print NHC coordinates in the proof, a log excerpt or a hand-back.
  - **DO NOT** run any heavy job before the lead confirms the cutover and slice 13 is audited.

## Resuming CPA and NHC after slice 14 (replan 12-09; TJ "(b) allow ee over ensembles" and "A: turn the existing check on")

This section governs wherever it differs from the text above.

- **What stopped.**
  - CPA's job (at `591cfb1`, `uma.ens.plan.yaml`) ran about 57 min of compute. `eta-rxncat run` then exited with `SelectivityInputError` before writing `scheduler_run.json`.
  - The cause is a product gap: `selectivity.py` ~93-97 refuses `kind="ee"` over a multi-member pathway (DV-08).
  - Behind that refusal sits F8: the face check can't tell enantiomeric pathways apart (`ts_ensemble.py` ~1124-1131; CPA's two SI seeds share face `(-1,)`), and the absolute check was off.
  - Slice 14 turns that check on (`orientation_centers`: CPA `[5, 10]`, NHC `[3, 71]`) and lets ee run over ensembles only under it.
  - The builder kept the store copy and the original run dir.
- **Precondition.** Slice 14 is audited, or audited without its near-flat item on the lead's ruling. This slice resumes on slice 14's commit. Translate nothing: every sha from `591cfb1` on is post-cutover.
- **CPA resumes from the cached compute, not a full re-run.**
  - Run the same job command against the **same store** (the kept copy; work on a copy of it) with a **new run dir**, at slice 14's code and plan.
  - Line: `--ram-mb 9216` (lead 12-09; replaces this SPEC's 7936 for this rerun). No `--gpu`. Host check first, as before.
  - **Why it should be all cache hits.** Slice 14 changes the plan digest but no stage key (its stage-key equality test). Every compute stage (CREST blocks, pre-relaxations, `ts_opt`, Hessians, the refine single points, the minima) is keyed as it was. CPA's graph has no pruning rule, so the scorer ran last (`scheduler.py` `selectivity()`): every compute stage had already been stored when the first job stopped.
  - **The rerun reports** per stage kind: engine calls and cache hits from the run record's metrics. The proof states whether the 57 min stayed cached.
  - **An engine call on any compute stage is stop-and-report.** No silent recompute.
  - **What the proof attests.** The computation is the first job's (line, exit 1, wall, peak RSS, as recorded). The member verdicts (now with `orientation_mismatch` and `orientation_ambiguous`) and the scoring are the rerun's, at slice 14's commit. One sentence beside CPA's job row says so, as for Ru's re-export.
- **NHC is rerun from its cache the same way** (its after-job store, new run dir, `--ram-mb 9216`, the SI check as above).
  - **NHC's earlier single-member result is superseded by the rerun.**
  - **Will slice 14 change NHC's numbers?**
    - With one member per pathway, the scorer is byte-identical (slice 14's test 2).
    - NHC's numbers change only if the orientation check excludes a member. If it excludes a pathway's only member, the node stops. That is stop-and-report under RT-10, with the member's centre signs.
  - The rerun's `scheduler_run.json`, summary and comparison replace the earlier ones in scratch, so only the rerun's numeric files are candidates (T16).
- **The start → end records** (item "The order" above) add, per member and per declared centre: the seed's sign, the member's sign, and |V| in Å³. They also add the counts excluded as `orientation_mismatch` and as `orientation_ambiguous`.
  - **Per pathway**, CPA (TS-1-major, TS-1-minor) and NHC (TS5RR, TS5SS): members searched, kept, excluded by `orientation_mismatch`, and excluded by `orientation_ambiguous`.
  - For NHC: numbers only, never coordinates.
  - Write these before any junit read, as before.
- **The |V| table (amended 12-09; ε = 0.5 Å³, TJ "A: absolute 0.5 Å³ (Rec)").**
  - Record |V| in Å³ for **every** searched member at every declared centre, kept or excluded, in both the CPA and the NHC rerun. Record the seeds' |V| too.
  - Send the full |V| table to the lead with this slice's report:
    - CPA's as a file in scratch;
    - NHC's local only, numbers with no coordinates, and never committed.
  - **The proof gives, per pathway:** the count of members with |V| < 0.5 Å³ at any centre, i.e. the `orientation_ambiguous` count, and the smallest |V| seen. For NHC that is counts and the minimum only.
  - Many members inside ε is reported to the lead as a finding. It is never tuned away: ε changes only on TJ's word.
- **The comparisons.**
  - **NHC K1e** (`selector: selectivity`, `signed_ddG_dagger_kcal_mol`, `ss_vs_rr`, sign gate) reads the summary's selectivity row, which the scorer writes. It is the same function for one member or many, so the row compares the ensemble ΔΔG‡ the same way the single-member row does.
  - **CPA K1e and K2e** are `node_difference` rows. A TS node's G is its pathway's Boltzmann G (`scheduler.py` ~1300-1305, `G_pathway_hartree`), so they are ensemble values already. Slice 14 changes them only through members it excludes, under the existing 1.5 kcal/mol margin stop rule.
  - **CPA's ee:** K3 (`selectivity`, `minor_vs_major`) is on the seeds-only `uma` plan and has no `K3e` mirror. CPA's ensemble ee is therefore reported in the summary and on the page, not gated. Say so in the Phase 3 body.
- **TJ's structure review gates this slice's PASS and the v0.10.4 push** (TJ 12-09 ~02:00Z: "Show me the structures when they're ready so I can look at their vibrational modes and the faces that they are reacting on to determine if there's any scrambling of an antiomeric excess").
  - **Export:** every CPA and NHC TS member, kept and excluded, with its mode and its centre signs and |V|.
    - CPA goes into the candidates and the bundle (CC BY).
    - NHC is local only, in the scratch bundle (T16, ADR-0099).
  - **For the advisor's page:** resolve's F8 analysis goes beside the structures (slice 14's Intent and ADR-0100; file:line, the atoms that define each face, and that the check runs on every member of these plans).
  - If TJ finds scrambling the check missed, slice 14 is reworked before any push.
- **Phase 3 body, added:**
  - section 3 gains each member's centre signs and |V|, and the exclusions by `orientation_mismatch` and `orientation_ambiguous`;
  - section 2 states which ee values are ensemble values and that CPA's ee is ungated;
  - a short section gives the F8 cover in plain words, citing ADR-0100 (PROPOSED until TJ approves it).
- **Stop-and-report, added:**
  - an engine call on a compute stage in either rerun;
  - a pathway left with no kept member by the orientation check;
  - a member's |V| below slice 14's ε (0.5 Å³). That is not a stop: it is recorded and shown as `orientation_ambiguous`, and counted in the proof.
- **Negative space, added.** **DO NOT** recompute CPA or NHC from scratch, or raise `--ram-mb` above 9216 without the lead.

## Rerunning CPA after slice 15 (replan 12-09; TJ "C: fix now (~1 day)" and "CPA TSs are all good.")

This section governs CPA wherever it differs from the text above. NHC is unaffected: its plan declares no `research_initial_mode`, so its rerun stands.

- **Why.** All 10 of CPA's TS-1-major re-searches failed `ts_search_failed:no_reaction_mode` before step 0. P-RFO's forming-only first-step pick scores 0.568 on the synchronous UMA seed core, against a 0.60 bar (the architect's diagnosis, 12-09). Slice 15 makes a re-search follow the start's single negative mode when exactly one exists, declared only in CPA's `uma.ens.plan.yaml` (T20, ADR-0101).
- **Precondition.** Slice 15 is audited. This rerun runs at slice 15's commit and plan.
- **What recomputes, and only this.** Run the same job command against a copy of the store left by the slice 14 CPA rerun, with a new run dir.
  - **Recomputed:** CPA's re-search `ts_opt` stages, both pathways (10 + 10, the `max_research` cap); each converged search's `frequency`; and the GFN2 refine single points of kept members whose geometry is new.
  - **Cache hits:** the seeds' `ts_opt` and `frequency`, the CREST blocks, the pre-relaxations, the minima, and every refine single point of an unchanged geometry.
  - **The proof gives per-stage engine calls and cache hits** (the run record's metrics). An engine call on a seed, CREST, pre-relax or minimum stage is stop-and-report.
- **Wall-time estimate,** from the CPA store's row timestamps (spec-architect's private, read-only copy of the slice 06 CPA store, `<home>/.cache/eta-rxncat-tmp/arch-cpadiag/store/ens.sqlite`):
  - a UMA Hessian takes about 16 s (each failed major `ts_opt` row = 1 Hessian = 16 s; each `frequency` 16 s);
  - minor's 10 re-searches took 16–150 s each (sum 329 s, mean 33 s; 2–5 steps for 9 of them, 40 steps for one);
  - the seeds took 118 s (major, 32 steps) and 179 s (minor, 48 steps).
  - **Projection:** if major's re-searches look like minor's, 20 × (33 + 16) s ≈ 17 min, plus start-up, cache reads, the refine single points, dedup and scoring: **about 25 min**.
  - **Upper bound:** every re-search as long as the slowest seed, 20 × (179 + 16) s ≈ 65 min, **about 75 min** in all.
  - **`timeout` 9000 s** (2 × the upper bound).
- **The line and the memory rule stand:** `--ram-mb 9216` (Pss), no `--gpu`, the host check first in the slot, and the stop rules above.
- **Report** (in the proof, the summary and the Phase 3 body):
  - CPA's new ensemble ee, beside the seeds-only value and beside the slice 14 rerun's value;
  - **per pathway:** members searched, kept, merged, and excluded with each reason. Each kept member's weight and G relative to the pathway's lowest. Each member's `initial_mode` (rule, `n_negative`, `forming_overlap_followed`, `forming_overlap_best`).
    - **A major start that still falls back** (K ≠ 1) is counted with its K. Most major starts falling back is a finding for the lead. Slice 15's bar is never tuned.
  - **major's recovered members against minor's crest:7:** C5–C10 and C0–C1 (Å), the imaginary mode's per-bond components, the imaginary frequency, and G relative to each pathway's seed;
  - **whether minor's set moved, and how.** Where minor's start had one negative mode and the old pick chose that same mode (`forming_overlap_best_index == followed_index`), the search should follow the same path: name any member whose final geometry or G changed. Give the kept-set difference, and the weight change for crest:7;
  - the |V| table and the inside-ε counts for every new member, as above.
- **TJ's structure review.** TJ cleared CPA's hold at 12-09 ~04:40Z: "CPA TSs are all good." The members slice 15 recovers are new structures, so the advisor adds them to TJ's page (geometry, mode, centre signs and |V|, `initial_mode`) before the push. The rule "if TJ finds scrambling the check missed, slice 14 is reworked first" applies to them too.
- **Stop-and-report, added:**
  - an engine call on a seed, CREST, pre-relax or minimum stage;
  - a timeout, cap kill or OOM;
  - a pathway left with no kept member.
- **Negative space, added:**
  - **DO NOT** rerun NHC or Ru for this.
  - **DO NOT** change `research_initial_mode`, the bar or any plan field.
  - **DO NOT** raise `--ram-mb` above 9216 without the lead.

## Dependencies

- OPR.0.10.4.15 (replan 12-09, TJ C): an ensemble re-search follows the start's single negative mode, on CPA only. CPA reruns its re-search stages after it is audited.

- OPR.0.10.4.14 (replan 12-09): the absolute orientation check on CPA and NHC, and ee over ensembles under it. CPA and NHC resume from the cache after it is audited.
- OPR.0.10.4.9 (amended 12-07).
- OPR.0.10.4.12 (replan 12-08): the refined CREST ensemble export fix. Ru resumes by re-export (above); NHC and CPA run after it.
- OPR.0.10.4.13 (replan 12-08, after cutover): `ETA_RXNCAT_SI_DIR`, the NHC graph rebuild, clean NHC skips, the memory fix (T15) and the history-rewrite map. Slice 06 resumes only after it is audited. The pairing is wired at every dedup site with ADR-0098 CANON; slice 09 itself depends on 08, which depends on 05 (the ensemble plans, records and tooling).
