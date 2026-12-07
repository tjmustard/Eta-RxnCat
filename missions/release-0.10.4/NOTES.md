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

## Lore capture

- replans: <filled by the lead at mission close>
- stories: <STORY ids proposed by the scribe, or none>
