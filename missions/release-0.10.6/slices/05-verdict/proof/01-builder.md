---
slice: OPR.0.10.6.5
candidate_sha: 09b5b0a77ffd259d0d960e004be128c7acd7eab2
artifact_type: guard
verdict: CLEAR
money_evidence: version 0.10.6, CHANGELOG, README, tutorials, design export;
  extras and no-extras suites exit 0, 0 Ir or NHC skips; scrub 0
---


# Builder evidence: OPR.0.10.6.5, the v0.10.6 verdict

Start `b862a1546e62cf2ff3e3db04ff845a1e80a18f56` (the promotion commit), build commit `09b5b0a77ffd259d0d960e004be128c7acd7eab2`. Builder evidence, not a QA verdict. CPU only:
no engine run, no replay, no dependency added, no third-party code read. No Ir coordinate, SI text or SI file name is in this file.
`<scratch>` is the builder's scratch folder, `<planning>` the lead's folder `drafts/v0.10.6-ir/`.

## 1. TJ's Phase 3 answer and the five ADR states

Answer, 2026-12-14, word for word: "1 confirm, 2 confirm, 3 confirm, 4 confirm, 5 confirm, 6 confirm; P1 A, P2 A, P3 A". Promotion commit
`b862a15`, 30 files.

States read from `lore/MAP.md` at Start (every Canon line there also reads "stale; still binding", from the updater's impact flags):

| ADR | State |
|---|---|
| ADR-0107 | CANON |
| ADR-0108 | CANON |
| ADR-0109 | SUPERSEDED by ADR-0110 |
| ADR-0110 | CANON |
| ADR-0111 | CANON |

No lore file was edited. The bodies of ADR-0110 and ADR-0111 still say "PROPOSED" in their own Status lines; they are approved and immutable.

## 2. Version

`pyproject.toml`, `src/eta_rxncat/__init__.py`, `uv.lock` (the project's own line only): 0.10.6. `tests/unit/test_package.py` asserts it (passed).

## 3. Every number in the CHANGELOG and README Features, and its record

| Number | Record |
|---|---|
| V1 +3.492, V2 −0.788, V3 +4.280, window 2.4 to 4.6, verdicts | `docs/prd/v0.10.6/ACCEPTANCE_RESULT.ir-ps-hydrogenation-faiges2021.json`, `tests/fixtures/v0.10.6/ir-ps-hydrogenation-faiges2021.uma/case_comparison.json` |
| +4.248, −1.226, +5.474 (derived) | the same records (`literature_value`, class `derived`) |
| The paper's 0.9 and 0.1, article Table 1, p. 3425 | slice 03 `proof/03-qa.md` (read in the article), the tutorial's table |
| 14.202, 13.61, window [10.61, 16.61], 10.602 (10.60) | `docs/prd/v0.10.6/ACCEPTANCE_RESULT.sn2-cl-identity-parthiban2001.json` |
| GFN2 −432.0 cm⁻¹, C–Cl 2.2111 Å, overlap 0.905, scores 0.784 | `tests/fixtures/v0.10.6/sn2-cl-identity-parthiban2001.gfn2/ts_review/ts_review.json` |
| UMA −439.2 cm⁻¹ | slice 04 `proof/02-qa.md` §1 |
| `L1_R` third run: −244.2, 0.4737, 0.478, 0.217, 0.092 Å (tutorial) | `tests/fixtures/v0.10.6/ir-ps-hydrogenation-faiges2021.uma/ts_review/ts_review.json` as summarised in slice 04 `proof/01-builder.md` §2, §3 |
| 33 plans, 305 stage keys | slice 01 `proof/02-qa.md` |
| 57.8, 52.9, 38.3 % skipped; 4.07 → 1.74, 3.32 → 1.2, 4.86 → 2.92 min | `docs/prd/v0.10.6/dedup_exact_bound.md` |
| "0 skipped" before | CHANGELOG `[0.10.5]` (0 of 17,767, 21,515 and 32,539) |
| Window 1.15 (was 1.2), 1.9; `L1_R` 1.2695 Å | ADR-0111; `src/eta_rxncat/core/ts_models.py`; slice 08 `proof/02-qa.md` |
| 0.40, 0.08 | ADR-0110; slice 04 `proof/01-builder.md` §3 |
| 30 files | `git show --stat b862a15` |
| [1.55, 2.55] Å (C–N, C–O); the 0.10 Å margin | ADR-0077; `src/eta_rxncat/core/ts_models.py` |
| The 0.03 margin that was dropped | ADR-0110 |
| `L1_R` paper geometry: no imaginary mode on UMA; `L1_S`'s: two | ADR-0110 |
| `L1_R` found in the second search, then a third from the shipped start | tutorial's `L1_R` section; slice 04 proofs |

## 4. The marker sweep

`grep -rniI 'pending.\{0,30\}confirm\|PENDING TJ' src tests/unit --exclude-dir=assets --exclude-dir=__pycache__` leaves four lines, all in
`tests/unit/test_identity.py` (`pending_confirmation` status values of fixtures), none about the C–N or C–O window.
`git diff b862a15 09b5b0a -- src/eta_rxncat/core/ts_models.py`: one comment line. No value and no assertion changed in the two test files (a
comment block, one assertion message, one docstring line).

## 5. Design export

| File | Source sha256 (`<planning>`, as the mission SPEC) | Exported sha256 |
|---|---|---|
| `Draft_PRD.md` | `7d2cbb97c9206a39b6c4a7a03ebeec3cce46e6805f511cf636d29ba4a9453c67` | the same (nothing to replace) |
| `RedTeam_Report.md` | `a7b88dcc999a6c9dde580bf46c0f6d7357943e615e9088bc3bd40ab1a2a72fe2` | `8ab4f9c51560d3b2c8c95cdfba018e439ec3a194d8c70395890ea36af7bc86e6` |

One replacement: one home-relative path, `~/` → `<home>/`. A search for queue ids, seat addresses, home paths and SI file names found no other.
Role words ("the lead", "the advisor") stay, as in the v0.10.5 export.

## 6. `COUNTS`

`scheduler_run.json` 87 → 89, `summary.json` 29 → 31; `plan.json` 74 and `run_data.json` 29 unchanged. Run at Start, before any edit,
`test_dump_stability.py` failed only `test_the_record_files_are_all_there` (1 failed, 256 passed, 5 skipped): every promoted record re-dumps
byte for byte. The new files are named in the docstring.

## 7. Clean-up

Deleted the slice 04 test folder `<scratch-root>/pytest-of-<user>/pytest-2427` (it held Ir structures) and the `pytest-current` link beside it.
The link pointed at `pytest-2429`, which did not exist.

## 8. Checks

Each ran inside the host line (`hacf-host.py job run --ram-mb 4096`, a host check first in the slot) with `TMPDIR` on disk,
`ETA_RXNCAT_XTB` and `ETA_RXNCAT_SI_DIR` set, on the diff that was committed (the diff's hash was the same at start, end and commit).

| Command | Exit | Result |
|---|---|---|
| `uv run --no-sync ruff check .` | 0 | All checks passed |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1703 files already formatted |
| `uv run --no-sync mypy` | 0 | no issues in 116 source files |
| `python3 tools/publish_scrub.py` | 0 | 5342 tracked files, 0 violations |
| `uv run --no-sync pytest -q -rs -p no:cacheprovider` (extras) | 0 | 5995 passed, 1 skipped (torch installed, real skip path), 273 deselected; 22:05 |
| `<scratch>/venv-noextras/bin/python -m pytest -q -rs -p no:cacheprovider` (`uv sync --frozen`, numpy 2.5.5, imports 0.10.6 from the checkout) | 0 | 5992 passed, 4 skipped (all fairchem not installed), 273 deselected; 17:08 |

**Ir and NHC skips: 0 in both forks.**

## 9. Ledger

- `hyper_ledger.py ensure-node --from-spec` exit 0: added `docs/tutorials/ir-ps-hydrogenation-faiges2021.md` to `eta_rxncat_scaffold`
  and nothing else. It skipped the glob `docs/prd/v0.10.6/**` (covered by the node's `docs/**`) and four files owned by
  `eta_rxncat_core` and `eta_rxncat_thermo`.
- `hypergraph_updater.py --from-diff b862a15... --apply --slice OPR.0.10.6.5 --json` ran once, after the build commit, exit 0: dirty
  `eta_rxncat_cli`, `eta_rxncat_core`, `eta_rxncat_scaffold`, `eta_rxncat_thermo`; blast radius marked `needs_review`; no stale lore.

## Deviations for the auditor

1. The updater reported `code graph stale_index` (the index was built before the edits), so the blast radius came from the git diff and
   the `files:` globs. It was not re-run. `src/eta_rxncat/__init__.py` is the only change to the public surface.
2. The `eta_rxncat_scaffold` node's description still says 0.10.5. `ensure-node` doesn't set it; it is the auditor's `apply-review`.
3. A no-extras suite run was added: the SPEC says "CPU suites" and the earlier verdicts ran both forks.
4. The design export keeps role words ("the lead", "the advisor"), as v0.10.5's did.
5. The tutorial keeps its sentence "Measured on 12-13, before this plan existed. The shipped plan runs it again" (a test pins it); the
   12-14 run's result is added after the table.

## Addendum, 2026-12-14: the CHANGELOG sentence about the design documents

The lead asked for it after reading the diff. Commit `03ad94f8b783f4ae64fc96ed906bf9f40458d7f0` changes only `CHANGELOG.md` (11 added lines, under "Documentation"): the two
design documents are kept as written at planning (2026-12-12), and the entry replaces them where they differ. It names five points: derived
values under "Paper", the paper's reversal between the ligands, the SI's licence, V1's window, and `L1_R` (no transition state, V2 and V3
missing, check value 0.45). The fifth is beyond the lead's four. The exported documents are unchanged.

| Command | Exit | Result |
|---|---|---|
| `uv run --no-sync pytest -q -p no:cacheprovider` on `test_run_plan_candidate.py`, `test_doc_refs.py`, `test_identity.py`, `test_media.py`, `test_references.py`, `test_publish_scrub.py`, `casestudy/test_ir_tutorial.py` | 0 | 347 passed, 2 skipped |
| `uv run --no-sync ruff check .` | 0 | All checks passed |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1704 files already formatted |
| `python3 tools/publish_scrub.py` | 0 | 5343 files, 0 violations |
| `git diff --check` | 0 | |

No full suite: only CHANGELOG text changed.
