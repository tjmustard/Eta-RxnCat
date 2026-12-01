---
id: OPR.0.9.0.2
slice: 02-tier5-data-cycle
mission: release-0.9.0
status: active
stage: wip
verified: "2026-12-01 against scaffold (hyper_scope slice create)"
created: "2026-12-01"
intent: "Re-transcribe the nine Tier 5 structures from the Cheong and Houk 2004 SI byte-equal to the pinned sha256s, check and cite them, and write the Tier 5 plans with the minimal one-pair cycle and the early TJ confirmation row body."
depends_on: [OPR.0.9.0.1]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: null
parent: null
hacf_touches: ["tests/e2e/data/e2e9/**", tests/e2e/test_e2e9_tier5_data.py, "tests/unit/**", README.md, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Tier 5 data — dual transcription, checker, SOURCES, plans and the minimal one-pair cycle

## Intent

Re-transcribe the nine Tier 5 structures from the Cheong & Houk 2004 SI byte-equal to resolve's pinned
sha256s, check them offline, cite them, write the Tier 5 RunPlans (proline O vs N, dimethylamine O vs
N, the minimal one-pair cycle) and the early TJ confirmation row body (mission R13–R16, R30, R31,
R15; G4; US-004, US-009; red team H-2, M-1, M-2, M-6).

Context the builder needs:
- **Source:** Cheong, P. H.-Y.; Houk, K. N. *J. Am. Chem. Soc.* 2004, 126, 13912–13913, DOI
  10.1021/ja0464746 (verified by resolve against Crossref), Supporting Information. The lead's brief
  gives the SI's location in the planning inbox; check its sha256 against mission §5 "Tier 5 pins"
  first. Its file name never appears in a committed file.
- **Independent re-transcription (H-2):** do not ask for or read resolve's copy. Use mission R14's
  procedure exactly (half-page `pdftotext -layout` crops, reading order, atom regex, verbatim
  strings) and the pinned file format and labels. Every file must equal its pinned sha256; a mismatch
  is stop-and-report with the differing lines (do not "fix" toward the pin).
- **Checker** `tests/e2e/test_e2e9_tier5_data.py` (marked `e2e`, engine-free, so it also runs in the
  harness suite): pinned sha256s; SCF E and G(corr) equal the pinned SI values (from this SPEC, not
  the comment line); formula; every H degree 1, every C degree ≥ 3 via `perceive_bonds`; fragment
  counts and SSSR rings as pinned; TJ's active sets O-Anti-10 `[1,2,3,17,18,19,20]`, N-Anti-12
  `[6,7,8,3,4,10,11]`, each containing its transferring H (H18, H4; M-2); pyrrolidine `[0,1,3,5,11]`.
  Make it runnable in the default (non-e2e) suite too if the marker scheme allows, or add a unit twin.
- **SOURCES** `tests/e2e/data/e2e9/SOURCES.md` (R16), in the e2e5 SOURCES style: citation, DOI, SI page,
  transcribers ("team: spec-resolve first, then this slice; byte-equal"), sha256, energies as printed
  (thermal corrections, not totals; no level stated in the SI), the note that TJ's builder O-Anti TS
  literal has 35 atoms (the SI's has 37; DV-13), and the N-14/N-14′ measurement. README References
  gains the paper; `test_references` green.
- **Plans (R30):** `tests/e2e/data/e2e9/t5.gfn2.plan.yaml` and `t5.uma.plan.yaml` (graph schema 1 +
  RunPlan schema 1, Q-E3 B; TJ's builder YAML is reference only): species proline enamine, PhNO,
  dimethylamine enamine (SI seeds), propanal, product, and whatever the cycle bookkeeping needs; TS
  nodes for the proline O and N pathways (O-Anti-10, N-Anti-12; O-Syn-11 as an extra O template or
  member — your choice, stated) and the dimethylamine O and N pathways (O-13, **N-14′**), unmapped from
  the SI TSs (Q-C3 A); `spectator_rings` for the pyrrolidine and phenyl rings; v0.8.0's stall
  budget/cap. N-14 is committed as data but not run.
- **Cycle (R15, M-1):** one `CycleSpec`: I0 = proline enamine + PhNO, T0 = O-Anti-10; overall
  reactants propanal + PhNO; overall product 2-(phenylaminooxy)propanal (C9H11NO2; mass balance
  C14H18N2O3 = enamine + PhNO; enamine = proline + propanal − H2O). Prove offline with a fake-energy
  run that the plan binds and `analyze_cycle`'s mass balance passes. If `CycleSpec` cannot express
  the proline/water bookkeeping, stop and report (resolve replans). Name it "minimal one-pair cycle"
  everywhere.
- **Early TJ row (R31):** the proof holds the body of one non-blocking `question-for-tj` row for the
  lead to send: transcription confirmations (indices, the N-Anti-12 H remap TJ 34 → SI 36, the derived
  SMILES), and which dimethylamine N TS is the paper's N-14, with options and **Recommended: N-14′**
  (it lies 3.47 kcal/mol below O-13 in gas-phase header G, matching the paper's N-major −3.7; the SI's
  unprimed N-14 lies 14.07 above). Include Grimme 2012 where ΔG appears.
- No engine beyond the fake engine; GFN2 unit-size checks only if needed. No heavy run.
- **Seat rules (every slice; mission §5 Slice rules SR-1…SR-7 are normative):**
  - **SR-1 Publish:** `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise
    without a lead ruling. Proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>` placeholders.
    Commit messages carry no queue ids, seat addresses or home paths.
  - **SR-2 Heavy runs:** only in slice 06 (and resolve's PMs). Blocking host check in its own call,
    output in the proof; UMA 12 GiB floor; GFN2 `systemd-run --user --scope -p MemoryMax=3G -p
    MemorySwapMax=0`, 6 GiB floor; cap kill or timeout = stop-and-report, never lower a floor or retry
    larger; eta gets the host first; tell the eta lead "eta heavy run starting, ~N min" before and
    "eta heavy run done" after (the eta lead tells the HACF lead).
  - **SR-3 Candidates:** never read `spec/archive/` or `tests/candidate_outputs/`; only TJ promotes.
  - **SR-4 Lessons:** unit-suffixed keys; order-free compared lists; measured tolerances; doc claims
    derived from records; contracts exactly as mission §5 Contracts names them.
  - **SR-5 Process:** `TMPDIR` on disk (the lead's brief names it; never /tmp); every framework
    script with `python3`; Task 1 `python3 .agents/scripts/hyper_codegraph.py index` (`index: ok`);
    `hypergraph_updater.py --from-diff <start> --apply` **once** after the commit (re-index first; a
    rerun needs `git restore spec/compiled/architecture.yml` and a disclosure); never edit
    `architecture.yml` by hand; ruff format oracle only `uv run ruff format --check .
    --extend-exclude spec/archive --extend-exclude spec/process`; edits via Write/Edit; plain literal
    `rm -f`, never `rm -rf` on a computed path; stage named files only; no push, tag or promote; never
    touch older missions or `PRDs/`; no new dependency. Commit under this machine's git identity,
    ending with exactly `Agentic-Assistant: OpenRig (Claude Code harness) · model <model-id>` and
    `Agentic-Framework: HACF v<version> (OpenRig)` (version from `.agents/hacf-manifest.json` at
    commit time); no co-author trailer; never `--no-verify`. Ledger description cap 2000 chars
    (compress above 1700, counts in the proof).
  - **SR-6 Citations:** any ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012, DOI 10.1002/chem.201200497;
    every paper relied on is in README `### References` and re-cited in E2E docs; verified DOIs only;
    `tests/unit/test_references.py` green.
  - **SR-7 Clean room:** never open, clone, fetch or search Eta_Scripts or nMAP; geomeTRIC stays a
    black box through eta's wrapper.

## 1. The Confidence Mandate

**Score: 9/10.** The transcription is pinned and the procedure is fixed. Residual: the cycle's
free-species bookkeeping under the v0.8.0 `CycleSpec` (proven offline here, replan if not).

## Mini-requirements

1. Nine XYZ files byte-equal to the pinned sha256s.
2. Checker passes, asserting pins, energies, formula, connectivity, rings, active sets with the
   transferring H.
3. SOURCES with verified DOI; README References; `test_references` green.
4. Both Tier 5 plans bind offline; the minimal one-pair cycle passes mass balance on a fake-energy run.
5. Early TJ row body in the proof.

## 3. Implementation Plan (Task List)

- [x] Index; SI sha256 check; scratch re-transcription; byte compare to pins.
- [x] Copy into `tests/e2e/data/e2e9/xyz/`; checker test.
- [x] SOURCES; README References.
- [x] Plans; binding test; fake-energy cycle test.
- [x] TJ row body; required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** read resolve's transcription or adjust a file toward a pin.
- **DO NOT** commit the SI, extracted SI text, TJ's builder or his YAMLs; never write a PDF file name.
- **DO NOT** put Tier 5 data in `tests/fixtures/` (only TJ promotes).
- **DO NOT** include the PhNO-dimer pathway or the zwitterionic TSs (out of scope).
- **DO NOT** gate ΔG_r against literature.

## Proof contract

- [x] sha256 table: transcribed vs pinned (requirement 1).
- [x] Checker and reference test outcomes (requirements 2–3).
- [x] Plan binding and cycle mass-balance outcomes (requirement 4).
- [x] The TJ row body (requirement 5).

## Source material

- Mission §5 R13–R16, R30, R31, R15, Tier 5 pins, Finding dispositions (H-2, M-1, M-2, M-6).
- `tests/e2e/data/e2e5/SOURCES.md` (format precedent), `core/run_plan_models.py` (`CycleSpec`),
  `orchestrator/energetic_span.py`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.9.0.1 (`spectator_rings`, `topology_policy`).
