---
slice: OPR.0.8.0.4
candidate_sha: "1713000"
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: 24-combination route tests, record diff
  one row; full pytest 3182 passed; ruff, format oracle, mypy exit 0"
---

# Execute proof: OPR.0.8.0.04 GPU KS Hessian routing keyed on cartesian_basis

Builder record, not a QA verdict. Start `bd5ffe8`; code commit `1713000`.

## TJ's answer (requirement 1), recorded before any code change

Row `qitem-20261129020245-e7ee95b660331544`, closed by `advisor-lead@kernel` at 02:42:17Z 11-29,
resolution verbatim: "TJ: A: analytic, 2e-4 limit (Recommended) - relayed". Mission TJ table
(41c3c59): "A: analytic, 2e-4 limit (Recommended)". Option A built. It is also in the
`executing` event detail.

## Route tests (requirements 2 and 3)

`tests/unit/engines/test_gpu_hessian_record.py` (99 tests collected, offline, fake GPU):

- `test_every_spherical_route_is_unchanged`: 24 combinations (RKS/UKS, none/C-PCM/IEF-PCM, ECP,
  grids 3/9) x `cartesian_basis` unset and False, against a frozen copy of the v0.7.1 table;
- `test_the_spherical_table_is_the_v071_table`;
- `test_a_cartesian_stage_is_analytic_only_for_the_recorded_class`: the same 24 at True; analytic
  only for (RKS, none, no ECP, 3), FD otherwise;
- `test_a_row_is_judged_by_its_own_limit_else_the_default`,
  `test_one_rows_limit_does_not_cover_another_row_or_class`.

## Record and table (requirement 4)

`test_routing_constant_equals_record` (now also compares `routing.analytic_classes`),
`test_only_the_approved_cartesian_row_has_its_own_limit`, and the unchanged-file test
`test_pyscf_gpu.py::test_gpu_support_record_matches_code`.

Record diff (`git diff bd5ffe8 1713000 -- docs/prd/v0.2.0/evidence/pyscf-gpu-support.json`):
one row appended (`ts1a_n`, `m06-2x`, `6-31g*`, `cartesian_basis: true`, grid 3,
`max_abs_analytic_minus_fd` 0.00012103560288001525, `limit` 0.0002, `approved_by` naming TJ's
row); `analytic_classes` entries gain the fifth field and the one cart class; header text fields
(timestamp, commit_base, generated_by, method, criterion, classes_covered, routing.rule) updated.
No existing row changed; verdict values unchanged.

Generated, not hand-edited: new seat command
`~/.hacf/eta-rxncat-hacf/evidence/v080-slice04-raw/make_gpu_support_v3.py` (extends the
`make_gpu_support_v2.py` path), reading `v080-resolve/pm4b_s6b_matched.json`. No GPU job ran.

## Checks (requirement 5), `TMPDIR` and `ETA_RXNCAT_XTB` set

| Command | Exit | Result |
|---|---|---|
| `timeout 3600 uv run ruff check .` | 0 | All checks passed |
| `timeout 3600 uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 961 files already formatted |
| `timeout 3600 uv run mypy` | 0 | no issues in 95 source files |
| `timeout 3600 uv run pytest -p no:cacheprovider` | 0 | 3182 passed, 202 deselected, 219 s |

No stage key changed: the diff touches no stage or key code; `test_pyscf_cartesian.py` key tests
pass in the suite.

## Ledger

- `ensure-node --from-spec`: appended the two exact paths `gpu.py` and `engine.py` to
  `eta_rxncat_engines` (both already under `src/eta_rxncat/engines/**`); the three prior globs
  are kept. Skipped: the test glob (covered by `tests/unit/engines/**`), and the record,
  CHANGELOG and ledger (owned by other nodes).
- engines description: 1694 -> 1683 chars (dropped "(v0.2.0)" and "internal", routing phrase
  updated for the cart field).
- `hyper_codegraph.py index`: ok before the build and before the updater. Updater run once,
  `--from-diff bd5ffe8`, exit 0.
