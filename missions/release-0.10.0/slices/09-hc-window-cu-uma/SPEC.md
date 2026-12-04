---
id: OPR.0.10.0.9
slice: 09-hc-window-cu-uma
mission: release-0.10.0
status: active
stage: wip
verified: "2026-12-04 against scaffold (hyper_scope slice create)"
created: "2026-12-04"
intent: "Add TJ's forming H-C distance window of 1.2-1.9 Angstrom for every forming H-C bond with its tests, mutation pins and the gate-diagnosis step in the repository, then re-locate the Cu TS on UMA with its committed plan and compute the Cu minimum by R14b, handing the candidate sets to the operator with a sha256 manifest."
depends_on: [OPR.0.10.0.4, OPR.0.10.0.5]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: null
parent: null
hacf_touches: [src/eta_rxncat/core/ts_models.py, tests/unit/core/test_ts_windows.py, tests/unit/thermo/test_ts_pair_windows.py, tests/unit/review/test_export_pair_window.py, tests/unit/orchestrator/test_pair_window_invariance.py, tests/e2e/gate_diagnosis.py, tests/unit/orchestrator/test_gate_diagnosis.py, tests/e2e/acceptance_record_v0100.py, tests/unit/test_dump_stability.py, "tests/e2e/data/openconf_cu/**", "tests/candidate_outputs/v0.10.0/**", "docs/prd/v0.10.0/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: 09-hc-window-cu-uma

## Intent

Add TJ's forming H–C distance window, 1.2–1.9 Å, for every forming H–C bond (TJ Q-HC1 A; mission R23,
T21, PM12), with its tests, mutation pins and the gate-diagnosis step moved into the repository
(R23b; slice 05 audit finding 1). Then, after that code is committed, re-locate the Cu TS on UMA with
its committed plan and compute the Cu minimum by R14b. These are slice 05's requirements 2 (UMA) and 3,
deferred to this slice by the lead's ruling. The candidate sets go to the operator with copy commands, a
sha256 MANIFEST and a commit message, because seats cannot write `tests/candidate_outputs/`.

Context the builder needs:
- **Why.** Slice 05's UMA Cu TS failed only on `forming_distance_out_of_window`: H79–C81 1.5778 Å,
  below the global 1.90 Å minimum. One imaginary mode at −943.66 cm⁻¹, active-core fraction 0.926,
  forming-stretch overlap 0.544, in phase, and Cu78–C80 2.0696 Å inside the window (slice 05 proof
  `02-qa.md`). H–C had no element-pair entry: `ts_models.py` left X–H to v0.10.5. TJ chose 1.2–1.9 Å
  for every forming H–C bond, not only Cu, after it was checked against the TSs TJ judged good.
- **The 83-TS check is done (PM12, mission NOTES "H–C window check (replan 5)").** 7 good TSs list a
  forming H–C bond, at 1.2695–1.4351 Å, all inside. The Cu TS is 1.667 Å (eSEN seed), 1.578 Å (UMA) and
  1.520 Å (GFN2). The 5 NHC TS5RR/TS5SS TSs list no forming bond. Resolve measured them: all 5 form
  C3–C71 (2.18–2.37 Å), which dominates the imaginary mode in the 3 that store one. The proton relay moves
  H86 between O69 and N85 (H–O/H–N), so none has a forming H–C bond. The only judged H–C outside the window is a TJ "bad" (2.07 Å). **No outlier.** The
  builder cites PM12 in the proof and does not re-derive it from the planning files.
