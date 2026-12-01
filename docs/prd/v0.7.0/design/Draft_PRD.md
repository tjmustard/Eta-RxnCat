---
intent: 'Enumerate N candidate ReactionGraphs from a reference graph and an R-group/ligand library with explicit charge/multiplicity propagation, keep ranked TemplateGeometry fallbacks per node and run TS seeds through them, and export each run as versioned run-data JSON rendered by a static, serverless HTML review bundle of reusable view components (animated imaginary modes, optimization trajectories, per-candidate summaries): TJ''s Phase 3 visual audit and the foundation of eta''s future UI.'
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: draft
lore_refs: [ADR-0005, ADR-0016, ADR-0023, ADR-0024, ADR-0027, ADR-0028, ADR-0029, ADR-0030, ADR-0031, ADR-0032, ADR-0042, ADR-0043, ADR-0044, ADR-0045, ADR-0046, ADR-0048]
---

# SuperPRD: eta v0.7.0 — Combinatorial Library Enumeration, Multi-Template Fallback & Phase 3 Review Bundle

## Intent

Release v0.7.0 of eta-rxncat (plan PR #14, `feat/graph-enumerator`, plus TJ's review-bundle feature).
What is new:
- **`eta_rxncat.mapping.enumerator`** turns a reference `ReactionGraph`, declared graft sites and an
  R-group/ligand library into N candidate graphs. Every mapped node's charge and multiplicity is
  declared by the library and checked; none is inferred. Each enumerated node keeps every template
  that grafted cleanly, in declared rank order.
- **A TS seed runner** falls through those templates when a seed fails TS validation.
- **An eta command** exports each run as **versioned run-data JSON** (`schema_version` 1, a public
  contract). It then writes a static, serverless, offline HTML **review bundle** that only renders
  that JSON, using reusable view components:
  - each TS's frequencies, with the imaginary mode animated;
  - each optimization's trajectory;
  - a per-candidate summary;
  - an index with the mechanics gates.

  TJ audits every enumerated TS and optimization in it at Phase 3, and every future Phase 3 uses it.
  It is the first piece of eta's UI track (TJ placement A; §5 "Proposed master-plan changes").

A small E2E on the Tier 4 TSs with v0.6.0's alkyl series proves the mechanics.

- **Revision 2.** It folds in:
  - TJ's answers Q-A1 B and Q-A2 A;
  - TJ's revised Q-A3 (A plus his expert visual audit, and the review bundle), which supersedes
    "Q-A3 B" and input request `<queue-item>` (closed by the advisor as
    superseded);
  - the red team's cheap fixes on revision 1 (F1, F3, F4, F5, F8, F9, F10, F12).

  The rest of the report (F2, F6, F7, F11, F13) is left to resolve; see §2.
- **Revision 3.** It folds in TJ's UI track (row `<queue-item>`) and his
  placement decision A (row `<queue-item>`):
  - the data/view split, with run-data JSON as the single contract (P11, which replaces rev 2's
    review manifest);
  - reusable view components (P17);
  - the proposed master-plan changes;
  - a slice-count assessment.
- **Base:** v0.6.0 release sha (TBD). The lead sets it when committing the mission after v0.6.0's
  push. The draft was written against `feature/eta-rxncat-v0.6.0` HEAD 097fa2a.
  - **No v0.7.0 slice writes `src/` or `spec/compiled/architecture.yml` before that sha exists**
    (F10).
  - Resolve re-verifies every cited symbol at that sha: `run_ts_ensemble_detailed`, `_PreRelax`,
    `deadline`, `PRE_RELAX_BUDGET_S`, `geometric_impl._bridge`, `TSStep`, `_opt_payload`,
    `OptimizationResult`, `TS_VALIDATION_REASONS`.
- **Scope source:** `PRDs/Eta-RxnCat_Living_Master_Plan.md` › v0.7.0 (authoritative, read-only), plus
  TJ's review-bundle decision. `PRDs/Eta-RxnCat-v0.7.0.zip` is reference only (sha256 `ad7b7616…f0b25`).
- **Authors:** the architect drafted this from the lead's rows `<queue-item>`
  and `<queue-item>`. Every decision quoted as TJ's is quoted verbatim and names
  its row.

### TJ decisions (binding)

| Id | Decision | Text (verbatim) | Effect here |
|---|---|---|---|
| Q-A1 | Fallback meaning (row `<queue-item>`, answering `…13b2ac08`) | "**Q-A1: B** (recommended). Graft every template in declared rank order and record each failure with its reason. At run time the TS ensemble runner falls through to the next template when a seed fails TS validation. An EngineError still propagates. The general scheduler stays at v0.8.0." | P4, P5, G5, G6. Fall-through is an **allow-list of TS-validation failures**. Every other reason, including a cached `engine_error` and a stall, stops the node (F1). |
| Q-A2 | HF-13 bound (same row, answering `…496e5fb7`) | "**Q-A2: A** (recommended). Keep the 600 s guard and ADR-0024 unchanged, and size the E2E small. Report the stall rate and time lost. The out-of-process cure goes to v0.8.0." | The guard and ADR-0024 are unchanged. A per-ensemble stall cap and per-unit commands bound the worst case inside `timeout 3600` (F4, P10). The stall rate and time lost are reported. |
| Q-A3 | Fixture + human gate (row `<queue-item>`; supersedes "Q-A3 B" of row `…84c25e2f`) | "I don't think there is a paper for that, but what we can do is you generate the output for these enumerated reactions, transition states, provide them to me with the files to me. I'm going to need a way to visualize them, visualize the frequencies to ensure that the transition state negative frequency is correct, that the optimization geometries are correct. I can manually audit them, and then we won't need to go to a paper because I've seen enough of these in my time to know when something is right or wrong" | **A + TJ's visual audit.** Tier 4 + ethyl/n-propyl on TS1a_n and TS1a_x, both engines, the refused-rank-1 fallback node, and the mechanics gates. ΔΔG‡ per R is report-only. No literature series; TJ supplies nothing. The human gate is TJ's Phase 3 visual audit in the review bundle. |
| Review bundle | New v0.7.0 feature (same row) | "eta feature in v0.7.0"; format "HTML page only" | G10–G13, P11–P17, slices 06, 07, 08 and 12. |
| UI track | The bundle is the foundation of a future UI (row `<queue-item>`) | "This actually fits in perfectly to some requirements later on for a user interface. Potentially setting ourselves up for being able to visualize and build the reaction networks as well as the selecting the swapping atoms, keep, remove, align, transition state active, all of those types of things in an HTML solution, also being able to visualize outputs with frequencies, multiple conformers, etc. So, yes, if we can start building out that user interface in HTML, that would be great. Longer term, the question is: should that be HTML or a different solution that is compatible with macOS, Linux, Windows, etc. Nice thing about HTML is it is compatible. But you have to load up a server for non-technical, non-savvy scientists, this may be difficult, so it would be better to have a more user-friendly solution" | Data/view split: versioned run-data JSON as the one public contract (P11); the HTML only renders it. Reusable view components (P17). Static and serverless in v0.7.0, opening with a double-click. Vendored libraries pinned, licences re-verified, nothing copyleft, out of eta's core runtime deps. |
| Placement A | UI roadmap (row `<queue-item>`, TJ chose A) | "Placement as proposed: the static review bundle in v0.7.0; a read-only network view in v0.8.0; conformer, frequency and topology views in v0.9.0; the interactive 'eta ui' as v1.1.0; desktop packaging (pywebview recommended; final choice later) as v1.2.0. PRDs/ is TJ's. Record this as a proposed master-plan change for his edit or approval, not as an edit you make." | v0.7.0 builds only the static bundle. The later items are out of scope here and listed in §5 "Proposed master-plan changes" for TJ's edit. `PRDs/` is untouched. |
| Licence | Core stays permissive | "I would prefer to keep ASE out as it would be a major core dependency. The core work this repo does needs to be purely MIT/BSD/equivalent. The engines for DFT, MLIP, conf search can be copy left. Because they can be replaced with a new engine later. But the core remains." + "It's fine that the engine MACE pulls in ASE just not the core." | The enumerator is pure Python/numpy plus eta's own graft. 3Dmol.js (BSD-3) is a vendored **output asset**, not imported by any eta module and not a runtime dependency (P15). geomeTRIC stays out of vendored code and core runtime deps. |
| v0.3.0 Q2 | Starter is reference | "B use it as reference only. Keep a list of the discrepancies so that if needed, we can go through each of them and fix any issues that arise." | The zip unpacks to `docs/prd/v0.7.0/` with `.ruff.toml` `exclude = ["*"]`. DISCREPANCIES / PLAN_DISCREPANCIES (§5). |
| v0.4.0 Q5 | Graft charge and spin | "Q5. A" (explicit product charge and multiplicity; parity checked; the charge sum is reported, never used to infer) | The plan's "propagating formal charge/multiplicity deltas" is read as a **declared** delta per library entry (P3). |
| v0.4.0 Q2 / roadmap | Enumeration at v0.7.0 | "Q2. (b)"; roadmap "B: keep at v0.7.0" (PD-008) | This mission. |
| Phase 3 | TJ promotes | culture + every prior mission | Candidates and the review bundle go to `tests/candidate_outputs/v0.7.0/`. TJ's visual audit (slice 12) sits before the verdict (slice 13). Only TJ promotes. |
| Engines | Seats run engines | standing | A failed GPU run is a finding (v0.6.0 Q3 amended). |
| Push | Lead only | standing | Verdict pass plus checks. The README links only Eta_Scripts and the thesis. |
| Clean room | — | standing | Never open Eta_Scripts/nMap source. Read no TS-optimizer or conformer-search source: geomeTRIC is a black box, and frames are captured only at eta's own engine bridge (P12). |
| v0.6.0 Q-RES1 | Alkyl series | "Can we r-group enumerate a new TS from with a alkyl chain" (row `<queue-item>`) | The slice 14 fragments and graft recipe are the E2E's starting point. |

**OPEN TJ questions: none.** Revision 2 raises no new decision that needs TJ. If M11 (frames at the
bridge) fails, that becomes a TJ row before slice 06.

## 1. Introduction & Goals

**Problem.**
- eta grafts one fragment onto one template (v0.4.0) and runs competing TS ensembles (v0.6.0). A
  library screen still means hand-building every graph, and a node's ranked `templates` are never
  read.
- TJ's Phase 3 audit is a judgement on structures and modes. Until now he has had JSON numbers and
  bare XYZ, with no way to see the imaginary mode or the optimization path.

**Solution.**
- A pure, deterministic enumerator.
- Rank-ordered fallback templates.
- A TS seed runner that falls through only on TS-validation failures.
- Optimization frames stored at eta's own boundaries.
- An offline HTML review bundle written from the store and the run record.

**Audience.** TJ, screening R-groups or ligands over a fixed mechanism and auditing the results by
eye. v0.8.0's scheduler builds on the contracts.

### Goals (each is gated in §8)

- **G1 Contracts.** Typed, `extra="forbid"`, unit-suffixed models for sites, library entries,
  graft records, enumerated candidates and fallback records. `ReactionGraph` schema 1 is unchanged.
  `eta_rxncat.core` still imports no numpy or RDKit (an import-isolation test).
- **G2 Enumerator, single site.** Each entry × each (node, template) the site covers is grafted with
  eta's `graft`. Symmetric fragment orders: the lowest RMSD wins, ties broken by declared order
  (HF-14). A refusal is recorded with a reason. The output is byte-equal across two runs.
- **G3 Charge and multiplicity, per template and across nodes.**
  - **Per template:** product charge = template total charge + Σ declared `charge_delta`;
    multiplicity inherited or declared; parity refused before the graft.
  - **Across nodes (F3):** every node in a candidate's selectivity set carries the same entry
    multiset, and the TSs of competing pathways share element multiset, charge and multiplicity
    with each other and with the candidate's reactant nodes. Otherwise the candidate is refused
    `inconsistent_candidate:<detail>`. `reactant_key` is derived from the candidate, never passed
    in.
- **G4 Multi-site product.**
  - Deterministic Cartesian order.
  - A required `max_candidates` refuses rather than truncates.
  - Later sites are remapped through `index_map`, and every fallback template has its own
    `SiteTemplateMap`.
  - `site_atom_deleted` is refused.
- **G5 Ranked fallbacks (Q-A1 B, graft time).** Eligible templates keep declared order, renumbered
  1..k. With k = 0 the candidate is `unmappable:<node_id>`: kept in the output, with no graph.
- **G6 TS seed fallback (Q-A1 B, run time).** In rank order: a guarded pre-relax, then
  `run_ts_ensemble_detailed`.
  - Fall through **only** on a reason in the TS-validation allow-list (P5).
  - Any other reason stops the node with that reason, recorded. This covers a cached
    `engine_error`, `seed:engine_error`, `graft_pre_relax_timeout`, `stall_cap` and any unknown
    reason (F1).
  - A live `EngineError` propagates.
  - Every attempt is recorded. A rerun is all cache hits.
- **G7 Enumerated selectivity E2E.** ethyl and n-propyl on the C7 site of TS1a_n and TS1a_x, on GFN2
  and UMA, one engine and one (R × pathway) unit per command.
  - Gated mechanics: N = 2 candidates, `ok`; charge 0 / multiplicity 1; eligible graft RMSD ≤ the M2
    gate; no clash; G3's cross-node invariant; Σw = 1; seed faces; **zero `engine_error` and
    `face_mismatch` exclusions** (F12); an all-hit rerun.
  - Reported only: ΔΔG‡ per R, member counts, the stall count and the time lost (Q-A2 A).
- **G8 Fallback E2E.** A constructed node whose rank-1 template is refused at graft time, and one
  whose rank-1 seed fails TS validation. Rank 2 yields the ensemble, and the records name rank 1's
  reason. Zero `engine_error`. GFN2 is gated; UMA is reported once.
- **G9 Graph hygiene.**
  - Slice 01 splits selectivity/TS-ensemble out of `eta_rxncat_species_runner` (1994/2000).
  - It adds `eta_rxncat_enumerator` and `eta_rxncat_review`.
  - It compresses core (2000/2000).
  - The exact sequence is in §5 (F9).
- **G10 Frames stored.**
  - P-RFO `TSStep` gains the step's geometry.
  - geomeTRIC runs (pre-relax, GS/endpoint opt) gain frames captured at eta's engine bridge (P12).
  - Both are optional payload fields: older rows show "no trajectory stored". No cache-key change
    (ADR-0016; P13).
- **G11 Run-data contract and bundle writer (data/view split).**
  - `eta_rxncat.review.export_run_data(record, store) -> RunData` writes one `run_data.json` per run
    (`schema_version` 1, the public contract of P11). It carries the geometries, frequencies and
    normal modes, trajectories, energies, gates and provenance. It is the **single source** every
    view reads, now and later.
  - `write_review_bundle(run_data, out_dir)` writes the static bundle. It renders only that JSON; it
    reads no store and runs no engine.
  - The CLI command `eta-rxncat review-bundle` runs export then write.
  - The bundle is offline, opens with a double-click, is deterministic (byte-identical across two
    writes), carries no absolute host path or secret, and HTML-escapes every string (P11–P17).
- **G12 Review content (TJ's four items).**
  1. **Each TS:** the 3D structure; every frequency, with the imaginary one highlighted; the
     imaginary mode animated on the structure; and a loud banner if the count of imaginary modes is
     not exactly 1 (a second imaginary mode, or none).
  2. **Each optimization:** a step slider/player over the frames (pre-relax, TS search, and any
     endpoint optimization eta ran); an energy-vs-step plot; and the convergence data stored for
     that run.
  3. **Each candidate:** R, pathway, engine, the template rank used, the fallbacks with reasons,
     charge/multiplicity, ΔG‡ (when a reactant was computed; otherwise "not computed"), ΔΔG‡, the
     members and weights, and the graft RMSD.
  4. **An index** listing every candidate with the mechanics-gate pass/fail, linking to each.

  These are built from five reusable view components (P17): the molecule viewer, the mode animator,
  the trajectory player, the energy plot and the candidate table. Each takes a slice of the run-data
  JSON and a DOM element, so later views (v0.8.0 network, v0.9.0 conformer/frequency/topology,
  v1.1.0 `eta ui`) reuse them unchanged.
- **G13 Bundle for v0.7.0.** The bundle for every v0.7.0 E2E run is written into
  `tests/candidate_outputs/v0.7.0/review/` before Phase 3. TJ's visual audit of it is the Phase 3
  gate.

## 2. Confidence Mandate

**Score: 7/10.**
- **Settled:** the mapping primitives, the ensembles, and the endo graft recipe (HF-14). The
  Hessians are already stored, so the mode animation needs no engine call.
- **Open:** measurements M1–M11 are resolve's. Red-team findings F2, F6, F7, F11 and F13 are
  resolve's to mediate.

### Measurements OPEN for resolve (pre-build; evidence under `<planning>`; GPU only after v0.6.0's verdict run is off the host)

- **M1 Exo site.** Graft ethyl and n-propyl onto TS1a_x's C7. Record the site lists, both sp2
  orders' RMSD, contacts, atom counts and the core displacement after the guarded pre-relax. Define
  the replaced H by a geometric rule applied to both TSs (see F7).
  - **Pre-agreed fallback:** if the exo graft is not clean, the endo-only mechanics E2E stays gated,
    ΔΔG‡ is marked "not computed", TJ is told, and slice 10 is not blocked.
- **M2 Eligibility gate.** The RMSD of the correct and the mirror order on both TSs (endo measured:
  0.033–0.035 vs 0.49 Å). The proposed `max_alignment_rmsd_angstrom` is **0.15**. It is keyed, with
  no default; the fixture states it.
- **M3 Cost per unit.** The wall time per (R × pathway × engine) ensemble (healthy slice 14:
  192–819 s). Projected worst case per command = healthy max + graft pre-relax 600 s + k × 600 s
  (P10; k = 2 → ≈ 2600 s < 3600). Also report P(≥ 1 stall) from the measured rate (F4).
- **M4 Fallback construct.**
  - Graft-time: an alignment element mismatch → `graft_input`.
  - Run-time: a rank-1 seed that fails TS validation **deterministically on GFN2**. The red team's
    F13 suggests a contract failure (opposite declared face under F2's gate) over a stretched start.
  - Measure twice. If neither is deterministic, the run-time half is a unit test with a fake TS
    runner, and that is recorded.
- **M5 Host memory.** The **command-level** peak RSS of one UMA unit (slice 14: 8.1 GB per
  ensemble) with other rigs' builds present. That fixes the `MemAvailable` floor (proposed
  12 GiB) (F5).
- **M6 Charge path.** Every E2E entry is charge 0 / multiplicity 1. Charged or open-shell runs are
  refused in code in v0.7.0 (F8, P5). The unit tests cover ±1 and a doublet in enumeration only.
- **M7 Fall-through strings.** The exact `failed_reason` strings `run_ts_ensemble_detailed` can
  return at the release sha (`seed:<TSRunResult reason>`, `seed:gate_failed:<gate>`,
  `seed:face_undetermined`, `seed:engine_error`, …). Resolve fixes the P5 allow-list from them, and
  a test enumerates them.
- **M8 Frame size.** Bytes per stored frame and per row (TS search and geomeTRIC run) on the
  largest E2E species (n-propyl, ~27 atoms). Estimate: ~2 KB/frame, ≤ 0.5 MB/row. Report the
  store growth against an equal v0.6.0 run.
- **M9 3Dmol.js pin.** Re-verify the licence at source: the LICENSE file at the release tag of the
  upstream repository, plus the npm package's `license` field. Pin an exact version at least two
  weeks old and record the sha256 of the vendored `3Dmol-min.js`. Confirm it runs offline from
  `file://` in Chrome and Firefox: the vibration/frames animation and multi-model playback with no
  network request (devtools network log in the evidence).
- **M12 Components offline.** A recorded browser smoke of the five components rendering a stub
  run-data JSON from `file://` (Chrome and Firefox): the molecule, the mode animation, trajectory
  playback, the energy plot, and table sorting. No console error and no network request. Evidence:
  screenshots and the console/network log. This is the components' only rendering check: no JS
  toolchain enters CI (P17).
- **M10 Bundle size.** Total bytes of the v0.7.0 bundle. The proposed ceiling is 25 MB in
  `tests/candidate_outputs/v0.7.0/review/`; over that, the frames are decimated for display only
  (never in the store), and the decimation is stated on the page.
- **M11 Frames at the bridge.** eta's `geometric_impl._bridge.calc_new` receives the coordinates of
  every evaluation geomeTRIC requests. Measure on one GFN2 pre-relax:
  - the number of evaluations vs `n_steps` / `n_engine_calls`;
  - whether the final evaluated geometry equals `final_xyz` bitwise;
  - how the recovery ladder (tric → tric_tight_trust → cartesian) appears.

  **Clean room:** only eta's own wrapper is read. No geomeTRIC source is opened, and no geomeTRIC
  internals are relied on. Frames are labelled "engine evaluations requested by the optimizer
  (includes trial points)", because eta cannot tell accepted steps from trials without internals.
  If that labelling is not good enough for TJ's audit, it becomes a TJ row before slice 06.

### Red-team findings on rev 1 (`spec/active/RedTeam_Report.md`, sha `69042625…a007`)

- **Folded in (cheap and obvious):**
  - **F1:** fall-through allow-list; cached `engine_error` and stalls stop the node.
  - **F3:** cross-node invariant; derived `reactant_key`.
  - **F4:** per-ensemble stall cap, per-unit commands, worst case in M3.
  - **F5:** `ps` check for other rigs' heavy processes; command-level RSS.
  - **F8:** typed refusal of charged/open-shell runs.
  - **F9:** the command sequence (§5).
  - **F10:** no `src/` or graph writes before the release sha.
  - **F12:** zero `engine_error`/`face_mismatch` gates.
- **Left for resolve to mediate:**
  - **F2:** pathway-level expected face and per-template forming bonds.
  - **F6:** R syn/anti orientation descriptor.
  - **F7:** the exo site as a geometric rule. The fallback above is pre-agreed.
  - **F11:** projected TS-search count in `EnumerationResult`.
  - **F13:** prefer a contract-failure construct.

  Each is consistent with this draft. F2/F13 and F6 touch the selectivity node's gates, not the
  sampler or the scorer.

### Settled without TJ (reason recorded)

- **No `ReactionGraph` schema change.** Sites live in a separate `EnumerationPlan`.
- **Single-component templates only.** `multi_component_template` is refused.
- **No candidate ranking.** It belongs to v0.8.0/v0.9.0.
- **No `eta-rxncat enumerate` CLI.** That is plan v1.0.0. The `review-bundle` command is TJ's
  explicit ask and is the only CLI addition.
- **IRC is out of scope.** eta runs none, and the bundle shows what eta ran.
- **Bundle layout.** The bundle directory contains:
  - `index.html`: one page; candidates are reached by hash route `#c/<candidate>`, which satisfies
    "an index linking to each";
  - `run_data.json`;
  - `assets/eta-view.js`: eta's own components, MIT like eta;
  - `assets/3Dmol-min.js` and `assets/LICENSE-3Dmol.txt`;
  - `MANIFEST.sha256`.

  The run-data JSON is **also embedded** in `index.html` as `<script type="application/json"
  id="run-data">`, because browsers block `fetch()` of a sibling file over `file://`. The embedded
  bytes equal `run_data.json` byte for byte (tested). Scripts are classic `<script src>`, not ES
  modules, which browsers also refuse over `file://`. It opens by double-clicking `index.html` with
  nothing installed: TJ's "HTML page only", no server.
- **Energy plots** are SVG drawn by eta's own energy-plot component from the JSON. There is no chart
  library and no plot rendered in Python, because the view renders only the data.
- **v0.6.0's candidates are not re-bundled.** Their rows have no frames. Running the command on a
  v0.6.0 store works and shows "no trajectory stored".

## 3. Scope

### In scope

1. Starter unpack, DISCREPANCIES, and the graph split (G9).
2. Core contracts and the frame fields (G1, G10 models).
3. The single-site enumerator, eligibility, and charge with the cross-node check (G2, G3, G5).
4. The multi-site product (G4).
5. The TS seed fallback runner, with the fault allow-list, stall cap and charged-run refusal (G6).
6. Frame capture: the P-RFO step geometry and the geomeTRIC bridge frames in the payloads (G10).
7. The run-data JSON contract (`schema_version` 1, a committed JSON Schema, validation tests) and
   its exporter (G11, P11).
8. The view components, the bundle writer, the CLI command and the vendored 3Dmol.js (G11, G12,
   P17).
9. E2E inputs, with the M checks as offline tests.
10. The enumeration E2E (G7).
11. The fallback E2E (G8).
12. The review bundle for the v0.7.0 runs and the acceptance record, then **TJ Phase 3 visual
    audit** (G13).
13. The verdict, docs and the 0.7.0 bump.

### Out of scope (each would otherwise grow sideways)

- The DAG scheduler, resume, and general non-TS fallback (v0.8.0).
- Candidate ranking and CSV/JSON summaries (v0.9.0).
- Topology audit (v0.9.0).
- `eta-rxncat enumerate` (v1.0.0).
- A literature series (Q-A3 revised).
- An out-of-process optimizer (Q-A2 A → v0.8.0).
- Charged or open-shell engine runs (M6).
- Multi-component graft sites.
- IRC.
- Re-bundling v0.6.0.
- The rest of the UI track (TJ placement A):
  - the read-only network view (v0.8.0);
  - the conformer, frequency and topology views (v0.9.0);
  - the interactive `eta ui` with a local backend, network editing and graft atom selection
    (v1.1.0);
  - desktop packaging (v1.2.0).
- Any server, `fetch` of local files, or editing in v0.7.0's bundle.
- Any change to `ReactionGraph` schema 1, `graft`, `relax_constrained_core`, the P-RFO algorithm
  (only its step record gains geometry), the sampler or the scorer.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-001 | As TJ, I want the v0.7.0 starter logged as reference. | The zip is byte-identical under `docs/prd/v0.7.0/Eta-RxnCat-v0.7.0/` (38 files), with `.ruff.toml`. DV-01…DV-10. PLAN_DISCREPANCIES records that the zip's plan copy equals the authoritative plan (sha256 `ea483e29…3cb6`). | P0 |
| US-002 | As the lead, I want the graph to keep room. | `eta_rxncat_selectivity`, `eta_rxncat_enumerator` and `eta_rxncat_review` exist by the §5 command sequence. Glob and matched-file counts are equal before and after. Descriptions ≤ 1800 chars. The graph is acyclic. The updater runs once. | P0 |
| US-003 | As a chemist, I want typed site/library/candidate models. | §5 Contracts; round-trip JSON; existing graphs load; the core import-isolation test. | P0 |
| US-004 | As a chemist, I want one library entry grafted onto every node its site covers, with the reason when it can't be. | Per (entry, node, template): `ok` with the measures, or `refused` with a reason from the closed set. Byte-equal over two runs. | P0 |
| US-005 | As a chemist, I want charge and multiplicity explicit and consistent across a candidate. | P3; parity refused; ±1 and a doublet; a mixed-coverage candidate (site on TS1a_n only) refused `inconsistent_candidate` (F3). | P0 |
| US-006 | As a chemist, I want a TS node to fall back on a TS-validation failure, and only then. | P5 allow-list. A fake engine raising `EngineRuntimeError` through `run_transition_state` stops the node `seed:engine_error`. A cached-row replay does too. A `PreRelaxTimeout` on the graft stops it. A validation failure falls through. A rerun is all hits. | P0 |
| US-007 | As a chemist, I want multi-site libraries enumerated as a product, never silently truncated. | Deterministic order; the cap refusal; a two-site toy remap; `site_atom_deleted`. | P1 |
| US-008 | As TJ, I want each optimization's path stored. | P-RFO steps carry geometry. geomeTRIC bridge frames are stored. An old row without frames still loads and reads as "no trajectory stored". Stage keys are byte-equal to v0.6.0's for the same inputs. | P0 |
| US-014 | As a future UI (and as TJ's scripts), I want each run as one versioned JSON I can rely on. | `run_data.json` validates against the committed `run_data.v1.schema.json`. The committed schema equals `RunData.model_json_schema()` (a drift test). Every key with a unit carries it. A reader refuses `schema_version` > 1. The P11 versioning rule is documented in the schema's description. Round-trip is byte-equal. The embedded copy in `index.html` equals the file byte for byte. | P0 |
| US-009 | As TJ, I want a page per candidate where I can see the TS, its imaginary mode moving, and every optimization step. | G12's four items rendered by the P17 components from the run-data JSON only, offline tests on a stub run: byte-identical across two writes; no `http`/`https` in any `src=`/`href=` except anchors; no absolute path, `$HOME`, username or hostname in any file; every label HTML-escaped (a `<script>` label renders as text); a node with 2 imaginary modes shows the banner. | P0 |
| US-010 | As TJ, I want the enumeration proven end to end (G7). | Candidates in `tests/candidate_outputs/v0.7.0/`; G7's gates; host-check output in the proof. | P0 |
| US-011 | As TJ, I want the fallback proven end to end (G8). | Rank 1's reason recorded; rank 2's ensemble; zero `engine_error`; GFN2 gated. | P0 |
| US-012 | As TJ, I want to audit every v0.7.0 TS and optimization by eye before anything is promoted. | The bundle in `tests/candidate_outputs/v0.7.0/review/` covers every E2E run, with `MANIFEST.sha256`. The Phase 3 row to TJ (via `<seat>`) names the path and what to check. | P0 |
| US-013 | As the lead, I want an acceptance record and a verdict that gates on real outcomes. | `docs/prd/v0.7.0/ACCEPTANCE_RESULT.json` derived from candidate runs; claims derived from the record; suite counts and skips (an E2E skip is a fail under `ETA_RXNCAT_ACCEPTANCE=1`); version 0.7.0. | P0 |

## 5. Technical Specifications

### Proposals (resolve accepts, amends or rejects each)

- **P1 Where sites live.**
  - An `EnumerationPlan` holds `reference_graph`, `sites`, `library`, `max_candidates` and
    `selectivity_sets`.
  - Each `EnumerationSite` lists `SiteTemplateMap(node_id, template_id, template: AtomMappingSpec,
    constrained_core)`, one per fallback template too.
  - A template no site lists is copied unchanged.
  - `selectivity_sets` names the competing TS nodes and their reactant nodes, for G3's cross-node
    check.
- **P2 Library entry.** `LibraryEntry(id, site_id, fragment, fragment_orders (≥ 1),
  fragment_delete, charge_delta = 0, multiplicity: PositiveInt | None)`. The lowest-RMSD order wins,
  and every order's RMSD is recorded.
- **P3 Charge/multiplicity (TJ Q5 A).**
  - `product_charge = template.total_charge + Σ charge_delta`.
  - Multiplicity is declared, or else inherited. Two different declared values →
    `multiplicity_conflict`.
  - Parity is decided by electron count before the graft → `parity`.
  - The charge sum is reported, never used.
- **P4 Eligibility.** A graft is eligible iff all of these hold:
  - `graft` returns;
  - the best RMSD ≤ `max_alignment_rmsd_angstrom` (M2);
  - its total charge and element multiset match the node's other eligible templates.

  Closed refusal set: `graft_input`, `graft_clash`, `alignment_rmsd`, `composition_mismatch`,
  `parity`, `multiplicity_conflict`, `multi_component_template`, `site_atom_deleted`. Candidate
  level: `unmappable:<node>`, `inconsistent_candidate:<detail>`.
- **P5 Run-time fallback (Q-A1 B; F1).** `run_ts_with_fallback` runs each eligible template in rank
  order:
  1. Pre-relax under `deadline(PRE_RELAX_BUDGET_S)`. A timeout → `graft_pre_relax_timeout`, which
     **stops** the node.
  2. `run_ts_ensemble_detailed`.

  The first ensemble with members and no `failed_reason` wins. Otherwise:
  - **Fall through only if** the reason is in the allow-list of TS-validation failures:
    `seed:ts_search_failed:*`, `seed:` + any `TS_VALIDATION_REASONS` member, `seed:gate_failed:*`
    and `seed:face_undetermined` (the exact strings come from M7, with a test that enumerates
    them).
  - **Every other reason stops** the node with `stopped:<reason>`. That includes `seed:engine_error`
    (ADR-0045's cached crash), `scf_convergence`-class engine failures, `graft_pre_relax_timeout`,
    `stall_cap` and any reason not in the list.
  - A live `EngineError` / `EngineUnavailableError` propagates.
  - The function **refuses** any candidate with a node at charge ≠ 0 or multiplicity ≠ 1:
    `charged_run_not_supported_v070` (F8; the sampler perceives bonds at charge 0).
  - The result is `FallbackRecord(node_id, attempts: [FallbackAttempt(template_id, rank, outcome,
    reason, wall_time_s)], chosen_template_id | None, stop_reason | None)`.
- **P6 Multi-site.** Sites are applied in order. The product is lexicographic, and candidate ids are
  joined by `+`. The cap is refused before any graft. Indices are remapped through `index_map`, per
  template.
- **P7 Index carry-through.** Records keep `index_map` and the product's core and active indices.
  `map_template_indices(record, indices)`. `enumerated_pathway_inputs(candidate, node_id, recipe,
  member_gates)` derives `reactant_key` from the candidate's reactant nodes (F3).
- **P8 Purity and caching.**
  - Enumeration is pure and is not cached; G2 re-runs it byte-equal.
  - Engine work is keyed by geometry through the existing stages.
  - No new stage kind, and no key field.
  - The fallback record is re-derived from cached rows on a rerun.
- **P9 Names.** `name = f"{reference.name}__{candidate_id}"`; node ids are unchanged; template ids
  are `f"{template_id}__{candidate_id}"`.
- **P10 Stall cap (Q-A2 A, F4).**
  - `TSEnsembleOptions.max_pre_relax_timeouts` (proposed **2**; keyed in the options record, not in
    the stage key, like `pre_relax_budget_s`). After k `PreRelaxTimeout` exclusions the ensemble
    stops sampling, keeps the members it has, and records `stall_cap`.
  - In the fallback runner, `stall_cap` stops the node (P5).
  - Command worst case = healthy max + 600 (graft) + k × 600 ≤ `timeout 3600` (M3).
  - The 600 s guard and ADR-0024 are unchanged.
- **P11 Run-data JSON: the one contract (replaces rev 2's review manifest).**
  - **Export.**
    - The E2E (and later any eta run) builds a `RunRecord`: the candidates, R, pathway, engine, the
      graph name, `FallbackRecord`, `GraftRecord`s, the selectivity result, and the **stage keys**
      of every TS search, frequency and optimization row.
    - `export_run_data(record, store)` resolves those rows from the store into one self-contained
      `RunData`.
    - A missing row is exported as an explicit `{"status": "missing", "stage_key": …}`, never
      re-computed. The exporter runs no engine.
    - `RunRecord` is only the exporter's input. `RunData` is the only thing a view reads.
  - **Content** (`RunData`, pydantic in `eta_rxncat.review.run_data`, `extra="forbid"`; every key
    with a unit carries it):
    - `schema_version: 1`;
    - `provenance`: eta `__version__`, engine and optimizer identities with model hashes, stage
      keys, `thermo` options, and the store file name only (no path);
    - `species[]`: `symbols`, `charge`, `multiplicity`, `coordinates_angstrom`, `active_atoms`,
      `forming_bonds`;
    - `frequencies[]`: `frequencies_cm1`, `n_imaginary`, `imag_tol_cm1`, and per imaginary mode
      `displacements_angstrom` (normalised Cartesian, P14);
    - `trajectories[]`: `kind` (`pre_relax` | `ts_search` | `endpoint_opt`), `frames[]` with
      `coordinates_angstrom`, `energy_hartree` and `max_gradient_hartree_per_bohr`, the per-kind
      step data (`TSStep` fields, or `ladder_step`), `label` ("engine evaluations…" for geomeTRIC,
      M11), and the convergence data;
    - `candidates[]`: R, pathway, engine, `template_rank_used`, the fallback attempts, charge and
      multiplicity, `dG_dagger_kcal_mol` | null, `ddG_dagger_kcal_mol`, members with
      `weight_fraction`, `graft_rmsd_angstrom`, and references to species/frequency/trajectory ids;
    - `gates[]`: `gate_id`, `pass_bool`, the measured value with its unit, the threshold, and the
      detail.

    Ids are deterministic strings; references are by id, never by array position.
  - **Versioning rule.**
    - `schema_version` is an integer.
    - **Additive, optional** keys keep the version. They are recorded in a `CHANGES` list in the
      schema's description, and readers ignore keys they do not know.
    - **Removing, renaming or retyping a key, or changing its unit or meaning,** bumps the version.
      Readers refuse a version higher than they know.
    - The writer always emits the current version.
  - **Contract artefacts.**
    - `src/eta_rxncat/review/schema/run_data.v1.schema.json` is generated from
      `RunData.model_json_schema()` and committed. A drift test fails if they differ.
    - Validation is by the pydantic model, so no new dependency.
    - The JS reader checks `schema_version` first and shows a clear "unsupported run-data version"
      page otherwise.
- **P12 Frame capture (G10; clean room).**
  - **P-RFO:** `TSStep.coordinates_angstrom: list[list[float]] | None = None`, filled for every step
    (accepted and rejected) by eta's own P-RFO.
  - **geomeTRIC:** `_bridge.calc_new` already converts each requested geometry to a
    `MolecularState` and calls `engine.evaluate`. It appends `OptimizationFrame(coordinates_angstrom,
    energy_hartree, max_gradient_hartree_per_bohr, ladder_step)` to a per-run list.
    `OptimizationResult.frames: list[OptimizationFrame] | None = None` carries it, and
    `_opt_payload` and the pre-relax payload store it.
  - Nothing in geomeTRIC is read or patched. The frames are labelled as evaluations (M11).
- **P13 Cache and payload (ADR-0016).**
  - The stage key (stage, engine, resolved stage, keyed options) is unchanged. Frames are
    payload-only, additive and optional.
  - A v0.6.0 row has no `frames` → "no trajectory stored". A rerun against an old store is a cache
    hit and does **not** add frames; a fresh store does.
  - v0.7.0's E2E runs in fresh stores. No version bump and no migration.
  - Cost is storage only (M8). Engine calls are unchanged.
- **P14 Modes.**
  - The exporter (P11, never the view) computes the modes into `RunData` from the stored
    `hessian_hartree_per_bohr2` with
    `thermo.normal_modes` and the run's own `ThermoAnalysisOptions`. The listed frequencies are
    therefore the ones that were gated: no extra engine call, and the UMA Hessian cost is already
    paid.
  - The imaginary mode is animated as a fixed number of frames (proposed 20) of ± a fixed maximum
    displacement (proposed 0.4 Å), with the mode as Cartesian displacements.
  - Modes below `-imag_tol_cm1` are listed in red. A count ≠ 1 on a TS, or ≥ 1 on a minimum, shows
    a banner at the top of the page and on the index.
- **P15 3Dmol.js.**
  - BSD-3-Clause (re-verify at source, M9). Vendored as `src/eta_rxncat/review/assets/3Dmol-min.js`
    with its licence header intact, plus `LICENSE-3Dmol.txt`.
  - A `SOURCES.md` row gives the upstream URL, tag, version, the sha256 and the retrieval date. The
    file is shipped as package data and copied into each bundle.
  - No eta Python module imports it; it is an output asset. A unit test pins its sha256 and checks
    the licence file. `pip-licenses` does not see JS, so the `SOURCES.md` row is the licence record.
  - ruff ignores `.js`. The wheel includes the assets: a `pyproject.toml` package-data entry
    (scaffold node).
- **P17 View components (eta's own JS, `assets/eta-view.js`, MIT like eta).**
  - One classic script exposes `EtaView` with five components. Each has the signature
    `(element, runData, id) -> {update, destroy}`:
    - `moleculeViewer` (3Dmol);
    - `modeAnimator` (3Dmol frames from `displacements_angstrom`);
    - `trajectoryPlayer` (slider, play/pause, step readout; it drives a `moleculeViewer`);
    - `energyPlot` (dependency-free SVG; the current step is marked and linked to the player);
    - `candidateTable` (sortable; gate badges; links by hash route).
  - Components read only `RunData` and keep no global state, so later views compose them without
    change.
  - No framework, no build step, no npm, no transpiler. Plain ES2017 that runs in current Chrome,
    Firefox and Safari.
  - Rendering is checked by M12 (a recorded browser smoke) and TJ's Phase 3, not by CI. CI checks
    the Python side: the page references only the vendored assets, and the embedded JSON is equal
    and valid.
- **P16 Determinism and hygiene.**
  - No timestamps, run times, usernames, hostnames or absolute paths in any file. Wall times from
    the record are data and are allowed.
  - Sorted iteration. Floats printed with fixed precision. Ids sanitised for file names
    (`[A-Za-z0-9_.+-]`).
  - Every string from YAML or the record is HTML-escaped and JSON-encoded into `<script
    type="application/json">`, never interpolated into JS source.
  - `MANIFEST.sha256` over every file, sorted.
  - Two writes of the same inputs are byte-identical.

### Heavy-run rule (normative for every slice that runs an engine)

- **A blocking host check before each GPU/engine command,** as a separate call or one that exits
  non-zero. Never echo-then-run. It checks:
  1. `nvidia-smi`: no other compute process;
  2. `MemAvailable` ≥ the M5 floor (proposed 12 GiB);
  3. `ps`: no other eta E2E and **no other rig's heavy process** (python/pytest/uv/cargo/build
     workers above a CPU or RSS threshold that resolve sets; F5).

  The output is retained in the proof. If a run overlapped, disclose it and rerun.
- **One engine and one (R × pathway) unit per command** (F4/F5), re-checked between units. Every
  command runs under `timeout 3600`. A timeout is stop-and-report.
- **Environment:**
  - `ETA_RXNCAT_XTB=~/.local/share/eta-rxncat/xtb/6.8.0/stage/bin/xtb`;
  - `ETA_RXNCAT_ACCEPTANCE=1`;
  - `TMPDIR=<home>/.cache/eta-rxncat-tmp`.

  Assert all three in the proof.
- No GPU use while v0.6.0's verdict or any metis heavy run is on the host.

### Contracts (slice 02; `core/enumeration_models.py` and the frame fields; `CoreModel`, units in names, no numpy)

- **Enumeration models:**
  - `SiteTemplateMap`, `EnumerationSite`, `LibraryEntry`, `EnumerationPlan` (P1, P2, P6).
  - `GraftRecord`: node/template/entry ids; status and reason; `order_rmsds_angstrom`,
    `chosen_order_index`, `alignment_rmsd_angstrom`, `min_interatomic_distance_angstrom`,
    `close_contact_count`; `index_map`, `product_charge`, `product_multiplicity`.
  - `EnumeratedCandidate(candidate_id, entry_ids_by_site, status: Literal["ok", "unmappable",
    "inconsistent"], detail, graph | None, records)`.
  - `EnumerationResult(candidates, max_alignment_rmsd_angstrom)`.
- **Fallback records:** `FallbackAttempt` / `FallbackRecord` (P5).
- **Frame fields:**
  - `OptimizationFrame` and `OptimizationResult.frames` in `core/optimization_models.py`;
  - `TSStep.coordinates_angstrom` in `core/ts_models.py`.
- **Review models:** `RunRecord` (the exporter's input) and `RunData` (`schema_version` 1, the
  public contract, P11) live in `eta_rxncat.review.run_data`. They are pydantic, not core, so the
  contract can evolve on its own version rule without touching core's.
- **Functions:**
  - `enumerate_candidates` and `map_template_indices` in `mapping/enumerator.py`;
  - `run_ts_with_fallback` and `enumerated_pathway_inputs` in `orchestrator/ts_fallback.py`;
  - `export_run_data` in `review/export.py`;
  - `write_review_bundle(run_data, out_dir)` in `review/bundle.py`;
  - the `review-bundle` subcommand in `cli.py`.
- Lists that are compared are compared order-free unless the order is the contract.

### Graph and blast radius

- **Measured:** `python3 .agents/scripts/hyper_ledger.py impact --nodes
  eta_rxncat_mapping,eta_rxncat_core,eta_rxncat_species_runner` gives: cli, conformers, core,
  engines, mapping, optimize, species_runner, store, thermo.
- **Rev 2 adds** optimize (`geometric_impl` bridge frames, the P-RFO step record), cli, scaffold
  (`pyproject.toml` package data) and the new review node. Resolve re-measures with optimize, cli
  and scaffold included.
- **Slice 01 command sequence (F9; never hand-edit `architecture.yml`; after the release sha only):**
  1. Record the glob and matched-file counts per node.
  2. Narrow `eta_rxncat_species_runner`'s globs (drop the moved orchestrator files and the Tier 4 E2E
     globs it hands over).
  3. `ensure-node` `eta_rxncat_selectivity` (`orchestrator/selectivity.py`, `ts_ensemble.py`,
     `_deadline.py`, `ts_fallback.py`, their unit tests, and the Tier 4 / v0.7.0 E2E globs).
  4. `ensure-node` `eta_rxncat_enumerator` (`mapping/enumerator.py`, its tests). Narrow mapping's
     `mapping/**`, or record the overlap.
  5. `ensure-node` `eta_rxncat_review` (`src/eta_rxncat/review/**`, including `assets/` and
     `schema/`, and `tests/unit/review/**`).
  6. `set-edges`:
     - selectivity → species_runner, core, conformers, optimize, store;
     - enumerator → mapping, core;
     - review → core, thermo, store;
     - cli → review.

     Cycle-checked; there is no back-edge into selectivity.
  7. Compress the core and species_runner descriptions to ≤ 1800.
  8. `apply-review` (2000-char cap; it stamps `audit:<slice>`).
  9. `hypergraph_updater.py --apply` **once**.
  10. Record the counts again; they must be equal in total.

  Resolve writes the final glob list per touched node.

### Starter discrepancies (DV rows for `docs/prd/v0.7.0/DISCREPANCIES.md`, slice 01)

The zip has 38 files. Compared with the v0.6.0 starter, 5 differ: the plan copy (which now equals
`PRDs/…Master_Plan.md`), `pyproject.toml`, `__init__.py`, the new `mapping/enumerator.py`, and the new
`tests/unit/test_v070_enumerator.py`.

| Row | Starter | Starter does | eta v0.7.0 |
|---|---|---|---|
| DV-01 | plan copy | equals the authoritative plan | PLAN_DISCREPANCIES: v0.7.0 zip agrees; no new PD row |
| DV-02 | `SubstituentCandidate` | one fragment `AtomMappingSpec` | `LibraryEntry` + per-template `SiteTemplateMap` → `GraftSpec` (ADR-0028), `fragment_orders` |
| DV-03 | `charge_delta` | `charge = template.charge + delta`; multiplicity copied | declared delta and multiplicity; parity refused; cross-node check (Q5 A, P3, G3) |
| DV-04 | `select_best_template` | reorders by lowest RMSD | declared rank; RMSD is a gate (Q-A1 B) |
| DV-05 | after the graft | identity keep + alignment `[0, 1, 2]` | keeps `index_map` (P7) |
| DV-06 | models | `template_id` / `priority_rank` / `structure` / `stoichiometry_multipliers` | schema 1: `id` / `rank` / `components` |
| DV-07 | template loop | silent `continue` on an alignment-count mismatch | recorded refusal (P4) |
| DV-08 | `target_node_ids=None` | grafts every node | only declared (node, template) pairs (P1) |
| DV-09 | — | no multi-site | Cartesian product with a cap (P6) |
| DV-10 | `pyproject.toml` | `version = "0.7.0"`, `ruff>=0.7.0` | bump in slice 13; the ruff pin is not adopted |

The starter has no review bundle, so there is no DV row for it. It is TJ's addition.

Plan-vs-code (PLAN_DISCREPANCIES, slice 01):
- "propagating … deltas" is read as declared (Q5 A).
- "rank/select … fallbacks" is P4/P5 (Q-A1 B).
- The v0.8.0 orchestrator line keeps general fallback.
- The review bundle and run-data JSON are TJ additions beyond the plan's v0.7.0 entry (rows
  `…4331bdd0`, `…a8e19bbe`). The plan's v1.1.0+ item 18 (builder plus visualizer) is re-placed by
  TJ's placement A; see the next section.

### Proposed master-plan changes (for TJ's edit; `PRDs/` untouched)

TJ's placement A (row `<queue-item>`) as plan edits for him to make or
approve. No seat edits `PRDs/`.

1. **v0.7.0:** append to PR #14, or add a PR #14b: "static, serverless HTML review bundle rendering
   a versioned run-data JSON (`schema_version` 1) through reusable view components (molecule
   viewer, mode animator, trajectory player, energy plot, candidate table); `eta-rxncat
   review-bundle`; vendored 3Dmol.js (BSD-3)". Title: "… & Phase 3 Review Bundle".
2. **v0.8.0:** add "read-only reaction-network view over run-data JSON (static, reusing the v0.7.0
   components)". It needs a network-view library: Cytoscape.js (MIT) is the advisor's named
   candidate, with the licence re-verified then.
3. **v0.9.0:** add "conformer, frequency and topology views (static; topology view reads
   `topology_audit` output)".
4. **v1.1.0** (replaces "v1.1.0+" item 18's scope): "interactive `eta ui`. A small local backend
   started by eta opens the browser, with reaction-network view and editing, graft atom selection
   (swap/keep/remove/align/TS-active) exporting `ReactionGraph` YAML/JSON, and conformer/frequency
   comparison."
5. **v1.2.0** (new): "desktop packaging for non-technical scientists. Double-click installers for
   macOS, Windows and Linux wrap the same HTML UI with the server hidden. pywebview (BSD-3) is
   recommended; Tauri and Electron are alternatives; the final choice comes later. It includes
   macOS notarization and Windows code signing."
6. **Known Constraints:** add "UI assets: vendored, version-pinned, licence-verified, permissive
   only; never a core runtime dependency".

### Slice count (rev 3)

- Thirteen slices, against fourteen in v0.6.0, and the v0.7.0 E2E stays small.
- The bundle **cannot** move to a later version: TJ's Phase 3 visual audit of v0.7.0 depends on
  it.
- **Recommendation: no split.**
- If the lead or TJ wants v0.7.0 lighter, one split is safe: move **slice 04 (multi-site product,
  P1 priority, unused by the E2E)** to a v0.7.1. The single-site enumerator, fallback, frames,
  contract and bundle then ship in v0.7.0 with 12 slices.
- Nothing else splits cleanly, because the E2E needs 02, 03, 05, 06, 07 and 08, and Phase 3 needs
  12.

### Slices (build order; the lead's work queue; no `src/` or graph write before the v0.6.0 release sha)

| # | Slice | Depends | Engines |
|---|---|---|---|
| 01 | starter + DISCREPANCIES + graph split (G9, US-001/002) | release sha | none |
| 02 | core contracts + frame fields (G1, G10 models; US-003) | 01 | none |
| 03 | single-site enumerator + cross-node check (G2, G3, G5; US-004/005) | 02 | none |
| 04 | multi-site product (G4, US-007) | 03 | none |
| 05 | TS seed fallback + fault allow-list + stall cap + charged refusal (G6, P5, P10; US-006) | 03 | fakes; one GFN2 smoke |
| 06 | frame capture: P-RFO steps + geomeTRIC bridge + payloads (G10, P12, P13; US-008) | 02 | fakes; one GFN2 smoke (M11) |
| 07 | run-data JSON contract: `RunRecord`/`RunData` v1, committed JSON Schema + drift test, `export_run_data` (G11, P11, P14; US-014) | 05, 06 | none (stub store) |
| 08 | view components `eta-view.js` + `write_review_bundle` + `review-bundle` CLI + vendored 3Dmol.js (G11, G12, P15–P17; US-009; M9, M12) | 07 | none (stub run-data) |
| 09 | E2E inputs: exo site, M1–M5/M7 checks as offline tests, fixtures, `SOURCES.md` | 03, 05 | none (data) |
| 10 | enumeration E2E, one unit per command, GFN2 then UMA; writes candidates + `RunRecord` (G7; US-010) | 04, 06, 09 | GFN2, UMA |
| 11 | fallback E2E (G8; US-011) | 05, 06, 09 | GFN2 (UMA once) |
| 12 | run-data + review bundle for every v0.7.0 run + acceptance record → **TJ Phase 3 visual audit** (G13; US-012/013) | 08, 10, 11 | reruns (all hits) |
| 13 | verdict + docs (README: the review command, the run-data contract) + 0.7.0 bump (US-013) | 12 + TJ | reruns |

Fixture names: resolve picks names that don't collide with Human Fixture Tier 5 (rev 1 said `t5_`).

### Lessons carried forward (normative)

- **Data shape:** keys carry their units; compared lists are compared order-free.
- **Geometry:** re-dedup after any geometry change; tolerances are measured, not guessed.
- **Tests and verdict:** test outcomes are real, and the verdict gates on suite counts and skips.
- **Candidates and records:** the candidate rule, including `git show`; doc claims are derived from
  the record; host-check output is retained in the proof.

### Dependencies

- **No new Python dependency.** Schema validation is by pydantic; no `jsonschema`.
- **Vendored output assets:**
  - 3Dmol.js (BSD-3, pinned, P15);
  - eta's own `eta-view.js` (MIT).

  Neither is imported by Python, and neither is a runtime dependency.
- **No JS toolchain** (no node or npm) in the repo or CI.
- **geomeTRIC** stays in the `opt-geometric` extra (ADR-0023).

## 6. Negative Constraints

**Schema, records and cache:**
- **DO NOT** change `ReactionGraph` schema 1 or any existing fixture.
- **DO NOT** infer a product charge or multiplicity from fragment charges (Q5 A).
- **DO NOT** reorder templates by RMSD over the declared rank, or drop a refused template without a
  reason.
- **DO NOT** add a stage kind or a cache-key field.
- **DO NOT** let frames change a stage key or a computed result.

**Fallback and runs:**
- **DO NOT** fall through on anything outside the TS-validation allow-list. That includes
  `seed:engine_error`, `graft_pre_relax_timeout` and `stall_cap` (F1).
- **DO NOT** let a live `EngineError` / `EngineUnavailableError` fall through.
- **DO NOT** score pathways whose TS composition, charge or multiplicity differ, or take
  `reactant_key` from the caller (F3).
- **DO NOT** run a charged or open-shell candidate on an engine in v0.7.0 (F8).
- **DO NOT** truncate a product above `max_candidates`.
- **DO NOT** run two engine commands at once, run beside another rig's heavy process, or skip the
  blocking host check.

**Review bundle:**
- **DO NOT** re-compute anything in the review writer, or run an engine from it.
- **DO NOT** load anything over the network in the bundle, or need a server, `fetch()` or ES
  modules over `file://`.
- **DO NOT** let any view read anything but `RunData`, or add a second data contract beside it.
- **DO NOT** vendor any copyleft JS/CSS, or an unpinned or licence-unverified asset.
- **DO NOT** change the meaning, unit or type of a `RunData` key without bumping `schema_version`.
- **DO NOT** put timestamps, absolute paths, usernames, hostnames or secrets in it.
- **DO NOT** interpolate unescaped strings into HTML or JS.

**Licence and clean room:**
- **DO NOT** import ASE or Sella, or vendor geomeTRIC.
- **DO NOT** open, read or patch geomeTRIC source or internals; frames come only from eta's bridge.
- **DO NOT** open Eta_Scripts/nMap source, or any TS-optimizer or conformer-search source.
- **DO NOT** copy starter code.

**Process:**
- **DO NOT** write `src/` or `architecture.yml` before v0.6.0's release sha. Never hand-edit the
  graph, and run the updater once per slice.
- **DO NOT** promote a candidate, or read `tests/candidate_outputs/` or `spec/archive/` in stage
  work.
- **DO NOT** commit to v0.6.0's branch or touch `missions/release-0.6.0/`.

## 7. Risks & Mitigation

| Risk | Mitigation |
|---|---|
| Exo graft not clean (M1) | Measured pre-build; pre-agreed endo-only fallback; TJ told. |
| HF-13 stalls multiplied (P(≥ 1) ≈ 83 % over the E2E at R28's rate, F4) | Stall cap k = 2 per ensemble, one unit per command, worst case ≤ 3600 s (M3); stall rate and time lost reported (Q-A2 A). |
| A crash presented as a template result (F1) | Allow-list fall-through; cached `engine_error` stops the node; real-class fake engine and cached-replay tests. |
| Mixed-coverage candidate (F3) | Cross-node invariant; derived `reactant_key`; scorer-side refusal. |
| Wrong face in a fallback slot (F2), R/H swap at C7 (F6) | Left to resolve with the red team's fixes; G7 already gates seed faces and zero `face_mismatch`. |
| UMA memory with other rigs present (F5) | Command-level RSS (M5); `ps` + `MemAvailable` in the blocking check; one unit per command. |
| Charged entries reach an engine (F8) | Typed refusal in code. |
| geomeTRIC frames not interpretable without internals (M11) | Frames labelled as evaluations; ladder step recorded; if it is not good enough for TJ's audit, a TJ row before slice 06. Never read internals. |
| Bundle too large to commit (M10) | Shared JS copy; display-only decimation over 25 MB, stated on the page. |
| Run-data contract drifts as the UI grows | Committed JSON Schema + drift test; the versioning rule (P11); readers refuse unknown versions. |
| JS components untested in CI (P17) | Kept small and framework-free; M12 recorded browser smoke; Python-side checks of the assets and the embedded JSON; TJ's Phase 3 is the human check. |
| `file://` restrictions break the page | Embedded JSON, classic scripts, no fetch (P17); M9/M12 in Chrome and Firefox. |
| UI scope creep into v0.7.0 | Placement A fixes the later views to v0.8.0–v1.2.0; §6 bans a server or editing in v0.7.0. |
| Vendored JS licence or provenance drift | Re-verified at source (M9); sha256-pinned test; `SOURCES.md` and licence file. |
| XSS-style breakage from labels | Escaping and JSON-in-script rule (P16); a test with a hostile label. |
| Cited v0.6.0 symbols change in Phase 3 (F10) | No writes before the release sha; resolve re-verifies the symbols. |
| Graph split corrupts node files (F9) | The §5 sequence; counts before and after; the updater once. |

## 8. Success Metrics

- **G1–G4:**
  - Unit suites green; enumeration byte-equal across two runs; one test per refusal reason.
  - Charge tests cover ±1 and a doublet. The mixed-coverage refusal is tested. The core
    import-isolation test passes.
- **G5–G6:**
  - Exact attempt records. A `seed:engine_error` (live `EngineRuntimeError`, and the cached replay)
    stops the node. `graft_pre_relax_timeout` and `stall_cap` stop it. Validation failures fall
    through. The charged refusal works.
  - The second run has 0 engine calls.
- **G7:** N = 2 candidates, `ok`.
  - Per candidate × engine:
    - charge 0 / multiplicity 1;
    - RMSD ≤ the M2 gate, no clash, the G3 invariant holds;
    - Σw = 1 within 1e-12, seed faces;
    - zero `engine_error` / `face_mismatch`;
    - the rerun has 0 rows and 0 calls.
  - Reported, not gated: ΔΔG‡ per R, member counts, the stall count and the time lost.
- **G8:** the graft-time and run-time fallback each pick rank 2, with rank 1's reason in the
  allow-list or the closed set. Zero `engine_error`. GFN2 gated.
- **G9:** the new nodes; counts preserved; descriptions ≤ 1800; acyclic; the updater ran once.
- **G10:**
  - New TS and geomeTRIC rows carry frames.
  - On P-RFO the frame count equals the number of `TSStep`s. On geomeTRIC it equals
    `n_engine_calls` (or as M11 measured).
  - Stage keys are equal to v0.6.0's for the same inputs. A v0.6.0 row loads with "no trajectory
    stored".
- **G11–G12:**
  - `run_data.json` validates (pydantic) and equals its schema (the drift test). The embedded copy
    equals the file byte for byte. A `schema_version` 2 input is refused.
  - Pages reference only `assets/eta-view.js` and `assets/3Dmol-min.js`.
  - The M12 smoke has evidence for all five components.
  - On a stub store the bundle is byte-identical across two writes.
  - No network reference. No absolute path, `$HOME`, username or hostname.
  - A hostile label is escaped. The 2-imaginary-mode banner shows.
  - The 3Dmol sha256 is pinned and the licence file is present.
  - The M9 offline check passes in Chrome and Firefox.
- **G13:**
  - `tests/candidate_outputs/v0.7.0/review/index.html` covers every G7/G8 run.
  - `MANIFEST.sha256` verifies. Size ≤ M10's ceiling or decimation is stated.
  - TJ's Phase 3 audit is closed before slice 13.
- **Release:**
  - `uv run ruff check .`, `uv run ruff format --check .` (with the `spec/archive`, `spec/process`
    excludes), `uv run mypy` and `uv run pytest` all exit 0.
  - E2E skips = 0 under `ETA_RXNCAT_ACCEPTANCE=1`.
