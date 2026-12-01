---
id: OPR.0.8.0.15
slice: 15-dft-ts-refinement-e2e
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Run TJ's Q-B3 C acceptance: the lowest UMA TS1a_n member refined by P-RFO on DFT Hessians at M06-2X/6-31G(d) Cartesian d, with its DFT frequency, DFT reactants and DFT//DFT barrier, gated and reported, then an all-hit rerun."
depends_on: [OPR.0.8.0.9, OPR.0.8.0.13, OPR.0.8.0.14, OPR.0.8.0.21]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_species_runner
parent: null
hacf_touches: ["tests/e2e/test_v080_dft*.py", "tests/e2e/v080*.py", "tests/candidate_outputs/v0.8.0/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: DFT TS refinement E2E on TS1a_n

## Intent

Run TJ's Q-B3 C acceptance: the UMA TS1a_n ensemble's lowest member refined by P-RFO on DFT
Hessians at M06-2X/6-31G(d) Cartesian d, its DFT frequency, DFT-optimised reactants and the DFT//DFT
ΔG‡, gated and reported per G9, then an all-hit rerun (mission R15, R35, R36, R48; G9; US-007).

Context the builder needs:
- **Plan:** slice 13's `tests/e2e/data/e2e8/t3_ts1a_n_dft.plan.yaml` (UMA opt level; DFT `reoptimize`
  for cyclopentadiene and cyclopropene; DFT `ts_refine` with `only_lowest_bool: true`;
  `energy_level_id` the DFT level).
- **Two commands on one store (R36; ADR-0073, PROPOSED: a mixed UMA/DFT plan runs as two
  commands; mission R67).** `t3_ts1a_n_dft` is such a plan, so it is never one command. Command 1 runs the plan with its opt levels only (UMA); command
  2 runs the full plan on the same store, where every UMA task is a cache hit, so no UMA engine is
  built (R47) and the DFT process stays ≤ ~1.7 GiB RSS. Command 3 is the all-hit rerun (0 rows, 0
  engine calls, 0 engines constructed). Each is its own command.
- **Heavy-run rule (mission §5):** blocking host check as its own call before each command, read,
  then launch. Commands 2–3 may use the **capped-scope option** (6 GiB, floor 8 GiB, lead ruling
  `qitem-20261128080807-7749eb32618dd4ba` + 08:09Z amendment); command 1 (UMA) runs at the 12 GiB
  floor uncapped, or capped if PM3's ~5.1 GiB UMA peak fits (state which). No GPU compute process;
  record free VRAM before each command and the sampled peak against 6,979,321,856 B; one DFT Hessian
  job on the host; `timeout 5400`; `ETA_RXNCAT_XTB`, `ETA_RXNCAT_ACCEPTANCE=1`, `TMPDIR` asserted;
  `PYTHONFAULTHANDLER=1`. Order (R48): after slice 14's UMA runs have exited. A cap kill, GPU OOM or
  eta's VRAM-budget CPU fallback is a measured result: record it, never retry larger, and tell the
  lead (it becomes TJ numbers under Q-B3 C: "never a silent downgrade").
- **Expected from resolve's PM4** (`~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/PM34.md`): P-RFO 4
  steps, ~218 s; frequency ~88 s, ν ≈ −380 cm⁻¹; ΔG‡(1 M) ≈ 16.86 kcal/mol. A run more than 3× PM4's
  wall in any step is stop-and-report. PM4's UMA TS came from an inline run at the parent's host
  threads, and this slice's lowest UMA member comes from the default worker at 4 BLAS threads
  (mission R56), so the member and its geometry may differ from PM4's. Record the parent's thread
  variables and the member's id. A different member is reported next to PM4's numbers and is
  neither a failure nor a pass; the G9 gates below are unchanged.
- **G9 gated:** the TS converged; exactly one imaginary mode; the TS identity core passes
  (`validate_transition_state`); VRAM ≤ the budget or a recorded CPU fallback; `hessian_method`
  recorded per Hessian call; one DFT Hessian job on the host (host-check evidence); the all-hit rerun
  is all hits. **G9 reported (not gated):** ΔG‡(1 M) and ΔG‡(1 atm) against Liu's M06-2X values
  (cite Liu/Houk 2013 by DOI in the candidate's README, R49) and the window `[10.7, 24.7]` kcal/mol;
  |ΔE| of the TS and reactants against Liu's energies; the projected ensemble cost. TJ sets bounds at
  Phase 3.
- **Candidates (ADR-0027):** `tests/candidate_outputs/v0.8.0/dft_ts1a_n/` (scheduler_run.json,
  run_data.json, the gate/report JSON, the TS XYZ, host checks); candidates-only commit
  (`git show --stat`), separate from the test code commit.
- **Usage limit:** each command leaves a committed or recorded state; a stop loses at most one
  command.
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

**Score: 9/10.** Resolve ran this exact refinement on this host (PM4: fits, converges in 4 steps,
in the window). Residual: run-to-run UMA noise in the seed TS; the 3× wall rule and the gates catch a
different outcome.

## Mini-requirements

1. Three commands as specified, each with its host check and peaks recorded.
2. Every G9 gated item passes; the all-hit rerun builds no engine.
3. The reported values are written with their sources and Liu's citation.
4. Candidates are committed alone.

## 3. Implementation Plan (Task List)

- [x] Index.
- [x] `tests/e2e/test_v080_dft.py` (gates, report); offline dry check of the plan.
- [x] Command 1 (UMA opt levels); command 2 (DFT); command 3 (all-hit rerun).
- [x] Report; candidates-only commit; code commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** downgrade to an SP-only refinement, gate on the window, or retry a cap kill larger.
- **DO NOT** run beside another engine command or skip a host check.
- **DO NOT** promote a candidate or edit a fixture.

## Proof contract

- [ ] Per-command host check, wall, RSS and VRAM peaks, exit (requirement 1).
- [ ] The G9 gate table and the all-hit constructor count (requirement 2).
- [ ] The report JSON with ΔG‡, the window and |ΔE| vs Liu (requirement 3).
- [ ] The candidates-only commit stat (requirement 4).

## Source material

- Mission R15, R35, R36, R48, R56, G9; TJ Q-B3 C; `PM34.md`; lead ruling 7749eb32.

## Intent visual

N/A (non-visual slice; the run is viewed in slice 16's bundle).

## Status

- compiled

## Dependencies

- OPR.0.8.0.9 (refinement), OPR.0.8.0.13 (plan), OPR.0.8.0.14 (UMA runs first, R48),
  OPR.0.8.0.21 (the refinement chain, R64). The ladder has one kind per node and no
  `single_point`, so R64 leaves its keys and numbers unchanged. The candidate still comes from
  the final chaining code.
