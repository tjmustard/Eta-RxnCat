---
id: OPR.0.8.0.18
slice: 18-cartesian-d-second-functional
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Record a second functional's Cartesian-d GPU Hessian measurement and, by its number, keep the Cartesian-d analytic class for every functional or restrict it to the measured functional, before the DFT refinement slices rely on it."
depends_on: [OPR.0.8.0.4]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_engines
parent: null
hacf_touches: [src/eta_rxncat/engines/pyscf_gpu_cpu/gpu.py, "tests/unit/engines/test_gpu_hessian*.py", docs/prd/v0.2.0/evidence/pyscf-gpu-support.json, CHANGELOG.md, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: A second functional for the Cartesian-d GPU Hessian class

## Intent

Record resolve's second Cartesian-d measurement (B3LYP/6-31G(d), PM4 step 6c) in the GPU support
record and, by its number, either keep the one `cartesian_basis=True` class for every functional
or restrict it to the measured functional(s), before slices 09 and 15 rely on the class (mission
R55; TJ row `qitem-20261129043311-aa53fcfae8eb33c4`, "Measure a 2nd functional").

Context the builder needs:
- **TJ, verbatim** (advisor relay 04:44Z 11-29 on row `qitem-20261129043311-aa53fcfae8eb33c4`, quoted in the lead's row `qitem-20261129044557-7463be19fa164476`): "Measure a
  2nd functional". The lead's reading of it, which this slice implements: measure a second
  functional with Cartesian d on the same TS by PM4 step 6's method; within 2e-4, keep the class
  for all functionals and record both measurements; otherwise restrict the class to the measured
  functional(s) and go back to TJ through the advisor.
- **First step: the measurement and its outcome.** Resolve measures; this slice never runs a GPU
  job. Read `~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/pm4b_s6c_b3lyp.json` (script
  `~/.cache/eta-rxncat-tmp/v080dft2/pm4_s6c_b3lyp.py`, write-up in `PM34.md` §"Step 6c") and the
  **Outcome** line below, and record both in the proof. If the file is missing or the Outcome line
  says pending, stop and tell the lead.
- **Outcome: applies: Keep.** PM4 step 6c measured max |ΔH| = 3.1336725557e-5 Eh/Bohr² (0 elements
  > 1e-4; ν_imag −447.29 analytic vs −447.13 FD, max |Δν| 0.18 cm⁻¹; `pm4b_s6c_b3lyp.json`, rc 0,
  wall 3:56.6, VRAM peak 3698 MiB). It meets the default 1e-4, so under Keep the B3LYP row carries
  **no** own `limit` and no `approved_by` (the default judges it). The :79 test stays as is (only
  the M06-2X row has its own limit), and the docstring names both measurements. Ignore the
  Restrict bullet.
- **Today** (slice 04, `engines/pyscf_gpu_cpu/gpu.py`): `HessianClass = tuple[str, str, bool, int,
  bool]` (:25, scf_type, solvation, ecp, grids_level, cartesian_basis; "Functional and basis set are
  not part of the class"); `GPU_ANALYTIC_KS_HESSIAN_CLASSES` (:29-45) holds one cart class
  `("RKS", "none", False, 3, True)`; `classes_from_record` (:69-89) groups rows by class and admits a
  class only if every row is within its own `limit` (default 1e-4). The record
  `docs/prd/v0.2.0/evidence/pyscf-gpu-support.json` has one `cartesian_basis: true` row (M06-2X,
  1.2103560288e-4, `limit` 2e-4, `approved_by` Q-PM4H), written by the seat generator
  `~/.hacf/eta-rxncat-hacf/evidence/v080-slice04-raw/make_gpu_support_v3.py`.
  `tests/unit/engines/test_gpu_hessian_record.py` checks record ↔ table;
  `test_only_the_approved_cartesian_row_has_its_own_limit` (:79) pins the one per-row limit.
- **Record (both outcomes):** a seat generator `make_gpu_support_v4.py` in
  `~/.hacf/eta-rxncat-hacf/evidence/v080-slice18-raw/`, modelled on v3, appends one row from the
  6c JSON: `case: ts1a_n`, `xc: b3lyp`, `basis: 6-31g*`, `cartesian_basis: true`, grid 3,
  `grid_response: true`, `density_fit: true`, RKS, no solvent, no ECP, the measured
  `max_abs_analytic_minus_fd`, `hessian_s`/`fd_s`, and `slice` naming this slice and PM4 step 6c.
  Existing rows stay byte-unchanged; extend `generated_by`, `method` and `classes_covered` as v3
  did; regenerate `routing.analytic_classes` and the verdict through `classes_from_record`. Never
  hand-edit the JSON.
- **Keep (max |ΔH| ≤ 2e-4):** the row carries `limit: 2e-4` and `approved_by` naming TJ's row
  `qitem-20261129043311-aa53fcfae8eb33c4` with his words. The class key and the table are unchanged; the
  `GPU_ANALYTIC_KS_HESSIAN_CLASSES` docstring names both measurements (functional, value, limit).
  Rename and widen the :79 test to "only the approved Cartesian rows carry their own limit" (the two
  rows, each with its approval). Add a test that the cart class stays analytic for an M06-2X and a
  B3LYP stage, and that the class still does not depend on the functional (a third functional's
  cart stage routes the same).
- **Restrict (max |ΔH| > 2e-4):** the row carries no own `limit` (so the default 1e-4 judges it and
  it fails) and no `approved_by`. The cart class becomes functional-specific: `HessianClass` gains a
  sixth field `xc: str | None`, None for every `cartesian_basis=False` class (so every spherical
  class becomes `(…, False, None)` and its route is byte-for-byte unchanged) and the lowercase
  functional for a cart class. `gpu_ks_hessian_class` sets it from `stage.method.lower()` only when
  `cartesian_basis` is True; `classes_from_record` from `row["xc"]` likewise. The table then holds
  `("RKS", "none", False, 3, True, "m06-2x")` and no B3LYP cart class. A spelling the record does not
  hold routes FD (the safe side). Tests: the M06-2X cart stage stays analytic; the B3LYP cart stage
  routes FD; another functional's cart stage routes FD; every spherical route is unchanged
  (the existing parametrised test, with the 6-tuple); record ↔ table. The module docstring at :27
  says the functional is part of a Cartesian-d class. The lead files TJ's "come back through me"
  row (resolve compiled Restrict as its default); if TJ answers otherwise, the lead replans.
- **Both outcomes:** routing stays runtime and unkeyed (ADR-0018), no stage key or engine
  identity changes, `RawResult.hessian_method` records the route as today. Slices 09 and 15 run
  M06-2X, whose class is analytic under either outcome. CHANGELOG `[Unreleased]` gets one line
  under the slice 04 entry naming the second measurement and the outcome.
- **Ledger:** engines (≤ 1700 after slice 01); scaffold owns `docs/**` (the record).
- **Seat rules (every slice):**
  - Set `TMPDIR=/home/tjmustard/.cache/eta-rxncat-tmp` (never /tmp). Run every framework script with
    `python3`.
  - Task 1 is `python3 .agents/scripts/hyper_codegraph.py index`, which must print `index: ok`.
  - Run `hypergraph_updater.py --from-diff <Start> --apply` **once** after the commit, re-indexing
    first. A rerun needs `git restore spec/compiled/architecture.yml` first and a disclosure.
  - Never edit `spec/compiled/architecture.yml` by hand. Never read `spec/archive/` or
    `tests/candidate_outputs/` (slices 14–16 write candidates there; they never read other seats'
    candidates).
  - The ruff format oracle is only
    `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`.
  - Commit under this machine's git identity, ending with exactly
    `Agentic-Assistant: OpenRig (Claude Code harness) · model <model-id>` and
    `Agentic-Framework: HACF v<version> (OpenRig)`, the version read from
    `.agents/hacf-manifest.json` at commit time. No co-author trailer, never `--no-verify`.
  - Stage named files only. No push, tag or promote. Never touch `missions/release-0.7.1/`, older
    missions or `PRDs/`. Plain literal `rm -f` only, and never `rm -rf` on a computed path.
  - Ledger caps (mission R21): a description word in a node above 1700 chars is compressed for
    first, with the before and after counts in the proof. `apply-review` refuses over 2000.
  - Citations (mission R49): a paper this slice relies on for a number, equation or oracle that is
    not yet in README `### References` is added in this slice, and `tests/unit/test_references.py`
    stays green (from slice 01 on).
- **Clean room (hard rule):** never open, clone, fetch or search Eta_Scripts or nMAP. Read no
  TS-optimizer or conformer-search source (the installed `geometric` package, Sella, pysisyphus).
  geomeTRIC runs only as a black box through eta's own wrapper, making only the calls eta makes
  today (ADR-0024).
- **Licence:** no new Python or JS dependency (Cytoscape.js 3.35.0 is a vendored output asset, slice
  12); the core stays MIT/BSD.

## 1. The Confidence Mandate

**Score: 9/10.** The class code, the record, its generator and its tests were read at `fe3a456`;
both outcomes are specified, and the number decides between them before any code. Residual: under
Restrict, TJ may answer the follow-up row differently, which the lead replans.

## Mini-requirements

1. The 6c number and the applying outcome are recorded in the proof before any code change.
2. The record gains the B3LYP Cartesian-d row through the v4 generator; existing rows unchanged.
3. Keep: the class is unchanged and covers both functionals. Restrict: the cart class carries its
   functional, M06-2X stays analytic, B3LYP and unrecorded functionals route FD.
4. Every `cartesian_basis=False` route is unchanged; record and table agree.
5. The default suite is green; no stage key changes.

## 3. Implementation Plan (Task List)

- [x] Index; record the 6c number and the outcome.
- [x] `make_gpu_support_v4.py`; the record row; the class change if Restrict.
- [x] Tests.
- [x] CHANGELOG line; required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** run a GPU or DFT job (the measurement is resolve's PM4 step 6c).
- **DO NOT** change any `cart=False` route, any stage key, or ADR-0018's one resolved stage.
- **DO NOT** give the B3LYP row its own limit unless the outcome is Keep, and never raise the
  default 1e-4.

## Proof contract

- [ ] The 6c JSON path, max |ΔH|, its element, the frequency agreement and the outcome
  (requirement 1).
- [ ] The v4 generator path and the record diff (requirement 2).
- [ ] The route tests for M06-2X, B3LYP and an unrecorded functional at cart=True (requirement 3).
- [ ] The parametrised spherical-route test and the record ↔ table test (requirement 4).
- [ ] The required checks exit 0 (requirement 5).

## Source material

- Mission R45, R55; ADR-0018, ADR-0041; TJ rows `qitem-20261129020245-e7ee95b660331544` (Q-PM4H)
  and `qitem-20261129043311-aa53fcfae8eb33c4`; `~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/PM34.md`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.8.0.4 (the Cartesian-d class and its record).
<!-- END HACF GENERATED: current-state -->
