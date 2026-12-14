---
id: OPR.0.10.6.8
slice: 08-ch-window
mission: release-0.10.6
status: active
stage: wip
verified: "2026-12-13 against scaffold (hyper_scope slice create)"
created: "2026-12-13"
intent: "The forming C-H distance window starts at 1.15 A instead of 1.2 (ADR-0111), so every reference structure clears it by at least 0.10 A; no plan digest, stage key or stored verdict changes."
depends_on: [OPR.0.10.6.7]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_core
parent: null
hacf_touches: [src/eta_rxncat/core/ts_models.py, tests/unit/core/test_ts_windows.py, tests/unit/thermo/test_ts_pair_windows.py, tests/unit/casestudy/test_ir_case.py]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0077, ADR-0086, ADR-0099, ADR-0111]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the forming C–H window starts at 1.15 Å

`depends_on`: slice 07 (OPR.0.10.6.7), audited, **and the lead's history rewrite, done**. Start only when the lead releases it. Node: `eta_rxncat_core`. CPU only: no
engine run.

## Intent

`("C", "H")` in `FORMING_DISTANCE_WINDOWS_ANGSTROM` goes from (1.2, 1.9) to (1.15, 1.9) Å. TJ, 2026-12-13: "B: window starts at 1.15 Å".

**Why.** ADR-0077 wants every reference distance at least 0.10 Å inside its window. The paper's L1_R has a forming C–H of 1.2695 Å, which clears 1.2 by only
0.0695. It clears 1.15 by 0.1195. ADR-0111 has the reasoning and the cost.

### Files

| File | Change |
|---|---|
| `src/eta_rxncat/core/ts_models.py` | The value, and its comment: TJ 2026-12-13, ADR-0111. The only `src/` change |
| `tests/unit/core/test_ts_windows.py` | `PINNED_TABLE`; the lookup test's (1.2, 1.9); the containment test also reads the four Ir distances below |
| `tests/unit/thermo/test_ts_pair_windows.py` | The window in the module docstring and in two assertions. The distance used as "outside" was 1.15, which is now the edge, so it becomes 1.10. 1.17 joins the "inside" list. The docstring follows |
| `tests/unit/casestudy/test_ir_case.py` | One new test, under `requires_ir`: the four numbers equal the distances in the structures, to 0.0001 Å |

**The four Ir distances** (C–H at the paper's geometry). They are committed as numbers, because the structures are outside git:

| L2_S | L2_R | L1_S | L1_R |
|---|---|---|---|
| 1.3585 | 1.3851 | 1.4129 | 1.2695 |

In the table's other lines, `1.2` stays: line 171's wide window and the `1.2` in `test_ts_pair_windows.py:67` belong to other checks.

### What the change moves

**Measured:** the full CPU unit suite on a clone with only the value changed gave 5 failed, 5,892 passed, 55 skipped. The five are in the two window
test files:
- `test_pinned_values_need_tjs_reapproval`
- `test_the_window_lookup_uses_the_table_else_the_global_default`
- `test_h_c_uses_its_table_window` (2)
- `test_the_cu_plans_bonds_look_up_their_own_windows`

**What doesn't move:**
- **No plan digest, stage key or frozen atom.** The window is in no stage key, so cached stages stay valid. A run judges its saddles again. NHC's pins,
  which need its SI, passed too (red team: 441 passed, 0 skipped).
- **No stored verdict.** The window only widens, and no TS found so far has a forming C–H between 1.15 and 1.20 Å. ADR-0111 has the counts.
- **One stored record names the old window:** `tests/fixtures/v0.10.0/cu_ts.uma/gate_diagnosis.json` (C–H 1.578 Å, accepted). It says what was used then, so it
  stays.
- **The topology check** reads only the upper bound.

## 1. The Confidence Mandate

**Score: 9/10.** The change ran through the whole unit suite on a clone. The census covers 104 of the 108 committed plans. The other four are NHC's, whose forming bonds are
C–C.

Residual: members that an earlier sampling run refused and didn't store can't be checked. Nothing that is stored depends on them.

## Mini-requirements

1. The table reads (1.15, 1.9) for C–H. No other entry and no other constant changes.
2. Every reference distance clears its window by at least 0.10 Å, the four Ir ones included.
3. 1.10 Å is refused and 1.17 Å is accepted.
4. Only the tests named here change. Any other failure is a stop.

## 3. Implementation Plan (Task List)

- [x] `hyper_codegraph.py index`; progress `executing`; record the Start sha.
- [x] Tests first: see them fail on the old value.
- [x] The value and its comment.
- [x] The suites with the SI and without it (through the line, 4096 MiB). Scrub.
- [ ] Mutations: 1.2 and 1.17 as the lower bound must each fail a test.
- [ ] Commit named files; updater once; proof; progress `executed`; hand back.

## 4. The Negative Space (Constraints)

- **DO NOT** change another window, the 0.10 Å rule, the global window, a check value or the topology check.
- **DO NOT** edit a stored record, the CHANGELOG, ADR-0077 or ADR-0086.
- **DO NOT** write ADR-0111 as approved. Its state is in `lore/MAP.md`.
- **DO NOT** commit or print an Ir coordinate.

## Proof contract

- [ ] The diff of `ts_models.py`: one value and its comment.
- [ ] Each test that changed, and the sentence that no other did. Both mutations.
- [ ] The clearance of every reference distance, the four Ir ones included.
- [ ] Both suite states: command, exit, totals. With the SI: **the number of Ir and NHC skips, which is 0.**
- [ ] ruff, the ruff format oracle, mypy, pytest (both suite forks) and the scrub, each with command and exit.

## Source material

- ADR-0111, ADR-0077, ADR-0086.
- `<ext-si>/evidence/census.out` and `suite-wt-window.txt` (`<ext-si>` is the lead's folder `drafts/v0.10.6-ext-si/`).

## Intent visual

N/A. One number changes.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 07 (OPR.0.10.6.7), audited, and the history rewrite after it.
