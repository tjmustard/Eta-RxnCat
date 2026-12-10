---
id: OPR.0.10.5.3
slice: 03-sn2-case-run
mission: release-0.10.5
status: active
stage: wip
verified: "2026-12-10 against scaffold (hyper_scope slice create)"
created: "2026-12-10"
intent: "The charged S_N2 E2E: Cl- + CH3Cl identity reaction (complex and TS), run on UMA and GFN2, gated on UMA central barrier sign and within 3.0 kcal/mol of Parthiban 2001's 13.61, with G-E at TJ's marked values."
depends_on: [OPR.0.10.5.1, OPR.0.10.5.2]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_species_runner
parent: null
hacf_touches: ["tests/e2e/data/cases/sn2-cl-identity-parthiban2001/**", tests/e2e/test_case_studies.py, "tests/unit/**", docs/tutorials/charged-sn2.md, README.md, "tests/candidate_outputs/v0.10.5/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0093, ADR-0094, ADR-0095, ADR-0102, ADR-0103]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the charged S_N2 E2E: Cl⁻ + CH₃Cl identity reaction, gated against Parthiban 2001 (TJ Q-X1 A, Q-K3 A, page 1A–3A)

`depends_on`: slices 01 and 02. Node: `eta_rxncat_species_runner` (the case harness, `tests/e2e/test_case_studies.py`;
blast radius also `eta_rxncat_casestudy`). Heavy: one UMA and one GFN2 E2E through the host line (SR-2).

## Intent

v0.10.5 proves charged closed-shell support (slice 01) and G-E (slice 02) on real engines. The test is the 6-atom
gas-phase identity S_N2, Cl⁻ + CH₃Cl → ClCH₃ + Cl⁻, at charge −1 and multiplicity 1:
- TJ Q-X1, 12-04: "A: Gas-phase SN2 (Rec)";
- TJ Q-J6: Parthiban 2001, printed numbers only.

It is an E2E for charged support, not a v0.10.x catalyst-family case.

**The benchmark.** Parthiban, S.; de Oliveira, G.; Martin, J. M. L. *J. Phys. Chem. A* **2001**, *105*, 895–904,
doi 10.1021/jp0031000. Crossref verified 12-10; © 2001 ACS; Crossref lists no licence.
- Printed numbers only, never coordinates, prose or figures. No PDF or PDF file name in the repo (data rule Q-D2 A /
  Q-E2 A).
- The central barrier is **13.61 kcal/mol** (Table 4, Cl rows, W1′ and W2h). It is a bottom-of-the-well value, so
  eta compares **ΔE**, never G or H.

**The gate (TJ Q-K3, 12-10 ~04:20–04:40Z, "±3.0 kcal/mol (Rec)").**
- On UMA, ΔE‡_cent(`cpx` → `ts`), `energy: e` (node E, ADR-0093): sign positive **and** |ΔE‡ − 13.61| ≤ 3.0
  kcal/mol.
- GFN2 is report-only.
- **Resolve's pre-compile value** (PM-C1, scratch prototype through eta's engines, worktree `ee61631`): UMA
  **14.20** kcal/mol (+0.59). GFN2 was 10.60 (report-only).
- A miss of the window is **stop-and-report** to the lead and TJ, never re-tuned or re-run for a better number
  (SR-8).

**The case (TJ page 3A, 12-10 ~03:50Z: the complex and the TS only; the barrier comes from the complex).**
`tests/e2e/data/cases/sn2-cl-identity-parthiban2001/`, charge −1, multiplicity 1:

| Node | What | Seed |
|---|---|---|
| `cpx` | ion–dipole complex Cl⁻···CH₃Cl, `identity: smiles` `ClC.[Cl-]`, seeds-only | script-built, AddHs order (Cl0, C1, Cl2, H3–H5): C₃ᵥ, C1 at the origin, Cl0 at +z 1.8 Å, Cl2 at −z 3.2 Å, C–H 1.09 Å, ∠H–C–Cl0 108.5° |
| `ts` | D₃ₕ TS, `reactant_node_ids: [cpx]`, forming [1, 2], breaking [0, 1], core [0, 1, 2], G-E opted in: `min_forming_stretch_overlap: 0.85`, `min_bond_motion_score: 0.70` | script-built: both C–Cl 2.3 Å, planar CH₃, C–H 1.08 Å |

