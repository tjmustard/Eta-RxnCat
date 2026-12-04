---
mission: OPR.0.10.0
name: release-0.10.0
created: "2026-12-03"
---

# Notes - release-0.10.0

Context and observations that help the mission but do not change its `SPEC.md` contract or its
`PROGRESS.md` acceptance checklist belong here. `hyper_lore.py note --mission <dir>` appends them.

## Notes

- 2026-12-03 - mission scaffolded.
- 2026-12-03 - compile inputs archived by `archive_specs.py --label release-0.10.0` (sha256 taken
  before the move):
  - `spec/archive/20261203_084242_release_0_10_0/Draft_PRD.md` (from Draft_PRD rev 1)
    `e8a50a6e3b453541f1384c689137b7fde571f4e883b38b25b60eca5605d442e4`
  - `spec/archive/20261203_084242_release_0_10_0/RedTeam_Report.md`
    `a8c104596847522764d99089e62bd7a29b83637849896490cccfb33c85e04992`
  - `spec/archive/20261203_084242_release_0_10_0/RedTeam_Report_rev1.md`
    `0fb950ea552d4598161281c4dab3f9103580652caa5c044bb8cb8c71134cffa6`
  The archive was written in the compile worktree; slice 07's design export (R21) reads these paths,
  so the lead places the directory in the main checkout's `spec/archive/`. The same bytes are also in
  the pre-compile drafts directory.
