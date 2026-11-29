---
slice: OPR.0.8.0.18
candidate_sha: a063273
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: B3LYP cart-d row 3.13e-5 appended (47 to
  48), routes unchanged; full pytest 3430 passed; ruff, format oracle, mypy exit
  0"
---

# Execute proof: OPR.0.8.0.18 A second functional for the Cartesian-d class

Builder record, not a QA verdict. Start `19342a2`; code commit `a063273`.

## The measurement and the outcome (requirement 1), read before any code change

`~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/pm4b_s6c_b3lyp.json` (script
`~/.cache/eta-rxncat-tmp/v080dft2/pm4_s6c_b3lyp.py`, write-up `PM34.md` "Step 6c"; rc 0, wall
3:56.64): B3LYP/6-31G(d), `cartesian_basis` true, nao 140, grids 3, TS1a_n.

- max |dH| = 3.1336725557048334e-05 Eh/Bohr^2 at element (0, 14); 0 elements above 1e-4.
- imaginary frequency -447.293 (analytic) vs -447.127 (FD) cm^-1; max |dnu| 0.179 cm^-1.
- Outcome: **Keep** (SPEC Outcome line; replan 3, `8758926`).

TJ, row `qitem-20261129043311-aa53fcfae8eb33c4`: "Measure a 2nd functional". No GPU or DFT job
was run by this slice.

## Record (requirement 2)

Generator `~/.hacf/eta-rxncat-hacf/evidence/v080-slice18-raw/make_gpu_support_v4.py`; it asserts
the old rows and the analytic class list are unchanged. `git diff 19342a2 a063273 --
docs/prd/v0.2.0/evidence/pyscf-gpu-support.json`: one row appended (47 to 48, the earlier rows
untouched), plus `generated_at_utc`, `commit_base`, `generated_by`, `method`, `classes_covered`.
`routing.analytic_classes` and `verdict` were regenerated and did not change. The new row has no
`limit` and no `approved_by`.

## Routes (requirements 3 and 4), `tests/unit/engines/test_gpu_hessian_record.py`

- `test_the_cartesian_class_does_not_depend_on_the_functional[m06-2x|b3lyp|pbe0]` (new): one cart
  class, analytic; pbe0 is the unrecorded functional;
- `test_the_second_cartesian_row_meets_the_default_limit` (new): two cart rows; B3LYP passes 1e-4;
- `test_every_spherical_route_is_unchanged`, `test_the_spherical_table_is_the_v071_table`,
  `test_routing_constant_equals_record` (unchanged), and
  `test_gpu_support_record_matches_code` in `test_pyscf_gpu.py` (unchanged).

The class table, `HessianClass`, `gpu_ks_hessian_class`, `classes_from_record`, engine.py, stage
keys and engine identity are unchanged; `gpu.py` changes only the table docstring.

## Commands and exit codes

- `python3 .agents/scripts/hyper_codegraph.py index`: `index: ok`, exit 0 (before the build and
  again before the updater).
- `hyper_spec.py resolve`: exit 0; `progress --event executing` exit 0, `executed` exit 0.
- generator: `timeout 3600 uv run python make_gpu_support_v4.py <record> <record> <6c json>`,
  exit 0, 48 rows.
- `timeout 3600 uv run pytest tests/unit/engines/test_gpu_hessian_record.py
  tests/unit/engines/test_pyscf_gpu.py tests/unit/test_references.py -q`: exit 0, 144 passed,
  19 deselected.
- `uv run ruff check .`: exit 0. `uv run ruff format --check . --extend-exclude spec/archive
  --extend-exclude spec/process`: exit 0, 995 files. `uv run mypy`: exit 0, 101 files.
- `timeout 3600 uv run pytest` (TMPDIR and ETA_RXNCAT_XTB set), once: exit 0, 3430 passed,
  4 skipped, 203 deselected, 231.94 s. `free -g` just before: 12 GiB available. The default
  marker filter excludes gpu, mlip, xtb, e2e, acceptance and slow.
- `git commit`: exit 0 (pre-commit ruff passed), `a063273`, Thomas J. L. Mustard Ph.D.
  <tjmustard@mustardfamily.com>.
- `hyper_ledger.py ensure-node --from-spec`: exit 0.
- `hypergraph_updater.py --from-diff 19342a2 --apply --slice OPR.0.8.0.18 --json`, once: exit 0.
- `hyper_lore.py note`: exit 0.

## Ledger

- `eta_rxncat_engines` files before: `src/eta_rxncat/engines/**`, `tests/unit/engines/**`,
  `tests/acceptance/**`. After: the same three plus the exact path
  `src/eta_rxncat/engines/pyscf_gpu_cpu/gpu.py` (redundant under the first glob). Skipped: the
  test glob (covered), and the record, CHANGELOG and ledger (owned by other nodes).
- Description unchanged, 1420 chars before and after.
- Updater dirty: cli, core, engines, hw_probe, scaffold, store (the ledger path is in the diff and
  several nodes own it). Radius: cli, conformers, core, energetic_span, engines, enumerator,
  hw_probe, integration, mapping, optimize, review, scaffold, scheduler, selectivity,
  species_runner, store, thermo.
- `unmapped`: the two untracked `.claude/settings.local.json.bak-*` files, mission PROGRESS and
  this slice's SPEC/PROGRESS, and untracked files under `spec/archive/` and `spec/process/` (names
  only, as the updater printed them; none was read).
- `lore_stale_candidates`: none; no lore file changed.

## Deviations for the audit to rule on

1. **SPEC contradiction on the row's limit.** The "Keep" bullet says the row carries `limit: 2e-4`
   and `approved_by` and asks to widen the own-limit test to two rows. The later "Outcome" line
   says Keep with **no** own `limit` and no `approved_by`, and the lead's row says the same. Built
   the Outcome line.
2. **The own-limit test could not stay literally "as is"** (Outcome line): it unpacked the single
   Cartesian row and equated Cartesian rows with limited rows, both false with a second row. Name
   kept; it now selects rows with `limit`, asserts they equal rows with `approved_by`, and its
   remaining assertions are unchanged. The B3LYP checks are in the new record test.
3. The module docstring of the test file was rewritten to name both measurements and cite
   M06-2X, 6-31G(d), GPU4PySCF and B3LYP (all already in README References).
4. README near line 109 still says the class "does not include `cartesian_basis`"; outside this
   slice's touches, already noted for slice 17.

## Not done

Nothing in the task list. No push, tag or promote.
