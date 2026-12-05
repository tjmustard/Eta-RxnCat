---
slice: OPR.0.10.2.2
candidate_sha: 45ba0b210a98d4e7951023a806af1c37faeb41e2
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: UMA E2E 1 passed 0 skipped, peak 6798
  MiB, K1 sign pass +3.48 read after TS5RR record; GFN2 actuals differ from L-8,
  report-only; suite 5198 passed"
---

# Slice 02 builder evidence (not a QA verdict): the rerun

Start `143513e`. Candidate commit `fc4a936` (candidates only). `<scratch>` is the rerun's directory
`exec0102-02r` and `<first>` the first run's `exec0102-02` (kept, untouched), both under `<home>`.
Every ΔG, ΔG‡ and ΔΔG‡ is quasi-RRHO: Grimme, Chem. Eur. J. 2012, 18, 9955, DOI
10.1002/chem.201200497. Case: DOI 10.1021/acs.joc.0c00769. Atom indices are SI order, 0-based.

The first run (head `946cc86`) stopped both UMA TS nodes `dedup_capped` with no value; slice 04
fixed it; TJ allowed this rerun (Q-H1). No value, quote, index, plan or tolerance changed.

## 1. Start (requirement 1)

- R12 commits `cc38982`, `946cc86` (first run). At the rerun's start: `eta-rxncat case check
  tests/e2e/data/cases/nhc-michael-wang2020/case.yaml` exit 0;
  `git diff 946cc86 -- tests/e2e/data/cases/nhc-michael-wang2020/` empty.
- `hyper_codegraph.py index`: ok. `hyper_spec.py progress --event executing` (escape_tracking: v1):
  exit 0.

## 2. Runs (requirement 2)

Each: `hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb <N> -- bash <slot.sh>`, no
`--gpu`, the host check first and blocking inside the slot, `ETA_RXNCAT_XTB` set.

| Job | N | Host check | Result |
|---|---|---|---|
| `v0102-e2e-uma` | 7168 | MemAvailable 14921 MB (floor 8192) ok; desktop GPU clients recorded | job exit 0, one attempt; 05:27:06Z to 05:44:19Z |
| `v0102-e2e-gfn2` | 4096 | MemAvailable 13737 MB (floor 6144) ok | job exit 0, one attempt; 05:51:02Z to 06:50:45Z |

- UMA slot: `ETA_RXNCAT_ACCEPTANCE=1 PYTHONFAULTHANDLER=1 timeout --signal=ABRT --kill-after=30 1200
  uv run --no-sync pytest tests/e2e/test_case_studies.py -m e2e -k nhc-michael-wang2020 -v -rs
  -p no:cacheprovider --basetemp=<scratch>/uma-basetemp --junitxml=<scratch>/uma-junit.xml`:
  1 passed, 0 skipped, 1 deselected, 1031.31 s. **Peak RSS 6,961,132 kB (6,798 MiB), under 7,168**
  (margin 370 MiB). Under the 1200 s timeout by 168 s.
- The GFN2 ALPB(toluene) refine rows of the UMA run ran (levels `gfn2_alpb_toluene` computed for all
  four nodes).
- GFN2 slot: `systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0` over a driver:
  `eta-rxncat run plans/gfn2.plan.yaml` (timeout 5400): exit 0, 3582.6 s; `summary`: exit 0, 0.3 s;
  `case compare` with BOTH summaries: exit 0, 0.3 s. Peak RSS 447,936 kB.

## 3. The order, TS5RR's record, then K1 (requirement 3)

1. After the UMA job: read only the job log (host check, start, end, exit; the pytest output went to a
   separate file) and the `Maximum resident set size`, wall and exit lines of `time -v`.
2. `case_ts_review.py` on a copy of the kept run (originals' sha256 unchanged): exit 0.
3. TS5RR's and TS5SS's rows written to `<scratch>/r14-record.md` at **05:44:34Z**.
4. Only then the junit, the pytest log, the summary and the comparison.

The E2E's job exit (0) itself says no gated row failed; no value was visible from it.

| TS (UMA) | C3-C71 start -> end | O69-H86 | N85-H86 | bond changes | nu cm-1 | n_imag |
|---|---|---|---|---|---|---|
| TS5RR | 2.2913 -> 2.1821 | 1.0889 -> 1.6932 | 1.3821 -> 1.0386 | O69-H86 broken, N85-H86 formed | -484.85 | 1 |
| TS5SS | 2.2050 -> 2.1818 | 1.8391 -> 1.7334 | 1.0329 -> 1.0347 | none | -445.89 | 1 |

**K1: pass**, signed ΔΔG‡(SS − RR) +3.4758814395826416 kcal/mol (sign gate on L4 5.3395; PM2
+3.5476). H86 on N85 in both: the stop rule (H-1 (3)) does not fire. All four UMA nodes `computed`;
no TS node stopped.

## 4. TS review (requirement 4)

`<scratch>/ts-review-uma/ts_review.json` (committed under `.uma/ts_review/`):
`TS5RR.t1.uma.m0`, `TS5SS.t1.uma.m0`, `TS5RR.t1.gfn2_alpb_toluene.m0`,
`TS5SS.t1.gfn2_alpb_toluene.m0`, all `ok`. The two `gfn2_alpb_toluene` rows have the same xyz
coordinates and byte-equal mode files as the UMA rows.

`<scratch>/ts-review-gfn2/ts_review.json` (under `.gfn2/ts_review/`): `TS5RR.t1.gfn2.m0` `ok`;
`TS5SS.t1.gfn2.failed` `failed_unit`, `seed:ts_search_failed:max_steps`. No `not_run` row, so that
branch of `case_ts_review.py` is still not exercised by a run.

## 5. GFN2: expected vs actual (report-only)

| | Expected (L-8) | Actual |
|---|---|---|
| TS5RR | `missing` (`wall_time_exceeded` or `seed:ts_search_failed:no_reaction_mode`) | **converged**: nu -109.03, one imaginary mode, C3-C71 2.370, **O69-H86 1.033**, N85-H86 1.488, no bond change |
| TS5SS | the same | `missing`, `seed:ts_search_failed:max_steps` (a reason not listed ahead) |
| K1g | missing | missing (`quantity_missing`) |
| K3g | missing | **reported**, -1.9009908498603756 |

Lead ruling (12-05 06:51Z): the O69 stop rule is H-1 (3), tied to K1 (UMA); a converged GFN2 TS is
reported, never gated. Nothing re-run, nothing tuned.

## 6. Candidates, bundle, record (requirement 5)

- `fc4a936`: 43 files, all under `tests/candidate_outputs/v0.10.2/`. Not read back; nothing
  promoted. The one edit: `junit.xml`'s `hostname` attribute replaced.
- Verification without reading the tree: all 25 `inputs` sha256 of the record equal the sha256 of the
  files collected from scratch (`<scratch>/candidates.sha256`, 43 files).
- Bundle (tutorial block 5, UMA comparison): `sha256sum -c MANIFEST.sha256` on the scratch bundle,
  7 files OK; the recorder re-verified the copied tree against it. No browser check this time.
- `uv run --no-sync python tests/e2e/acceptance_record_case.py --case nhc-michael-wang2020 --version
  0.10.2 tests/candidate_outputs/v0.10.2 docs/prd/v0.10.2/ACCEPTANCE_RESULT.json`: exit 0,
  `stall_count 0`. UMA rows: 1 pass, 2 reported, 2 missing; junit skips 0. GFN2: 1 pass, 3 reported,
  1 missing. `unconfirmed_literature_ids` empty.

## 7. Phase 3 body (requirement 6)

`<home>/.cache/eta-rxncat-tmp/exec0102-02r/phase3-v0102-body.md`: TS table with confirm/reject for
UMA TS5RR, UMA TS5SS and GFN2 TS5RR (report-only), proton panel with all three relaxed geometries
side by side, expected vs actual for GFN2, the rerun note. TJ's cells are empty.
