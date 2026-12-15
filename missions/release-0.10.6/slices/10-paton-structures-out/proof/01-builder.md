---
slice: OPR.0.10.6.10
candidate_sha: 7b8c100bed3143c06b77abc1757cbd3fa6dd9e85
artifact_type: guard
verdict: CLEAR
money_evidence: eight files gone, 0 removed blob ids in HEAD; guard exits 1 with
  external_si_path or external_si_content on six returns; no-extras suite 5930
  passed, main suite 6014 passed, 0 Ir or NHC skips; scrub 0
---

# Builder evidence: OPR.0.10.6.10, the Paton 2011 structures leave the current version

Start `2d4e405d3ead6b2586c542759511fb7d55eb0bf6`, build commit `7b8c100bed3143c06b77abc1757cbd3fa6dd9e85`. Builder evidence, not a QA verdict.
CPU only, no engine run, no `src/` change, no third-party code read. `<scratch>` is the builder's scratch folder, `<planning>` the lead's drafts folder.
No removed file was opened or printed: the removal and the checks below print paths, blob ids, exits and categories only.

## 1. The prototype

`<planning>/v0.10.6-paton/prototype.patch`: sha256 `ce2ba9a9a9faf8a874bb8a519b9bca595ac801b28f4fa77d21403daeadda13ab`, equal to the SPEC's. `git apply --check` exit 0, then applied unchanged (exit 0).
The suites below are its first full check. No test failed outside section 4 of the SPEC.

## 2. Blob ids, before and after

- Before (`git ls-tree HEAD -- <path>` for the six paths at Start): all six present, with the SPEC's ids `b2b8fc69…`, `21694025…`, `2784a0b4…` (two paths), `209e9173…` (two paths).
- After (`git ls-tree -r HEAD | grep -c` for the four ids, at the build commit): **0**.
- `git rm` of all eight files, the two candidate copies included, exit 0. No permission rule refused it.

## 3. The diff

`git diff --name-status 2d4e405..7b8c100`: eight `D` (the six paths and the two other files of SPEC section 1), one `A` (`tests/withdrawn.sha256`), and the `M` edits of SPEC section 3
(`CHANGELOG.md`, `README.md`, `docs/licence-inventory.md`, `tools/publish_scrub.py`, `tests/unit/test_publish_scrub.py`, five `tests/e2e/*.py`, `tests/e2e/acceptance_record_v050.py`, `tests/e2e/data/e2e5/SOURCES.md`),
plus the slice's own PROGRESS and SPEC records. Nothing under `src/`, `docs/prd/` or `tests/e2e/data/*/*.plan.yaml`.

## 4. The guard, in a throwaway worktree at the build commit (removed afterwards, exit 0)

A withdrawn file was restored with `git show <Start>:<path> > <file>` (no output printed), staged, and `python3 tools/publish_scrub.py` run each time:

| Case | Exit | Category |
|---|---|---|
| Clean tree (control, before and after) | 0 | none |
| `TS_N4.xyz` at its own path | 1 | `external_si_path` |
| `TS_N4.xyz` content under another name | 1 | `external_si_content` |
| `cyclobutenone.xyz` at its own path | 1 | `external_si_path` |
| `t3_n4.uma.json` fixture at its own path | 1 | `external_si_path` |
| `t3_n4.xtb.json` content under another name | 1 | `external_si_content` |
| Candidate `t3_n4.xtb.json` at its own path | 1 | `external_si_path` |
| `t3_n4_unmapped.yaml` with other content | 0 | none (not one of the six: no coordinates, SPEC section 1) |

The unit tests cover `--range` and the baseline for both list names (`si.sha256`, `withdrawn.sha256`).

## 5. Suites and gates