- **Step 0, offline, before any heavy job.**
  - **(i) The window.** In `src/eta_rxncat/core/ts_models.py`, `FORMING_DISTANCE_WINDOWS_ANGSTROM`
    gains `("C", "H"): (1.2, 1.9)`, with a comment citing TJ Q-HC1 A and PM12. The values are TJ's, so
    they carry no "pending TJ confirmation" marker. The C–N/C–O marker stays as it is. The docstring
    says that X–H pairs other than C–H still use the global window. `check_forming_window_table`
    accepts the entry (width 0.7 Å, inside the envelope). Nothing else in `thermo/ts.py`, the gate
    sets, `TSValidationOptions` or any plan changes.
  - **(ii) Tests, CPU only.**
    - `tests/unit/core/test_ts_windows.py`:
      - `PINNED_TABLE` gains the H–C entry.
      - The "no X–H" assertion becomes "C–H is the only entry containing H".
      - The containment test's references gain the committed Cu TS H79–C81 (1.667 Å, read from
        `tests/e2e/data/openconf_cu/cu_ts.uma.plan.yaml`), so every table pair has a committed reference
        cleared by ≥ 0.10 Å on both sides.
      - The lookup test moves `("C", "H")` and `("H", "C")` to `(1.2, 1.9, "element_pair")` and keeps
        `("H", "N")` and `("H", "O")` on the default.
    - `tests/unit/thermo/test_ts_pair_windows.py`:
      - `("C", "H")` leaves `test_other_pairs_keep_the_global_window`.
      - A new H–C test: 1.15 and 1.95 Å fail `forming_distance_out_of_window`; 1.25, 1.578 and 1.85 Å
        pass. The verdict records `forming_windows_angstrom` (1.2, 1.9) and source `element_pair`.
      - The Cu plan's bonds look up as `79-81` → H–C `element_pair` and `78-80` → C–Cu `default`.
    - `test_pair_window_invariance.py` and `test_export_pair_window.py` stay green. Touch them only if
      an assertion names the H–C default, and record any such change.
  - **(iii) Blast radius, measured.** A census script (in the proof, CPU) lists every forming bond by
    element pair in the committed plans (`tests/e2e/data/**`) and in `tests/fixtures/**`. Resolve's census
    of the loadable RunPlans found 28 C–C, 6 C–N, 6 C–O, 2 C–Cu and 2 H–C (only the two Cu TS plans).
    **Any other committed H–C forming bond is stop-and-report**, because its recorded verdict could change.
    The window is a code constant with no plan field, so no `plan_sha256` moves and every committed dump
    stays byte-equal (`test_dump_stability.py` green, unchanged).
  - **(iv) The gate diagnosis in the repository (R23b).** Slice 05's `cu_ts.uma/gate_diagnosis.json` was
    written by an out-of-repository scratch script. Add `tests/e2e/gate_diagnosis.py` (CPU, no engine):
    - Input: a run's `scheduler_run.json`, its store, its plan and a TS node id. For each template, it
      takes the frequency row that the run's gate judged, found from the record and not as "the only
      row". It refuses (exit 1) if it cannot name that row uniquely.
    - It re-runs `validate_transition_state` with the plan's forming bonds and core and the run's
      options.
    - It writes `gate_diagnosis.json`: `validation` (the `TSValidation` dump, whose keys
      `acceptance_record_v0100.py` already reads), whether each engine's `member_gates_for` set passes,
      and `source` (the store row key and the record's and plan's sha256). It is labelled
      `derived_offline`.
    - `acceptance_record_v0100.py` keeps reading the file and cites it in `inputs`. It changes only if
      the file's shape forces it, and the proof says how.
    - Unit test `tests/unit/orchestrator/test_gate_diagnosis.py` on the toy harness:
      - a failed seed gives its reasons;
      - a passing one gives `passed_bool` true;
      - a record with two candidate rows judges the gate's own row;
      - a missing row exits 1.
  - **(v) Reproduce slice 05's diagnosis, offline (if its stores are kept).** Run the step on slice 05's
    kept UMA Cu store (`<tmp>/s05-run/state/stores`) twice:
    - With the H–C entry removed (monkeypatched), `validation` must equal the committed
      `docs/prd/v0.10.0/ACCEPTANCE_RESULT.json` `cu_ts.uma.failed_gate` block field for field.
    - With the entry present, it must pass the full identity gate.
    - Run it on the kept GFN2 store too. Slice 05 says it would pass the full gate under the window.
    - Record all three. If the stores are gone, record `unknown`. That is not a blocker, because the
      unit tests and the new UMA run carry the proof.
  - **(vi) Mutation pins**, in a throwaway worktree (`PYTHONPATH=<wt>/src`, main `.venv`), each with old
    and new test results in the proof, all caught by the new tests:
    - W1: H–C entry removed.
    - W2: lower bound 1.1.
    - W3: upper bound 2.0.
    - W4: `forming_window_for` without the sorted key, so `("H", "C")` misses.
    - D1: the diagnosis drops the plan's forming bonds.
    - D2: the diagnosis judges a row other than the gate's.
  - Then the five oracles are green and step 0 is committed (named files, code, tests and the ADR
    pointer only) **before the first `job run`**. Record the commit sha.
