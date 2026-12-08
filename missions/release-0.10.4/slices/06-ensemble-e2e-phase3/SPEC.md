---
id: OPR.0.10.4.6
slice: 06-ensemble-e2e-phase3
mission: release-0.10.4
status: active
stage: wip
verified: "2026-12-06 against scaffold (hyper_scope slice create)"
created: "2026-12-06"
intent: "Run the Ru, NHC and CPA CREST ensemble plans through the host line one job per case, write each member's start-to-end record before any junit, re-check every kept member's identity offline, apply ADR-0094's stop rule to every searched Ru member (Q-I3 B), measure each case's GFN-FF-to-UMA re-ranking against the 6.72 basis, commit the candidates alone, and write TJ's one Phase 3 body."
depends_on: [OPR.0.10.4.9, OPR.0.10.4.12]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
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
  2. **Q-I3 B (T5).** For Ru TS_cis and TS_trans, every **searched** member (kept or not, at every gated level): reaction overlap ≥ 0.40 and highest non-reaction overlap ≤ 0.32 (threshold 0.35; ADR-0094 item 2, CANON). A break withholds the Ru rows and is stop-and-report, with every number. CPA and NHC use the global 0.50 and set no per-TS threshold, so the rule does not apply to them (TJ's reading, recorded at Phase A).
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

## Dependencies

- OPR.0.10.4.9 (amended 12-07).
- OPR.0.10.4.12 (replan 12-08): the refined CREST ensemble export fix. Ru resumes by re-export (above); NHC and CPA run after it. The pairing is wired at every dedup site with ADR-0098 CANON; slice 09 itself depends on 08, which depends on 05 (the ensemble plans, records and tooling).
