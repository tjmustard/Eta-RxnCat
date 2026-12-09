---
slice: OPR.0.10.4.6
candidate_sha: 2dca0293768068d289eec49a179f72107248396b
artifact_type: guard
verdict: CLEAR
money_evidence: SI set 5685 passed 1 failed (scrub, fixed, 144 passed rerun);
  no-SI 5634 passed exit 0; CPA ee 28.48% major; oracle 60 pairs 0 failures; CPA
  minor old replay bounded
---

# Builder evidence: OPR.0.10.4.6 ensemble E2E, dedup before/after, Phase 3 body

Start `473e4c5` (slice 15's close-out). Builder evidence, not a QA verdict. Scratch: `<scratch>/s06/` (scripts, logs, run dirs); nothing from it is committed except the files named below. Every ΔG cites Grimme, S. *Chem. Eur. J.* **2012**, 18, 9955 (SR-6).

## What this commit holds

- `docs/prd/v0.10.4/PHASE3_BODY.md`: TJ's Phase 3 batch (identity panel, gated rows, member tables with confirm/reject, window records, dedup before/after, the `in_gap` Q-RT3 table, oracle table, open items, promotion A/B/C as stated plainly; the mission names A/B/C without defining them).
- `docs/prd/v0.10.4/ensemble/ACCEPTANCE_RESULT.{ru,cpa,nhc}.json` and `docs/prd/v0.10.4/identity/ACCEPTANCE_RESULT.{cpa,nhc}.json`; `docs/prd/v0.10.4/measurements/window_gap.json` (Ru 2.993, CPA 3.344, NHC 4.769 kcal/mol; limit 6.72).
- Candidates (not promoted): `uma-ens` dirs for Ru (39 files) and CPA (50 files, with `ts_review/` and the review bundle) and NHC (15 numeric files only: `summary/*`, `case_comparison.json`, `comparison.csv`, `ts_review/ts_review.json`, `scheduler_run.json`, `junit.xml`). No NHC geometry, `mode.json`, xyz, store or review bundle is committed.
- The candidate junit files are the FIRST E2E jobs' (CPA red, Ru red, NHC green). The numeric candidates come from the cached reruns (CPA rerun3, NHC rerun) and the Ru run as exported. The CPA and Ru junit home paths were redacted to `<scratch>/` and `<repo>/` after the scrub test failed on them (lead 12:10Z); no other byte was changed.

## Results that matter

- **CPA ensemble ee 28.48 % favouring major** (ΔΔG 0.347 kcal/mol), against seeds-only 94.22 % and the withdrawn 33.71 % favouring minor. All 20 re-searches (rerun3) had K = 1, followed the single negative mode and converged; 4 major members (weights 0.268/0.279/0.294/0.160); minor kept set {1,2,3,7,8}, the same structures as slice 14 (start 2 and 9 tie). Released for TJ's review under ADR-0101 (PROPOSED), interim to v0.11.0.
- **Cache proof (rerun3):** the only `ts_opt` store misses were the 20 re-search keys; both seeds' `ts_opt`/`frequency` were hits; `store_gets.json` logs every get; any other miss kind would have exited 64.
- **Orientation (F8):** 0 `orientation_mismatch`, 0 `orientation_ambiguous`; smallest |V| CPA 2.214/2.227, NHC 0.914/0.856 Å³.
- **NHC:** TS5RR and TS5SS kept one member each (RT-10, an open item), K1e 3.586.
- **`in_gap` ruling (lead 12-09 08:44Z):** four sampler pre-dedup merges lie between 0.507 and 0.781 Å (Ru TS_trans crest:393; CPA minor crest:23, crest:27, crest:197). Each ranks beyond the 10 searched starts (ranks 30, 17, 17, 63; last searched crest:145 for Ru, crest:11 for CPA minor); option (a), accepted, no recompute. All four are rows in the body (6.3) for TJ.
- **Dedup before/after**, per-TS table in the body 6.1. Same-pool replays: Ru TS_cis 58 → 65, TS_trans 47 → 59; NHC TS5RR 113 → 136, TS5SS 50 → 56 distinct starts (slice 11's stored-block 45 → 51 is a different block). CPA major old code = current = 16 distinct, same searched set, 52 = 52 merges (through the line, exit 0). **CPA minor old-code replay is BOUNDED:** it hit the 3600 s cap (exit 124, user CPU 3054 s); current code 119 distinct.
- **Dedup share of wall (replay / job wall):** Ru 6.5 %, NHC 14.9 %, CPA 29.7 %; NHC and CPA go in the body as a v0.10.5 item.
- **Oracle on the real runs** (iRMSD 0.2.0, `--inversion off`, through the line, exit 0; 60 pairs, 0 failures): every ensemble merge pair is "same" under both iRMSD and eta (largest |eta − iRMSD| 0.025 Å, NHC TS5RR); no kept-kept pair is called the same by iRMSD; Ru kept-kept values differ up to 0.48 Å (TS_cis) but both call them distinct. spyrmsd not run (all graphs exceed the 5,000-automorphism cap). Molalign out.

## Gates (through the line, `--ram-mb 4096`)

- Static + SI set (`v0104-s06-gates-static`): ruff check exit 0; ruff format oracle (`--extend-exclude spec/archive --extend-exclude spec/process`) exit 0; mypy exit 0; pytest exit 1 = `1 failed, 5685 passed, 1 skipped, 271 deselected` in 19:42; the one failure was `test_publish_scrub::test_real_tree_passes_check` (two home paths in the CPA candidate junit, my staging).
- Fix: redacted the home paths in the CPA and Ru candidate junit files; `tools/publish_scrub.py check` exit 0 (4856 tracked files, 0 violations); `tests/unit/test_publish_scrub.py` 144 passed.
- No-SI set (`v0104-s06-gates-nosi`): `5634 passed, 53 skipped, 271 deselected` in 18:51, pytest exit 0 (the redaction landed during this run; the scrub test passed)
- The old-code replays and the oracle ran through the line: `v0104-s06-cpa-replay-old-major` exit 0, `-minor` exit 124 (bounded), `v0104-s06-oracle-real` exit 0 (a first submission exited 1 in about a second from my own script bug, a wrong dict key; fixed and resubmitted).

## Jobs through the line

Ru ens, NHC ens, CPA ens, the before runs, both gap jobs (exit 75 three times, resubmitted, then exit 0), CPA rerun (exit 64, my would-compute guard, not resubmitted), rerun2 and rerun3 (exit 0), NHC rerun (exit 0). The E2E jobs that exited 1 wrote red junit files from the case test's own check (unconfirmed rows pending Phase 3); their logs are in scratch.

## Offline checks

Identity records re-checked against the current `case.yaml`: 0 failures (CPA and NHC). The NHC identity scratch copy was re-verified against the backup bundle's `b8880ad` tree: 28 of 30 files match; the two that differ (`case_comparison.json`, `comparison.csv`) differ by the recorder's `comparison_rederived` (the new `K1e` row and `case_sha256`), written 6 s before the record. NHC coordinate-fingerprint scan (positive controls hit; ref.git as the third argument for the post-purge scan): 0 hits on the body, the acceptance records, the per-TS and oracle numbers; the candidate set is rescanned before the commit.

## Disclosures

Heredoc and inline file writes in three scripts; an `ls` of the candidates directory; one `git grep` without the candidate exclusion that printed candidate content; `pkill -f` killing my own shell; two replays started as bare processes (stopped and resubmitted through the line at the lead's 09:39Z word); the CPA rerun's first attempt exit 64 was the lead's engine-level guard, replaced by a store-level one.

## Translated shas

`b8880ad` → `2317c42f36ec523f04bc8d2c73b35cf6dc60c022`; `0b472df` → `a8513add8c1c4ec75de292a0a4c946238e4e9a30` (the "before" worktree, removed by its literal path at close).
