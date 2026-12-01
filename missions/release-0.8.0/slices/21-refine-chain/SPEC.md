---
id: OPR.0.8.0.21
slice: 21-refine-chain
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Start every refinement of a node from its latest earlier geometry-changing refinement (ts_refine, reoptimize), else the last opt level, with single_point running on that geometry and passing it on unchanged (TJ, R64)."
depends_on: [OPR.0.8.0.9]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_scheduler
parent: null
hacf_touches: [src/eta_rxncat/orchestrator/scheduler.py, src/eta_rxncat/orchestrator/refine.py, tests/unit/orchestrator/test_refine_chain.py, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Refinement chain from the latest changed geometry

## Intent

Make every refinement start from the latest geometry a refinement actually changed, as TJ ruled.
A `single_point` runs on that geometry and passes it on unchanged (mission R15 as amended by R64;
TJ, advisor relay 15:35Z 11-29 on row `qitem-20261129142059-a86c471facdef32c`: "A: latest changed
geometry (Recommended)"; slice 09 audit `qitem-20261129142025-23a07f6d`, "Ruled not a defect: 3a").

Context the builder needs:
- **TJ's rule (R64).**
  - "Previous level" for a node means its latest earlier refinement entry that **changed the
    geometry**: a `ts_refine` (TS) or a `reoptimize` (species). With none, it means the last opt
    level.
  - Every kind starts from it, `single_point` included.
  - A `single_point` changes no geometry, so a later entry skips it.
  - Example: with `[ts_refine@L1, single_point@L2, ts_refine@L3]`, L2 is on L1's TS and L3 starts
    from L1's TS.
- **Today's code, read at `6ea68e4`.**
  - `_Node.previous` (`orchestrator/scheduler.py:377-387`) gives `single_point` the last opt level
    always, and the other kinds the latest earlier entry in `refined`.
  - `run_refine` (`scheduler.py:1103-1161`) stores every outcome's geometry in `state.refined`,
    including a single point's (`refine.py:434`, which is the opt ensemble re-summed).
  - So in the audit's repro (`test_3a_third_entry_start`,
    `~/.hacf/eta-rxncat-hacf/evidence/v080-audit09/test_audit09_repro.py`), L3's member
    `start_sha256` equals L1's start, the opt TS.
- **The change.**
  - `_Node.previous(index, kind)` returns the latest `refined[i]` with `i < index` for every kind,
    else `opt()`.
  - `state.refined[index]` is written only for a kind that changes the geometry (`ts_refine`,
    `reoptimize`). A `single_point` outcome still records its G, ensemble and units as today but
    no geometry.
  - **TS `single_point`.** `_single_point_ts` (`refine.py:389-437`) already works on whatever
    `previous` it gets. Its correction `member.G_hartree - e_opt` reads `e_opt` from each
    sample's `frequency` row, so on a `ts_refine` geometry it is that level's own correction. G
    is therefore `E_ref + G_corr(the level that made the geometry)`; R15's "G_corr(opt level)" is
    the case with no earlier changer. The member choice under `only_lowest_bool` uses the source
    level's G.
  - **Species `single_point`.** After a `reoptimize`, the single point must read the
    `reoptimize`'s rows. `species_job` therefore runs `run_species` with exactly the spec that
    `reoptimize` built (seeded options and `seed_geometries`) and at that level's recipe and
    minimizer, instead of the last opt level's, and adds the single point.
    - Every `reoptimize` row is a cache hit, so only the single-point rows are new.
    - `LevelGeometry` carries what this needs: the producing level id and the per-component spec
      (an additive dataclass field).
    - With no earlier changer, the call is today's, byte for byte.
- **Stage keys.**
  - A `single_point` on a new geometry has a new key, which is correct because its input
    changed.
  - Plans that change behaviour are those where, for one node, a `single_point` comes after a
    changer (it now runs on the changed geometry), or a changer comes after a `single_point` (it
    now skips it). The second case changes what `only_lowest_bool` ranks by, and the species
    seeds' order.
  - **Every other plan keeps byte-equal keys, rows and projections**: a single kind per node,
    `single_point` entries only, or changers only. That covers every plan in slices 09 and 10's
    tests (`refine_plan("single_point")`, `("reoptimize","ts_refine")` on different nodes,
    `resume_plan`).
  - Slices 13–15's plans, read at `6ea68e4`: the Tier 4, HF-13 and resume plans have no refine
    levels. The TS1a_n DFT ladder (slice 13, `t3_ts1a_n_dft.plan.yaml`; slice 15) is
    `reoptimize` for the reactants plus `ts_refine` (`only_lowest_bool`) for TS1a_n at one DFT
    level, one kind per node, with no `single_point`. **None uses the changed shape**, so slice
    15's keys and numbers are as before.
  - Slice 15 still depends on this slice, so the DFT candidate is made on the final chaining
    code.
- **Unchanged:** slice 09's U1 refusal (the gate level not first), the overlap refusal ("same nodes
  twice"), R35's gates, the failure rule (no lower-level fallback), and every stage-key formula.
- **Tests** (`tests/unit/orchestrator/test_refine_chain.py`, new; reuse the slice 09 fixtures in
  `test_refine_scheduler.py` by import, without editing them):
  - **The 3a repro inverted.** In `[ts_refine@high, single_point@l2, ts_refine@l3]`, L3's
    members start from L1's refined TS (`start_sha256` equals L1's refined member geometry, not
    the opt TS). Use fake levels that differ in an engine option, so L3 is not a cache hit of L1.
  - **A `single_point` after a `ts_refine`** is computed on the refined TS: its single-point row's
    geometry equals L1's member geometry, and G = E(L2) + (G − E_freq)(L1) term by term. Swapping
    in the opt correction fails.
  - **The species path `[reoptimize@L1, single_point@L2, reoptimize@L3]`.** L2 single-points L1's
    kept geometries with L1's correction, and its `reoptimize` rows are all hits (0 new opt
    rows). L3 is seeded with L1's kept geometries.
  - **Unchanged shapes.** For `refine_plan("single_point")` and `refine_plan("reoptimize",
    "ts_refine")`, the stage keys, store rows and `canonical_json(result_projection)` are
    byte-equal to a run on the pre-change code. Take the expected values from the parent commit
    in the proof, or assert on the slice 09 tests, which stay green unedited.
  - **The all-hit rerun** of each new chain plan makes 0 rows and builds no engine (R47).
