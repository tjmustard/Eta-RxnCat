---
slice: OPR.0.8.0.16
candidate_sha: 6f24610
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: 20-run bundle, all gates; M12 Chrome and
  Firefox 0 CSP violations; record fails closed, stall_count 2; Phase 3 body
  written; full pytest 3864 passed; ruff, format oracle, mypy exit 0"
---

# Execute proof: OPR.0.8.0.16 review bundle, acceptance record, Phase 3 body

Builder record, not a QA verdict. Start `9702c28`; candidates-only commit `7772e88`; code commit
follows this proof. Free energies, and every ΔG‡ here, are quasi-RRHO: Grimme, Chem. Eur. J. 2012,
18, 9955, DOI 10.1002/chem.201200497. Reference values: Liu et al., J. Am. Chem. Soc. 2013, 135,
15642, DOI 10.1021/ja408437u.

## Commands and exit codes

| Command | Exit |
|---|---|
| `hyper_codegraph.py index` | 0 (`index: ok`) |
| `uv run pytest tests/e2e/test_acceptance_record_v080.py` | 0 (25 passed, before the docstring pass) |
| `uv run python tests/e2e/review_v080.py build <candidates> <scratch> <report>` | 0 (20 sub-bundles, 40,148,306 B, all gates) |
| M12 driver (Chrome 158, Firefox 159), niced, host check first (11 GiB, free) | 0 for the runner; 40 order-only check failures, see below |
| `uv run python tests/e2e/review_v080.py copy <scratch> <candidates>/review` | 0 (162 files, each checked against the manifest) |
| `uv run python tests/e2e/acceptance_record_v080.py <candidates> docs/prd/v0.8.0/ACCEPTANCE_RESULT.json` | 0 (`stall_count 2`) |
| `python3 tools/publish_scrub.py` (bundle staged, before its commit) | 0 (2534 files, 0 violations) |
| `uv run ruff check .` | 0 |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 (1056 files) |
| `uv run mypy` | 0 (102 files) |
| `uv run pytest` (TMPDIR and ETA_RXNCAT_XTB set; host check first: 11 GiB, free) | 0: 3864 passed, 4 skipped, 226 deselected (504 s) |

## Bundle gates (requirement 1)

20 sub-bundles (4 Tier 4, 2 kill-and-resume, 13 HF-13, 1 DFT) from each run's `run_data.json`, read
as written (the bundled file equals it byte for byte). Not bundled: `exo_start.xtb`,
`exo_start.uma` (no scheduler run). Each sub-bundle: 7 files plus its manifest (Cytoscape
vendored, bytes equal to the packaged files); manifests verify (`sha256sum -c`, root 161 files).
Root manifest sha256 `721fb84b706cbfbbe3a2360c39de0be70c26cb5d01664da3868bf4fa2f58e13a`.
- Size: total 40,148,306 B; largest sub-bundle 2,790,017 B (limit 25,000,000 each); no trajectory
  decimated (every `decimation_stride` is 1), stated on the root page. About 1 MB of each
  sub-bundle is the vendored 3Dmol and Cytoscape files. The total is above 25 MB; the SPEC reads
  "≤ 25 MB or the decimation is stated", and v0.7.0 gated per sub-bundle. Phase 3 item 8 asks TJ.
- Host data: no absolute path, `$HOME`, user or host name, timestamp or message key; the committed
  publish scrub gate passes on every file (also in the harness).
- Network literals: counted on the four vendored files, none gated; eta-written files have none;
  sink scan clean (vendored files skipped); 21 HTML pages carry the CSP meta.
- Data gate: every stored trajectory has frames, except the two the optimizer failed on
  (labelled by their codes); the two stalled samples read `missing` with
  `pre_relax_failed:OptimizerStallError`; no frequency row missing; embedded run data equals the file.
- Dispositions (every run, in `review_report.json` kept on the host): each excluded, merged,
  pruned, stopped, failed or missing item has a code and the root page lists them; no TS node twice
  at one level; the gap is shown on the energy level's candidate only (the DFT run has two levels);
  no run declares a cycle, so the `state_keys` check had nothing to check on real data. Fix round
  1: its cycle branch is now tested on stub cycles (an in-order pass, an out-of-order refusal, a
  refusal reason missing from the row, a key found only in another cycle's row), and the key search
  is scoped to that cycle's own table row. Nothing checks the cycle ring, which the browser draws,
  against `state_keys`.

## M12 on the real bundle (requirement 2)

Both browsers from `file://`, every sub-bundle opened from the root page: 0 CSP violations, no
console error, no request but `file:`, `blob:` or `data:`, no dialog; negative controls catch a
blocked image, a console error and a request. Per browser: 68 network nodes drawn, equal to
`len(network.nodes)` in all 20 documents; non-zero canvases; static tables readable with
JavaScript off; 280 of 280 TS modes animate; 678 of 678 trajectories play (4 rows have no frames).
Driver `proof/m12/m12_driver.py.txt`. The run's `checks.txt` was not kept: its scratch directory
was removed after the run, and it was not rerun for this (fix round 1). The counts above are from
that run's output as recorded then. **40 failures are the driver's "frequency options" check,
which compares the option list with the record's order; the counts are equal and the view lists
used rows first (the same failure as the v0.7.0 driver in slice 12). The driver was not changed
and not rerun.**

## Record and stall count (requirement 3)

`docs/prd/v0.8.0/ACCEPTANCE_RESULT.json`, from the candidate files only, fail-closed (ten tests
break one input each and expect `RecordError`). G9 8 of 8 items pass; G10 4 of 4 pass; G11 13 of 13
commands, 2 stalls in 2 runs, 225.2 s lost, largest completed gap 9.88 s. `stall_count` 2 (R57):
`pre_relax_failed:OptimizerStallError` twice, other codes 0. Test: one pre-relax stall plus one
graft stall give 2, none gives 0, and a graft attempt listed in the node and the unit counts once.
`acceptance_record_v070.py` and `review_v070.py` are byte-unchanged (`git diff` empty).

## Phase 3 body (requirement 4)

`PHASE3-BODY.md` (in the slice directory, outside `proof/`, so TJ reads it without frontmatter;
fix round 1): 8 numbered items with paths, what TJ accepts and a Recommended option, the
DFT result (ΔG‡(1 M) 16.997 against Liu's 17.742, the window, member 10 against PM4's 0), the HF-13
report and the transcription confirmations with both `(to check)` temperatures. Placeholders only.
Not sent; the lead adds the lore list and sends it.

## Ledger

`ensure-node --from-spec`: exit 0, `no change` (globs and files owned elsewhere were skipped). No
description change.

## Deviations for the auditor

1. **Candidates read by the harness.** The SPEC makes this slice read its own release's candidates;
   `review_v080.py` and `acceptance_record_v080.py` read them in code. A Bash `ls` of the candidate
   directory was denied by the permission rule early on; I did not retry it, and did not read any
   candidate file with a shell tool or the Read tool. Counts above come from the harness reports.
2. **Review-harness tests live in `test_acceptance_record_v080.py`** (the SPEC lists one test file):
   gates, the Cytoscape wrap, the dispositions and the data gate, each with a failing case.
3. **Total size above 25 MB** (see Bundle gates); asked as Phase 3 item 8.
4. **Superseded run bundled.** `kill_resume.xtb` is in the bundle and labelled superseded.
5. **A `printf` redirect wrote the one-line `executing` detail file** (it should have been Write).
   No product file was written that way.
6. Throwaway Playwright 1.65.2 and Firefox under the temp directory (removed after the run).