- **The noise band** is 0.02 (page 1A), or the value slice 02's re-measure recorded if TJ re-marked it.
- **The seed script** lives in the case dir and writes the two xyz files deterministically. The case's `SOURCES.md`
  records its sha256, the construction above, and that no coordinate comes from the paper. Resolve's PM-C1 used the
  same construction (`pmc1.py` `seed_cpx`, `seed_ts`).
- **No separated reactants** (page 3A). PM-C1 found a lone `[Cl-]` fails geomeTRIC optimisation (the Hessian, modes
  and thermo run). Skipping the optimiser for one atom is backlog (slice 07 notes it).
- **Topology.** The TS's C–Cl (≈ 2.21–2.32 Å) sit near the C–Cl cutoff (2.23 Å) and may perceive either way. The
  identity gate exempts both declared pairs (ADR-0095); the proof records the perceived graphs.
- **Replan (mission R-12, lead ruling 12-10 12:05Z, option A): the face descriptor at the cutoff.**
  - ADR-0095's exemption covers the identity gate, not the face descriptor. `forming_bond_configuration`
    (`conformers/ts_sampler.py`) reads the TS's own perceived graph.
  - At GFN2's C–Cl 2.211 Å (under the 2.23 Å cutoff), the breaking partner Cl0 perceives as bonded to C1 and becomes
    C1's lowest "other". Cl0–C1–Cl2 is collinear, so the volume is 0 and the GFN2 `ts` is refused
    `seed:face_undetermined` (all templates failed), although the saddle is right (−432.0 cm⁻¹, D₃ₕ). At UMA's
    2.320 Å the face is defined.
  - GFN2 is report-only (Q-K3), so this refusal was recorded, not a stop, by the lead's ruling. Under Q-K3 TJ had
    only un-gated GFN2; TJ accepted the refusal at Phase 3 (below). No `src` fix in this slice: the face descriptor
    sits on the seed path of every shipped case.
  - **TJ's conditions (Phase 3, 12-10, "G: A"; mission R-13).** The refusal is accepted **for v0.10.5 only**:
    - the CHANGELOG calls it a **defect** that removed the report-only GFN2 number (slice 07 writes it);
    - the fix is a **committed v0.10.6 item**, and the GFN2 barrier is re-run then;
    - the promoted GFN2 fixture records the refusal and is expected to fail once the fix lands, which forces a new
      Phase 3 review.

