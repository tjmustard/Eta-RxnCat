---
mission: OPR.0.10.4
name: release-0.10.4
created: "2026-12-06"
---

# Notes - release-0.10.4

Context and observations that help the mission but do not change its `SPEC.md` contract or its
`PROGRESS.md` acceptance checklist belong here. `hyper_lore.py note --mission <dir>` appends them.

## Notes

- 2026-12-06 - mission scaffolded.
- 2026-12-06 - compile archive (`archive_specs.py`, for slice 07's design export), hashed before the move:
  - `spec/archive/20261206_124759_release_0_10_4/Draft_PRD.md`: sha256 `cf192ccb712b74f49e6fe8d1da77335a4fe532436243188ed1c8bd473d4a3d17`, architect rev 0.
  - `spec/archive/20261206_124759_release_0_10_4/RedTeam_Report.md`: sha256 `705ce6ac2bf25b60eab805ec967c2af69c55b2c758b5c689795e32c9bfd39ca6`.
  - The draft's README (`60fdea2e…0554`) and resolve's Phase A report (`d2131098…4da6`) and addendum (`ef82c518…`) stay in `<planning>` and scratch; they are not archived.
- 2026-12-06 - compile: ADR-0095 (structure identity; amends ADR-0035/0047/0074/0085), ADR-0096 (dedup fallback + chunked RMSD; amends ADR-0044) and ADR-0097 (pre-optimisation window 8.7; amends ADR-0087's "never reported") are registered PROPOSED. TJ approves them with `/hyper-lore-approve`. The lead opens the approval rows at the PASS of slices 01, 04 and 05 respectively. **The v0.10.4 push waits on all three.**
- 2026-12-06 [measurement] (agent:hyper-resolve) M-1…M-7 before compile:
  - All ran at `c9ac49c` (src identical to `b438fcd`), through `python3 <rig spec>/bin/hacf-host.py job run --rig eta-rxncat-hacf`, with the in-slot host check first (cooperating_pids excluded), no `--gpu`. Every job exited 0.
  - Table and numbers: mission §5 "Resolve measurements".
  - Scripts, logs and JSON: `<home>/.cache/eta-rxncat-tmp/v0104-resolve/`. Key inputs for later slices:
    - `m6_block_TS-1-major.json` sha256 `46aabc98c6327852b6913926d11592795a842daf11af3140a6c3e5bb538526a5` (slice 04 re-measure);
    - `m6_block_TS5RR.json` `c95651da778e9223d1e4ad56978bde16a6fe7368ed8bd1554f8a505aa54cce99`;
    - `m6_prededup.py` `8c2d35980ea610b74c22c1b9efead3a3f1ec17035576f27060795517d4ba7450`;
    - `m7_gfnff.py` `a8bfbece…` (slice 06's method).
  - Disclosed over-reservations, with no cap or OOM: M-5 5,868 MiB on `--ram-mb 4096`; M-6c 10,351 MiB on 7936 (→ F-5).
- 2026-12-06 - resolve rulings at compile (engineering, consequences of TJ's answers; the lead may overrule):
  - T1/T2: NHC's tutorial plan becomes `uma.gate.plan.yaml`, and the shipped plan stays as role `superseded`.
  - T7: the seed-relative re-ranking is measured offline in slice 06, not in-run.
  - R28: `docs/ROADMAP.md` is untracked at `b438fcd` and is touched only on the lead's ruling.
- 2026-12-06 - out of scope, carried by the lead: the CPA openconf-TS `ConformerInputError` (`conformers/ts_sampler._anchor`, M-3), backlog; any η⁵ (Cp) ligand case needs a CREST rotamer check at its own feasibility (resolve's Cp note; no shipped or planned case has one).
- 2026-12-06 [field-note] (agent:hyper-execute, slice OPR.0.10.4.1) checkpoint slice 01 (OPR.0.10.4.1), base/Start f84ef70, nothing committed. DONE: identity_check+IdentityVerdict (topology_audit.py) + tests/unit/orchestrator/test_identity_check.py (21 pass); core models (selectivity_models codes/LastFrameIdentity/seed_*/crest_excluded_identity_changed, run_plan_models TopologyAuditRecord identity fields, core/__init__); ts_sampler CrestStartRefusal identity_changed; ts.py last_frame_identity; ts_ensemble seed/sample/CREST identity wiring (identity_verdict helper); species.audit narrowing; refine identity withhold; scheduler _identity_fields; ts_fallback falls_through seed:identity_changed:; reporting identity.csv; review run_data StructureIdentity/chemistry + CHANGES + schema regenerated, export, bundle, eta-view.js; CHANGELOG. Pre-ruled test edits made: test_h_relabel (protected swap code; forming-H swap test REWRITTEN to RT-13 seed fail = deviation to report), test_ts_fallback_seed_checks, test_terminal_face_ensemble, test_ts_ensemble EXPECTED[7], test_ts_topology_record. NEXT: full unit run (log <home>/.cache/eta-rxncat-tmp/unit-a.log) had 21 failures to triage: test_crest_wiring x3 (start check now identity_changed), test_crest_ensemble x2, test_cu_minimum, test_cu_plans, test_loose_pucker x2, test_refine_kinds x2 (ts_refine identity), test_species_topology x2, test_views_v090 eta_view_js_is_unchanged (JS sha pin, not pre-ruled: STOP-and-ask lead before re-pinning), plus the already-fixed ones. Then: dump-stability/snapshot pins, ruff format oracle, mypy, full pytest via host line (hostcheck_cpu.sh in <home>/.cache/eta-rxncat-tmp), scrub, git add new files, tick SPEC boxes, ensure-node, commit (footers), updater once, progress executed, handoff to orch-lead. anchors: none
- 2026-12-06 [field-note] (agent:hyper-execute, slice OPR.0.10.4.1) slice 01 built at c556fc7 (Start f84ef70). Lead ruling 1: forming H bound = validator forming max (topology_audit.forming_distance_bounds -> identity_check forming_max). Post-gate, refine face-judging on own graph vs seed graph is unobservable (refined graph equals the seed graph or is withheld), so that mutation passes test_refine_kinds; automorphism-merge mutation is caught. Updater marked ADR-0095/96/97 stale (lore_hypergraph.yml, lore/MAP.md left uncommitted with the ledger and PROGRESS). anchors: none
- 2026-12-07 [field-note] (agent:hyper-execute, slice OPR.0.10.4.2) refine.py rebuilt the TS request from forming bonds only, so a declared breaking pair or allowed H move was dropped at a re-optimising refine level; fixed in slice 02 as a lead-ruled outside touch (12-07 00:00Z). The tests that proved the fields reach the identity rule use a spy on identity_check, because the metal toy has no H to judge a real move. anchors: none
- 2026-12-07 [field-note] (agent:hyper-execute, slice OPR.0.10.4.2) Of the "role readers" the SPEC listed, only acceptance_record_case.py and test_case_studies.py read CasePlan.role; bundle.py, export.py, case_ts_review.py and five_tier.py use a different role, so they stay untouched. The binder tests call _bind_identity_fields directly: the toy plan scaffold freezes every atom once its elements are O/H. anchors: none
- 2026-12-07 [field-note] (agent:hyper-execute, slice OPR.0.10.4.3) [deviation] acceptance_record_case.py wants <case>.<engine> dirs, every non-superseded plan (CPA/NHC GFN2 harness not run here) and one root-level review/ bundle; Ru writes in a scratch root, CPA/NHC cannot. Also export_scheduler_run drops last_frame_identity for failed TS candidates (run record holds it: Ru GFN2 both TSs H79 N75->Ru0). anchors: none
- 2026-12-07 [amendment] (agent:hyper-resolve) slices 05 and 06 were amended per the lead's ruling (12-07 ~03:15Z), on slice 03's deviation above.
  - **Slice 05, R20a:** `acceptance_record_case.py` keys run dirs `<case>.<plan.id>` (equal to `<case>.<engine>` for every plan shipped before v0.10.4, so older records re-derive unchanged). It takes:
    - `--plans` to record only the plans run (others listed as `plans_not_run`);
    - `--bundle-plan` to read a per-case bundle at `<case>.<id>/review/`;
    - selected ensemble plans, in their own `ensemble` block.

    Tests 1–6, four with named mutations.
  - **Slice 06:** writes CPA's (`--plans uma`) and NHC's (`--plans uma-gate`) identity records to `docs/prd/v0.10.4/identity/` from slice 03's committed candidates, with no re-run and fail-closed. Its ensemble records use `--plans uma-ens --bundle-plan uma-ens`.
  - **The push gate is unchanged:** all three identity records exist before release. Slice 03 was not edited.
- 2026-12-07 [amendment] (agent:hyper-resolve) the lead's ruling (12-07 ~03:20Z) on slice 03's second deviation.
  - **Slice 05, R20b:** `export_scheduler_run` takes `last_frame_identity` from the first-ranked failed unit when no template was chosen (`_shared_run` took `ensemble` only from the chosen unit), and the page shows it in the identity panel. Tests 1–3, one with a named mutation.
  - **Pre-ruled in slice 05's R21:** the two `eta-view.js` sha256 pins from slice 01 (`test_case_section.py`, `test_views_v090.py`), one move each.
  - **Slice 06:** the Phase 3 body cites the Ru GFN2 last frames in section 1, from slice 03's proof (`01-execute.md`, "Ru GFN2 last_frame_identity"), with no re-run.
- 2026-12-07 [field-note] (agent:hyper-execute, slice OPR.0.10.4.4) Chunked min_rmsds is byte-identical only if each chunk reproduces the whole call's array layout (non-contiguous batches change _proper_rotation_rmsd's sum order by ~7e-14) and never is a 1-pair chunk. Heavy-only dedup can have more automorphisms than H-included. Probe heavy graphs only through job run. anchors: none
- 2026-12-07 [amendment] (agent:hyper-resolve) **Slice 05 R20c**, an amendment by lead ruling (12-07 ~12:25Z, both parts accepted). The builder carries it in slice 05's fix round, so slice 05's SPEC was not edited.
  - **Finding (slice 05 audit, re-derived by resolve).** `comparison_rows` (`tests/e2e/acceptance_record_case.py` ~168) refuses any `case_comparison.json` whose `case_sha256` is not the current `case.yaml`'s. Slice 05 changed all three `case.yaml` files (R19/R20), so slice 03's committed comparisons are refused.
  - **A cheap re-compare does not escape it.** Probed offline: `compare_case` with no summaries on the current manifests, with no engine and no candidates read. It adds the un-run `K..e` rows as `missing`/`plan_run_missing` (CPA K1e, K2e; NHC K1e; Ru K1e–K6e). With no ensemble selected, the recorder refuses any row outside the run plans (`set(rows) <= wanted`). This also hits any tutorial-plan record written against a post-slice-05 manifest.
  - **R20c (1).** With no ensemble selected, rows whose plan is un-run (`superseded`, `gate_rerun`, `ensemble`) are skipped, not refused, as the ensemble branch already skips other plans' rows.
  - **R20c (2).** An optional `--rederived-from <committed candidates root>`. The recorder checks that the re-compare read the same `summary.json` (sha equal to the committed one), and writes `comparison_rederived` per plan key: the committed `case_comparison.json` sha256 and its `case_sha256`, the summary sha256s, the current `case_sha256`, and the reason.
  - Each part gets a test with a named mutation.
  - **Slice 06** writes the deferred CPA and NHC identity records by this route: copy slice 03's committed dirs to scratch (blob-checked), re-compare against the current manifest, then record with `--rederived-from`.
  - Ru's identity record is not rewritten. The push gate is unchanged.
- 2026-12-07 [amendment] (agent:hyper-resolve) ADR-0097 is re-worded to what is built (lead, 12-07 ~12:20Z). The coverage and window records are on the sampled (gated) level; refine levels (e.g. Ru's `gfn2_alpb_toluene` single point) inherit the members and carry no record of their own (`refine._sampler_record`/`_summed` do not carry them).

- 2026-12-07 [amendment] (agent:hyper-resolve) **Dedup redesign: ADR-0098 (PROPOSED), slices 08–09, slices 06/07 amended.** This follows TJ's DO (12-07 12:28Z; earlier inputs 12:12Z, 12:15Z, 12:17Z). It was red-teamed: 2 Critical, 5 High, 8 Medium, 3 Low (F1–F18); report sha256 `fc5bd009…`.
  - **TJ's answers (12-07):**
    - Q-D1 A: D is the data midpoint.
    - Q-D3 B: the mirror/degeneracy check moves onto the pairing next version, under its own ADR (roadmap; slice 07).
    - Q-D4 B-then-A: licence-verified benchmark sets first, else constructed or generated structures; the route is recorded per case.
    - Q-D5 A: B is measured.
    - Q-RT1 B: an uncertain contact gives fail-safe singleton classes, reported on the page.
    - Q-RT2 A: no local parity.
    - Q-RT3: keep the midpoint, plus `in_gap`; an `in_gap` merge is stop-and-report in slice 06.
    - Q-RT4: keep B-then-A, plus int4atrans.
  - **Lead rulings (12-07):**
    - F5 (12:51Z): ADR-0096's code stays until ADR-0098 is CANON. TJ's approval row opens at slice 08's PASS. Slice 09 starts only once ADR-0098 is CANON.
    - conformsd input (12:50Z): HNA from the TJ-approved pseudocode PDF only (sha256 `d639834a…`).
  - **HNA vs heavy-first + parent-locked: HNA, for four reasons.**
    - It is exact over graph automorphisms for a fixed orientation, and valid by construction. Covered by construction: t-Bu, Cp C–H, ring flips, and canonical-rank classes that are coarser than orbits.
    - Class-wise Hungarian without a graph constraint gave non-automorphic mappings on 178 of 354 Ru pairs (`automorphic_check.json` `d4bca1ab…`). Heavy-first + parent-locked would also need a separate repair path for heavy cross-assignments (red team F7).
    - It needs no parity. Parity was dropped by TJ's Q-RT2; it is a false-split source (F3).
    - Its cost is a sum over independent branches, not their product. Slice 08 measures it against M-6c.
  - **Eta departs from the paper in one place:** deterministic starts (identity, 4 inertia sign sets, and 90° extras for near-symmetric tops) replace random rotations, for reproducibility.
  - **Red-team findings, all accepted, none rebutted:**
    - F1, F10: B and B_H come from the ensemble spread, not the SI → eta change; H uses a nearest/second-nearest gap.
    - F2: count first.
    - F3, F12: parity dropped.
    - F4: a fifth site (`generate.py` `_pre_dedup`); `include_h_in_rmsd` is inert for dedup and recorded; each site keeps its operator.
    - F5: as ruled.
    - F6: one reference graph, `perceive_bonds(seed_final)` ∪ forming pairs, for the sampler and the ensemble. Re-measured: the prototype counts are unchanged on that graph (NHC 76, CPA 17, Ru 24/13; Ru TS_cis largest class 6, not 12; `saddle_graph_rerun.json` `5bea1cf0…`).
    - F7: the identity is always a candidate; mutations isolated.
    - F8: `displacement_margin` and `in_gap`.
    - F9: the OH case needs N > (d/0.125)².
    - F11: the table is labelled prototype; TJ approves on slice 08's re-measure.
    - F13: Ru before = replay on the stored CREST block (`ts_ensemble.py` ~702-714); fresh store root.
    - F14: int4atrans added; Q-D4's route kept.
    - F15: spyrmsd dropped; eta's own tables are the exact reference.
    - F16: cap and starts specified.
    - F17: cite the released plans by tag.
    - F18: face equality kept; Kabsch 1976 cited.
  - **ADR-0098 restates ADR-0096's kept clauses** (the chunked `min_rmsds`, and the cap on the remaining tables), because approval supersedes ADR-0096 as a whole.
  - **Measurements** (resolve, no engine, no candidates read; scripts in `<scratch>/v0104-polarh/`):
    - `pairing_proto.py` `91fd904b…` / `.json` `174e57ea…`;
    - `saddle_graph_rerun.py` `016c2d47…` / `.json` `5bea1cf0…`;
    - `automorphic_check.py` `7b688f28…` / `.json` `d4bca1ab…`.
    - Inputs in `<scratch>/v0104-resolve/`: `m6_block_TS5RR.json` `c95651da…`, `m6_block_TS-1-major.json` `46aabc98…`, `m1_starts_TS_cis.json` `7ea43e6f…`, `m1_starts_TS_trans.json` `ce1e7c72…`; the CPA baseline M-6c is `m6p_TS-1-major.json` (1,987 s, 10,351 MB, 17 kept).
  - **Licence log (TJ's hard rule, 12-07 12:39Z):**
    - Read: eta (MIT, own code); RDKit, scipy, numpy (BSD, installed metadata, 12-07; source not opened); the conformsd SI pseudocode PDF (TJ-approved).
    - Not read: iRMSD/CREST (LGPL-3.0-or-later, README/LICENSE only, 12-07); molalignlib/conformsd (GPL-3.0, advisor 12-07); Molcomp (GPL per TJ, 12-07); FlashRMSD (no licence).

- 2026-12-07 [amendment] (agent:hyper-resolve) **Test-only oracle comparison** (TJ's DO, 12-07 ~13:00Z: "Ok let's go with that plan for now. If it doesn't work out then we will restart and prioritize cleanroom."). Slices 08 and 06 are amended; slice 09 and ADR-0098 are unchanged.
  - **The oracles:**
    - spyrmsd (MIT) returns as a dev dependency, on the networkx backend only. This reverses red-team F15's settle on TJ's word, and it meets F15's two concerns: the runtime licence gate never sees a dev package, so its licence and dependencies are checked by hand; and the graph-tool (LGPL) backend is excluded.
    - iRMSD (LGPL-3.0-or-later) and molalign/conformsd (GPL-3.0) run as pinned, sha256-verified, pre-built binaries, CLI only, with their paths in env vars (`ETA_RXNCAT_IRMSD`, `ETA_RXNCAT_MOLALIGN`). No pip install and no source build. A crash is recorded and skipped, never debugged.
  - **Marker:** a default-skipped `oracle` marker, like `crest`. The oracle table is evidence; the release gate stays on eta's own tests.
  - **Where the tables land:** slice 08 owns the harness and the agreement table on the stored blocks and the hard cases, inside `DEDUP_BODY_08.md` (the page TJ approves ADR-0098 on). Slice 06 runs the same harness on the real after-runs for the Phase 3 page.
  - **Stop rule:** if no pre-built binary exists at a pinned version, if an oracle cannot run usefully on these sets, or if the papers do not specify behaviour eta needs, the builder stops and reports to the lead with the evidence. Never read code to work around it.
  - **No new red-team pass is needed (resolve's judgement).** The amendment adds test evidence and changes no dedup decision. The one red-team decision it touches (F15) is reversed by TJ, with both F15 concerns handled as above.
  - **Licence log:** no new third-party code was read for this amendment. The binaries' and spyrmsd's licences are checked by the slice 08 builder, first, and recorded.
- 2026-12-07 [field-note] (agent:hyper-execute, slice OPR.0.10.4.8) checkpoint slice 08 (Start a714f2e, nothing committed): pairing.py + 25 tests + tests/oracle + pairing_measure scripts + SOURCES.md + CHANGELOG + pyproject/uv.lock dev pins (spyrmsd 0.9.0, rustworkx 0.18.1; numpy 2.4.6, torch/fairchem verified) written; measurement chain running via s08-chain.sh (log in scratch). NEXT: run mutations (s08-mutate.py via the line), body.py -> DEDUP_BODY_08.md, proof, scrub, suites, commit, ensure-node, updater. Stop rule fired once (no iRMSD/molalign binary); lead ruled option A, TJ Q-O1 pending: do NOT hand to audit. anchors: none anchors: none
- 2026-12-07 [field-note] (agent:hyper-execute, slice OPR.0.10.4.8) D has no separating value: pairs under 0.125 A RMSD reach 0.536 A displacement (NHC TS5RR, CPA 0.507) while the smallest really-distinct hard case moves 0.321 A (moved hydride); Q-D1 A midpoint 0.428 is not a gap, so the page reports both ends and TJ decides. anchors: docs/prd/v0.10.4/DEDUP_BODY_08.md anchors: none
- 2026-12-07 [field-note] (agent:hyper-execute, slice OPR.0.10.4.8) A pairing mutation (per-part Hungarian instead of the graph-constrained assignment) passed the t-Bu turn and exactness tests; only an explicit H-coordinate swap between methyls catches it. A one-start Kabsch alternation sticks above the exact minimum on ethane and mesitylene, hence the fit starts and rotation grid. anchors: tests/unit/conformers/test_pairing.py anchors: none
- 2026-12-07 [field-note] (agent:hyper-execute, slice OPR.0.10.4.8) iRMSD compare defaults to --inversion auto (may match a mirror image): run it with --inversion off against a never-reflecting pairing. The ChemRxiv DOI the SPEC cites for the HNA preprint does not resolve at doi.org or DataCite; cite only the JCTC DOI. anchors: tests/oracle/oracle_tools.py anchors: none
- 2026-12-07 [resolve] (agent:hyper-resolve) **D without a gap: Q-D6 drafted** (lead's row, 12-07 17:37Z). ADR-0098 stays PROPOSED; D's wording waits for TJ.
  - **Measured:**
    - Both scripts are in `<scratch>/v0104-qd6/`: `qd6_options.py` `ab2bcdda…` → `.json` `d16ca463…`, and `qd6_hydride_angles.py`.
    - They read slice 08's guarded rows, `after_*_g.json`: NHC `617077be…`, CPA `338328c9…`, Ru cis `268b09b1…`, Ru trans `3154c8fc…`.
  - **The 0.321 Å end is a 6-atom artefact.** In the 6-atom model, RMSD alone already separates the moved hydride (0.211 Å). In a rigid 100-atom frame, the same move gives RMSD 0.219 Å and moves the atom 2.12 Å.
  - **Over pairs under 0.125 Å RMSD only, the ends are 0.536 Å and 1.026 Å.** The 1.026 Å end is the agostic H in a 99-atom frame, at RMSD 0.104 Å. The other high-end cases are a hydride at 45° in the frame (1.145 Å) and the OH rotamer (1.625 Å).
  - **A 30° hydride in the frame moves 0.774 Å**, at RMSD 0.080 Å.
  - **Any D above 0.536 Å keeps what RMSD alone keeps:** NHC 76, CPA 17, Ru 24 and 13. The NHC rise from 45 comes from the H-included RMSD, not from D: all 86 declined merges are at RMSD 0.127–0.223 Å.
  - **Per-class D gains nothing.** Heavy atoms in same-structure pairs move up to 0.507 Å.
  - **The guard plays no part for the hydride**, which is its own class.
  - **The options (A, the gap midpoint 0.781 Å, Recommended; A′ 0.655; B, the same-structure end plus B_H, 0.785; C, per-class; D, RMSD only; E, 0.428), their ADR wording and the slice deltas** are in the hand-back to the lead.
  - **DOI:** ChemRxiv DOIs carry a version. ADR-0098 now cites `10.26434/chemrxiv.10002011/v8`: Crossref lists v1, v2 and v6–v8 as the JCTC article's preprint, and all five resolve at doi.org (12-07). Slice 08's SPEC line waits for its audit to close.
  - **Licence log:** no third-party code read; only eta's own `pairing.py` and the slice 08 scripts were run.
- 2026-12-07 [resolve] (agent:hyper-resolve) **Q-D6 A applied** (TJ, verbatim: "A: 0.781 Å (Rec)", relayed in the lead's row of 12-07 19:09Z).
  - **ADR-0098 decision 3** now takes both ends only over pairs under 0.125 Å, with the hard cases in a rigid frame of about 100 atoms. D = 0.781 Å, the midpoint of 0.536 Å (NHC) and 1.026 Å (the agostic H in the frame). A 30° hydride shift merges. The ADR stays PROPOSED.
  - **Slice 10 (`10-dedup-frame-evidence`, OPR.0.10.4.10, depends on .8)** adds the frame cases, their tests, the ends script and the regenerated `DEDUP_BODY_08.md`. It has no `src/` change, and a stop rule if the midpoint leaves 0.781 ± 0.005 Å.
    - **Why a new slice:** slice 08's audit ends at `audited`, which `hyper_spec` treats as terminal, so slice 08 cannot take more build work.
    - **Why not slice 09:** slice 09 starts only once ADR-0098 is CANON, and TJ's approval needs this evidence first.
    - TJ's approval row now opens at slice 10's PASS.
  - **Slice 09** depends on .8 and .10. It adds `DISPLACEMENT_MAX_ANGSTROM = 0.781` and `DISPLACEMENT_SAME_END_ANGSTROM = 0.536` (the `in_gap` threshold) to `pairing.py`, used at all five sites.
  - **Slice 06:** `in_gap` means above 0.536 Å; the per-TS header shows the recorded D (any other value is stop-and-report); the page shows D with both ends and the frame.
  - **Slice 08's SPEC DOI line** waits for its audit to close.
- 2026-12-07 [field-note] (agent:hyper-execute, slice OPR.0.10.4.8) Fix round 1: a skipped refinement hung until pairing.py got MAX_TREE_NODES and MAX_ASSIGN_OPTIONS bounds (PairingError); mutation copies need the int4atrans data or the baseline fails. anchors: none
- 2026-12-07 [resolve] (agent:hyper-resolve) **After slice 08's PASS (`d66fced`):**
  - **DOI:** slice 08's SPEC now cites `10.26434/chemrxiv.10002011/v8`, as ADR-0098 does. The slice 08 proof (`proof/01-guard.md`) still names the unversioned DOI. It is the auditor's record, so it was not edited, and this note stands in for a correction.
  - **Slice 09** gains a task to correct the `MAX_TREE_NODES` docstring ("52-55 nodes on the shipped blocks") from measured values. Slice 08's audit found 17–109 nodes, and 34–242 for `MAX_ASSIGN_OPTIONS`. No bound value changes.
- 2026-12-07 [field-note] (agent:hyper-execute, slice OPR.0.10.4.10) Slice 10: body.py carries section 7 (oracles) over byte for byte unless --rerun-oracles; re-measured D = 0.7808 A (ends 0.536 / 1.026); the DEDUP_BODY_08.md sha in the SPEC (0e1f0a9f) is the a02f733 page, the fix-round page was 341949ea. anchors: none
- 2026-12-08 [resolve] (agent:hyper-resolve) **TJ b′: the free-rotor rule** (TJ, verbatim, 12-08 ~00:45Z: "Methyl decision and page reviewed. Looks good." and "b′: contact test, D 0.781 (Rec)"). ADR-0098 is CANON at `b60ec0a`, with decision 8.
  - **The finding** (the advisor's page): 74 of NHC TS5RR's 86 new splits moved atom 101, 102 or 103 (0-based), the H of C100, a tolyl CH3 on C97.
  - **Resolve's measurement** (`<scratch>/v0104-qd7/`; `rotor_measure.py` `0c19cd06…`, `rotor_summary.json` `08535a46…`, host line, all exit 0). With contact-free CH3/NH3/SiH3 H left out of the comparison:
    - NHC keeps 51 (76 before; 45 for today's code), CPA 17, Ru 24 and 13.
    - 58 of the 86 pairs merge again; the other 28 are split by RMSD alone.
  - **Hazard found and closed:** the perceiver gives each H one bond, so an agostic CH3 looks free. The contact test refuses it (Ti–H 1.85 Å < 2.36 Å).
  - **The ends under the rule:** 0.507 Å (CPA pair 41/53; CPA has no rotor) and 1.026 Å. D stays 0.781 Å by TJ's word.
    - **Correction:** resolve's first reply gave 0.426 Å, which is NHC's own end, not the end over the four blocks. The canon has 0.507.
  - **Slice 11** (`11-dedup-rotor-rule`, OPR.0.10.4.11, depends on .10): the rule in `pairing.py` (unwired), its tests and the re-measured page, as audited evidence for the CANON rule.
  - **Slice 09** depends on .11:
    - `DISPLACEMENT_SAME_END_ANGSTROM` = 0.507;
    - the records list the rotor H left out and the refusals;
    - a methyl/agostic site test;
    - item 5(d): the stored blocks through the wired path reproduce NHC 51.
  - **Slice 06:** `in_gap` means above 0.507 Å; the per-TS header lists the rotors; NHC's figure is 45 → 51.
  - **Slice 07:** the CHANGELOG names the rule; the v0.10.5 hard cases add CF3 rotors.
  - **For the next lore touch (lead, 12-08 00:47Z), not done now:** ADR-0098's title and its `lore/MAP.md` line still say "all atoms". Decision 8 makes free-rotor H the one exception. `hyper_lore.py show` also lists the node `stale: true` (`impact`); MAP line 60 says "stale; still binding".
- 2026-12-08 [field-note] (agent:hyper-execute, slice OPR.0.10.4.11) Ru TS_cis has 7 free rotors, not 8: centre 41 (C) is in the guard set (Ru0-C41 within B of the perceiver cutoff), so the fail-safe refuses it; count stays 24. No contact refusal on the four blocks. anchors: none
- 2026-12-08 [field-note] (agent:hyper-execute, slice OPR.0.10.4.9) Scripts that replay a toy-plan pin (pin_diff.py, probe_pairs.py) must apply test_scheduler's autouse stubs fixture (TagTS, HybridMinimizer, DE_KCAL costly=4); without it they run another plan and report moves that are not there (retracted to orch-lead 12-08). anchors: none
- 2026-12-08 [field-note] (agent:hyper-execute, slice OPR.0.10.4.9) run_data.json lists a frequency for every optimised sample (merged ones too) and gives one TS at two levels the same species_id; the kept members of an ensemble come from scheduler_run.json (ts_units samples[index].frequency_key, species_conformers members) or the candidates' members, grouped per node and level. anchors: none
- 2026-12-08 [resolve] (agent:hyper-resolve) **Replan: slice 12 for the review export of refined CREST ensembles** (the lead's ruling, 12-08 11:48Z; slice 06 blocked at 11:47Z).
  - **Cause.**
    - `refine.py` `_summed` and `_failed_ensemble` copy `_sampler_record`, which includes `sampler_used: crest` and no `crest_*` block.
    - `export.py` `_crest_sampling` requires a full block on every `crest` ensemble.
    - Latent since v0.10.0 (`6688523`). Slice 05's `uma.ens` plans are the first CREST plans with a refine level. Not slice 09.
  - **Decision (T8):**
    - the export changes, not the record;
    - a block-less `crest` ensemble is accepted only at a plan refine level, and stays fail-closed everywhere else.
  - **Resolve's probe** (`<scratch>/s12-resolve/probe_export.py`, on a copy of Ru's kept record `c2b62e83…`): with only that function patched, export, bundle and summary exit 0. Compare runs to its verdicts, and every `K..e` row has a value.
  - **NHC and CPA:** their plans have the same shape (CREST at `uma`, GFN2 single-point refine), so they hit the same path. Checked from the plans offline.
  - **Slice 06:**
    - depends on .9 and .12;
    - Ru is re-exported from the job's kept record with slice 12's code, not re-run, on the condition that slice 12's `src/` diff stays in `review/`;
    - NHC and CPA run after slice 12.
  - **Folded in:**
    - the ensemble E2E asserts the blocks before it reads the comparison;
    - slice 09's join test is scoped to site 2 (its audit, U2).
  - **Licence log:** no third-party code was read.
- 2026-12-08 [resolve] (agent:hyper-resolve) **Replan: slice 13, NHC's SI outside the repo (b′); slice 06 amended for NHC (i), Q-I3-R B and TJ's memory ruling** (TJ 12-08: Q-L1 "c: purge history" with Plan B, "I agree with all the recommendations on the open questions", Q-I3-R 15:06Z, memory 15:50Z).
  - **The NHC case now requires an SI supplied by the user.**
    - `ETA_RXNCAT_SI_DIR/<case>/` mirrors the case directory and is pinned by a committed `si.sha256` (T9).
    - The graph is rebuilt from a committed coordinate-free skeleton (T11).
    - Without the SI, every NHC test skips with a named reason.
    - CI and clean checkouts lose NHC coverage, by design.
  - **Slice 13 is built after cutover** (T10). Slice 06 depends on it and stays `blocked` until it is audited.
  - **NHC-reading tests, derived from the code at `9cb76da`:**
    - `tests/e2e/test_case_studies.py` (collection-time `load_case`: without the SI it also takes down the Ru and CPA E2E);
    - `test_nhc_case.py`, `test_nhc_tutorial.py`, `test_case_dump_pins.py`, `test_node_energy_compare.py`, `test_plan_bonds.py`, `test_ensemble_plans_v0104.py`;
    - `test_dump_stability.py` (four NHC plan digests inline the graph; `COUNTS["run_data.json"]` 27 → 26, pre-ruled);
    - `test_dedup_fallback.py`, `test_identity_check.py`.
    
    The purged v0.10.2 `ts_review` geometry is read from `local-fixtures/` in the SI directory, sha-pinned.
  - **Memory (T15).** The line's tree peak sums per-process RSS. CREST's `preexec_fn` launch forks the whole run process, and resolve's probe shows the child counting the parent's pages before exec. The E2E's availability probe also keeps a UMA model in pytest. Slice 13 removes both, and `--ram-mb` stays 7936. Over budget is now stop-and-report, and `memory.peak` is recorded. The measured 15,091 MB could not be declared on this host.
  - **Push gate:** still three identity records, all numeric. NHC's local copy for its record comes from the backup bundle, and the 12-08 record is kept if its blobs re-verify.
  - **Lore:** ADR-0099, PROPOSED (TJ approves it with `/hyper-lore-approve`): a closed-licence SI is read from outside the repo. It amends ADR-0090's "committed third-party data" sentence and POLICY.md's default.
  - **Licence log:** no third-party code was read. Slice 13 must read `pdftotext`'s licence before its extractor.
- 2026-12-09 [field-note] (agent:hyper-execute, slice OPR.0.10.4.7) Slice 07: tutorial and CHANGELOG numbers come from comparison.csv (ensemble), v0.10.4 identity records (re-run) and the v0.10.1-.3 ACCEPTANCE_RESULT files (shipped); design exports must pass test_every_cited_doi_is_in_the_readme_references, so the dedup design drafts (DOIs not in README References) stay out; per-member electronic energies are not in any committed file. anchors: none
- 2026-12-09 [field-note] (agent:hyper-execute, slice OPR.0.10.4.16) CI fix C cannot be reproduced on this host (no AVX-512); proof is a worktree mutation of exo_graft atoms 15/16 (2 ULP passes the new tests and fails the old; 2e-9 A fails all 13). ensure-node skips test paths owned by other nodes (hw_probe, review, species_runner), so the updater marks all four nodes via the files globs. anchors: none

## Lore capture

- replans: 5
- stories: STORY-0001, STORY-0002, STORY-0003, STORY-0004, STORY-0005

Replan commits (HACF-Replan-Of grep over 9e9d91c..HEAD): edf26df (slice 12, STORY-0001),
20c9f53 (slice 13, STORY-0002), 1fc9d74 (slice 14 ee, STORY-0003), ccbe2a4 (slice 14 near-flat
rule, STORY-0004), 9d77a14 (slice 15, STORY-0005). All stories PROPOSED, none approved.
