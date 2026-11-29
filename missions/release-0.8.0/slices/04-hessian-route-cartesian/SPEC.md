---
id: OPR.0.8.0.4
slice: 04-hessian-route-cartesian
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Key the GPU analytic KS Hessian route on cartesian_basis so a Cartesian-d stage is analytic only for a class measured at Cartesian d, leaving every spherical route unchanged."
depends_on: [OPR.0.8.0.1]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_engines
parent: null
hacf_touches: [src/eta_rxncat/engines/pyscf_gpu_cpu/gpu.py, src/eta_rxncat/engines/pyscf_gpu_cpu/engine.py, "tests/unit/engines/test_gpu_hessian*.py", docs/prd/v0.2.0/evidence/pyscf-gpu-support.json, CHANGELOG.md, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: GPU KS Hessian routing keyed on cartesian_basis

## Intent

Make the GPU analytic KS Hessian route depend on `cartesian_basis`, so a Cartesian-d DFT stage
takes the analytic path only for a class measured at Cartesian d, closing the v0.7.1 known issue
before the DFT refinement slices rely on it (mission R45; lead input 1; TJ row Q-PM4H
`qitem-20261129020245-e7ee95b660331544`).

Context the builder needs:
- **First step: TJ's answer.** Read row `qitem-20261129020245-e7ee95b660331544` (`rig queue show …
  --full`) or ask the lead for it, and record it verbatim with its row id in the proof. The slice is
  written for **A** (recommended, compiled). If TJ chose **B** or **C**, the "Record" bullet below
  changes as stated there; if there is no answer yet, stop and tell the lead (do not guess).
- **Today** (`engines/pyscf_gpu_cpu/gpu.py`): `HessianClass = tuple[str, str, bool, int]` (:25,
  scf_type, solvation, ecp, grids_level); `GPU_ANALYTIC_KS_HESSIAN_CLASSES` (:28-42) is generated
  from `docs/prd/v0.2.0/evidence/pyscf-gpu-support.json` by `classes_from_record` (:61-75, limit
  1e-4, grid response on); `gpu_ks_hessian_class(stage, state)` (:50-58) ignores
  `cartesian_basis`; `engine.py:622-634` `_hessian_method` routes analytic when the class is
  listed. `tests/unit/engines/test_gpu_hessian_record.py` checks record ↔ table.
- **Change:** `HessianClass` gains a fifth field `cartesian_basis: bool`. Every existing record row
  without the field reads as `false`, so every existing class becomes `(…, False)` and every
  `cartesian_basis=False` route is byte-for-byte unchanged. `gpu_ks_hessian_class` reads
  `stage.options.get("cartesian_basis") is True`. A `cart=True` stage routes analytic only for a
  recorded `cart=True` class; otherwise FD of GPU analytic gradients. Routing stays runtime and
  unkeyed (ADR-0018); `RawResult.hessian_method` records the route as today.
- **Record (A):** add one row to the support record for the class resolve measured: RKS, no solvent,
  no ECP, grids_level 3, `cartesian_basis: true`, functional M06-2X, basis 6-31G(d), with
  `max_abs_analytic_minus_fd = 1.21e-4` from resolve's PM4 step 6
  (`~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/PM34.md` §"Step 6", raw in `pm4b_s6b_matched.*`,
  method of the v0.2.0 probes: conv_tol 1e-11, central FD 0.005 Bohr of grid-response gradients,
  symmetrised), a `limit` field `2e-4` and `approved_by` naming TJ's row. `classes_from_record`
  honours a row's own `limit` when present (default 1e-4 unchanged). If the record is produced by a
  seat script (`make_gpu_support_v2.py`, see the docstring at `gpu.py:43-48`), extend that path
  rather than hand-editing JSON, and say which you did. **B:** no row; instead make eta's FD Hessian
  use grid-response gradients and bump the engine's implementation identity (ask the lead first —
  that re-runs cached FD Hessians and is a contract change). **C:** no row; Cartesian d routes FD.
- **Tests** (offline, no GPU): the 5-tuple class for a cart=True and a cart=False stage; every
  existing class keeps its analytic route (parametrised over the table); a cart=True stage of an
  unrecorded class routes FD; the recorded cart=True class routes analytic (A); the record ↔ table
  test passes with the new field and the per-row limit; a row over its own limit is excluded.
- **Known issue (A):** eta's FD Hessian path takes gradients without grid response (PM34: 2.5e-3 vs
  analytic, ν 5.3 cm⁻¹ off). Write it into CHANGELOG `[Unreleased]` known issues (slice 17 carries
  it into `[0.8.0]`).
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

**Score: 9/10.** The route, the record and its test were read at `9bc070c`, and the class was
measured at resolve with the record's own method. Residual: TJ's choice among A/B/C, recorded first;
B would need a lead ruling on the engine identity before building.

## Mini-requirements

1. TJ's answer is recorded verbatim before any code change.
2. `HessianClass` carries `cartesian_basis`; every `cart=False` route is unchanged.
3. A `cart=True` stage routes analytic only for a recorded `cart=True` class (per TJ's answer).
4. The record and table agree under the per-row limit rule.
5. The default suite is green; no stage key changes.

## 3. Implementation Plan (Task List)

- [x] Index; record TJ's answer.
- [x] `gpu.py` class and router; record row (A) via the generator path.
- [x] Tests.
- [x] Known issue entry (A); required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change any `cart=False` route, any stage key or `ADR-0018`'s one resolved stage.
- **DO NOT** run a GPU job (the measurement is resolve's PM4).
- **DO NOT** raise the default 1e-4 limit for any other class.

## Proof contract

- [ ] TJ's verbatim answer and row id (requirement 1).
- [ ] The parametrised route test over every class and the cart=True cases (requirements 2–3).
- [ ] The record ↔ table test and the record diff (requirement 4).
- [ ] The required checks exit 0 (requirement 5).

## Source material

- Mission R45; ADR-0018, ADR-0041; CHANGELOG [0.7.1] known issues;
  `~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/PM34.md`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.8.0.1 (engines description room).
