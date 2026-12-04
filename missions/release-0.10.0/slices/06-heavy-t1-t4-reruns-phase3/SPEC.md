---
id: OPR.0.10.0.6
slice: 06-heavy-t1-t4-reruns-phase3
mission: release-0.10.0
status: active
stage: wip
verified: "2026-12-03 against scaffold (hyper_scope slice create)"
created: "2026-12-03"
intent: "Rerun Tiers 1-4 on GFN2 then UMA on the openconf default, record the reported Tier 1 s-cis supplement row, commit candidates alone with tier deltas, extend the acceptance record and write TJ's one Phase 3 row body."
depends_on: [OPR.0.10.0.4, OPR.0.10.0.5, OPR.0.10.0.8, OPR.0.10.0.9]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: null
parent: null
hacf_touches: ["tests/candidate_outputs/v0.10.0/**", tests/e2e/acceptance_record_v0100.py, "docs/prd/v0.10.0/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Heavy Tiers 1–4 reruns on GFN2 then UMA, Tier 1 s-cis supplement row, acceptance rows and the Phase 3 row

## Intent

Rerun Tiers 1–4 of the five-tier harness on the openconf default, GFN2 first and then UMA (mission R15
steps (4)–(5)), gate each row exactly as v0.9.0 defines it, Tier 1's both-classes row included (R16,
TJ Q-T1b A), record the reported Tier 1 s-cis supplement row (R16b), commit the candidates alone with a
`tier_delta.json` per run, write the Tiers 1–4 and `t1_scis_supplement` rows of `ACCEPTANCE_RESULT.json`
(G5), and write the body of TJ's single Phase 3 row (R18). This is the lead's "05b" (ruling M-f).
Nothing is descoped (TJ Q-T3 B).

Context the builder needs:
- **Start gate:** slice 05's runs (Tier 5 GFN2/UMA, the Cu TS on GFN2) and slice 09's runs (the Cu TS
  on UMA and the Cu minimum; replan 5) are done and their candidates committed. The audits of both may
  run in parallel (mission §5 Execution checklist). Record both candidates commit shas in the proof.
  Slice 09's H–C window (R23) does not touch Tiers 1–4, whose forming bonds are all C–C.
- **Run order (R15):** (4) Tiers 1–4 on GFN2, then (5) Tiers 1–4 on UMA. One tier × engine per job, so
  a cap kill names one run. Each command runs its plan's `openconf_max_out` as slice 04/PM5 left it
  (the preset default unless PM5 added an explicit value to that plan) and PM5's `timeout` (2 ×
  projected wall, mission NOTES; T11, R15; the walls count openconf's second seeded search, T19).
- **Gates (R16):** determinism (R1); frozen atoms byte-equal before the reset; each Tier 1–4 row's gate
  exactly as v0.9.0 defines it on the new default (openconf + `diene_v1`), Tier 1's s-cis and s-trans
  classes both gated (TJ Q-T1b A, R13). A pass that becomes a fail is a finding for TJ, never a tuned window
  (mission §6). **Reported:** every v0.9.0 → v0.10.0 change, the walls, member counts by origin,
  `sampler_used` per node, TS ensemble sizes per template (Q-T2 B: 1–5 per template expected).
- **`tier_delta.json` (R13, R15):** one per tier × engine run, from slice 04's `delta` step: each
  assertion row's v0.9.0 value and outcome (from the promoted `tests/fixtures/v0.9.0/`) beside
  v0.10.0's, member counts by origin, `sampler_used` per node. Candidates are never read.
- **R16b (reported, never gated):** for Tier 1's species, openconf s-cis / total counts with
  `diene_v1` and with `none` at the default preset and window, `random_seed` 42 (a CPU step in the
  harness, no engine), plus the s-cis count among the engine-optimised members of each Tier 1 run.
  PM10's offline numbers and cause (torsion rule `crystalff_205`) sit beside it. s-cis is
  PM10's criterion, |φ(0-1-2-3)| < 90°, as slice 04's `t1_scis_supplement` row implements it.