- 2026-12-03 - lore proposed at compile: ADR-0078 … ADR-0084 (mission SPEC "PROPOSED lore" items 1–7).
- 2026-12-03 - TJ Q-T1b A folded in at compile (R5a, T14, ADR-0084): the `diene_v1` supplement
  restores Tier 1's s-cis gate. PM10 scripts and outputs stay in resolve's scratch, outside the repo.
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.0.1) openconf has no __version__ (use importlib.metadata); max_out only cuts its final selection, and it seeds random and numpy.random globally anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.0.1) Cu TS pose search yields 7 samples only with preset transition_metal at 100 kcal/mol (1 with ensemble/analogue); relevant to slice 03 PM1 and slice 04 PM5 anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.0.2) openconf finds both mirror conformers that a small ETKDG pool can miss (n-butane: anti, g+, g-), so tests that count records or engine calls on a small pool must say sampler: etkdg; openconf ignores n_embed. anchors: tests/unit/orchestrator/orchestrator_helpers.py
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.0.3) An openconf TS sample can re-converge onto the seed saddle and absorb the seed in the lowest-G merge (the seed index is then no member), or give nothing distinct; tests that need a separate sample must say sampler: etkdg. anchors: tests/integration/test_seams_ts_gfn2.py anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.0.8) Accepting a structure by relabelled H is not local to the gate that admits it: every later face, RMSD or merge on the stored (unpermuted) geometry, refine.py included, must apply the recorded pairs first, or the refined node fails face_mismatch or sums one shape twice. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.0.4) OPR.0.10.0.4: openconf's TS default preset (rapid) returns no sample on the 95-atom Cu hydrocupration TS (transition_metal gives 36), so the committed Cu plans' TS ensemble is the seed alone; see PM5 in NOTES. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.0.4) A perceived_graph species' graph key replaces SMILES in reports and RunData; reaction-energy and barrier element conservation stay SMILES-only, so a graph species cannot enter them yet. anchors: none
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.5) The UMA TS gate set checks the forming distance and the GFN2 set does not: an H-C forming bond (1.58 A) falls below the global 1.9 A window on UMA while the same saddle passes on GFN2. anchors: src/eta_rxncat/orchestrator/scheduler.py
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.5) An openconf TS member can be the seed's own saddle (the merge keeps the lowest-G index), so count openconf conformers by the merge list, never by member source alone. anchors: src/eta_rxncat/orchestrator/ts_ensemble.py
- 2026-12-04 - replan 6 (the CREST amendment) inputs archived by `archive_specs.py --label
  release-0.10.0-replan6` (sha256 taken before the move; both match the lead's brief):
  - `spec/archive/20261203_210058_release_0_10_0_replan6/Draft_PRD.md`
    `15ae5ac04d6414589bce8f9a096adef376e1f443cb57d7fe01ca999dc129c07e`
  - `spec/archive/20261203_210058_release_0_10_0_replan6/RedTeam_Report.md`
    `750c1fa2b62e179eb991e230bd8dd786a3bbb85a3a1c6ab8854616ea5fe01f2e`
  Slice 07's design export (R21) reads these two paths beside the three above.
- 2026-12-04 - lore proposed by replan 6: ADR-0087 (CREST accepted, opt-in, never a fallback) and
  ADR-0088 (the `ts_conformer_search` cache; amends PROPOSED ADR-0080 for `sampler: crest` only). No
  CANON node is amended: ADR-0016 and ADR-0022 hold by design (mission T24).
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.9) acceptance_record_v0100.py reads cu_ts.uma/gate_diagnosis.json only for a TS not located, so a re-located rerun drops that inputs entry. anchors: none
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.9) hypergraph_updater --from-diff <Start> includes commits other seats landed after Start (replan 6 here), so its unmapped list and lore stale marks carry their files. anchors: none
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.6) openconf can generate nothing beyond the seed pose for a rigid TS (cyclopropene + cyclopentadiene endo on GFN2), so no sample is searched and no ts_sample audit is written; five_tier's ts_topology_records_allowed_forming row then fails although every existing audit matches. A row over sampled audits assumes at least one searched sample per TS node. anchors: none
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.13) A TS seed failure still records a TSUnitRecord with a non-None ensemble (failed_reason set) and samples = the seed only (ts_ensemble.py fail()); anything that classifies units by their samples must also check ensemble.failed_reason. anchors: none
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.10) A single mobile atom makes CREST 3.0.2 exit 1 (cregen finds no rotamer file); the doubled-atom atoms line itself parses (a one-fixed-atom run succeeded). anchors: none
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.10) GFN-FF conformer counts on the proline_N seed at -T 8 ranged 19 to 67 across runs on one host (38 vs 44 in PM13); -T 1 blocks were never identical (52/52, 37/22, 49/50). Slice 12 must not size anything from one run's count. anchors: none
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.10) systemd-run --user --scope for the memory cap makes a sibling scope, so CREST leaves the host job's own MemoryMax scope; only the cap itself bounds CREST (relevant to T31 --ram-mb). anchors: none
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.10) Between slices 10 and 11 a plan with sampler crest binds, and search_ts_samples runs the ETKDG starts labelled crest; slice 11 must replace that branch before anything runs such a plan. anchors: none
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.10) publish_scrub reads only tracked files: new untracked test files pass the suites and fail after git add; run the scrub again once files are staged. anchors: none
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.11) CREST fixtures: frozen-atom drift as RMSD after the fit is 0.038 A (proline_N) and 0.148 A (Cu); PM13's 0.27 A is the largest single-atom deviation on Cu. crest_frozen_drift_max_angstrom records the RMSD. anchors: none
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.11) The sampler's shared tail also writes frozen coordinates back, so a missing reset in place_and_reset is invisible in TSSample coordinates. Pin it at place_and_reset or at the start check's input (mutant P3). anchors: none
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.11) The post-reset check needs orchestrator helpers; they reach the pure sampler as a CrestStartCheck callable, so conformers imports nothing from orchestrator. anchors: none
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.12) On UMA the Tier 5 CREST run peaked at 6770 MiB resident, above the 6144 + 256 MB reservation; size UMA --ram-mb for the engine peak, not the floor. anchors: none
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.12) A pre-relax that freezes only the face closure can flip the proline ring back to the seed pucker before P-RFO; a located TS in a pucker diagnostic must be compared with the seed. anchors: none
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.7) A version bump that crosses 0.9 to 0.10 trips test_identity (roadmap version list) and a fixture promotion trips test_dump_stability record counts; run the default suite before the docs commit, not first at the verdict. anchors: tests/unit/test_identity.py, tests/unit/test_dump_stability.py
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.7) publish_scrub export puts its backticks around a placeholder even inside an existing code span, which leaves the placeholder bare; check exports outside code spans. anchors: tools/publish_scrub.py
- 2026-12-04 [field-note] (agent:hyper-execute, slice OPR.0.10.0.7) A requirement that says re-cite in the E2E docs means every doc of those slices that names the method: grep the DOI over all of them, not just the main test. anchors: tests/e2e

## PM4a record (R14)

Copied by slice 04 from the scratch record (headings demoted two levels, home paths written
as `<home>`). The scratch files are not committed:

- `PM4a-record.md` sha256 `b3c008dfecb0aefbcb18c979c16fb16ff818410206dafbfc3d28c1aa78a8c92f`
- `PM4a-result.json` sha256 `495c7b191d0c1ace5bdbfdbaa7683261ee2647b7de372796163c8376b69312aa`
- `pm4a-modecheck.json` sha256 `c82078d8a7023ab0d691b20385e78c45d4eae3d38342ba78a1ae4a09231999da`

`pm4a-modecheck.json` (CPU, from the saved Hessian): imaginary mode
−783.5731896697964 cm⁻¹; largest mover atom 79 (H); cos(H79 displacement, H79→C81) = 0.9844
on the plus direction; atoms 78–81 are Cu, H, C, C.

**Ruling (TJ, Q-P4 A, 2026-12-03, relayed by the advisor):** after this record's
stop-and-report; slice 04 names the Cu forming bonds H79–C81 and Cu78–C80 (0-based), as its
SPEC states.

### PM4a record — UMA frequency on the as-given eSEN Cu TS (v0.10.0, mission R14)

**Outcome: STOP-AND-REPORT.** Exactly 1 imaginary mode (pass), but **0 forming-bond pairs** at ±0.05 Å
(R14's rule needs 1–2). No forming bonds are recorded. Slice 04 must not write the Cu TS plans from this
record until the lead rules.

#### Input
- `tests/e2e/data/openconf_cu/hydrocupration_ts.xyz`, read from a worktree at e909056. 95 atoms; comment:
  `charge: 0; multiplicity: 1; description: hydrocupration transition state structure optimized with OMol25's eSEN conserving small;`
- sha256 `09a88294cc6db72d788264a90e7a62d6a35dfbc35eab03aaa619e4247eb9a604` (matches the expected value).

#### Versions
- eta_rxncat at e909056 (`__version__` 0.9.0; the fairchem log shows `v0.9.0-3-ge909056`). Worktree
  `<home>/.cache/eta-rxncat-tmp/wt-pm4a`, run with the main `.venv` python and `PYTHONPATH=<wt>/src`.
- fairchem-core 2.26.0; torch 2.13.0+cu129 (CUDA 12.9); numpy 2.4.6; rdkit 2026.9.2.
- Engine `uma_direct`, model `uma-s-1p2p1@sha256:b2673b85037b075674c25f55c34ffe1ff1e15db924be977b10a184765df0d5ce`.
  The checkpoint is in the fairchem HF cache (`models--facebook--UMA/.../checkpoints/uma-s-1p2p1.pt`).
- Stage keyed as eta's UMA plans use it: kind `frequency`, method `uma-s-1p2p1`, task `omol`,
  `inference_settings: high-precision`, `fd_step_bohr` 0.005, engine_impl 1. atom_refs sha
  `8d6b57a3…`, form_elem_refs sha `6de4f510…`. Device **cuda** (NVIDIA GeForce RTX 5060 Ti).
- Path: `orchestrator.species.build_engine(stage, {device: cuda}).evaluate(hessian=True)`, which gives
  a finite-difference Hessian (max asymmetry 2.9e-5), then `thermo.modes.normal_modes` with the default
  `ThermoAnalysisOptions` (an imaginary mode is below −20 cm⁻¹).
- E(UMA) = −4216.204231641 Eh.

#### Host job
- `python3 <home>/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job run --job pm4a-cu-uma-freq --rig eta-rxncat-hacf --ram-mb 6144 -- bash <home>/.cache/eta-rxncat-tmp/pm4a/pm4a-run.sh`
- Job name `pm4a-cu-uma-freq`. **job run exit 3**: the script's own stop-and-report code, passed
  through. It is not a crash, OOM or cap kill.
- The job waited behind a hacf pytest from about 17:49 to 17:56Z. It started in its slot at 17:56:12Z
  and ended at 17:56:44Z. Wall time in the slot was 32 s (model load 6.4 s, Hessian 23.5 s). Total
  time including the wait was 432 s. The command ran under `timeout 3600`.
- In-slot host check (`pm4a-hostcheck.py`, blocking): MemAvailable 18712 MB (floor 8192), no foreign
  heavy process, no eta engine on the GPU, result `ok`. Recorded GPU clients: gnome-remote-desktop,
  ptyxis, handy, nautilus, marktext and chrome GPU processes.

#### Frequencies below +50 cm⁻¹
| # | cm⁻¹ |
|---|---|
| 1 | **−783.5731896697964** (the only imaginary mode; it is the only negative value) |
| 2–8 | 10.358, 24.982, 25.573, 29.135, 40.273, 42.707, 48.367 |

#### Displacement
The imaginary mode is eta's unit-norm Cartesian column, scaled so the largest per-atom displacement is
**0.05 Å**. The largest mover is atom 79 (H), 0-based. "plus" = TS + d and "minus" = TS − d, using
the sign of the column as `normal_modes` returns it.

The mode is the hydride shift H79 → C81. Relative amplitudes: H79 1.00, H86 0.19, H87 0.18, C81 0.13,
H85 0.11, H89 0.10, C80 0.06, Cu78 0.02.

#### Bonds (`perceive_bonds`, 0-based indices)
**There are 104 bonds at the TS, at plus and at minus, and the three sets are identical** (all
diffs are empty). The full lists are in `PM4a-result.json` under `bonds_0based`. The bonds at the
reacting centre are the same at the TS and at both ends:
P0–Cu78, P1–Cu78, **Cu78–H79**, Cu78–C80, Cu78–C81, C80–C81, C81–C82, C81–H87, C80–H85, C80–H86.

| pair (0-based) | TS Å | plus Å | minus Å | perceive threshold (Rcov + 0.45) Å |
|---|---|---|---|---|
| Cu78–H79 | 1.6228 | 1.6252 | 1.6220 | 2.08 (bonded) |
| **H79–C81** | **1.6673** | **1.6121** | **1.7226** | **1.52 (not bonded at any of the three)** |
| Cu78–C80 | 2.0732 | 2.0708 | 2.0756 | bonded |
| Cu78–C81 | 2.1238 | 2.1222 | 2.1255 | bonded |
| C80–C81 | 1.4275 | 1.4329 | 1.4220 | bonded |

**Forming-bond pairs: none** (R14's rule needs 1–2). Product and reactant sides are therefore **not
assigned by R14's rule**.

#### Why the rule finds nothing (diagnosis only; this is not a ruling)
- At ±0.05 Å the H79–C81 distance only reaches 1.612 Å. The connect-the-dots threshold is
  0.31 + 0.76 + 0.45 = 1.52 Å. A linear estimate puts the crossing at a max-atom displacement of about
  **0.13 Å**. The next nearest pair would need more than 1.0 Å, so a larger scale would cross H79–C81
  alone first.
- `perceive_bonds` gives each H one bond, to its nearest atom. If H79–C81 crossed, Cu78–H79 would also
  drop, which makes 2 pairs. That is still within R14's 1–2 limit, though R14 calls both "forming".
- Cu78–C80 and Cu78–C81 are already bonded at the TS, so the Cu–C formation of the 4-centre step is
  invisible to this perceiver at any small displacement.
- The geometry suggests plus is the H-on-C (product) direction: H79–C81 shortens along plus. That is
  an observation, not R14's rule.

The lead's options (for the lead or TJ to decide; resolve picks none): a larger displacement scale; a
different forming-bond rule for this TS; or naming the forming pair (H79–C81, and possibly Cu78–C80)
from the chemistry. Any of these changes R14 and slice 04.

#### Files (scratch, not committed)
`<home>/.cache/eta-rxncat-tmp/pm4a/`:
- `PM4a-record.md` (this file) and `PM4a-result.json` (the full record, including bond lists and
  frequencies);
- `pm4a-diag.json` (the CPU-only diagnosis from the saved Hessian);
- `pm4a-hessian.npy`, `pm4a-plus.xyz`, `pm4a-minus.xyz`;
- `pm4a.py`, `pm4a-diag.py`, `pm4a-hostcheck.py`, `pm4a-run.sh`, `pm4a-submit.sh`, `pm4a-job.log`.

## PM5 offline table (slice 04)

Measured 2026-12-03 on the working tree of slice 04, CPU, one thread, no engine, seed 42. Pool =
members after pre-dedup (species) or samples besides the seed (TS), `openconf` (v0.10.0 default)
against `etkdg` (v0.9.0's sampler). TS seeds are the plans' unsearched template geometries, so a
run's verified seed can give different counts. Each openconf wall includes the second seeded
search openconf runs whenever a cut is possible (T19).

### Species pools (rows identical across tiers are listed once)

| node | tiers | openconf | etkdg | openconf wall s | etkdg wall s |
|---|---|---|---|---|---|
| dimethoxybutadiene | t1 | 11 | 81 | 0.28 | 0.5 |
| cyclopentadiene | t2, t3, t4 | 2 | 21 | 0.09 | 0.01 |
| cyclopropene | t2, t3, t4 | 2 | 21 | 0.04 | 0.0 |
| P1a_n | t2 | 2 | 21 | 0.25 | 0.02 |
| cyclobutene | t3 | 2 | 21 | 0.06 | 0.01 |
| proline_enamine | t5 | 9 | 21 | 0.42 | 0.05 |
| nitrosobenzene | t5 | 3 | 21 | 0.16 | 0.01 |
| dimethylamine_enamine | t5 | 3 | 21 | 0.18 | 0.18 |
| propanal | t5 | 3 | 20 | 0.03 | 0.01 |
| product | t5 | 21 | 20 | 0.47 | 0.03 |

### TS templates (`max_research` 10)

| template | tiers | openconf | etkdg | openconf sampler used | wall s (openconf / etkdg) |
|---|---|---|---|---|---|
| TS1a_n `TS1a_n` | t3, t4 | 1 | 11 | openconf | 0.02 / 0.01 |
| TS1b_n `TS1b_n` | t3 | 1 | 11 | openconf | 0.02 / 0.01 |
| TS1a_x `TS1a_x` | t4 | 1 | 11 | openconf | 0.02 / 0.01 |
| TS_proline_O `O_Anti_10` | t5 | 20 | 20 | etkdg_fallback | 0.14 / 0.14 |
| TS_proline_O `O_Syn_11` | t5 | 20 | 20 | etkdg_fallback | 0.15 / 0.14 |
| TS_proline_N `N_Anti_12` | t5 | 1 | none (no conformer embedded) | openconf | 0.04 / 5.11 |
| TS_dma_O `O_13` | t5 | 2 | 20 | openconf | 0.05 / 0.51 |
| TS_dma_N `N_14_prime` | t5 | 1 | 20 | openconf | 0.04 / 0.48 |
| TS_dma_N14 `N_14` | t5 | 1 | 20 | openconf | 0.04 / 0.48 |

`TS_proline_O` falls back to ETKDG (`etkdg_fallback`) on both templates, so its samples are
v0.9.0's. `TS_proline_N` has an openconf sample where v0.9.0 embedded nothing.

### Cu structures

| what | openconf preset | samples / members | openconf wall s |
|---|---|---|---|
| Cu TS (95 atoms) | rapid | 0 | 0.59 |
| Cu TS (95 atoms) | transition_metal | 36 | 4.14 |
| Cu TS (95 atoms) | transition_metal, window 100.0 | 36 | 4.14 |
| Cu minimum, seeded from PM4a's reactant-side end | ensemble (minima default) | 11 | 7.48 |

**For the lead before slice 05:** at the TS default preset (`rapid`, PM1) openconf gives **no
sample** on the Cu TS, so its ensemble is the seed alone; `transition_metal` gives 36 (of which
`max_research` 10 would be searched). The Cu plans keep the default preset (R14 names none). Replan 4 sets `transition_metal` on both; see "Cu TS walls re-derived".

### Cut possible, and `openconf_max_out`

- Organic species (`ensemble`, max_out 50 < pool 500) and organic TS (`rapid`, 5 < 100): a cut
  is possible, so the second search runs; no measured pool was truncated.
- Cu TS (slice 04): `openconf_max_out: 100` (rapid's pool size, the metal default of R8): no cut possible. **Replaced by replan 4:** `transition_metal` with max_out 4 (uma) and 1 (gfn2), below the pool of 36, so a cut is possible and the second seeded search runs (T19).
- Cu minimum species (`ensemble`, 50 < 500): a cut is possible; 11 members, none truncated.
- **No Tier 1–5 plan needs an explicit `openconf_max_out`:** every pool is no larger than
  v0.9.0's except `TS_proline_N`'s one added sample. No `plan_sha256` changes.

### Projected walls and timeouts (timeout = 2 × projected)

Basis: v0.9.0's measured walls (`tests/fixtures/v0.9.0/*/walls.json` for Tiers 1–4; the largest
per-node `job_exit` wall of v0.9.0 slice 06 for Tier 5), plus 60 s start-up and model load.
openconf's own walls are under 1 s per command. Smaller pools are not credited. The Cu rows have
no earlier run: they are estimates from PM4a's 23.5 s UMA Hessian, not measurements.

| slice | command | cut possible | projected s | timeout s |
|---|---|---|---|---|
| 05 | t5 gfn2 TS_proline_O | yes | 200 | 400 |
| 05 | t5 gfn2 TS_proline_N | yes | 220 | 440 |
| 05 | t5 gfn2 TS_dma_O | yes | 170 | 340 |
| 05 | t5 gfn2 TS_dma_N | yes | 150 | 300 |
| 05 | t5 gfn2 TS_dma_N14 | yes | 110 | 220 |
| 05 | t5 uma TS_proline_O | yes | 330 | 660 |
| 05 | t5 uma TS_proline_N (one added sample, +200 s) | yes | 1400 | 2800 |
| 05 | t5 uma TS_dma_O | yes | 1980 | 3960 |
| 05 | t5 uma TS_dma_N | yes | 290 | 580 |
| 05 | t5 uma TS_dma_N14 | yes | 460 | 920 |
| 05 | cu_ts gfn2, `transition_metal`, max_out 1 (estimate; replan 4) | yes | 1900 | 3800 |
| 09 (was 05; replan 5) | cu_ts uma, `transition_metal`, max_out 4 (estimate; replan 4) | yes | 1870 | 3740 |
| 09 (was 05; replan 5) | Cu minimum recipe + species, uma (estimate) | yes | 600 | 1200 |
| 06 | t1 gfn2 | yes | 150 | 300 |
| 06 | t1 uma | yes | 130 | 260 |
| 06 | t2 gfn2 (gas + main) | yes | 70 | 140 |
| 06 | t2 uma (gas + main) | yes | 100 | 200 |
| 06 | t3 gfn2 | yes | 250 | 500 |
| 06 | t3 uma | yes | 290 | 580 |
| 06 | t4 gfn2 (unmapped, exo relax, pruned) | yes | 480 | 960 |
| 06 | t4 uma (unmapped, exo relax, pruned) | yes | 420 | 840 |

With `transition_metal` on the Cu TS (10 samples searched) the estimates become about 2400 s
(uma) and, much less certainly, 3 h (gfn2); the lead decides before slice 05.

### Cu TS walls re-derived (replan 4, resolve, 2026-12-03)

Lead ruling: both Cu TS plans use `transition_metal`, with an explicit `openconf_max_out` sized so
that each job fits slice 05's per-job timeout. The mission names no other per-job ceiling, so the
ceiling is slice 05's largest existing timeout, **3960 s** (t5 uma TS_dma_O), which slice 05
already runs under the host rules. Timeout = 2 × projected, so projected ≤ 1980 s. Only the
first `min(max_out, max_research)` samples are TS-searched (`run_ts_ensemble_detailed`), so
`max_out` sets the number of searches.

- **UMA.**
  - Seed with start-up and model load: 600 s (slice 04's seed-only estimate).
  - Per searched sample: about 310 s. This is a 255 s TS search, measured on v0.10.3's 100-atom
    UMA TS_trans P-RFO (20 Hessians plus 98 gradients), plus about 30 s of pre-relax and PM4a's
    23.5 s Hessian at 95 atoms.
  - openconf: 2 × 4.14 s (the second search, T19).
  - 600 + 4 × 310 + 8 = **1848 s** for max_out 4. Five samples would be 2158 s, over the ceiling.
- **GFN2.**
  - Seed: 900 s.
  - Per searched sample: about 990 s (slice 04's 3 h for 10 searched, less the seed). This is less
    certain: v0.10.3's 100-atom GFN2 TS_trans hit `max_steps`.
  - 900 + 1 × 990 + 8 = **1898 s** for max_out 1. Two samples would be 2888 s, over the ceiling.
- **Rounding:** projected 1870 s (uma) and 1900 s (gfn2), so the timeouts are 3740 s and 3800 s.
  The `--wait-s` default stays 3600.
- **Both are estimates, not measurements.** A timeout is stop-and-report (SR-2), never a retry with
  a larger max_out.
- **Sample choice:** openconf's `final_select: diverse` picks the samples kept by the cut. A kept
  sample that merges into the seed leaves the ensemble at the seed, and slice 05 reports that as it
  stands.
- **Plan sha256 prefixes**, measured on scratch copies with the test's own method:
  - uma `ff8fcae8fddb1cf7` → `90177e5a51867941`
  - gfn2 `d59a7ee62b1fdfd0` → `9e5201a5697312d4`

## H–C window check (replan 5, PM12; resolve, 2026-12-04)

TJ Q-HC1 A: a forming H–C window of 1.2–1.9 Å for every forming H–C bond, checked against TJ's 83 good
TSs before pinning. CPU only, read-only, on the planning files `tj_verdicts_v3.json` (sha256
`8e503823cb48428d…`; 83 good, 12 bad, 4 unsure) and `ts_inventory_v3.json` (`430fec96eb613ec4…`).
The architect's check (`HC-WINDOW-CHECK.md`, `8dd4e3088b12049c…`) was recounted independently by
resolve, with the same result.

| TS (TJ verdict) | forming pair (0-based) | d(H–C) Å | in 1.2–1.9 |
|---|---|---|---|
| L1_R@paper-SI (good) | 96–97 | 1.2695 | yes |
| L2_S@paper-SI (good) | 51–95 | 1.3585 | yes |
| L2_R@uma-v0.10.5 (good) | 51–95 | 1.3783 | yes |
| L2_R@paper-SI (good) | 51–95 | 1.3851 | yes |
| L2_S@uma-v0.10.5 (good) | 51–95 | 1.3955 | yes |
| L1_S@paper-SI (good) | 96–97 | 1.4129 | yes |
| L1_S@uma-v0.10.5 (good) | 96–97 | 1.4351 | yes |
| Cu TS (good, eSEN seed; slice 05 UMA / GFN2) | 79–81 | 1.6673 / 1.5778 / 1.5196 | yes |
| L2_S@gfn2-v0.10.5 (**bad**) | 51–95 | 2.0731 | no (correctly outside) |

- **No outlier.** 74 good TSs list forming bonds, and 7 of them have an H–C pair. The other 67 have only
  C–C, C–N, C–O or O–Pd pairs.
- **9 good TSs list no forming bonds.** They are TS1b_n, TS1b_x and TS4a (paper SI; Diels–Alder C–C),
  the Cu TS (above, from PM4a and slice 05), and 5 TS5RR/TS5SS (NHC Michael step, v0.10.2 precompute).
  The v0.10.2 plans are not compiled yet: its Draft_PRD (R5, PM1) names the forming C–C pair. Resolve
  measured the 5 geometries:
  - All 5 have C3–C71 at 2.18–2.37 Å. In the 3 with a stored mode, the imaginary mode is dominated by
    C3 and C71, the forming C–C bond (UMA amplitudes 0.61/0.57 and 0.61/0.60, GFN2 0.49/0.43). The 2
    paper-SI entries store no mode.
  - The "proton relay" H86 sits between O69 and N85: O–H 1.03–1.84 Å, N–H 1.03–1.49 Å. That is an H–O
    or H–N pair, not H–C.
  - So the H–C window does not apply to them.
  - Heads-up for v0.10.2: if it declares H86's relay as a forming bond, H–O and H–N still use the global
    1.90 Å minimum.
- **Clearance.** ADR-0077 asks each entry to clear its references by ≥ 0.10 Å on both sides.
  - The committed reference, the Cu TS seed at 1.667 Å, clears both bounds (by 0.467 and 0.233 Å).
  - L1_R paper-SI (1.2695 Å, not committed) is 0.07 Å above the lower bound. When a release commits it as
    a reference, that test needs TJ's ruling. This is noted in ADR-0086 and for TJ's page; it does not
    block v0.10.0.
- **Blast radius in this repository.** Resolve's census of the loadable committed RunPlans
  (`tests/e2e/data/**`) gives 28 C–C, 6 C–N, 6 C–O, 2 C–Cu and 2 H–C forming bonds. The 2 H–C are the Cu
  TS plans' H79–C81. Slice 09 re-runs the census over `tests/fixtures/**` too.
- Scripts: resolve's scratch `qc10/replan5/` (`hc_recount.py`, `ts5_check.py`, `hc_census.py`). They are
  not committed.

## Lore capture

- replans: <filled by the lead at mission close>
- stories: <STORY ids proposed by the scribe, or none>