- **Ledger:** scheduler (`scheduler.py`, `refine.py`, test file). Its description is above the
  R21 1700 cap (1906 chars at the slice 10 audit; slice 20 compresses it first, so re-count it
  here), so compress it before adding a word, with the before and after counts in the proof.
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
  - Edit files with Write/Edit only (no heredoc or inline-script file writes).
  - Ledger caps (mission R21): a description word in a node above 1700 chars is compressed for
    first, with the before and after counts in the proof. `apply-review` refuses over 2000.
  - Citations (mission R49): a paper this slice relies on for a number, equation or oracle that is
    not yet in README `### References` is added in this slice, and `tests/unit/test_references.py`
    stays green (from slice 01 on).
- **Clean room (hard rule):** never open, clone, fetch or search Eta_Scripts or nMAP. Read no
  TS-optimizer or conformer-search source (the installed `geometric` package, Sella, pysisyphus).
  geomeTRIC runs only as a black box through eta's own wrapper, making only the calls eta makes
  today (ADR-0024).
- **Licence:** no new Python or JS dependency; the core stays MIT/BSD.

## 1. The Confidence Mandate

**Score: 9/10.** The two code sites were read at `6ea68e4`, the TS single-point correction already
follows its input geometry, and no E2E plan uses the changed shape. Residual: the species
single-point replay of the `reoptimize` spec must hit every row; the test counts new opt rows (0).

## Mini-requirements

1. Every refinement starts from the node's latest earlier geometry-changing entry, else the last
   opt level. A `single_point` records no geometry.
2. A `single_point` after a changer is computed on the changed geometry with that level's
   correction (TS and species).
3. `[ts_refine, single_point, ts_refine]` starts L3 from L1's TS, and the species chain likewise.
4. Plans without a mixed `single_point` chain keep byte-equal keys, rows and projections; U1 and
   the overlap refusal are unchanged.
5. The all-hit reruns build nothing; the default suite is green.

## 3. Implementation Plan (Task List)

- [x] Index.
- [x] `_Node.previous` and the `refined` write rule; the species single-point replay.
- [x] Tests.
- [ ] Required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change a stage-key formula, the Boltzmann rule, the P-RFO algorithm or R35's gates.
- **DO NOT** edit slice 09's or 10's tests; import their fixtures.
- **DO NOT** fall back to a lower level's energy on a failure.

## Proof contract

- [ ] The inverted 3a test, and the single-point-after-`ts_refine` term test (requirements 1–3).
- [ ] The species chain test with its 0 new opt rows (requirement 2–3).
- [ ] The unchanged-shape key and projection comparison, and slice 09's tests green unedited
  (requirement 4).
- [ ] The all-hit counts, and the required checks exit 0 (requirement 5).

## Source material

- Mission R15, R35, R47, R64; TJ's ruling (advisor relay 15:35Z 11-29,
  `qitem-20261129142059-a86c471facdef32c`); slice 09 audit `qitem-20261129142025-23a07f6d` item 3a.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.8.0.9 (the refinement kinds and the scheduler hook).
<!-- END HACF GENERATED: current-state -->
