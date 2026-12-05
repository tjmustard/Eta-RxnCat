---
slice: OPR.0.10.3.4
candidate_sha: 48762ce
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: UMA E2E 1 passed 0 skipped, peak 5292
  MiB; K1 +5.35, K5 +2.42, K2 15.92 pass after the records; TS_cis gains three
  Ru contacts; GFN2 TS rows missing; suites 5292 and 5289 passed"
---

# Slice 04 builder evidence (not a QA verdict)

Start `1e8d9ec`. Commits: R15 `0504651`, candidates `16f80c4` (candidates only), record `48762ce`.
`<scratch>` is the builder's scratch directory under `<home>`. No file under `src/` changed.
Every ΔG, ΔG‡ and ΔΔG‡ is quasi-RRHO: Grimme, Chem. Eur. J. 2012, 18, 9955, DOI
10.1002/chem.201200497. Case: DOI 10.1021/acs.jpca.1c09336. Atom indices are SI order, 0-based.

## 1. R15 (requirement 1)

The person's early answer (page record `verdicts/ru-v0103-transcription` v1, 2026-12-05T15:11:14Z):
E1 all, E2 all, charge 0 / singlet, no notes. Written to the eight literature `confirmation` blocks
only (E2 and the charge answer have no block; the commit message records them). `eta-rxncat case
check` exit 0 before the commit. `0504651` holds four files: `case.yaml`, `test_ru_case.py`,
`test_case_dump_pins.py` (Ru entry to `f89bbfd1…deb9`) and `test_ru_tutorial.py` (**ruled
addition, lead 12-05 15:22Z**). With three files, `tests/unit/casestudy` + dump stability +
references gave 473 passed, 1 failed (`fail: K2` in the fake-engine tutorial); with four, 474
passed.

## 2. Runs (requirement 2)

Each: `hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb <N> -- bash <slot.sh>`, no
`--gpu`, one attempt, the host check first and blocking inside the slot, `ETA_RXNCAT_XTB` set.

| Job | N | Host check | Job exit, times | Wall | Peak RSS |
|---|---|---|---|---|---|
| `v0103-e2e-uma` | 7168 | MemAvailable 13970 MB (floor 8192) ok; desktop GPU clients recorded | 0; 15:22:42Z to 15:35:31Z | 12:49 | 5,419,156 kB (5,292 MiB) |
| `v0103-e2e-gfn2` | 4096 | MemAvailable 13924 MB (floor 6144) ok | 0; 15:36:34Z to 16:14:49Z | 38:15 | 420,020 kB |

- UMA slot: `ETA_RXNCAT_ACCEPTANCE=1 PYTHONFAULTHANDLER=1 timeout --signal=ABRT --kill-after=30
  2400 uv run --no-sync pytest tests/e2e/test_case_studies.py -m e2e -k ru-metathesis-martinez2022
  -v -rs -p no:cacheprovider --basetemp=<scratch>/uma-basetemp --junitxml=<scratch>/uma-junit.xml`
  under `/usr/bin/time -v`: 1 passed, 0 skipped, 2 deselected.
- GFN2 slot: `systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0` over a driver: `run`
  (timeout 5400) exit 0, 2294.2 s; `summary` exit 0; `case compare` with both summaries exit 0.
- GFN2 rows ran: the GFN2 run's three nodes have outcomes; the UMA run's `gfn2_alpb_toluene` rows
  are in `node_energies.csv` for all three nodes.

## 3. Order, records, stop rules (requirements 3 and 4)

1. After the UMA job: read only the job log (host check, start, end, exit), the exit, wall and RSS
   lines of `time -v`, and the basetemp's directory names.