- **`ACCEPTANCE_RESULT.json` (G5):** this slice adds `tier_delta` for Tiers 1–4 × GFN2/UMA and
  `t1_scis_supplement` (reported) beside slice 05's `tier_delta` (Tier 5 × 2), `proline_n_openconf` and
  Cu GFN2 TS rows and slice 09's Cu UMA TS and Cu minimum rows. Generated fail-closed by extending slice 05's
  `tests/e2e/acceptance_record_v0100.py`, writing `docs/prd/v0.10.0/ACCEPTANCE_RESULT.json` (mission
  R15); never hand-edited.
- **Phase 3 row body (R18):** one TJ row; the advisor builds the page; only TJ promotes to
  `tests/fixtures/v0.10.0/`; v0.9.0's fixtures stay v0.9.0's record. The body lists: every changed
  fixture (Tier 1–5 candidates vs v0.9.0, led by rows whose outcome changed, one delta table per tier ×
  engine), PM7's re-pins (from slices 02/03 proofs), the `diene_v1` supplement and R16b's row, every
  TS ensemble and selectivity change from Q-T2 B, the Cu TS and Cu minimum candidates, and the
  frozen-atom design with L-c's sentence (frozen atoms are held in sampling and pre-/graft relaxation,
  never in P-RFO), and slice 09's H–C window check (PM12, ADR-0086). Tier 5 and Cu GFN2 content comes
  from slice 05's proof and acceptance rows, and the Cu UMA TS, Cu minimum and H–C window content from
  slice 09's, never from candidates. Any ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012, DOI 10.1002/chem.201200497. Derive the
  Tiers 1–4 parts from this slice's scratch outputs **before** the candidates commit. **Replan 6:** this
  slice needs nothing from CREST and runs before slices 10–12; the row body it hands to the lead is
  complete for the default path, and slice 12 later appends one CREST block per TS template to it
  (mission R32). The advisor's page goes to TJ after that append, so say in the hand-back that the row
  is not yet for TJ.
- **TS confirm/reject table (mission R13b/R18/T16, TJ Q-C8 A: "Start now").** The Phase 3 row body
  carries one table with a line for **every gated TS** in the batch: Tiers 1–4 × GFN2/UMA from this
  slice, Tier 5 × GFN2/UMA and the Cu TS on GFN2 from slice 05's proof, and the Cu TS on UMA from slice
  09's proof. Each line gives:
  - the TS id (the node/template id the bundle uses);
  - its imaginary frequency in cm⁻¹;
  - the bond-distance changes along the imaginary mode, as (i, j, d at the TS, d₊, d₋) at ±0.05 Å
    max-atom, with indices stated as **0-based**: the forming pairs, any breaking pairs, and the 3
    other pairs within 3.0 Å that change most;
  - the paths of its xyz file and mode file (relative to the repository, in its candidate directory);
  - **identity** (replan 2, mission R22/T20, TJ Q-C10 B): `exact`, or `H relabel` with the moved
    `(label, found index)` pairs, 0-based, from the `ts_review` row's `identity_rule`. TJ sees which TS
    entered only because H labels were allowed to swap. The table's header line gives the count of
    `H relabel` lines per tier × engine;
  - an empty TJ verdict column (confirm/reject + note).
  The advisor builds TJ's page from it. For this slice's runs, run slice 04's `ts_review` step on each
  run's record and store after the run (CPU only, no new heavy job). Its files go into the run's
  candidate directory and are committed with the candidates; its rows are taken from scratch before
  that commit (SR-3). Keep each run's store until `ts_review` has run. A `mode_unavailable` line stays
  in the table, marked. The table is generated from the `ts_review.json` rows, never typed by hand.