**Expected structure (PM-C1, for the builder's check, not a gate):**
- `ts`: one imaginary mode (UMA −439 cm⁻¹, GFN2 −432 cm⁻¹); C–Cl 2.320 Å (UMA) / 2.211 Å (GFN2); G-E signed
  0.929 / 0.905; per-bond 0.805 / 0.784.
- `cpx`: no imaginary mode, C₃ᵥ, Cl–C···Cl⁻ 179.2° / 180.0°.
- A plan run that lands elsewhere (a different saddle, an off-axis complex) is a finding, recorded with numbers.

**The runs (SR-2).**
- UMA: `--ram-mb 7168`. PM-C1's 6-atom UMA process peaked at 6,634 MiB; take max(7168, measured peak + 1 GiB).
- GFN2: `--ram-mb 4096` in the systemd scope.
- Timeouts at 2 × projection. PM-C1's walls were 40 s (UMA) and 6.5 s (GFN2), so 900 s each is ample.

**Deliverables:**
- **The case dir:** `case.yaml`, `SOURCES.md` (Parthiban and Grimme cited, verified DOIs), the seed script and seeds,
  `plans/uma.plan.yaml` and `plans/gfn2.plan.yaml`.
- **Tests:** the per-case test in `tests/e2e/test_case_studies.py`, and the plan pins (a new plan file is pinned).
- **The tutorial** `docs/tutorials/charged-sn2.md`:
  - what eta supports with charge and what it refuses (each closed code from slice 01 and why);
  - gas-phase S_N2 energetics;
  - the ΔE-vs-ΔH note;
  - G-E in one paragraph, including that the S_N2's values are a regression guard and the energy window is the
    independent test (advisor note, lead ruling);
  - run verbatim by its own offline fake-engine test.
- **The candidates:** `ACCEPTANCE_RESULT.json` (fail-closed; every UMA node has a G and an E; a GFN2 row the
  refused GFN2 `ts` leaves without a value, such as the ungated K1g, may read missing; any ΔG cites Grimme 2012),
  `case_ts_review.py` output, and the review bundle, under `tests/candidate_outputs/v0.10.5/` (SR-3, committed alone).
- **The Phase 3 row** to the lead for TJ, with the Q-C8 TS table (each gated TS with its mode for confirm/reject).
  A GFN2 `ts` refused at the cutoff (R-12) is a row of that table too: its saddle's mode and C–Cl distances, marked
  refused `seed:face_undetermined`, for TJ's confirm/reject.

**The Phase 3 record (replan, mission R-13).** TJ's verdict, 12-10 (advisor relay ~16:24Z), verbatim:
"1 confirm · 2 confirm · P: A · G: A".
- **1, 2: both TSs confirmed:** UMA `ts.t1.uma.m0` (−439.2 cm⁻¹, D₃ₕ, C–Cl 2.3204 Å) and the GFN2 saddle
  (−432.0 cm⁻¹, D₃ₕ, C–Cl 2.2111 Å).
- **P: A: promoted.** All 38 candidates at `30d2fec` were promoted by the lead's commit `40ac927` ("Promote v0.10.5
  S_N2 case fixtures (TJ's Phase 3)") to `tests/fixtures/v0.10.5/`; every blob equals `30d2fec`'s. The slice's E2E
  outputs are no longer novel: the auditor checks this promotion record and judges the outputs as deterministic
  tests against the approved fixtures.
- **G: A:** the GFN2 refusal is accepted with TJ's conditions (the R-12 bullet above).

**The audit range (replan).** b61bada..(the builder's count-update commit). The range also holds `40ac927` (the
lead's promotion), resolve's replan commits and slices 04 and 05 (the 04 range, `e857b71`, `ed3718b`, `76e3d24`). The
auditor judges only slice 03's own commits plus the promotion record; slices 04 and 05 have their own audits.

## 1. The Confidence Mandate

**Score: 9/10.**

- PM-C1 ran both seeds through eta's own engines, optimizer and P-RFO at `ee61631`.
- Every pick converged to one D₃ₕ saddle, A2 passes, G-E passes at the marked values with margin, and the UMA
  barrier sits 0.59 kcal/mol from 13.61.
- The case harness, `case_ts_review.py` and the Phase 3 flow are reused from v0.10.3/v0.10.4.

Residuals:
- **The plan path differs from PM-C1's direct calls** (pre-relax, the seeds-only TS route, refine). If the plan's
  saddle or barrier differs from PM-C1's beyond the window, that is stop-and-report.
- **The node-E row** relies on ADR-0093 (PROPOSED, agent). The lead accepted gating on it for this release.

## Mini-requirements

1. **The case dir**, the seed script (deterministic, recorded sha), `SOURCES.md` with verified citations,
   UMA + GFN2 plans (G-E opted in at the TJ-marked values), pins.
2. **The E2E runs** on UMA and GFN2 through the host line.
   - **UMA:** every node has a G and an E. The TS passes G-E.
   - **GFN2 runs and is report-only.** A GFN2 `ts` refused `seed:face_undetermined` at the perception cutoff
     (R-12) is a recorded finding, accepted by TJ for v0.10.5 only (R-13). The proof and the Phase 3 page report its saddle (the imaginary mode,
     both C–Cl distances, the perceived graph) for TJ's confirm/reject. Any other GFN2 failure is stop-and-report.
3. **The gate row:** UMA ΔE‡_cent sign + ±3.0 of 13.61. GFN2 report-only. `ACCEPTANCE_RESULT.json` fails closed.
4. **The tutorial** and its offline test.
5. **The candidates and the Phase 3 row** with the TS table.
6. **The record counts (replan, R-13).** After TJ's promotion (`40ac927`), `tests/unit/test_dump_stability.py`
   `COUNTS` matches the committed records, and the test passes.

## 3. Implementation Plan (Task List)

- [x] Run `hyper_codegraph.py index`. Set progress to `executing`. Record the Start sha. Count the pins (SR-4).
- [x] The seed script and seeds; check the AddHs order and the geometry against the construction above.
- [x] `case.yaml`, plans, `SOURCES.md`; `case check` exit 0; the plan pins.
- [x] The per-case test (`-m e2e`) and the tutorial with its offline test.
- [x] UMA E2E, then GFN2 E2E, through the line (SR-2). Read the start → end record before the junit.
- [x] The gate; `ACCEPTANCE_RESULT.json`; `case_ts_review.py`; the bundle; candidates committed alone.
- [x] Gates (CPU suites through the line). Commit named files. Run the updater once. Write the proof. Hand back to
  the lead with the Phase 3 body.
- [x] **Replan (R-13): the record counts.** Update `COUNTS` in `tests/unit/test_dump_stability.py` for the promoted
  records: `summary.json` 27→29, `scheduler_run.json` 85→87, `run_data.json` 28→29 (`plan.json` unchanged); extend
  its docstring with the v0.10.5 promotion line (commit `40ac927`, like v0.10.4's). The lead measured at HEAD:
  `uv run --no-sync pytest -q tests/unit/test_dump_stability.py` → 1 failed (`test_the_record_files_are_all_there`),
  exit 1. Count from the tree yourself, run the test green, then the oracle. Record progress with the fix-round
  events (`executing`, then `executed`, with a detail line). Nothing else changes.

## 4. The Negative Space (Constraints)

- **DO NOT** gate ΔG, ΔH or any GFN2 value against Parthiban. **DO NOT** take coordinates, prose or figures from the
  paper, or commit a PDF or PDF file name.
- **DO NOT** add separated-reactant nodes or the complexation/overall rows (page 3A).
- **DO NOT** change the G-E values except by TJ's mark. **DO NOT** re-run for a better number.
- **DO NOT** run outside the host line, use `--gpu`, or reserve UMA below 7168 MiB.
- **DO NOT** promote candidates, or read `tests/candidate_outputs/` or `spec/archive/` (verify by sha).
- **DO NOT** edit or approve lore.

## Proof contract

- [ ] The seed script's sha256 and the seeds' sha256; the construction check.
- [ ] `case check` exit 0; the plan pins.
- [ ] Each `job run` line, its exit, wall and peak RSS (UMA and GFN2).
- [ ] The start → end record per node: the TS's imaginary mode, G-E values, A2 verdict, perceived graphs, and the
  `cpx` frequencies and geometry. For a GFN2 `ts` refused `seed:face_undetermined` (R-12): the refusal record, the
  saddle's imaginary mode, both C–Cl distances against the 2.23 Å cutoff and the perceived graph.
- [ ] The gate: UMA ΔE‡_cent, deviation from 13.61, pass/fail. GFN2 reported; any GFN2 row left missing named.
- [ ] `ACCEPTANCE_RESULT.json` and candidate sha256s; the tutorial test's result.
- [ ] ruff check, the ruff format oracle, mypy, the full suite and the scrub, each with command and exit.
- [ ] Replan (R-13): the promotion record (`40ac927`, blobs equal to `30d2fec`); the counts measured from the tree;
  `pytest -q tests/unit/test_dump_stability.py` before (exit 1) and after (exit 0); the count commit's sha.

## Source material

- The mission SPEC (§5 Requirements, PM-C1 and the Q-K3 unseal rows, R-5).
- Resolve's PM-C1: `<home>/.cache/eta-rxncat-tmp/r0105/pmc1/` (`summary.json` per level; `pmc1.py` for the seed
  construction) and `<planning>/v0.10.5-charged/resolve/pmc1-page/`.
- The shipped case dirs (`tests/e2e/data/cases/*`) as models; `tests/e2e/test_case_studies.py`; `case_ts_review.py`.
- ADR-0093 (node E), ADR-0094, ADR-0095, ADR-0103 (G-E) and ADR-0102 (charged support), both PROPOSED.
- Parthiban 2001 (doi 10.1021/jp0031000); Grimme 2012 (doi 10.1002/chem.201200497).

## Intent visual

N/A. The Phase 3 page is built by the advisor from this slice's body.

## Slice rules

SR-1…SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 01 (OPR.0.10.5.1): charged bind.
- Slice 02 (OPR.0.10.5.2): G-E.