2. `case_ts_review.py` on a copy of the kept store (originals' sha256 unchanged), exit 0.
3. The start → end records written to `<scratch>/r14-record-uma.md` at **15:36:17Z**.
4. Junit, pytest log, summary and comparison opened from **15:36:25Z**.

The job's exit 0 already said no gated row failed; no value was visible from it.

| UMA, SI → end (Å) | int4atrans | TS_trans | TS_cis |
|---|---|---|---|
| C1-C94 | 2.9771 → 2.8828 | 2.1809 → 2.0846 | 3.0280 → 3.0751 |
| C1-C95 | 3.0664 → 2.9549 | 2.8315 → 2.7354 | 2.0909 → 2.0635 |
| Ru0-C94 | 2.2878 → 2.2152 | 2.3391 → 2.2319 | 2.1259 → 2.0836 |
| Ru0-C95 | 2.2019 → 2.1465 | 2.1102 → 2.0455 | 2.3332 → 2.1983 |
| C94-C95 | 1.3935 → 1.3921 | 1.4490 → 1.4636 | 1.4469 → 1.4629 |
| Ru0-S73 | 2.8411 → 2.6202 | 2.7228 → 2.5037 | 2.5414 → 2.4800 |
| N75-H79 | 1.0550 → 1.0313 | 1.0329 → 1.0150 | 1.0252 → 1.0166 |
| Ru0-H79 | 2.2148 → 2.4429 | 2.4132 → 2.6373 | 2.8543 → 2.7871 |

| UMA TS | ν cm⁻¹ | imag | reaction overlap | threshold | highest other | margins (≥0.05, ≥0.03) |
|---|---|---|---|---|---|---|
| TS_trans | −347.28 | 1 | 0.4200 | 0.35 | 0.2830 | 0.070, 0.067 |
| TS_cis | −346.50 | 1 | 0.5188 | 0.35 | 0.2059 | 0.169, 0.144 |

Stop rules, each checked: int4atrans converged with no imaginary mode (lowest 15.1 cm⁻¹), kept
ethene, H79 stayed on N75, audit no changes; both TSs pass identity at 0.35; the two-sided rule
holds at both (at GFN2 neither TS reached a frequency run, so it has no overlap to check); K1, K2,
K5 present and pass; RSS under the reservation; no timeout, cap kill or OOM; no `dedup_capped`
(σ → 1 provisional, `automorphism_cap`, on every node). **None fired.**

| Row | Value kcal/mol | Gate | Verdict | Two-code-base figure ahead |
|---|---|---|---|---|
| K1 ΔΔG‡ | +5.3468 | sign (L1 12.594) | pass | +5.36 |
| K5 ΔΔE‡ | +2.4242 | sign (L2 10.777) | pass | +2.42 |
| K2 ΔG‡ | 15.9168 | window [14.4, 20.0] (L3d 18.936) | pass | PM2 15.91 |
| K3 / K4 / K6 | 21.264 / 4.795 / 17.119 | none | reported | |
| K1g | | none | missing | missing |

**A finding no stop rule covers (sent to the lead before the GFN2 job ended).** Relaxed TS_cis, against the SI's:
Ru0-N25 2.821 → 2.607, Ru0-C33 2.912 → 2.177, Ru0-C40 3.448 → 2.346 Å; eta's perceived graph goes
from 106 to 109 bonds (those three, all to Ru0; none lost). N25 is on the carbene carbon C24, C33
and C40 are ring carbons of its aryl. TS_trans and int4atrans show no change. H-5's converged
TS_cis (`cbd0671`) has the same three distances to four decimals. K1, K3, K4 and K5 use this
structure. It is for the person's confirm/reject; nothing was changed or re-run.

## 4. GFN2: expected and actual (report-only)

TS_trans `missing`, `seed:ts_search_failed:max_steps`; TS_cis `missing`,
`seed:ts_search_failed:mode_lost`; K1g missing. int4atrans: N75-H79 1.055 → 2.318, Ru0-H79 2.215 →
1.485 Å (audit `spectator_formed` / `spectator_broken`, disposition kept), ethene kept. All as
labelled ahead (H-3).

## 5. Review, candidates, bundle, record (requirement 5)

`<scratch>/ts-review-uma/ts_review.json`: `TS_trans.t1.uma.m0`, `TS_cis.t1.uma.m0` and their
`gfn2_alpb_toluene` rows, all `ok`. `<scratch>/ts-review-gfn2/ts_review.json`:
`TS_trans.t1.gfn2.failed`, `TS_cis.t1.gfn2.failed`. `16f80c4`: 43 files, all under
`tests/candidate_outputs/v0.10.3/`; not read back; nothing promoted; the one edit is the junit
`hostname`. Bundle: `sha256sum -c MANIFEST.sha256` on the scratch bundle, 7 files OK.
`uv run --no-sync python tests/e2e/acceptance_record_case.py --case ru-metathesis-martinez2022
--version 0.10.3 tests/candidate_outputs/v0.10.3 docs/prd/v0.10.3/ACCEPTANCE_RESULT.json`: exit 0,
stall count 0, `unconfirmed_literature_ids` empty; all 27 input sha256 equal the sha256 of the files
collected from scratch (`<scratch>/candidates.sha256`).

## 6. Phase 3 body (requirement 6)

`<home>/.cache/eta-rxncat-tmp/exec0103-04/phase3-v0103-body.md`; TJ's cells are empty.

## 7. Oracle, suites, ledger

On `48762ce`, each through the host line (`--ram-mb 4096`, CPU host check):

| Job | Command | job exit | Result |
|---|---|---|---|
| `v0103-s04-suite` (16:18Z-16:32Z, numpy 2.4.6) | ruff check; ruff format --check (excluding spec/archive, spec/process); mypy; publish scrub; pytest | 0 | all clean (1411 files formatted, 112 typed, scrub 0 of 4466); 5292 passed, 1 skipped, 257 deselected |
| `v0103-s04-suite-none` (16:32Z-16:43Z, numpy 2.5.5) | `<scratch>/venv-none/bin/python -m pytest -q -p no:cacheprovider -rs` | 0 | 5289 passed, 4 skipped, 257 deselected |

- `hyper_codegraph.py index --if-stale`: exit 0 at the start and before the updater.
- `hyper_ledger.py ensure-node --from-spec <spec>`: exit 0, `eta_rxncat_integration: no change`
  (globs and files owned by other nodes skipped).
- `hypergraph_updater.py --from-diff 1e8d9ec --apply --slice OPR.0.10.3.4 --json`: exit 0, run once.
  Dirty: `eta_rxncat_casestudy`, `_scaffold`, `_species_runner`; radius 9 nodes; no stale lore
  candidate; `unmapped`: mission record files and untracked files already in the work tree.

## 8. For the auditor to rule on

1. R15's fourth file (lead ruling A).
2. The UMA timeout is 2400 s, the SPEC's stated figure; its formula's terms give 2 × 1145 = 2290 s.
3. `case.yaml`'s header comment and `SOURCES.md` ("unconfirmed until the person's transcription
   review") are unchanged: neither is a confirmation block, and `SOURCES.md` is not in the touches.
   v0.10.2 registered the same pair (DV-07, DV-08).
4. While the R15 ruling was pending the queue row was blocked; no `progress --event blocked` was
   recorded.
5. The records were built by scratch scripts that load the copied run record (which holds the
   energies) and print none of them.
