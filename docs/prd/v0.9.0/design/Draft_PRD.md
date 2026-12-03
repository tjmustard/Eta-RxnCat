---
intent: 'eta v0.9.0: a covalent topology audit on every optimized structure (spectator and ligand bonds diffed against the start), deterministic CSV/JSON summary reports with candidate ranking and an eta-rxncat summary command, topology and conformer views in the review bundle, the Tier 5 proline aminoxylation fixtures with an eta-computed cycle, and one five-tier E2E harness that re-runs Tiers 1-5 through the v0.8.0 scheduler.'
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: draft
lore_refs: [ADR-0003, ADR-0007, ADR-0013, ADR-0014, ADR-0019, ADR-0027, ADR-0035, ADR-0036, ADR-0040, ADR-0047, ADR-0049]
---

# SuperPRD: eta v0.9.0 — Covalent Topology Audit, Summary Reports & the Five-Tier Human-Fixture E2E Harness

**Draft rev 1, architect, 2026-12-01.** Queue row `<queue-item>` (plan ahead while v0.8.0 builds).
TJ's go is the advisor relay `<queue-item>`: "Let me know how we can accelerate the ETA work. I'd
like to build as many of the versions as possible before the end of the week usage reset", with
"Plan next while building" picked.

- **Base:** v0.8.0 release sha (TBD). Code facts were read at `feature/eta-rxncat-v0.8.0` HEAD
  `4ce1061` (slice 15 executed and in audit; slices 16 and 17 compiled, not built). Anything v0.8.0
  delivers after `4ce1061` is cited from `missions/release-0.8.0/SPEC.md` and its slice SPECs.
  Resolve re-verifies every cited symbol and line at the real base sha.
- **Version files at `4ce1061` still say 0.7.1** (`pyproject.toml:7`, `src/eta_rxncat/__init__.py:3`).
  v0.8.0 slice 17 bumps them, so v0.9.0's verdict bumps from 0.8.0.
- **Compile timing (lead):** the mission is compiled only after the v0.8.0 push. v0.8.0 keeps the
  host and the build seats first.
- **Lore:** `hyper_lore.py list --json` (2026-12-01): ADR-0001…0053 (less the retired 0012) are
  binding CANON. ADR-0054…0073 are PROPOSED with `origin: agent`, so they are context, not
  constraints. The draft obeys every CANON node. The ones it leans on are in `lore_refs`.
  - ADR-0035: TS identity is gated on the imaginary mode, not on perceived connectivity. The audit
    must not become a TS identity gate (R5).
  - ADR-0036: TS sigma comes from the perceived bond graph. The audit uses the same perceiver (R1).
  - ADR-0040: TS windows need a pre-build UMA go/no-go with a 1 kcal/mol margin (PM1).
  - ADR-0047: GFN2 gates convergence, the mode count and the TS identity core; UMA gates all of
    that plus the windows (R22).
  - ADR-0049: RunData v1 is the single view contract, additive keys keep the version (R11).
  - ADR-0027: candidates-only commits, read by no seat; only TJ promotes (R24).

### TJ decisions (verbatim; binding)

