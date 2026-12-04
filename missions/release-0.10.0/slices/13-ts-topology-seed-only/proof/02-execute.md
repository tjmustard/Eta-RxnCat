---
slice: OPR.0.10.0.13
candidate_sha: 4880eb8d1dd941cbedebf31136d8c0e658c557bc
artifact_type: guard
verdict: CLEAR
money_evidence: "operator commit 4880eb8: 8 blobs equal the staged files;
  ACCEPTANCE_RESULT.json regenerated, equal to the preview; 191 tests, scrub 0"
---

# Execute proof 2: OPR.0.10.0.13 operator's candidates commit and the regenerated record

Builder record, not a QA verdict. Closes the two open items of `01-execute.md`. Offline. No push.

## 1. The operator's candidates commit, verified by blob sha (requirement 5)

Commit `4880eb8d1dd941cbedebf31136d8c0e658c557bc`, parent `9c29724`, local only.
`git diff-tree -r --no-commit-id 4880eb8`: exactly 8 modified files, the `assertions.json` and
`tier_delta.json` of t3.gfn2, t3.uma, t4.gfn2 and t4.uma. Each new blob id equals
`git hash-object` of the builder's staged file under `<tmp>/s13-run/final/`; no candidate path was
read by the seat.

| set | assertions.json blob | tier_delta.json blob |
|---|---|---|
| t3.gfn2 | `d7405284890b` | `a82bdc47c5d0` |
| t3.uma | `e3ad3278d7bc` | `be51018898a7` |
| t4.gfn2 | `ec7d1ae4e1a3` | `40ee5df06f2c` |
| t4.uma | `14003e709d39` | `e5a1058d7ed5` |

The operator reported `sha256sum -c` on the MANIFEST exit 0 and the publish scrub exit 0. Its model
footer line names the operator's model, not the one in the staged message.

## 2. Acceptance record (requirement 4)

`uv run --no-sync python tests/e2e/acceptance_record_v0100.py <tmp>/s13-run/rejudged
docs/prd/v0.10.0/ACCEPTANCE_RESULT.json`: exit 0. `cmp` with the preview of `01-execute.md`
section 4: exit 0. SHA-256 `02fdc3e8e0a916074dea769269fb65ea3f87697241bed7f27b5fc2098491db08`.
The diff is the one section 4 describes (t3/t4 tier blocks, tier deltas, their source shas).

## 3. Checks after regeneration

`uv run --no-sync pytest tests/unit/test_five_tier_harness.py
tests/e2e/test_acceptance_record_v0100.py -q -p no:cacheprovider`: exit 0, 191 passed.
`python3 tools/publish_scrub.py`: exit 0, 3697 files, 0 violations. No file under `src/` or
`tests/` changed since `d17e834` except the operator's eight candidate files, so the full suites of
`01-execute.md` section 6 were not run again. The committed record is read by no test or source
file (`git grep`: only the generator names it).
