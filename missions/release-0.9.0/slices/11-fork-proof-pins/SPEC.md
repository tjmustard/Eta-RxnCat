---
id: OPR.0.9.0.11
slice: 11-fork-proof-pins
mission: release-0.9.0
status: active
stage: wip
verified: "2026-12-02 against scaffold (hyper_scope slice create)"
created: "2026-12-02"
intent: "Make the full default suite pass in both uv.lock numpy forks (extras numpy 2.4.6, no extras numpy 2.5.5) by comparing the eight float-output pins to committed snapshots whose sha256 equals the unchanged pins at a 1e-12 relative tolerance, and the geomeTRIC dihedral test to its documented recovery ladder, with tests only and no re-pin."
depends_on: [OPR.0.9.0.9]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: null
parent: null
hacf_touches: ["tests/unit/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Fork-proof pins — the full suite passes in both uv.lock numpy forks

## Intent

The default suite passes in **both** environments that `uv.lock` resolves. **Extras:**
`uv sync --extra gpu --extra mlip-uma --extra opt-geometric` (SR-5) gives numpy 2.4.6; every engine and
E2E run uses it. **No extras:** a plain install gives numpy 2.5.5 on Python ≥ 3.12; users install
this way. Eight byte pins on float output hold in only one fork. Each is repaired by the smallest honest
change: tests only, no product code, and no silent re-pin (mission R34, T19; lead ruling, 12-02).

Context the builder needs:
- **The 8 tests (at `c30047c`):**

  | Test | Holds in | Fails in | What differs |
  |---|---|---|---|
  | `tests/unit/orchestrator/test_plan_compat_v090.py::test_the_projection_is_byte_equal_to_the_base` (`default`, `fall_through`, `two_levels`) | no extras | extras | `nodes/{R,Dn}/g_hartree_by_level/*` at relative 3.6e-15. Nothing else: stage keys, statuses, pruning, selectivity and tasks are equal. |
  | `tests/unit/thermo/test_ts.py::test_minimum_path_output_unchanged_since_start` (`butane_anti`, `water`) | no extras | extras | `frequencies_cm1`, entropy and thermal-correction floats, relative ≤ 2.6e-14. `gibbs_free_energy_hartree` is equal in both forks. |
  | `tests/unit/optimize/test_optimize_geometric.py::test_planar_t1_dihedral_constraint` | no extras | extras | With numpy 2.4.6 the first `tric` step fails, and the documented ladder converges on `tric_tight_trust`: `recovery_steps == ["tric", "tric_tight_trust"]`, 92 steps, E 0.015977 Eh. With 2.5.5 `tric` converges directly: `["tric"]`, 127 steps, E 0.022438 Eh. Both are converged with \|φ\| ≤ 0.01° and the same constraint string. Only the `recovery_steps == ["tric"]` assert fails. |
  | `tests/unit/orchestrator/test_no_embedding_plan.py::test_a_run_whose_embedding_succeeds_is_byte_equal_to_the_start_sha` (`default`, `fallback`) | extras | no extras | The same toy runs as the first row. Slice 09 took its pins in the extras env; its default projection pin `6c7fbb95…` is the extras form of `test_plan_compat_v090`'s `9e4e9bf4…`. |

- **The cause is numpy alone (resolve's evidence, 12-02; host-queue jobs; evidence in
  `<home>/.cache/eta-rxncat-tmp/s11/`, outside the repo):**
  - main `.venv` (numpy 2.4.6, scipy 1.18.1, torch 2.13.0): the first 6 fail;
  - scratch no-extras venv (numpy 2.5.5, scipy 1.18.1, **no torch**): the first 6 pass;
  - the same scratch venv with **only** numpy swapped to 2.4.6 (still no torch): the first 6 fail, and
    every dumped value is byte-equal to the main `.venv`'s. So torch is not a factor.
  - Shared packages differ only in numpy and setuptools.
  - Full default suite in the no-extras venv at `c30047c` (clean worktree): 2 failed (the
    `test_no_embedding_plan` pair), 4237 passed, 5 skipped, 248 deselected.
- **Why these are test defects, not product defects:**
  - The projection and thermo outputs agree to ≤ 3e-14 relative, which is LAPACK/ufunc last-bit
    rounding. No key, status or decision differs.
  - The geometric difference is the optimizer taking its documented recovery ladder. The class
    docstring (`optimize/geometric_impl.py`, `GeometricOptimizer`) already says a soft constrained
    case can converge to a different minimum when the arithmetic changes. The test's own contract
    (R42/H15 in its docstring) is "converges within 0.1 degrees", and both forks meet it.
- **The fix, per test (one comparison helper, no copies):**
  - **Snapshot plus tolerance, for the projection, thermo and slice-09 pins.**
    - Commit the pinned output as a JSON snapshot under the test's existing `data/` directory (`tests/unit/orchestrator/data/`), or create a `data/` directory beside the thermo test.
    - The snapshot holds the **exact canonical bytes** whose sha256 is the existing pin. The test asserts `sha256(snapshot bytes) == <the existing pin constant>`, so the snapshot provably is the base output. That is the "no silent re-pin" guarantee.
    - Then compare the live output to the snapshot structurally: same keys and list lengths, and every str, int, bool and None exactly equal. A float equals only by `math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-15)`, and an int never equals a float.
    - Make the snapshots in the fork where each pin holds: no extras for `test_plan_compat_v090` and thermo, extras for `test_no_embedding_plan`. The sha256 check fails if the wrong fork was used.
    - Keep the pin constants and their provenance comments (base `4fcc4c7`, start `4c4dfdf`, start `33e1cd7`). Add one line saying which fork they were taken in.
  - **Thermo:** keep `assert result.gibbs_free_energy_hartree == START_GIBBS_HARTREE[name]` as it is;
    it holds in both forks. Replace only the digest assert with the snapshot comparison of
    `result.model_dump(mode="json")`.
  - **`test_no_embedding_plan`:** both the record (walls zeroed by the existing `zero_walls`) and the
    projection go through the snapshot comparison. Keep `zero_walls` and `WALL_KEYS` unchanged.
  - **Geometric:** replace `assert result.recovery_steps == ["tric"]` with: `result.converged` is True,
    and `result.recovery_steps` is a non-empty prefix of the ladder's step names, which starts with
    `"tric"`. Read the names from `GeometricOptimizer.ladder(<resolved default options>, True)`; do
    not hardcode them. Keep the dihedral ≤ 0.1° assert and the constraint-string assert.
    `test_planar_t1_dihedral_on_hdlc` and `test_constrained_run_is_reproducible` are unchanged.
  - **The helper:** one function (for example `assert_json_close(actual, expected, *, rel_tol, abs_tol)`). On a mismatch it names the first differing JSON path. It lives in one module that both test directories import, and the builder picks where. It needs its own unit tests:
    - equal trees pass;
    - a float off by 1e-9 relative fails;
    - a changed string, int or bool fails;
    - a missing key, an extra key or a different list length fails;
    - `1` against `1.0` fails.
- **Seat rules (every slice; mission §5 Slice rules SR-1…SR-7 are normative):**
  - **SR-1 Publish:**
    - `python3 tools/publish_scrub.py` exits 0 before each commit. Raise no baseline without a lead ruling.
    - Proofs use the `<home>`/`<seat>`/`<queue-item>`/`<planning>` placeholders.
    - Commit messages carry no queue ids, seat addresses or home paths.
  - **SR-2 Heavy runs:** none. The two-fork suite runs are CPU-only, through the host queue
    (`hacf-host.py job run --ram-mb 4096`), with a blocking host check first.
  - **SR-3 Candidates:** never read `spec/archive/` or `tests/candidate_outputs/`. Only TJ promotes.
  - **SR-4 Lessons:** unit-suffixed keys; compare lists without regard to order; contracts exactly as mission §5 names them.
  - **SR-5 Process:**
    - Environment and scripts:
      - `TMPDIR` on disk, never `/tmp`.
      - Run every framework script with `python3`.
      - **Never a bare `uv sync` on the main checkout.** The only allowed form is `uv sync --extra gpu --extra mlip-uma --extra opt-geometric`.
      - In the main checkout, run pytest and mypy as `uv run --no-sync …`, so the `.venv` fork is never changed.
      - **The no-extras fork:** a scratch venv **outside** any worktree and outside `.venv`, made from the main checkout with `UV_PROJECT_ENVIRONMENT=<home>/.cache/eta-rxncat-tmp/<dir>/venv-noextras uv sync --frozen`. That never touches `.venv`. Remove it afterwards with a literal path.
    - Ledger and checks:
      - Task 1: `python3 .agents/scripts/hyper_codegraph.py index` (prints `index: ok`).
      - After the commit, run `hypergraph_updater.py --from-diff <start> --apply` **once**. Re-index first; a rerun needs `git restore spec/compiled/architecture.yml` and a disclosure.
      - Never edit `architecture.yml` by hand.
      - The ruff format oracle is only `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`.
    - Edits and staging:
      - Edits via Write/Edit only. Plain literal `rm -f`; never `rm -rf` on a computed path.
      - Stage named files only.
      - No push, tag or promote.
      - Never touch older missions or `PRDs/`.
      - No new dependency.
    - Commit:
      - Commit under this machine's git identity. End with exactly these two lines, version from `.agents/hacf-manifest.json` at commit time:
        - `Agentic-Assistant: OpenRig (Claude Code harness) · model <model-id>`
        - `Agentic-Framework: HACF v<version> (OpenRig)`
      - No co-author trailer; never `--no-verify`.
      - Ledger description cap 2000 chars (compress above 1700, counts in the proof).
  - **SR-6 Citations:** nothing new is shown. `tests/unit/test_references.py` stays green.
  - **SR-7 Clean room:** never open, clone, fetch or search Eta_Scripts or nMAP. geomeTRIC stays a black box through eta's wrapper.

## 1. The Confidence Mandate

**Score: 9/10.**
- The cause was measured, not inferred:
  - the 6 tests in both forks, plus a numpy-only swap that reproduces the extras values byte for byte without torch;
  - the full suite in the no-extras fork, which found the other 2.
- The differing values were diffed field by field (largest relative difference 2.6e-14). Every non-float field is equal.
- The snapshot's sha256 check ties each new comparison to the existing pin, so the baseline cannot move unnoticed.

Residual:
- `rel_tol=1e-12` leaves ~40× margin over the observed spread. A future numpy that moves these values by more than 1e-12 relative fails the test. That is wanted: it is no longer last-bit noise.
- The geometric case reaches two different constrained minima (0.0160 vs 0.0224 Eh) depending on numpy's last bits. That is documented optimizer behaviour and out of scope here (see Negative Space). The lead decides whether it needs product work.

## Mini-requirements

1. **The helper.** One JSON-tree comparison: exact on str/int/bool/None, keys and lengths; floats by
   `math.isclose(rel_tol=1e-12, abs_tol=1e-15)`; never int against float. Its unit tests cover each
   case listed in Context, and a mismatch message names the JSON path.
2. **Snapshots are the base.** For each of the 7 pinned outputs:
   - 3 projections in `test_plan_compat_v090`;
   - 2 thermo results;
   - 2 records plus 2 projections in `test_no_embedding_plan`.

   The committed snapshot's sha256 equals the existing pin constant, and the test asserts it. No pin constant changes value.
3. **The pins compare with tolerance.** The 5 projection/thermo/record tests compare the live output to the snapshot with the helper. The thermo Gibbs equality assert is unchanged.
4. **Geometric.** The test asserts convergence, |φ| ≤ 0.1°, the constraint string, and that
   `recovery_steps` is a non-empty prefix of the ladder names (read from `GeometricOptimizer.ladder`) that starts with `"tric"`.
5. **Both forks green.** Run the 8 tests, then the full default suite, in both forks, each through the host queue. Record numpy and scipy versions, the command and the exit code for each:
   - extras: the main `.venv` via `uv run --no-sync`;
   - no extras: a scratch venv per SR-5.

   Both must report 0 failed. Remove the scratch venv afterwards.
6. **The tests still catch a real change.** One test per kind (projection, thermo, record) feeds the
   helper the snapshot with one float scaled by (1 + 1e-9) and asserts that it fails. One test changes a stage key or status string and asserts that it fails.

## 3. Implementation Plan (Task List)

- [ ] Index; reproduce the 8 failures (6 in extras, 2 in no extras) at the start sha.
- [ ] Helper and its tests (requirement 1).
- [ ] Generate each snapshot in the fork where its pin holds, check its sha256 against the pin, commit it,
  and switch the 5 tests to it (requirements 2, 3, 6).
- [ ] Geometric assert (requirement 4).
- [ ] Both-fork runs of the 8 tests and the full suite; required checks; commit; run the updater once (requirement 5).

## 4. The Negative Space (Constraints)

- **DO NOT** change any product code under `src/`. If the evidence shows a product fault, stop and report it to the lead.
- **DO NOT** change any pin constant's value, or re-pin to whatever the current env gives. A snapshot whose sha256 does not equal the existing pin is a stop, not a re-pin.
- **DO NOT** widen the tolerance past `rel_tol=1e-12` or compare non-float fields with any tolerance.
- **DO NOT** loosen the geometric dihedral bound (0.1°) or pin a per-fork `recovery_steps`. Do not touch `test_planar_t1_dihedral_on_hdlc` or `test_constrained_run_is_reproducible`.
- **DO NOT** change `uv.lock`, `pyproject.toml` or any dependency to unify the forks.
- **DO NOT** run a bare `uv sync` or a syncing `uv run` on the main checkout.

## Proof contract

- [ ] Helper and its unit tests, every case listed in the requirement (requirement 1).
- [ ] Each snapshot's sha256 equals its unchanged pin constant (requirement 2).
- [ ] The 5 pin tests use the helper; the Gibbs assert is unchanged (requirement 3).
- [ ] Geometric assert per the ladder prefix (requirement 4).
- [ ] The 8 tests and the full suite are green in both forks, with versions, command and exit for each (requirement 5).
- [ ] Mutation tests: a 1e-9 relative float change and a changed key string both fail (requirement 6).

## Source material

- Mission §5: R34, T19, R29 (projection byte-equality), R32 (slice 09's pins), SR-5.
- Evidence: resolve's two-fork runs and the numpy-only swap (12-02); slice 09's build report ("Pre-existing failures").
- Code: `tests/unit/orchestrator/test_plan_compat_v090.py`, `tests/unit/orchestrator/test_no_embedding_plan.py`, `tests/unit/thermo/test_ts.py`, `tests/unit/optimize/test_optimize_geometric.py`, `src/eta_rxncat/optimize/geometric_impl.py` (`GeometricOptimizer`, `ladder`), `src/eta_rxncat/orchestrator/scheduler.py` (`canonical_json`, `result_projection`), `uv.lock` (resolution markers).

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.9.0.9 (its pin test is amended here).
- **Build order:** after slice 10's audit, and before slice 06's audit and slice 07, whose verdict runs the real suites. The files are disjoint from slice 10's (`five_tier.py`, `test_five_tier_harness.py`) and from slice 06's.