- **Seat rules (mission §5 SR-1…SR-7 are normative):**
  - **SR-1 Publish:** `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise
    without a lead ruling; proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>`; commit messages
    carry no queue ids, seat addresses or home paths.
  - **SR-2 Heavy:** `hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb <N> -- bash -c
    '<host check> && timeout <s> <command>'`. UMA `--ram-mb 6144` (8 GiB floor); GFN2 `--ram-mb 4096`
    inside `systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0`; CPU suites `--ram-mb 4096`.
    **No `--gpu` flag (M-e); UMA still runs on `device: cuda`;** the in-slot host check does the GPU
    check, runs first and blocks; a refusal is reported, not looped on. Exit 75 = busy: resubmit, never
    a verdict. `--wait-s` ≤ 3600. Cap kill or timeout = stop-and-report; never lower a floor or retry
    larger. `TMPDIR` on disk, `PYTHONFAULTHANDLER=1` for UMA, `ETA_RXNCAT_XTB` set. A background run
    ends by waking the lead. 60% weekly ceiling (TJ Q-T3 B): if the meter forces a pause mid-slice,
    the running job finishes, no new job starts, and the builder asks the lead.
  - **SR-3 Candidates:** never read `spec/archive/` or `tests/candidate_outputs/`; candidates committed
    alone, checked with `git show --stat`; only TJ promotes; Phase 3 is TJ's, on a page.
  - **SR-4 Determinism:** seed ≥ 1 under openconf, `num_threads=1`, global RNG restored; float pins in
    both numpy forks; unit-suffixed keys; order-free lists; measured tolerances; claims from records.
  - **SR-5 Process:** main checkout `uv run --no-sync`; worktrees `PYTHONPATH=<wt>/src` with the main
    `.venv` python, never `uv`; Task 1 index; `hypergraph_updater.py --from-diff <start> --apply` once
    after the commit (re-index first); format oracle `uv run --no-sync ruff format --check .
    --extend-exclude spec/archive --extend-exclude spec/process`; Write/Edit; literal `rm -f`; stage
    named files; no push, tag or promote; never touch older missions or `PRDs/`; no new dependency;
    machine git identity, the two footer lines (version from `.agents/hacf-manifest.json`), no co-author
    trailer, never `--no-verify`; ledger description ≤ 2000 chars.
  - **SR-6 Citations:** ΔG/ΔG‡/ΔΔG‡ cite Grimme 2012 (10.1002/chem.201200497); verified DOIs only.
  - **SR-7 Clean room:** never open Eta_Scripts or nMap; geomeTRIC a black box.

## 1. The Confidence Mandate

**Score: 9/10.** The harness, the delta step, the R16b row and PM5's budgets come from slice 04; slice
05 proves the heavy path on Tier 5 first. Residual risks (outcomes, not buildability):
1. **Plans:** Tier plans run as slice 04 left them (preset `openconf_max_out` unless PM5 added a value);
   any such plan change is already listed for TJ.
2. **Walls:** openconf members may lengthen runs past PM5's estimates; a timeout at 2 × projected wall
   is stop-and-report, never a silent retry.
3. **Pass → fail flips** across Tiers 1–4 (every result moves; TS ensembles shrink) are findings for
   TJ, not defects to fix here.
4. **Host contention, UMA stalls and the weekly meter** can pause the slice between jobs.

## Mini-requirements

1. Eight runs (Tiers 1–4 × GFN2, then × UMA), each through SR-2, with its host check, `job run` line,
   exit, wall and no silent skip in the proof.
2. Each run gated per R16, Tier 1's both-classes row included; flips reported, not tuned.
3. One `tier_delta.json` per run, from the promoted v0.9.0 fixtures and this run's outputs.
4. R16b recorded: s-cis/total with `diene_v1` and with `none`, and the engine-optimised s-cis count per
   Tier 1 run, beside PM10.
5. Candidates committed alone with their `tier_delta.json` (`git show --stat` shows nothing else).
6. `ACCEPTANCE_RESULT.json` has `tier_delta` for 5 tiers × 2 engines and `t1_scis_supplement`,
   generated fail-closed; slice 05's and slice 09's rows unchanged.
7. The Phase 3 row body covers every R18 item, derived before the candidates commit.
8. Required checks exit 0; updater run once.
9. The Phase 3 row carries the TS confirm/reject table: one line per gated TS of all 5 tiers × 2
   engines and the Cu TS × 2 engines, with id, imaginary frequency, 0-based pair distances, xyz and
   mode paths, and an empty TJ verdict (TJ Q-C8 A).

