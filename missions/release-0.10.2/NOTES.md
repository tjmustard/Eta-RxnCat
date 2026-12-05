---
mission: OPR.0.10.2
name: release-0.10.2
created: "2026-12-04"
---

# Notes - release-0.10.2

Context and observations that help the mission but do not change its `SPEC.md` contract or its
`PROGRESS.md` acceptance checklist belong here. `hyper_lore.py note --mission <dir>` appends them.

## Notes

- 2026-12-04 - mission scaffolded.
- 2026-12-04 - compile archive (`archive_specs.py`, for slice 03's design export, R18), hashed before the
  move:
  `spec/archive/20261204_151755_release_0_10_2/Draft_PRD.md` (sha256
  `8864bbedf26f071b7e3880b71dc7347b1695cdb15941c90b47554f4ebc3ef252`, architect rev 1) and
  `spec/archive/20261204_151755_release_0_10_2/RedTeam_Report.md` (sha256
  `dec1fab9ffa04cfbd1da87e4eb9a6f7b03c57a65f51fe6b7eb41f70dc7417a11`, red team rev 1). The rev 1
  CONFLICTS file (`df3763ad2f6e077b3b4cd1ad8567e30900cc22a0967a498837ab43dbdabe2057`) stays in the lead's
  planning drafts (`<planning>`), not archived.
- 2026-12-04 - compile: lore proposal ADR-0091 (sign-only gate read with each TS's start → end bond record)
  registered PROPOSED; TJ approves with `/hyper-lore-approve`.
- 2026-12-04 [measurement] (agent:hyper-resolve) Pre-compile M-R1…M-R5 (mission §5 "Resolve measurements").
  Resolve's R6 transcription equals the 12-01 precompute inputs digit for digit (max |Δ| 0.0 Å), so the
  12-02 PM records (eta `e946532`) apply to the pins. `check_case` on a scratch case gives exactly
  `known_mismatch_unconfirmed: L2` with L2 unconfirmed and `[]` with L2 confirmed (R-1). Scratch:
  `<home>/.cache/eta-rxncat-tmp/resolve-0102/`.
- 2026-12-04 - out of scope, carried by the lead: the G-2 product fix for v0.11.0 ("record, never exclude, a
  bond change within the TS's declared active set; the NHC E2E is its regression", red team M-1); L-7 (ADR-0089's
  title omits the sign gate; lore note for TJ); the GFN2 100+-atom TS 1800 s P-RFO wall (polish).
- 2026-12-05 [field-note] (agent:hyper-execute, slice OPR.0.10.2.1) A new case plan must be pinned in tests/unit/test_dump_stability.py (plan_sha256); the case tests alone do not catch it, only the full suite did. anchors: none
- 2026-12-05 [field-note] (agent:hyper-execute, slice OPR.0.10.2.1) ensure-node --from-spec adds spec/compiled/architecture.yml to a node when the slice lists it in hacf_touches; v0.10.1 slice 01 removed that. Leave the ledger file out of hacf_touches. anchors: none
- 2026-12-05 [field-note] (agent:hyper-execute, slice OPR.0.10.2.2) A non-metal TS whose H-included bond graph has more than max_automorphisms (default 100000) fails its whole ensemble as dedup_capped after the TS search and frequencies, even with one seeds-only member; NHC TS5RR/TS5SS have 1990656 (heavy only 192), and the fake-engine toy tutorial cannot catch it. Count it offline when a case is planned. anchors: none
- 2026-12-05 [replan] (agent:hyper-resolve, slice OPR.0.10.2.2) Replan 1 (TJ Q-H1 B): slice 04 (lazy TS permutations, ts_ensemble.py) added before slice 02's rerun; slice 02 depends on it and stays blocked until its builder records executing (blocked->compiled is not an allowed transition); slice 03 gains the scope-change record, SOURCES.md:83 and two case_ts_review polish notes; lore proposal ADR-0092 registered PROPOSED. Checked, not changed: ts_sampler.py ~683 (not reached under seeds-only), refine._merge_shapes (returns below 2 members). anchors: eta_rxncat_selectivity
- 2026-12-05 [field-note] (agent:hyper-execute, slice OPR.0.10.2.4) Deferring the ts_ensemble relabelling table to the first rmsd() call turns a capped sampled graph into an uncaught DedupCappedError (M3): search_ts_samples raises first. Keep the build before sampling. anchors: none
- 2026-12-05 [field-note] (agent:hyper-execute, slice OPR.0.10.2.2) Rerun expected vs actual (report-only GFN2, L-8): TS5RR converged (nu -109.03, H86 on O69) instead of missing; TS5SS missing via seed:ts_search_failed:max_steps, a reason not listed ahead; K3g is reported (-1.90, quasi-RRHO, Grimme 2012). Slice 03 CHANGELOG Known issue must state these actuals. anchors: none
- 2026-12-05 [field-note] (agent:hyper-execute, slice OPR.0.10.2.2) The E2E judges K1 itself, so its exit code carries the verdict; keep pytest output in its own file so the R14 record can be read before any value is seen. anchors: none
- 2026-12-05 [replan] (agent:hyper-resolve, slice OPR.0.10.2.3) Amendment R22 (after TJ's Phase 3 'NHC TS done', promotion 048cffb): slice 03 gains the GFN2 expected-vs-actual Known issue, the tutorial GFN2 section and K4 relabelled as a ddG-dagger with UMA qRRHO (Grimme 2012), the Phase 3 record, and the Roadmap order Q-O1 (v0.10.3 Ru ... v0.10.8 Ni) + v0.10.9 Rh (Q-R1, DOI 10.1021/cs501828e Crossref-checked) + one unversioned Eta-TSOpt line (Q-RM1); Planned citations are copied from d3df4ca and narrowed only at Built. No new TJ question; no lore proposal (TJ decisions, not trade-offs). anchors: none
- 2026-12-05 [field-note] (agent:hyper-execute, slice OPR.0.10.2.3) A Phase 3 promotion moves the committed-record counts in tests/unit/test_dump_stability.py; no suite runs between promotion and the verdict slice, so the verdict slice should list that test (and test_package.py) in its touches. anchors: none

## Lore capture

- replans: <filled by the lead at mission close>
- stories: <STORY ids proposed by the scribe, or none>