- **Heavy part, after the step 0 commit (R15 (2) UMA and (3), moved from slice 05).**
  1. `cu_ts` on UMA with the committed `tests/e2e/data/openconf_cu/cu_ts.uma.plan.yaml`, exactly as
     pinned: `transition_metal`, `openconf_max_out` 4, plan sha256 prefix `90177e5a51867941`. A
     different prefix is stop-and-report. `--ram-mb 6144`, timeout **3740 s** (PM5, replan 4). Then
     run `gate_diagnosis` and slice 04's `ts_review` on its record and store (CPU only) before handing
     the candidates over. Keep the store until both have run.
  2. Only if the TS is located (one imaginary mode, the full TS gates pass, `computed`): the Cu minimum
     via R14b, `python tests/e2e/cu_minimum.py --record <dir>/scheduler_run.json --store <store> --out
     <dir>` (`--ram-mb 6144`, timeout 1200 s). Exit 3 is stop-and-report: nothing is retried or relaxed.
     Then `eta-rxncat run tests/e2e/data/openconf_cu/cu_min.uma.plan.yaml`, openconf's species search on
     UMA (`--ram-mb 6144`, timeout 1200 s). The two jobs share PM5's single 600 s / 1200 s row, so each
     gets its full timeout. A timeout is still stop-and-report.
  - **Not located is stop-and-report (PM4b).** The Cu minimum is not run; report the gate diagnosis
    and the openconf counts to the lead.
  - **The Cu GFN2 TS and Tier 5 results from slice 05 stand. Do not rerun them.** Their committed
    acceptance rows stay byte-identical.
  - **`cu_min.uma.plan.yaml`** is written by the recipe at run time (slice 04). Commit it as a named data
    file and pin it in `PLAN_SHA256_V0100`, with the measured 16-hex prefix recorded in the proof
    (`test_dump_stability.py` requires every committed plan to be pinned).
- **Candidates (SR-3, ADR-0027; slice 05's route).** Seats are denied on `tests/candidate_outputs/`.
  - Every run writes to disk scratch. The builder derives this slice's acceptance rows and Phase 3 part
    from scratch, before the hand-over.
  - The hand-back to the lead gives the operator:
    - copy commands from scratch into `tests/candidate_outputs/v0.10.0/cu_ts.uma/` and
      `tests/candidate_outputs/v0.10.0/cu_min.uma/`;
    - `git rm` lines for the files of slice 05's failed `cu_ts.uma` set that the new set does not
      replace (names from slice 05's proof manifest, not from the candidate tree);
    - a `MANIFEST.sha256` of every file;
    - the candidates-only commit message.
  - **The new `cu_ts.uma` set replaces slice 05's in place**, because the acceptance record reads the
    `cu_ts.uma` key. The failed set stays in history (`af02175`) and in slice 05's proof.
  - After the operator's commit, the builder checks it: `git show --stat` shows only those paths, and
    every blob's sha256 matches the MANIFEST. Never open or read the candidate files.
- **Acceptance record.** Copy slice 05's scratch acceptance root (`<tmp>/s05-run/accroot`, which slice
  05's audit reproduced byte-identically) to this slice's scratch. Replace `cu_ts.uma`, add `cu_min.uma`,
  and re-run `tests/e2e/acceptance_record_v0100.py` into `docs/prd/v0.10.0/ACCEPTANCE_RESULT.json`.
  - The diff against the committed file may touch only the `cu_ts.uma` and `cu_min` rows and their
    `inputs` entries. Every Tier 5, proline_N and `cu_ts.gfn2` row stays byte-identical.
  - If slice 05's accroot is gone, stop and ask the lead (it cannot be rebuilt without reading
    candidates).
- **Phase 3 (R18, T16; TJ Q-C8 A).** Write this slice's part into the proof; slice 06 assembles TJ's
  one row from it.
  - The Cu UMA TS confirm/reject line, from its `ts_review` row: id, imaginary frequency, 0-based pair
    distances, xyz and mode paths, identity, and an empty TJ verdict.
  - The Cu minimum result.
  - The H–C window check: PM12's table, the TS5RR/TS5SS finding, and the L1_R note (1.2695 Å, 0.07 Å
    above the bound; ADR-0086).