| Check | Command | Exit | Result |
|---|---|---|---|
| ruff | `uv run --no-sync ruff check .` | 0 | All checks passed |
| format oracle | `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1717 files already formatted |
| mypy | `uv run --no-sync mypy` | 0 | no issues in 116 source files |
| scrub, before commit | `python3 tools/publish_scrub.py` | 0 | 5352 tracked files, 0 violations |
| lore | `python3 .agents/scripts/hyper_lore.py validate` | 0 | `validate: ok` (ADR-0037 and ADR-0040 anchors) |
| No-extras suite, as GitHub runs it | `uv sync --frozen` into `<scratch>/venv-noextras` (exit 0), `uv pip install --no-deps -e .` (exit 0), then `env -u ETA_RXNCAT_SI_DIR <venv>/bin/python -m pytest -rs -p no:cacheprovider` | 0 | 5930 passed, 85 skipped, 267 deselected, 2 warnings, 18 min 14 s |
| Main-environment suite | `ETA_RXNCAT_SI_DIR=<si folder> ETA_RXNCAT_XTB=<xtb> uv run --no-sync pytest -rs -p no:cacheprovider` | 0 | 6014 passed, 1 skipped, 267 deselected, 4 warnings, 23 min 55 s; 0 Ir or NHC skips (the one skip: torch is installed, the real skip path can't be observed) |

Both suites ran in the working tree before the commit, as one host-line job `s10-suites` (4096 MB, host check first and blocking in the slot, `TMPDIR` on disk, `PYTHONDONTWRITEBYTECODE=1`).
The committed tree equals the working tree that ran: the commit staged every changed path; the only later changes are the ledger and records.

**Test count against Start.** The slice-09 builder proof at Start reports 5933 (no extras) and 6016 (main), in the same main checkout with one untracked test file. Now 5930 and 6014: **-3** and **-2**.
Section 4 of the SPEC removes 13 collected tests (inputs 6 file + 5 case, gated_on 2; the six run-by-hand E2E cases are deselected, so they were never in the counts).
The edits add tests: the refusal test (1), the four scrub tests now run for both list names (+4), the list check (1), the withdrawn `SOURCES.md` rows (2), the N4 reference (1), and the `gated_on` text for the withdrawn case (several). I did not collect per file at Start, so the exact per-file split is **unknown**; the totals are consistent with it.

## 6. Ledger

- `ensure-node --from-spec` exit 0: `eta_rxncat_scaffold` files 45 → 47 (added `tests/withdrawn.sha256`, `tools/publish_scrub.py`), none dropped; `eta_rxncat_species_runner` 29 → 29. It skipped four glob touches (`tests/e2e/*.py`, `tests/e2e/data/e2e5/**`, `tests/fixtures/v0.5.0/t3_n4.*`, `tests/candidate_outputs/v0.5.0/t3_n4.*`), as it documents.
- `hypergraph_updater.py --from-diff <Start> --apply --slice OPR.0.10.6.10 --json` exit 0, once: nodes `eta_rxncat_scaffold`, `eta_rxncat_species_runner` dirty; blast radius nine nodes; `lore_stale_candidates` empty. `unmapped`: the three mission records, `architecture.yml` itself, the untracked `tests/test_hacf_readme.py` and `uma_LICENSE.txt`, and the untracked `.claude` backups and `spec/archive`, `spec/process` files.
- `hyper_codegraph.py index` exit 0 at the start (`index: ok`) and `--if-stale` after the commit (re-indexed).

## 7. Deviations for the audit

1. **SR-2 wait.** Lead ruling, a stated deviation from mission SPEC SR-2 (`--wait-s` ≤ 3600): `s10-suites` waits with `--wait-s 21600`, for slice 10 only. Reason: this rig runs alone, a ts-hacf job held a lane, and each one-hour timeout sent the suites to the back of the line. It changes only the waiting time, not the reservation, the host check or the command. The rest of SR-2 stands.
   Both earlier submissions with the 3600 s wait ended in exit 75 ("host busy", resubmit, never a verdict). The third, with 21600 s, ran.
2. **A setup failure, not a defect.** That third run had no `TMPDIR` exported in my job script, so pytest wrote to `/tmp` and hit the disk quota: 565 failed, 302 errors, 582 `Disk quota exceeded` lines. I discarded it, exported `TMPDIR` (on disk), and reran: the results in section 5. The failures were my script, not the product.
3. **The case file is not guarded.** `t3_n4_unmapped.yaml` is deleted but not on the guard's list (no coordinates, SPEC section 1). Restoring it passes the scrub (section 4, last case).
4. **Version of the tool footer.** The commit carries `HACF v0.6.16 (OpenRig)`, read from `.agents/hacf-manifest.json` at commit time.

## 8. Not done

No push. No history rewrite, tag move or `git gc`. `docs/prd/v0.9.0/E2E_FIVE_TIER.md` untouched (the lead's backlog note).

## 9. Fix round 1

The audit's one Unmet item (MR-5): the README Paton reference said the structures were "withdrawn from this repository" and did not say the old tags still hold them.

- `README.md` (the Paton 2011 reference, "Used for"): now says the structures were withdrawn "from the current version" on 2026-12-14, and that "the tags v0.5.0 to v0.10.6 still hold them", as the CHANGELOG and `SOURCES.md` already do. Nothing else changed.
- The CHANGELOG line stays as written (lead ruling; the auditor ruled it not a finding). The auditor's optional "replace them with structures of our own" wording was not adopted: the structures are removed, not replaced.
- **Suites not rerun.** The change is one README sentence; no code, test or data file changed. The audit runs the full suites once, on the final sha, in the next host gap.
- The three mission records (slice SPEC.md and PROGRESS.md, mission PROGRESS.md) left uncommitted by `progress --event audit_failed` are committed with this fix by explicit path. `progress --event executing` ran without refusal.