| Id | Row | Text (verbatim) | Effect |
|---|---|---|---|
| Go | `<queue-item>` | "Let me know how we can accelerate the ETA work. I'd like to build as many of the versions as possible before the end of the week usage reset" + "Plan next while building" | This draft, written while v0.8.0 builds. Few, large slices; one heavy slice, late (§5 Execution checklist). |
| Licence | standing | "I would prefer to keep ASE out as it would be a major core dependency. The core work this repo does needs to be purely MIT/BSD/equivalent. The engines for DFT, MLIP, conf search can be copy left. Because they can be replaced with a new engine later. But the core remains." + "It's fine that the engine MACE pulls in ASE just not the core." | No new dependency. Audit and reports use RDKit (core, BSD-3), numpy and the stdlib `csv`/`json` only. No networkx (it is only transitive in `uv.lock` and never imported). |
| Q-E1 = A | 11-23 (5-tier assessment) | "Q1. A" — each tier's physics in its own version; the YAML harness runs all five at v0.9.0 | R17–R22. |
| Q-E3 = B | 11-23 | "Q3. B, but these may need updating as we define the YAML/JSON format." | Tier 5 fixtures are written in the real formats (graph schema 1 + RunPlan schema 1); TJ's builder YAML is reference only (R14). |
| Q-E4 = A | 11-23 | "Q4. A but the files attached can be used as reference." | Index fixes `[1,2,3,5]` (forming-bond carbons) and `[0,1,3,5,11]` (pyrrolidine ring) stand; the 37-atom TSs come from the Cheong & Houk 2004 SI (R14). |
| Q-E5 = C | 11-23 | "Q5. C, if it turns out MACE, UMA, or OMol25 are needed then they should become standard." | Literature windows gate UMA, not GFN2 (now ADR-0047). |
| Q-B2 = A | `<queue-item>` (v0.8.0) | "…The computed cycle waits for v0.9.0." | Tier 5 is eta's first computed catalytic cycle (R15). |
| Placement A | `<queue-item>` (v0.8.0) | "…a read-only network view in v0.8.0; conformer, frequency and topology views in v0.9.0; the interactive 'eta ui' as v1.1.0…" | R12; extent is OPEN Q-C5. |
| PRDs / Phase 3 / Clean room | standing | culture | `PRDs/` is read only; master-plan changes are PROPOSED for TJ's edit. Only TJ promotes candidates. Never open Eta_Scripts/nMap. |
| Citations | standing | cite every paper in README References and again in the integration/E2E docs and tutorials; verified DOIs only; any ΔG shown cites Grimme 2012 (DOI 10.1002/chem.201200497) | R16, R26. |
| Publish rule | 12-01 | committed files pass `python3 tools/publish_scrub.py` (exit 0, no baseline raise without a lead ruling); proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>` placeholders; commit messages carry no queue ids, seat addresses or home paths; the verdict exports a scrubbed Draft_PRD + RedTeam_Report into `docs/prd/v0.9.0/design/` | Slice rule SR-1 in every slice (§5); R27. |
| Heavy-run rule | standing + 12-01 | blocking host check in its own call; UMA at a strict 12 GiB floor; DFT in `systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0` with an 8 GiB floor; GFN2 at `MemoryMax=3G` with a 6 GiB floor; a cap kill is stop-and-report; never lower a floor; announce each heavy run to the lead | Slice rule SR-2 (§5). No DFT in this release. |

### OPEN TJ questions (do not block the draft; resolve folds the answers in)

Each is one row to the advisor, tagged `question-for-tj`, with one option marked Recommended.

| Id | Row | Decision | Recommended | Who answers |
|---|---|---|---|---|
| Q-C1 | `<queue-item>` (id in hand-off) | How the Tier 5 cycle closes (no post-TS structure in the SI) | B: eta computes the closing minima itself | TJ (fixture/Phase 3) |
| Q-C2 | `<queue-item>` | Which SI dimer TS is "(R)-O-Anti-14", and whether the dimer pathway is in Tier 5 | B: leave the dimer pathway out of v0.9.0 | TJ (fixture) |
| Q-C3 | `<queue-item>` | The dimethylamine regioinversion variant | A: run it unmapped from the SI TSs | TJ (scope) |
| Q-C4 | `<queue-item>` | Audit policy for minima: gate or report | A: gate per conformer member | advisor (routine) |
| Q-C5 | `<queue-item>` | Extent of the v0.9.0 bundle views (Placement A) | A: topology + conformer views; frequency view is v0.7.0's | TJ (scope) |
| Q-C6 | `<queue-item>` | Candidate ranking key in the summary | A: by declared objective, default ΔΔG‡ then ΔG‡ | advisor (routine) |
| Q-C7 | `<queue-item>` | Which engines the five-tier harness re-runs | A: GFN2 all five, UMA all five, small sizes | TJ (scope) |

## 1. Introduction & Goals

**Problem.**
- **No structure-wide topology check on minima.** TS samples already have whole-graph gates:
  `connectivity_changed` (`orchestrator/ts_ensemble.py:605-607`), `bond_changed:ts` (`:597-600`)
  and `seed:bond_changed:pre_relax` in the fallback (`orchestrator/ts_fallback.py:383-385`). But
  the species path (`orchestrator/species.py`) never compares its optimized graph with the start,
  and the DFT refine re-optimization (`orchestrator/refine.py:576`) reuses the seed graph without a
  re-check. A ligand can dissociate or a ring can open in a minimum and still feed ΔG_r, ΔG‡ and the
  energetic span.
- **No summary output a person can open in a spreadsheet.** eta writes canonical JSON
  (`scheduler_run.json`, `run_data.json`, `orchestrator/report.py`) and an HTML bundle, but no CSV
  exists anywhere in `src` (nothing imports `csv`). There is no cross-run comparison and no
  candidate ranking (deferred to v0.9.0 by `missions/release-0.8.0/SPEC.md:217`).
- **Tier 5 does not exist, and Tiers 1–4 never ran as one suite.** Tiers 1–4 are separate tests with
  their own loaders (`tests/e2e/fixtures.py`, `t3.py`, `t4.py`) and, for Tier 4 only, v0.8.0
  RunPlans (`tests/e2e/data/e2e8/`). Tier 5 has no data, no plan and no test
  (`missions/release-0.8.0/SPEC.md:216`; DV-01). eta has never computed a catalytic cycle: v0.8.0
  proved `analyze_cycle` on transcribed paper examples and a fake-engine toy (Q-B2 A).

**Solution.**
1. `eta_rxncat.orchestrator.topology_audit`: diff the covalent graph of every optimized structure
   against its start, with the project's one perceiver (`mapping/report.py:17` `perceive_bonds`).
   Classify each change, gate minima per conformer member (Q-C4), record TS samples without changing
   their gates, and carry the audit into `SchedulerRun` and RunData.
2. `eta_rxncat.orchestrator.reporting` + `eta-rxncat summary`: canonical `summary.json` plus fixed
   CSV tables from one or more `scheduler_run.json` files, with a candidate ranking.
3. Review bundle: a topology view and a conformer view (Q-C5).
4. Tier 5 data: the proline α-aminoxylation fixtures from the Cheong & Houk 2004 SI, written as graph
   schema 1 + RunPlan schema 1, with eta's first computed cycle (Q-C1, Q-C2, Q-C3).
5. A five-tier harness: one parametrized E2E over five tier RunPlans through `run_plan`, each tier
   asserting its physics, its topology audit and its summary row.
6. One heavy E2E slice, a Phase 3 review bundle for TJ, then the verdict.

**Audience.** TJ (an audit he can read in the bundle and a CSV he can sort), the v0.10.x catalyst
family work (organometallic ligands dissociate; the audit is its guard), and the build/audit seats (one
harness instead of five loaders).

### Goals (each gated in §8)

- **G1 Audit.** Every optimized minimum, TS sample and refined structure has a `TopologyAudit` record;
  minima with a spectator change are excluded with a coded reason; TS gates are unchanged (R1–R8).
- **G2 Reports.** `eta-rxncat summary` writes byte-deterministic `summary.json` + CSVs from real
  `scheduler_run.json` files, with unit-suffixed headers and a stated ranking (R9–R10).
- **G3 Views.** RunData gains optional `topology` (and conformer) sections; the bundle renders them
  under the unchanged CSP (R11–R12).
- **G4 Tier 5 data.** Complete, checked Tier 5 geometries and plans with SOURCES and citations (R13–R16).
- **G5 Harness.** Five tier plans run through one harness; each tier's assertions are table-driven
  (R17–R22).
- **G6 E2E + Phase 3.** One heavy slice produces candidates, a review bundle and
  `ACCEPTANCE_RESULT.json`; TJ's Phase 3 row is written before the verdict (R23–R25).
- **G7 Verdict.** 0.9.0 bump, CHANGELOG, README, DISCREPANCIES closed, scrubbed design export (R26–R27).

## 2. Confidence Mandate

**Score: 7/10.** The audit and the reports are well grounded in code at `4ce1061`. The score is held
down by Tier 5:

1. **Cycle closure (Q-C1).** The SI has no post-TS structure. The `CycleSpec` contract
   (`core/run_plan_models.py:184`) needs overall reactants and products with a checked mass balance
   (ADR-0070, PROPOSED). The recommended closure needs three extra minima eta computes itself.
2. **UMA at the Tier 5 windows (PM1).** The literature span (22.2 kcal/mol) and the O vs N gap
   (2.5 kcal/mol) are B3LYP with PCM(DMSO). UMA has no implicit solvent. The gas-phase B3LYP ΔE gap
   is only 1.48 kcal/mol against the `ΔΔG(N−O) > 1.0` assertion. ADR-0040 requires a pre-build
   go/no-go; until PM1 runs, whether UMA meets Tier 5's windows is unknown.
3. **Spurious diffs at stretched geometries (M1).** RDKit `DetermineConnectivity` at covFactor 1.3
   may perceive a forming bond or a long dative bond differently between start and end. The rate on
   eta's real structures is unmeasured; slice 01 measures it before writing any gate.
4. **Harness wall time (PM2).** Re-running Tiers 1–4 on two engines is the largest heavy run this
   project has done. PM2 sizes it from v0.8.0's recorded walls.

## 3. Scope

### In scope

1. Starter as reference, DISCREPANCIES, graph room, the audit module and its wiring (slice 01).
2. Summary reports, `eta-rxncat summary`, candidate ranking, RunData `topology`/conformer sections and
   the bundle views (02).
3. Tier 5 data: SI transcription, checks, SOURCES, graph + RunPlans, the cycle (03).
4. The five-tier harness, its tier table, plans for Tiers 1–3 and 5, offline harness tests (04).
5. The five-tier heavy E2E on GFN2 and UMA, candidates, the review bundle, the acceptance record, the
   Phase 3 row body (05).
6. Verdict: 0.9.0, CHANGELOG, README, DISCREPANCIES, design export (06).

### Out of scope

- v0.10.x catalyst families (planned next); charged and open-shell engine runs (v0.10.4). Tier 5 is
  neutral and closed-shell throughout.
- The v1.1.x GUI (`eta ui`), desktop packaging (v1.2.0), and HTE/C (parked, post v1.x).
- `eta-rxncat enumerate`, `validate` changes, `cache-status` (v1.0.0).
- DFT runs of any kind. No GPU4PySCF in this release.
- Implicit solvation for UMA; a solvated Tier 5 span. Literature solvated values are compared as
  reported, never re-gated by a solvent model (R22).
- Any change to `ReactionGraph` schema 1, RunPlan schema 1 fields that exist, stage keys, cache
  payloads, `score_selectivity`, `graft`, the P-RFO algorithm, the sampler, `analyze_cycle`'s
  conventions, or the TS gates (`connectivity_changed`, `bond_changed:*`, identity).
- An IRC. "Endpoint" stays the v0.7.0 reactant-species meaning.
- Branched or multi-cycle energetic span; off-cycle pathways in the span (the PhNO dimer is Q-C2).
- A new Python dependency (networkx, pandas, ase, any CSV library).
- The v0.8.0 carry-forwards with no v0.9.0 tag: R44 scanner residuals, multi-site forming bonds, the
  R14 MACE import-order limit, `PotentialResult` floats, the red frequency box, CSP tightening, FD
  Hessian grid response, promoting private helpers. They stay in the CHANGELOG Known issues.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-001 | As TJ, I want every optimized minimum checked for broken or formed spectator bonds, so a dissociated ligand never feeds an energy. | R1–R4: each species member, TS sample and refined structure has a `TopologyAudit`; a minimum member with a non-allowed change is excluded `topology_changed:<kind>`; a node with no intact member fails `no_intact_member`; Boltzmann weights are recomputed over the intact members. Unit tests cover a Pd–P dissociation, a ring opening, a proton shift and an intact case. | P0 |
| US-002 | As a builder, I want the audit to reuse the one bond perceiver and leave TS gates alone. | R1, R5: the audit calls `perceive_bonds`; a test asserts identical bond sets to the TS gates on the same geometry; every existing TS test passes unchanged; `connectivity_changed` semantics unchanged. | P0 |
| US-003 | As TJ, I want a CSV I can sort and a JSON I can diff. | R9: `eta-rxncat summary RUN.json... --out DIR` writes `summary.json` + `nodes.csv`, `cycles.csv`, `selectivity.csv`, `topology.csv`, `candidates.csv`; bytes equal across two writes; headers unit-suffixed; NaN refused, `Infinity` as in ADR-0065 context. | P0 |
| US-004 | As TJ, I want enumerated candidates ranked by a stated objective. | R10: `candidates.csv` ranked by the Q-C6 key; ties broken by candidate id; the key and direction are written in `summary.json`. | P1 |
| US-005 | As TJ, I want to see in the bundle which bonds changed and which conformers carry the weight. | R11–R12: RunData `topology` + `conformers` optional sections; bundle renders them; 0 CSP violations; v0.8.0 documents still read. | P1 |
| US-006 | As TJ, I want Tier 5 built from complete, cited structures. | R13–R16: 37-atom TSs, formula and connectivity checks, SOURCES with DOI and SI page, `test_references` green. | P0 |
| US-007 | As a builder, I want all five tiers driven by one harness. | R17–R21: `tests/e2e/test_e2e9_five_tier.py` parametrized over the tier table; each tier's assertions are table rows; offline harness tests with a fake engine prove each assertion can fail. | P0 |
| US-008 | As TJ, I want Tier 5's cycle computed by eta. | R15, R20: TDI/TDTS ids, span, TOF, ΔG_r and the O-selective major pathway from a real run; UMA windows gated per ADR-0047. | P0 |
| US-009 | As the lead, I want one heavy slice and one TJ review. | R23–R25: one slice runs everything heavy; one bundle; one Phase 3 row. | P0 |
| US-010 | As the lead, I want a verdict that gates on real outcomes. | R26–R27: suite counts and skips (E2E skips = 0), version 0.9.0, design export passes the scrub gate. | P0 |

## 5. Technical Specifications

### Resolved trade-off log

| # | Item | Decision | Why |
|---|---|---|---|
| T1 | Perceiver | `perceive_bonds` (RDKit `DetermineConnectivity`, covFactor 1.3), not the zip's 1.25 radii table | One graph for all gates. The zip's rule would disagree with `connectivity_changed`. ADR-0036 already ties TS sigma to this perceiver. |
| T2 | Audit scope | Diff the whole graph, then classify; spectator = both atoms outside the declared active set | The plan names "ligand dissociation or mechanism switches"; both need whole-graph diffs. |
| T3 | TS samples | Record only; existing gates unchanged | ADR-0035; the TS gates already cover whole-graph changes. Double gating would change v0.8.0 numbers. |
| T4 | Minima | Gate per conformer member (Q-C4 Recommended) | Same shape as the TS gate; the node survives if one member is intact. |
| T5 | Reports input | `scheduler_run.json` (+ the plan for labels), never the store | The summary must be reproducible from committed records; the store is a cache. |
| T6 | CSV | stdlib `csv`, `lineterminator="\n"`, fixed column order, `repr` floats as `report_text` does | Determinism and no dependency. |
| T7 | Tier 5 format | Graph schema 1 + RunPlan schema 1, written fresh; TJ's builder YAML is reference | Q-E3 B; the builder's schema is rejected by the loader (assessment §c). |
| T8 | Harness | One parametrized test over a tier table, through `run_plan`, not five loaders | Q-E1 A; v0.8.0 made `run_plan` the entry point. |
| T9 | Slices | 6, with one heavy slice (05) | TJ's speed ask; each slice still one audit pass. |

### Requirements

**Audit (slice 01)**

- **R1 Perceiver.** `topology_audit.audit_structure(start: MolecularState, end: MolecularState, *,
  active_atom_indices: Sequence[int], allowed_changes: Sequence[tuple[int, int]] = ()) ->
  TopologyAudit` calls `mapping.report.perceive_bonds` on both. No second radii table.
- **R2 Classification.** Bonds are compared as sorted `(i, j)` pairs, order-free. Each change is one
  of `spectator_broken`, `spectator_formed`, `active_broken`, `active_formed`. A change in the
  fragment count is also recorded (`fragments_start`, `fragments_end`). `intact_bool` is true when no
  change remains after removing `allowed_changes` (a TS's forming bonds).
- **R3 Minima.** In `orchestrator/species.py`, after each member's optimization (and after any
  imaginary-mode push), audit the member against its own start geometry. For a minimum the active
  set is empty, so any change is a spectator change. A changed member is excluded with
  `topology_changed:<first kind>` (a code matching RunData `Code`). The ensemble is **re-deduplicated
  and re-weighted** over the intact members. No intact member → node fails `no_intact_member`.
  Policy is a plan field `topology_policy: gate | report` on the RunPlan, default `gate`, additive
  (R18) — subject to Q-C4.
- **R4 Refine.** `orchestrator/refine.py` audits every re-optimized member against the member it
  refined (same policy as R3; for a TS, record only).
- **R5 TS record-only.** TS samples get a `TopologyAudit` with `allowed_changes` = the template's
  forming bonds. No TS gate, exclusion or reason code changes. A test runs the existing TS suites and
  asserts the same exclusion sets as at the base sha.
- **R6 Declared invariants.** A node may declare `spectator_rings: list[list[int]]` in its plan
  binding (additive). Each ring's bonds must be present at start and end; a missing ring bond is a
  spectator change even if the atom is in the active set. Tier 5 uses this for the pyrrolidine and
  phenyl rings (TJ spec §5).
- **R7 Records.** `TopologyAuditRecord` in `SchedulerRun.topology_audits` (additive, sorted by
  `(node_id, template_id, component_index, level_id, stage_kind, member_index)`), fields named in
  §Contracts. `result_projection` includes it (no wall times in it).
- **R8 Measured tolerance (M1).** Before any gate code, slice 01 runs the audit over every committed
  start/end geometry pair available without an engine: `tests/fixtures/v0.*/**` promoted records and
  `tests/e2e/data/e2e5/xyz/` pairs. It reports how many pairs differ and why. If any intact-by-eye
  pair differs, the builder stops and reports; the factor is never tuned in the slice.

**Reports and views (slice 02)**

- **R9 Summary.** `reporting.summarize(runs: Sequence[tuple[SchedulerRun, RunPlan]]) ->
  SummaryReport` and `reporting.write_summary(report, out_dir) -> list[Path]`. CLI
  `eta-rxncat summary RUN_JSON [RUN_JSON...] --plan PLAN [--plan PLAN...] --out DIR`. Tables and
  columns are in §Contracts. Every energy column has a unit suffix. Relative energies are only those
  the records hold (per-cycle `g_rel`, ΔG‡/ΔΔG‡ from selectivity); no new network-wide reference is
  invented (v0.8.0 R61(3)).
- **R10 Ranking.** `candidates.csv` has one row per (run, candidate) with `rank`. The key is stated in
  `summary.json` (`ranking_key`, `ranking_direction`). Q-C6.
- **R11 RunData.** Optional `topology` (list of `TopologyEntry`) and `conformers` (per species: members
  with `g_rel_kcal_mol`, `boltzmann_weight`, disposition) sections; schema version stays 1
  (ADR-0049). The lenient reader reads v0.7.0 and v0.8.0 documents unchanged.
- **R12 Bundle views.** A topology table per structure (changed bonds named by atom symbol and index,
  the allowed changes greyed) and a conformer table per species, both Python-rendered (no new JS),
  plus an optional 3Dmol highlight of changed bonds in the existing viewer. CSP unchanged; M12-style
  render check in slice 05. Frequency animation already exists (`review/assets/eta-view.js:495`), so
  the "frequency view" of Placement A is v0.7.0's unless Q-C5 says otherwise.

**Tier 5 data (slice 03)**

- **R13 Source.** Cheong, P. H.-Y.; Houk, K. N. *J. Am. Chem. Soc.* **2004**, *126*, 13912–13913,
  Supporting Information (DOI to be verified by the builder against the publisher; never invented).
  The SI file sits in the lead's planning inbox (`<planning>`); its name never appears in a committed
  file (the scrub gate fails on PDF names), only the citation, DOI and SI page.
- **R14 Geometries.** Transcribe with a column-aware, sign-aware parse into
  `tests/e2e/data/e2e9/xyz/`: proline enamine (24 atoms), PhNO, (R)-O-Anti-10 and (R)-N-Anti-12
  (37 atoms, C14H18N2O3), (R)-O-Syn-11; plus per Q-C3 the dimethylamine enamine and TS O-13/N-14.
  Each file must pass: formula, RDKit connectivity (every H degree 1, every C degree ≥ 3), the SCF
  energy in its comment line equal to the SI's, and the TJ indices: O-Anti-10 `active_atom_indices
  [1,2,3,17,18,19,20]`, N-Anti-12 `[6,7,8,3,4,10,11]` (its proton H moves from TJ's 34 to 36),
  pyrrolidine ring `[0,1,3,5,11]` (Q-E4 A fix), phenyl rings as perceived by SSSR. A checker test
  (`tests/e2e/test_e2e9_tier5_data.py`, offline, marked `e2e` but engine-free) asserts all of this
  from the files.
- **R15 Cycle.** Per Q-C1 Recommended B: one-pair cycle I0 = proline enamine + PhNO, T0 =
  (R)-O-Anti-10; overall reactants propanal + PhNO; overall products the O-aminoxylated aldehyde
  (2-(phenylaminooxy)propanal). Propanal and the product are SMILES-bound species (computed by eta);
  mass balance checked by `analyze_cycle`. ΔG_r is reported, never gated against literature (none
  exists in the SI).
- **R16 SOURCES.** `tests/e2e/data/e2e9/SOURCES.md` lists citation, DOI, SI page, transcriber, and the
  sha256 of each file; README References gains the paper; `test_references` passes.

**Harness (slice 04)**

- **R17 Tier table.** `tests/e2e/five_tier.py` holds one `TierCase` per tier: plan path, engines,
  assertions (each a named row: target, comparison, bound, unit, engine scope, source citation).
  Bounds are TJ's windows converted to 1 M (Δn·RT ln 24.46; assessment §e) where Δn ≠ 0, with the
  conversion written in the row.
- **R18 Plans.** `tests/e2e/data/e2e9/`: `t1.plan.yaml`, `t2.plan.yaml` (gas then solvation SP, for
  the cache assertion), `t3.plan.yaml` (TS1a_n unmapped + TS1b_n mapped, one plan), `t4.plan.yaml`
  (re-using the v0.8.0 e2e8 Tier 4 plans by reference, not copy), `t5.plan.yaml`. Tier 3's tetrazine
  and N4 cases stay in their v0.5.0 tests (not re-run; small-size rule).
- **R19 Assertions per tier** (from TJ's spec, adapted to eta's API):
  - T1: ≥ 2 conformers; 0 imaginary modes at the lowest; weights sum to 1 (±1e-12); G_BA ≤ G_low;
    topology intact for every kept member.
  - T2: ΔG_r present; second run: the gas stages are all cache hits per **node** (per-member counts
    reported beside them; assessment §c), solvation SP stages all misses; solvated ΔG reported beside
    gas ΔG (never overwriting it); UMA window −42…−20 at 1 atm converted to 1 M.
  - T3: TS gates pass (ADR-0047); ΔG‡ windows on UMA; topology record present with allowed changes =
    forming bonds.
  - T4: as v0.8.0 slice 14 (major = endo; ΔΔG‡ > 0.5; pruning of `downstream_exo_minor` when the rule
    fires).
  - T5: both TSs pass their gates; spectator rings intact at start and end; O-selective major;
    ΔΔG‡(N−O) > 1.0 (UMA only); TDI = enamine state, TDTS = O-Anti-10; span in [16, 28] (UMA only);
    TOF > 0; ΔG_r finite.
- **R20 Summary in the harness.** Each tier writes its `summary.json`/CSVs via `eta-rxncat summary`
  and asserts its row from them, so the reports are exercised by real runs.
- **R21 Offline proof.** `tests/unit/test_five_tier_harness.py` runs the harness machinery on a fake
  engine plan and shows each assertion row can fail (one mutated record per row).
- **R22 Engine scope.** GFN2 asserts convergence, mode counts, TS identity and topology; UMA asserts
  those plus every window (ADR-0047). A GFN2 window miss is reported in the acceptance record, never
  a failure.

**Heavy E2E + Phase 3 (slice 05)**

- **R23 One heavy slice.** Runs `-m "e2e and (xtb or mlip_uma)"` on `test_e2e9_five_tier.py` with
  `ETA_RXNCAT_ACCEPTANCE=1` (skips fail) and `ETA_RXNCAT_XTB` set, under SR-2, one tier × engine per
  command, smallest sizes from PM2. Candidates to `tests/candidate_outputs/v0.9.0/`, committed alone.
- **R24 Bundle + record.** One review bundle over all runs (topology and conformer views live);
  `tests/e2e/acceptance_record_v090.py` writes `docs/prd/v0.9.0/ACCEPTANCE_RESULT.json` from the
  junit and records, fail-closed. The M12 render check runs on the real bundle.
- **R25 Phase 3 row.** The slice writes the body of TJ's Phase 3 row (lead sends it): the Tier 5
  transcription confirmations, the cycle numbers against the literature, GFN2 reported misses, the
  audit's exclusions (with structures), and v0.8.0's open Phase 3 notes it can answer. ΔG values
  re-cite Grimme 2012.

**Verdict (slice 06), after TJ's Phase 3 answer**

- **R26 Release files.** 0.9.0 in `pyproject.toml`, `src/eta_rxncat/__init__.py`, `uv.lock`, README
  pitch/Features/Built line and References; CHANGELOG `[0.9.0]` with Known issues (the carry-forwards
  above); DISCREPANCIES rows marked with their resolving slices; verdict block from real suite runs
  (counts, skips; E2E skips = 0).
- **R27 Design export.** `python3 tools/publish_scrub.py export` of the archived Draft_PRD and
  RedTeam_Report into `docs/prd/v0.9.0/design/`; scrub gate exit 0.

### Slice rules (every slice SPEC carries these)

- **SR-1 Publish.** Committed files pass `python3 tools/publish_scrub.py` (exit 0; no baseline raise
  without a lead ruling). Proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>`. Commit messages
  carry no queue ids, seat addresses or home paths.
- **SR-2 Heavy runs.** A blocking host check in its own call, output kept in the proof. UMA: strict
  12 GiB floor. GFN2: `systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0`, 6 GiB floor.
  (DFT: `MemoryMax=6G`, 8 GiB floor — not used here.) A cap kill or timeout is stop-and-report;
  never lower a floor, never retry larger. The lead announces each heavy run to the HACF rig; the
  seat tells the lead "eta heavy run starting, ~N min" and "done". `TMPDIR` on disk, a scratch cwd.
- **SR-3 Candidates.** Never read `spec/archive/` or `tests/candidate_outputs/`; candidates
  committed alone and checked with `git show --stat`; only TJ promotes.
- **SR-4 Lessons.** Unit-suffixed keys; order-free compared lists; re-dedup after any geometry change;
  real test outcomes (verdict gates on suite counts and skips); tolerances measured, not guessed; doc
  claims derived from records; host-check output retained; contracts named field by field here and
  slice text kept in step.
- **SR-5 Process.** Task 1 `hyper_codegraph.py index`; the updater once after the commit; ruff format
  oracle with `--extend-exclude spec/archive --extend-exclude spec/process`; edits via Write/Edit;
  plain literal `rm -f`; no new dependency; clean room.

### Measurements

**For resolve, pre-build (after v0.8.0 releases the host; heavy, under SR-2):**

- **PM1 Tier 5 UMA go/no-go (ADR-0040).** At the 37-atom SI geometries: UMA single points of the
  enamine, PhNO, O-Anti-10, N-Anti-12 (and O-Syn-11); the projected span and ΔΔG‡(N−O) against
  [16, 28] and > 1.0 with 1 kcal/mol margin; the A2 mode criteria at each literature TS (one mode
  below −50 cm⁻¹, forming-bond overlap ≥ 0.60). Command: resolve writes
  `<scratch>/pm1_t5_uma.py` against the TS validation and species APIs at the base sha, then runs
  `python3 <scratch>/pm1_t5_uma.py --out <scratch>/pm1` after its own host check (12 GiB floor),
  `timeout 3600`. A fail goes to TJ with the numbers (Q-E5 C clause), before compile.
- **PM2 Harness wall time.** From v0.8.0 slice 14/15 proofs and `ACCEPTANCE_RESULT.json` walls
  (read, no run) plus a single GFN2 Tier 1 run: the per-tier × engine wall; sets slice 05's
  `timeout` values and confirms the total fits one slice.
- **PM3 Tier 5 GFN2 smoke.** One GFN2 TS optimization from O-Anti-10 (`MemoryMax=3G`, 6 GiB floor)
  to confirm the 37-atom TS converges under P-RFO before the harness relies on it.

**In-slice (offline):** M1 (slice 01, R8): audit diff rate on committed geometry pairs.

### Blast radius

Hypothesis, to be measured by resolve with `python3 .agents/scripts/hyper_ledger.py impact --files
<paths>` at the base sha (not run here: the brief forbids touching the graph, and the v0.8.0 seats
own it now):

| Area | Files | Change |
|---|---|---|
| orchestrator | `orchestrator/topology_audit.py` (new), `species.py`, `refine.py`, `ts_ensemble.py` (record only), `scheduler.py` (collect records), `reporting.py` (new) | audit + reports |
| core | `core/run_plan_models.py` (`TopologyAuditRecord`, `SchedulerRun.topology_audits`, `topology_policy`, `spectator_rings`, summary models) | additive fields |
| review | `review/run_data.py`, `export.py`, `bundle.py` | additive sections, views |
| cli | `cli.py` (`summary`) | new command |
| tests | `tests/unit/orchestrator/test_topology_audit.py`, `tests/unit/test_reporting.py`, `tests/unit/test_five_tier_harness.py`, `tests/e2e/five_tier.py`, `tests/e2e/test_e2e9_*.py`, `tests/e2e/data/e2e9/**`, `tests/e2e/acceptance_record_v090.py` | new |
| docs | `docs/prd/v0.9.0/**`, `docs/prd/PLAN_DISCREPANCIES.md`, README, CHANGELOG | release |

New graph nodes (slice 01 adds them through `hyper_ledger.py ensure-node` before code, per the v0.8.0
pattern): `eta_rxncat_topology_audit`, `eta_rxncat_reporting`. Ledger description caps apply.

### Execution checklist (build order)

| Slice | Name | Heavy? | Depends on | TJ needed |
|---|---|---|---|---|
| 01 | starter-graph-topology-audit | no | v0.8.0 release | Q-C4 (advisor) |
| 02 | summary-reports-views | no | 01 | Q-C5, Q-C6 |
| 03 | tier5-data-cycle | no | 01 | Q-C1, Q-C2, Q-C3 |
| 04 | five-tier-harness | no | 02, 03 | Q-C7 |
| 05 | five-tier-e2e-phase3 | **yes** (only heavy slice) | 04, PM1–PM3 | writes the Phase 3 row |
| 06 | verdict | no | 05 + TJ Phase 3 answer | Phase 3 |

**Critical path:** v0.8.0 push → compile → 01 → 02 → 04 → 05 → TJ Phase 3 → 06. Slice 03 runs
between 01 and 02 or in 02's audit window; it needs Q-C1–Q-C3 answered by its start, which is the
earliest TJ dependency. PM1 must pass before compile (a fail reshapes Tier 5).

**TJ batch for the lead:** before compile — Q-C1, Q-C2, Q-C3, Q-C5, Q-C7 (and PM1 if it fails); at
the end — the single Phase 3 review (slice 05's row) and any lore proposals (the PROPOSED ADRs below).

### Contracts (slices cite these by name)

- **`TopologyAudit`** (`orchestrator/topology_audit.py`, frozen, extra=forbid): `bonds_start`
  (list[tuple[int,int]], sorted), `bonds_end`, `changes` (list[`BondChange`]), `allowed_changes`
  (sorted pairs), `fragments_start` (int), `fragments_end` (int), `intact_bool`.
- **`BondChange`**: `atoms` (tuple[int,int], i<j), `kind` (`spectator_broken|spectator_formed|
  active_broken|active_formed`), `distance_start_angstrom`, `distance_end_angstrom`.
- **`TopologyAuditRecord`** (`core/run_plan_models.py`): `node_id`, `template_id`, `component_index`
  (int | None for TS), `level_id`, `stage_kind`, `member_index`, `role`
  (`species_member|ts_sample|refined_member`), `audit` (`TopologyAudit`), `disposition`
  (`kept|excluded|recorded`), `reason_code` (Code | None).
- **`SchedulerRun.topology_audits`**: list[`TopologyAuditRecord`], default empty (additive).
- **`RunPlan.topology_policy`**: `Literal["gate","report"]`, default `"gate"`; binding field
  `spectator_rings: list[list[int]]`, default empty (additive; existing plans load unchanged).
- **Reason codes:** `topology_changed:spectator_broken`, `topology_changed:spectator_formed`,
  `topology_changed:active_broken`, `topology_changed:active_formed`, `no_intact_member`.
- **`summary.json`** (`reporting.SUMMARY_SCHEMA = 1`): `schema_version`, `eta_version`,
  `ranking_key`, `ranking_direction`, `runs` (list: `plan_sha256`, `nodes`, `cycles`, `selectivity`,
  `topology`, `candidates`), canonical (sorted keys, `report_text` floats, NaN refused).
- **CSV columns** (fixed order):
  - `nodes.csv`: `plan_sha256, node_id, status, template_id_used, level_id, g_hartree, reason_code`
    (one row per node × level from `g_hartree_by_level`).
  - `cycles.csv`: `plan_sha256, cycle_id, energy_level_id, temperature_k, delta_g_rxn_kcal_mol,
    energetic_span_kcal_mol, tdi_node_id, tdts_node_id, tdts_before_tdi_bool, tof_span_per_s,
    tof_sos_per_s, refused_reason`.
  - `selectivity.csv`: `plan_sha256, kind, major_pathway, ddG_dagger_kcal_mol,
    signed_ddG_dagger_kcal_mol, ratio, selectivity_percent, temperature_k`.
  - `topology.csv`: `plan_sha256, node_id, template_id, component_index, level_id, stage_kind,
    member_index, role, intact_bool, n_changes, change_kinds, disposition, reason_code`.
  - `candidates.csv`: `rank, plan_sha256, candidate_id, ranking_value, ranking_unit, status`.
- **RunData additions** (`review/run_data.py`, optional): `topology: list[TopologyEntry]` (the record
  fields, atoms named by symbol+index), `conformers: list[ConformerSet]` (`species_id`, members with
  `member_index`, `g_rel_kcal_mol`, `boltzmann_weight`, `disposition`).
- **`TierCase`** (`tests/e2e/five_tier.py`): `tier` (1–5), `plan_path`, `engines`, `assertions`
  (list of `TierAssertion`: `id`, `target`, `op`, `bound`, `unit`, `engine_scope`
  (`all|uma`), `source`).

### Starter and plan discrepancies (for slice 01's `docs/prd/v0.9.0/DISCREPANCIES.md`)

Zip `PRDs/Eta-RxnCat-v0.9.0.zip` (sha256 `ea483e29…8e3cb6`, `docs/prd/PLAN_DISCREPANCIES.md:33`) is
reference only, unzipped byte-identical to `docs/prd/v0.9.0/Eta-RxnCat-v0.9.0/` with the starter
`.ruff.toml` gate inside it (ADR-0007).

| Id | Zip / plan | Real code | Resolution |
|---|---|---|---|
| DV-01 | `topology_audit.py` hardcodes covalent radii, factor 1.25 | `perceive_bonds`, covFactor 1.3 | R1 (T1) |
| DV-02 | `TopologyDiffReport` with free-text `warnings` | code-only reasons (`selectivity_models.py:36`) | R2, Contracts |
| DV-03 | audits only edges touching a non-active atom | whole-graph diff, then classify | R2 (T2) |
| DV-04 | `reporting.py` CSV only, no JSON despite docstring | JSON + CSV | R9 |
| DV-05 | `WorkflowExecutionReport`, `GraphOrchestrator` | `SchedulerRun`, `run_plan` | R9, R17 |
| DV-06 | columns `delta_g_dagger_kcal`, `ddg_dagger_kcal`, `ee_percent`, `tof_s_inv`, `cache_misses` | `ddG_dagger_kcal_mol`, `selectivity_percent`, `tof_span_per_s`; no `cache_misses` field | Contracts |
| DV-07 | `MolecularState(name=…)`, `coords_array()` | no such field/method (`core/models.py:41-118`) | real model |
| DV-08 | fixture YAML: `node_id`, `template_id`, `stage:`, engines `uma`/`pyscf`, thermo `concentration_mol_l` | schema 1 (`id`, `kind:`, `uma_direct`…, `standard_state_mol_l`) | R14, R18 |
| DV-09 | harness: one `e2e` marker, `tests/e2e/fixtures/`, no tiers | `e2e`+`slow`+engine markers; `tests/e2e/data/` | R17, R18 |
| DV-10 | zip pyproject: `geometric` core, one `mlip` extra, version 0.9.0 | `opt-geometric` extra, `mlip-mace ⟂ mlip-uma` (ADR-0010) | not adopted |
| DV-11 | plan PR #16 names both modules under `orchestrator` | same | adopted |
| DV-12 | PD-011/PD-012: zips put Tier 5 at v0.8.0 | plan puts it at v0.9.0 (Q-E1 A) | this release |

### Proposed lore (for TJ via `/hyper-lore-approve`; seats never approve)

- **ADR (new):** "The topology audit uses the one perceiver (`perceive_bonds`, covFactor 1.3), diffs
  the whole graph, gates minima per member and only records TS samples."
- **ADR (new):** "Summary reports are derived only from `scheduler_run.json` + the plan; schema 1;
  fixed CSV columns; ranking key stated in the output."
- **Master plan (PROPOSED edit for TJ, not made):** v0.9.0 entry gains "topology and conformer views
  in the review bundle" (Placement A) and "first eta-computed catalytic cycle (Tier 5)".

### Dependencies

Runtime: unchanged (`numpy`, `scipy`, `pydantic`, `pyyaml`, `rdkit`, `pyscf` core; engine extras as
in v0.8.0). Engines used: `xtb_subprocess` GFN2 (ADR-0021) and `uma_direct` uma-s-1p2p1 (ADR-0020).
Inputs: the v0.8.0 scheduler, RunPlan, `analyze_cycle`, RunData v1 + network/cycles sections, the
review bundle; TJ's 5-tier spec and the three SIs (planning inbox, never committed).

## 6. Negative Constraints

- **DO NOT** add a covalent-radii table or a second bond perceiver.
- **DO NOT** change any TS gate, exclusion code, identity rule (ADR-0035) or v0.8.0 TS result.
- **DO NOT** let the audit tune its factor in-slice; a spurious diff is stop-and-report (R8).
- **DO NOT** compute summaries from the store, or invent a network-wide energy reference.
- **DO NOT** add networkx, pandas, ase or any dependency; the core stays MIT/BSD.
- **DO NOT** change graph schema 1, RunPlan fields that exist, stage keys or cache payloads; only
  additive optional fields.
- **DO NOT** commit TJ's builder script, his YAMLs, or any SI file; never write a PDF file name.
- **DO NOT** gate GFN2 on a literature window (ADR-0047).
- **DO NOT** run any heavy command outside slice 05 and the resolve measurements; no DFT.
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/`; never promote a candidate.
- **DO NOT** open Eta_Scripts/nMap; geomeTRIC stays a black box.
- **DO NOT** edit `PRDs/`; plan changes are PROPOSED.

## 7. Risks & Mitigation

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| UMA misses Tier 5's solvated windows (span, ΔΔG‡ N−O) in gas phase | medium | Tier 5 UMA fails | PM1 go/no-go before compile; a fail goes to TJ with numbers (Q-E5 C); no silent window change |
| Perceiver flips on long dative/stretched bonds → false exclusions | medium | minima lost, v0.8.0 numbers shift | M1 before gating; `topology_policy: report` exists; TS untouched |
| Gating minima changes earlier tiers' promoted results | low | regressions vs fixtures | harness reports per-tier deltas vs promoted fixtures; any exclusion is listed in the Phase 3 row |
| 37-atom TS fails to converge on GFN2 | low–medium | T5 GFN2 red | PM3 smoke; GFN2 window misses are report-only |
| Q-C1/Q-C2/Q-C3 unanswered at slice 03 start | medium | critical-path stall | Recommended options are buildable; slice 03 placed after 01 to give TJ time |
| Harness too long for one slice | medium | release slips past 12-06 | PM2 sizes it; Tier 3 extra cases stay in v0.5.0 tests; one tier × engine per command |
| Publish scrub catches SI/PDF names or home paths in data/proofs | medium | push blocked | SR-1; SOURCES cite DOI + page only |

## 8. Success Metrics

| Goal | Gate |
|---|---|
| G1 | Audit unit tests (dissociation, ring opening, proton shift, intact, declared ring) pass; existing TS suites pass with identical exclusion sets (R5); M1 table in proof. |
| G2 | `eta-rxncat summary` on two real `scheduler_run.json` files: byte-identical output across two writes; header test; ranking test. |
| G3 | v0.7.0 and v0.8.0 RunData documents read unchanged; bundle render check 0 CSP violations. |
| G4 | `test_e2e9_tier5_data.py` passes (formula, connectivity, energies, indices, rings); `test_references` green. |
| G5 | Offline harness test shows every assertion row failing on its mutated record. |
| G6 | Slice 05: all five tiers × {GFN2, UMA} run with skips = 0; UMA windows pass or PM1's TJ ruling applies; `ACCEPTANCE_RESULT.json` written fail-closed; Phase 3 row body written. |
| G7 | Version 0.9.0 everywhere; CHANGELOG; DISCREPANCIES marked; `publish_scrub.py` exit 0; design export present. |