- **Heavy-run rules (SR-2, normative):**
  - Command form: `python3 <hacf-host.py> job run --job <name> --rig eta-rxncat-hacf --ram-mb 6144 --
    bash -c '<host check> && timeout <s> <command>'`.
  - **No `--gpu` flag (M-e).** UMA runs on `device: cuda` as the plan says; the in-slot host check
    does the GPU check. It runs first inside the slot and blocks.
  - A host-check refusal is reported, not looped on. It exits 3, not 75, so a driver that resubmits
    only on 75 needs the lead's call.
  - Exit 75 = resubmit, never a verdict. `--wait-s` ≤ 3600.
  - A cap kill or timeout is stop-and-report. Never lower a floor or retry larger.
  - `TMPDIR` on disk, `PYTHONFAULTHANDLER=1`. Record each `job run` line and exit.
  - A background run ends with a wake to the lead (never to the builder's own seat).
  - The 60% weekly usage ceiling stands (Q-T3 B).
- **Other seat rules (mission §5 SR-1, SR-4…SR-7):**
  - scrub exit 0 and placeholders; determinism;
  - `uv run --no-sync` in the main checkout; index first; updater once after the last commit;
  - named files; no push; the two footer lines, no co-author trailer;
  - any ΔG/ΔG‡/ΔΔG‡ shown cites Grimme 2012 (10.1002/chem.201200497); the Cu TS cites no paper;
  - clean room.

## 1. The Confidence Mandate

**Score: 9/10.**
- The code change is one table entry, through a lookup and record path that v0.9.0 slice 08 built and
  tested for C–N/C–O.
- The 83-TS check and the TS5 recheck are done (PM12).
- The census finds no other committed H–C forming bond.
- The UMA Cu TS fails today only on the bond the window fixes.
- Residual: the four openconf samples' walls (an estimate, PM5 replan 4), and whether R14b's downhill
  relaxation keeps the graph (stop-and-report by design).

## Mini-requirements

1. `FORMING_DISTANCE_WINDOWS_ANGSTROM` has `("C", "H"): (1.2, 1.9)`. Every forming H–C bond is judged
   against it with source `element_pair`. Other X–H pairs and C–C keep the global window.
2. The census shows no committed H–C forming bond outside the two Cu TS plans. Every committed dump and
   plan sha256 is unchanged.
3. `tests/e2e/gate_diagnosis.py` exists with a unit test. Run on slice 05's kept stores, it reproduces
   slice 05's failed gate without the entry and passes with it (or `unknown` if the stores are gone).
4. W1–W4 and D1–D2 are caught; step 0 is committed with green oracles before the first job.
5. The Cu TS re-locates on UMA with the committed plan (one imaginary mode, the full TS gates pass), with
   frozen atoms, ensemble and openconf counts recorded; or a stop-and-report.
6. The Cu minimum is computed on UMA by R14b (0 imaginary modes, graph check) and searched by openconf;
   or a stop-and-report. `cu_min.uma.plan.yaml` is committed and pinned.
7. The candidate hand-over (copy commands, `git rm` lines, MANIFEST, message) reaches the lead. The
   operator's commit is verified by sha256. `ACCEPTANCE_RESULT.json` changes only in the Cu UMA and Cu
   minimum rows.
8. The Phase 3 part (the Cu UMA TS line, the Cu minimum, the H–C window check) is in the proof.

## 3. Implementation Plan (Task List)

- [ ] `python3 .agents/scripts/hyper_codegraph.py index`.
- [ ] Step 0 (i)–(iii): the table entry, the tests, the census.
- [ ] Step 0 (iv)–(v): `gate_diagnosis.py`, its unit test, slice 05's stores re-judged.
- [ ] Step 0 (vi): mutation pins in a worktree; five oracles; commit step 0 before any `job run`.
- [ ] `cu_ts` UMA through the host line; `gate_diagnosis` and `ts_review` (CPU).
- [ ] If located: the R14b recipe, then the `cu_min` species search; pin `cu_min.uma.plan.yaml`.
- [ ] Acceptance record from the copied accroot; the Phase 3 part in the proof.
- [ ] Candidate hand-over to the lead; verify the operator's commit by sha256.
- [ ] Records commit (named files); scrub; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change the H–C values, any other window, a gate set, `TSValidationOptions`, a preset or
  `openconf_max_out` to turn a fail into a pass. A failure is a finding for TJ.
- **DO NOT** rerun the Cu GFN2 TS or Tier 5, or run Tiers 1–4 (slice 06).
- **DO NOT** start a heavy job before step 0 is committed with green oracles.
- **DO NOT** read, write or list `tests/candidate_outputs/`, or read `spec/archive/`. The operator
  commits the candidates; only TJ promotes.
- **DO NOT** pass `--gpu`, lower a floor, retry larger after a cap kill, or run outside the host line.
- **DO NOT** add CREST code, options or plans (a later Draft_PRD and red team, slices 10–12).

## Proof contract

- [ ] Step 0: the table diff, test names and exits, the census table, the mutation table (W1–W4,
      D1–D2, old and new), and the step 0 commit sha before the first job line (requirements 1, 2, 4).
- [ ] `gate_diagnosis` on slice 05's kept stores: without and with the entry, UMA and GFN2, or `unknown`
      (requirement 3).
- [ ] The Cu UMA job line, exit, wall against PM5's 1870 s projection, plan sha prefix, frozen atoms,
      openconf samples generated and searched, members by origin, and `gate_diagnosis.json`
      (requirement 5).
- [ ] The Cu minimum record: frequencies, graph check, the species search, the `cu_min.uma.plan.yaml`
      pin (requirement 6).
- [ ] The candidate hand-over, the operator's commit `git show --stat`, the sha256 check, and the
      `ACCEPTANCE_RESULT.json` diff (requirement 7).
- [ ] The Phase 3 part (requirement 8).

## Source material

- Mission §5 R14b, R15, R16, R18, R23, R23b, T15, T16, T19, T21, PM4b, PM5, PM12. Mission NOTES "H–C
  window check (replan 5)" and "Cu TS walls re-derived (replan 4)".
- Slice 05 proofs `01-execute.md` §5–§6 and `02-qa.md`.
- ADR-0077 and PROPOSED ADR-0086.
- `src/eta_rxncat/core/ts_models.py`, `src/eta_rxncat/thermo/ts.py`, `tests/e2e/cu_minimum.py`,
  `tests/e2e/acceptance_record_v0100.py`, `tests/e2e/five_tier.py` (`ts_review`),
  `tests/e2e/data/openconf_cu/`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.0.5 (its Cu plans as pinned by replan 4, its acceptance record and scratch accroot, its kept
  stores; requirements 2 (UMA) and 3 moved here by the lead's ruling) and OPR.0.10.0.4 (the Cu plans, the
  R14b recipe, `ts_review`, PM5). Slice 06 runs after this slice's runs finish; this slice's audit may
  run in parallel with 06.