## 3. Implementation Plan (Task List)

- [ ] Task 1: `python3 .agents/scripts/hyper_codegraph.py index` (`index: ok`).
- [ ] Record slice 05's and slice 09's candidates shas; read PM5's table, walls and timeouts from the
  mission NOTES.
- [ ] Tiers 1–4 on GFN2, one job each through SR-2; record line, exit, wall.
- [ ] Tiers 1–4 on UMA, one job each through SR-2; record line, exit, wall.
- [ ] R16b CPU step (CPU suite slot); collect `tier_delta.json` per run; run `ts_review` per run
  (CPU only) and collect its rows and files.
- [ ] Draft the Phase 3 row body from scratch outputs and slices 05's and 09's proofs, including the TS
  confirm/reject table generated from the `ts_review.json` rows.
- [ ] Candidates-only commit; verify with `git show --stat`.
- [ ] Generate `ACCEPTANCE_RESULT.json` rows fail-closed; scrub gate.
- [ ] Required checks (ruff check, format oracle, mypy, pytest, `publish_scrub.py`), commit, re-index,
  `hypergraph_updater.py --from-diff <start> --apply` once.

## 4. The Negative Space (Constraints)

- **DO NOT** start before slice 05's and slice 09's runs are done, or run two heavy jobs at once.
- **DO NOT** pass `--gpu`, run UMA on CPU, lower a floor, retry larger, or pause mid-job.
- **DO NOT** descope a tier or engine (TJ Q-T3 B).
- **DO NOT** tune a window, change a gate threshold or a Tier plan file to absorb a change.
- **DO NOT** gate R16b; it is reported only.
- **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`; never promote.
- **DO NOT** hand-edit `ACCEPTANCE_RESULT.json` or rewrite slice 05's or slice 09's rows.
- **DO NOT** report or use openconf FF energies (M-2).
- **DO NOT** change product code; a defect found is stop-and-report to the lead.

## Proof contract

- [ ] Per-run host check, `job run` line, exit, wall, `openconf_max_out` used (requirement 1).
- [ ] Per-run gate outcomes, with every pass→fail flip listed (requirement 2).
- [ ] The eight `tier_delta.json` sha256 values and a per-run summary (requirement 3).
- [ ] The R16b table beside PM10 (requirement 4).
- [ ] `git show --stat` of the candidates commit (requirement 5).
- [ ] The generated acceptance rows and generator exit (requirement 6).
- [ ] The Phase 3 row body (requirement 7).
- [ ] Required-check exits, commit sha, updater output (requirement 8).
- [ ] The TS confirm/reject table, with a count of lines per tier × engine and any `mode_unavailable`
      (requirement 9).

## Source material

- Mission `missions/release-0.10.0/SPEC.md` §5 R13, R13b, R15, R16, R16b, R18, T11, T12, T16, T19,
  SR-1…SR-7, Measurements (PM5, PM7, PM10), §6, §8 G5; TJ Q-T1 B, Q-T1b A, Q-T2 B, Q-T3 B, Q-C8 A;
  lead rulings M-e, M-f.
- `tests/e2e/five_tier.py` (slice 04's delta step and `t1_scis_supplement`); slice 04 PM5 proof;
  slice 05 and slice 09 proofs and acceptance rows; slices 02/03 PM7 proofs; `tests/fixtures/v0.9.0/`.

## Intent visual

N/A (TJ's page is built by the advisor from this slice's Phase 3 row).

## Status

- compiled

## Dependencies

Depends on OPR.0.10.0.5 (05-heavy-t5-cu-reruns: its runs done and candidates committed; its audit may
run in parallel), OPR.0.10.0.9 (09-hc-window-cu-uma, replan 5: the Cu TS on UMA and the Cu minimum
done and their candidates committed by the operator; its audit may run in parallel) and OPR.0.10.0.4 (04-metal-species-cu-plans-tier-delta: the delta step, the
`t1_scis_supplement` row and PM5's `openconf_max_out` budgets), and OPR.0.10.0.8 (replan 2: the
H-relabel identity rule these reruns use and the `identity_rule` the TS table shows).
