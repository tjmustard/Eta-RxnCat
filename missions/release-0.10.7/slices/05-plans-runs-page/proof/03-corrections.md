---
slice: OPR.0.10.7.5
candidate_sha: 0501844
artifact_type: guard
verdict: PASS
money_evidence: "five corrections in words to slice 05's proof; no number derived again, no run repeated"
---

# Slice 05 (OPR.0.10.7.5): corrections to the proof, in words only

Written in slice 06 (OPR.0.10.7.6) under mission T-16. Slice 05 is audited, so `proof/01-guard.md` and
`proof/02-qa.md` are not edited (their sha256s are the ones at `e765d17`). Every correction quotes the
wording it corrects, gives the true statement and names its source. No number is derived again and no
run is repeated. Sources are the audit's `02-qa.md` (findings 2 to 4 and "Disclosed deviations") and the
advisor's page check, both read as files.

| # | Wording corrected | True statement | Source |
|---|---|---|---|
| 1 | The hand-back and page summary line "the 17 run plans ... 15 run". `01-guard.md` row 1 already says it correctly ("17 plans bind, 15 run"); read it as 17 plans, **15 runs**: 14 tier runs and 1 CREST run. The two plans `e2e8/t3_ts1a_n_dft` and `e2e8/hf13_ts1b_x_graft.uma` were only rendered and bound. It is not 17 runs | 15 runs ran; two plans were only bound | `01-guard.md` mini-requirement 1; `02-qa.md` mini-requirement 1 |
| 2 | `01-guard.md`, "Runs": "TS_proline_O stalled in `relax_constrained_core` (GPU 0 percent, store untouched about 20 min); I sent SIGABRT at 34 min ... Stall 1 of 2" | It was a slow step, not a hang. The tier was aborted by hand at 34 minutes, 18.9 minutes into the constrained step. The unchanged rerun resumed from the first run's rows and shows the step takes about 20 minutes (19.7 min with no new row, then completed). From scratch the node would have needed about 50 minutes and would have met the 48-minute timer anyway. It did not "stall", and the stall counter was spent on it | `02-qa.md` finding 2 |
| 3 | `01-guard.md`, header and mini-requirement 7: "`2dced28` (candidates, 309 files)" and "Committed in `2dced28` (309 files ...)" (the count was corrected to 309 in `a46a45c`) | `2dced28` holds **260** candidate files. 309 is the total of `SHA256SUMS`, which is those 260 plus slice 04's 49 structures | `02-qa.md` mini-requirement 7 and finding 3 |
| 4 | `01-guard.md`, "Runs": host exit of `s0107-05-uma-all` ("134") and `s0107-05-crest-blocks` ("exited 1") | The host-line rc is **0** for both; the inner exits were 134 and 1 (the wrapper does not pass the inner exit on). Two exit-1 jobs were not listed: `s0107-05-unit1` (one test failing before C1) and `s0107-05-crest-tests` (the two old pins on the new data, the reason for the re-pin) | `02-qa.md` "Disclosed deviations" and finding 3 |
| 5 | `01-guard.md`, mini-requirement 7: "Deviation: `tests/e2e/own_plans.py` rode in that commit" | `own_plans.py` rode in `cf1f5c9` too, not only in `2dced28` | `02-qa.md` "Disclosed deviations" |

## Two files corrected in place (words only)

- `tests/data/crest/SOURCES.md`: the table's "From" column named probe-scratch paths for the three replaced
  files. It now names where they came from: slice 05's two CREST blocks on our N_Anti_12 TS (job
  `s0107-05-crest-blocks2`) and slice 04's TS as the seed, as `<scratch>/crest_blocks/...`. The column header
  no longer says "under the probe scratch" (the two Cu rows keep their probe paths). The sha256s do not change
  (`05fd0f0e...`, `9c4c6848...`, `a1a1ab34...`). Source: `02-qa.md` finding 4.
- `docs/prd/v0.10.7/structures/O_Anti_10.try2_link.json`: only `info.note` changed, from "the ensemble seed is
  placed before its pre-optimisation, so equality is not expected" to "the ensemble seed is placed before its
  pre-optimisation: not equal", which is what `link_o_anti_10` writes. Check: slice 04's try-2 store copy still
  exists in scratch (main sha256 `a9937655...`, equal to the link's `store.main_sha256`); `own_plans.py link`
  rerun on it (CPU, no engine) wrote a file that `cmp` reports byte-identical to the corrected file. No other
  field changed. Source: `02-qa.md` mini-requirement 9.

The page itself is the advisor's and is outside git; the lead passes the TS_proline_O wording on.
