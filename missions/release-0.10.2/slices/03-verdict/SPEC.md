---
id: OPR.0.10.2.3
slice: 03-verdict
mission: release-0.10.2
status: active
stage: wip
verified: "2026-12-05 against 048cffb (replan mode, mission R22)"
created: "2026-12-04"
intent: "After TJ Phase 3 answer, set version 0.10.2, write the CHANGELOG with Known issues, the README case-study entry and the Roadmap citation moves, mark DISCREPANCIES, export the scrubbed design documents and close on a verdict from CPU suites and slice 02 record with no heavy re-run."
depends_on: [OPR.0.10.2.2]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_scaffold
parent: null
hacf_touches: [pyproject.toml, src/eta_rxncat/__init__.py, uv.lock, README.md, CHANGELOG.md, "docs/prd/v0.10.2/**", tests/e2e/data/cases/nhc-michael-wang2020/SOURCES.md, docs/tutorials/nhc-michael-wang2020.md]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: The v0.10.2 verdict

## Intent

After TJ's Phase 3 answer, set version 0.10.2, write the CHANGELOG with Known issues, the README case-study
entry and TJ's Roadmap citation moves, mark DISCREPANCIES, export the scrubbed design documents and close on
a verdict from real CPU suite runs and slice 02's acceptance record, with no heavy re-run (mission R17–R18;
G3; US-006; red team M-1, L-6, L-8; Q-E6 B; lead rulings 3 and 5).

Context the builder needs:
- **Inputs:** TJ's Phase 3 answer (below, R22); slice 02's `docs/prd/v0.10.2/ACCEPTANCE_RESULT.json`
  and proofs; slice 04's CHANGELOG `[Unreleased]` block; the promotion commit `048cffb`.
- **Amendment (mission R22, 2026-12-05, after slice 02's audit and TJ's Phase 3):**
  - **TJ's Phase 3 (2026-12-05, page db doc `verdicts/nhc-v0102-phase3` v4), verbatim: "NHC TS done".** All
    three TSs confirmed: UMA TS5RR, UMA TS5SS and GFN2 TS5RR (report-only). Promotion A: the 43 candidates of
    `fc4a936`, committed as `048cffb` (`tests/fixtures/v0.10.2/`). The CHANGELOG `[0.10.2]` gets a
    `### Phase 3 (TJ's review, 2026-12-05)` block on the `[0.10.1]` pattern: his words quoted, the three
    confirmations, the page doc and version, promotion A and `048cffb`. The proof records the same.
  - **GFN2, expected vs actual (L-8, report-only, never gated).** The Known issue says what was expected (TS rows
    `missing`) and what slice 02's rerun gave: GFN2 TS5RR **converged** (ν −109.03 cm⁻¹; H86 on O69, the
    paper's protonation, unlike UMA's pair); TS5SS `missing` (`seed:ts_search_failed:max_steps`); K1g `missing`;
    K3g −1.90 kcal/mol reported (quasi-RRHO, Grimme 2012). Source: slice 02's `proof/01-execute.md` ("Rerun
    expected vs actual") and the mission NOTES; copy the numbers from there, never from this text alone.
  - **The tutorial (`docs/tutorials/nhc-michael-wang2020.md`):**
    - "The GFN2 plan" (~233–236) says the TS searches "are expected not to converge". Rewrite it to the actuals
      above, matching the CHANGELOG Known issue; keep "not part of this tutorial" and "reported only".
      Section 4's "The rows of the GFN2 plan read `missing` here, because that plan is not run" stays (true for
      a tutorial run).
    - The `K4` row (~213), "GFN2-xTB/ALPB single-point ΔΔE", becomes a ΔΔG‡, TS5SS minus TS5RR: the GFN2-xTB
      ALPB(toluene) single-point energy plus UMA's quasi-RRHO free-energy correction (Grimme 2012), on the UMA
      structures (`src/eta_rxncat/orchestrator/refine.py` docstring: `G = E_ref + G_corr`). Slice 02's record
      gives 2.87 kcal/mol (2.8717); quote it only if the tutorial quotes a value, with the release's record as
      its source.
    - Grep the tutorial for every other ΔE / ΔΔE label and check each is an electronic energy (the printed-
      geometry ΔΔE‡ −1.06 and the SI-derived ΔE‡ / ΔΔE‡ are). A G labelled ΔE is fixed; list each hit and its
      ruling in the proof.
  - **The Roadmap order (TJ Q-O1 "Ru, charged, Ir, Pd, Yu, Ni (Rec)"; Q-R1 "v0.10.9, full A/B/C (Rec)"; Q-RM1
    "In TS; eta imports later (Rec)").** After gate 1 moves v0.10.2 to Built, the Planned `v0.10.x` list reads,
    in this order, each citation **copied** from the README's Planned lines at `d3df4ca` (or, for Rh, from the
    README's Acknowledgements entry), never re-typed:
    - the lead sentence keeps "one point release per family …" and adds that v0.10.4 is a release of its own
      for charged-species support;
    - **v0.10.3**: Ru, with the two citations of today's v0.10.3 line (Peschek 2019; Martínez 2022), unchanged;
    - **v0.10.4**: charged-species support, a release of its own with no case study and no citation;
    - **v0.10.5**: Ir (the label drops "Rh/"), with today's v0.10.5 citations (Faiges 2021; Borràs 2015),
      unchanged. Crossref spells the first author "Faiges" (checked 2026-12-05); keep the README's spelling;
    - **v0.10.6**: Pd, with today's v0.10.4 citations (Melvin 2017; Kim, Kim & Baik 2020 "as a reference only,
      with no data taken from it"), dropping "where charged-species support lands" (that is v0.10.4 now);
    - **v0.10.7**: gate 2's Yu 2025 line (the citation copied from today's v0.10.2 line);
    - **v0.10.8**: Ni (stretch), with today's v0.10.6 citations (Singh & Sunoj 2019; Zhang 2022), unchanged
      (TJ Q-N4 narrows them only when Ni moves to Built);
    - **v0.10.9**: Rh: "Mustard, T. J. L.; Wender, P. A.; Cheong, P. H.-Y. *ACS Catal.* **2015**, *5*,
      1758–1763, DOI: [`10.1021/cs501828e`](https://doi.org/10.1021/cs501828e)" (Crossref checked 2026-12-05:
      authors, journal, 5, 1758–1763, 2015). The line names the catalyst family and the paper only.
    - Directly after the `v0.11.0` bullet, ONE unversioned Planned bullet reading "TS-finding tools from the
      sister project Eta-TSOpt; eta imports them when ready." No nMAP, `Eta_Scripts` or thesis reference in it.
    - If any copied line at `d3df4ca` lacks a DOI, stop and report; never invent one.
- **Replan 1 (mission R19–R21, 2026-12-05):**
  - **The scope change.** v0.10.2 was planned with no `src/` change except the version; slice 04 added one
    (~10 lines in `orchestrator/ts_ensemble.py`: a seeds-only TS ensemble builds no relabelling table, so it
    cannot fail `dedup_capped`), at TJ's request (Q-H1 B, 2026-12-05). Rename slice 04's `[Unreleased]`
    heading to `[0.10.2] - <date>`, keeping its Fixed and Changed lines word for word, and say the same in
    one sentence of the release summary. The README states it where it describes v0.10.2 (the Features or
    Case studies text, and the Built Roadmap line's description, not its citations: gate 1 still cites only
    the two papers). Nowhere may v0.10.2 be described as "no `src/` change".
  - **SOURCES.md:83** reads "Every row of `case.yaml` is `unconfirmed` until the person's transcription
    review.", stale since `cc38982`. Replace it with the confirmed state as `case.yaml` records it (E1,
    2026-12-05), derived from the file, never from memory.
  - **Known issues** also gain: the broader automorphism fix (heavy-atom-only permutations for large non-metal
    graphs, which a sampled ensemble of a 100+-atom TS would still need) is planned for v0.11.0.
  - **Two polish notes, not fixed here** (`tests/e2e/case_ts_review.py` and its test are outside this slice's
    touches): `case_ts_review.py` gives no distances or `start_vs_end` for a failed TS unit although the store
    holds its geometry; its `not_run` branch has no test. Record both in the slice 03 proof as notes for the
    lead (v0.11.0 polish list); change no file for them.
- **No heavy re-run (L-6, lead ruling 3):** per the v0.10.1 slice 07 precedent, the acceptance run is slice
  02's (skips = 0 in its record). This slice reads the E2E skips from that record and runs only CPU suites.
- **R17 release files:** 0.10.2 in `pyproject.toml`, `src/eta_rxncat/__init__.py` and `uv.lock` (edit the
  version line; never a bare `uv sync`, never a syncing `uv run`); CHANGELOG `[0.10.2]` with Known issues:
  the GFN2 TS outcome (expected vs actual, R22; L-8), σ provisional on the TSs, the TS5RR proton move, and G-2's
  product gap with M-1's wording ("record, never exclude, a bond change within the TS's declared active set
  (case: nhc-michael-wang2020 TS5RR, H86 O69→N85); the NHC E2E is its regression"); README pitch/Features and
  a "Case studies" entry for the NHC tutorial; DISCREPANCIES rows marked; the verdict block with suite counts.
- **The Roadmap citation gates (TJ 12-04; lead ruling 5), verbatim as acceptance:**
  1. v0.10.2 moves Planned → Built, citing "Wang, Y.; Qu, L.-B.; Wei, D.; Lan, Y. *J. Org. Chem.* **2020**,
     *85*, 8437–8446, DOI: [`10.1021/acs.joc.0c00769`](https://doi.org/10.1021/acs.joc.0c00769)" and "Fu,
     Z.; Jiang, K.; Zhu, T.; Torres, J.; Chi, Y. R. *Angew. Chem. Int. Ed.* **2014**, *53*, 6506–6510, DOI:
     [`10.1002/anie.201402620`](https://doi.org/10.1002/anie.201402620)", and nothing else;
  2. Yu et al., JPCA 2025 gets a new **Planned** line, versioned **v0.10.7** (Q-O1): a possible second NHC case (an ion-cluster TS with
     charged follow-on steps), after v0.10.4 lands charged species (Q-E6 B). Copy its citation from the
     README's current Planned v0.10.2 line at `d3df4ca`; never re-type it from memory; if that line has no
     DOI, stop and report;
  3. the v0.10.1 Built line gains "Falcone, B. N.; Grayson, M. N. *Org. Biomol. Chem.* **2021**, *19*,
     3656–3664, DOI: [`10.1039/d0ob02458a`](https://doi.org/10.1039/d0ob02458a)";
  4. README `### References` holds Wang 2020 and Fu…Chi 2014 (slice 01 added them; verify);
  5. `tests/unit/test_references.py` is green **after** the design export (it scans the exported docs); the
     README Roadmap diff is quoted in PROOF.
- **R18 design export:** `python3 tools/publish_scrub.py export` of the archived Draft_PRD and RedTeam_Report
  (paths and sha256s in the mission NOTES.md) into `docs/prd/v0.10.2/design/`, one call per file; sweep the
  exported copies for `\.pdf\b` and replace each hit with its citation (lead ruling M-6); record the count;
  scrub gate exit 0. Reading the archive goes through the export tool only (seats' direct reads of
  `spec/archive/` are denied).
- **Seat rules (every slice; mission §5 Slice rules SR-1…SR-7 are normative):**
  - **SR-1 Publish:** `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise without a
    lead ruling; placeholders in proofs; no queue ids, seat addresses or home paths in commits.
  - **SR-2 Heavy runs:** none. The full CPU suites go through the host line with `--ram-mb 4096` (6 GiB floor),
    no `--gpu`; exit 75 or 3 means re-submit, never a verdict (3 also wakes the lead).
  - **SR-3 Candidates:** never read `spec/archive/` or `tests/candidate_outputs/`; never promote.
  - **SR-4 Lessons:** doc claims derived from records; `uv run --no-sync`.
  - **SR-5 Process:** as slice 01 (index first; updater once; named-file staging, never
    `tests/test_hacf_readme.py` or `docs/ROADMAP.md`; the two footer lines; no `--no-verify` / `--amend`; no
    push or tag).
  - **SR-6 Citations:** Grimme 2012 on every ΔG; verified DOIs only.
  - **SR-7 Clean room:** never open Eta_Scripts or nMAP.

## 1. The Confidence Mandate

**Score: 9/10.** The verdict is file work plus CPU suites, on the v0.10.1 slice 07 pattern. Every Roadmap
citation is copied from lines the README already holds (the Rh DOI re-checked in Crossref at resolve).
Residual: the copies must be exact; the slice stops if a copied line lacks a DOI.

## Mini-requirements

1. 0.10.2 in the three version files; CHANGELOG `[0.10.2]` with the five Known issues (the GFN2 one as
   expected vs actual, R22), slice 04's Fixed and Changed lines kept word for word (the scope change) and the
   Phase 3 block (TJ's words, three confirmations, page doc v4, promotion A, `048cffb`, 2026-12-05).
2. README Case studies entry, the scope-change sentence, the five Roadmap citation gates and R22's Planned
   order (v0.10.3 Ru … v0.10.9 Rh, then the one Eta-TSOpt line after v0.11.0), citations copied.
3. DISCREPANCIES marked; SOURCES.md:83 states the confirmed state; the two polish notes in the proof.
4. The tutorial: "The GFN2 plan" states the actuals; `K4` is labelled a ΔΔG‡ with UMA's quasi-RRHO correction
   (Grimme 2012); no G labelled ΔE.
5. Design export with the `.pdf` sweep count; scrub exit 0.
6. CPU suites green; the E2E skips read from slice 02's record; the verdict block.

## 3. Implementation Plan (Task List)

- [x] Index; read TJ's Phase 3 record (R22), slice 02's record and proof `01-execute.md`.
- [x] Version files; CHANGELOG (Known issues, Phase 3 block); README (Case studies, Roadmap gates and order,
      References check); tutorial (GFN2 plan, K4, ΔE grep).
- [x] DISCREPANCIES; SOURCES.md:83; design export and sweep.
- [x] `test_references`; CPU suites through the host line; verdict block; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** run a heavy E2E or any engine (L-6).
- **DO NOT** cite a paper on the v0.10.2 Built line that the release did not use; do not drop Yu 2025.
- **DO NOT** write "UMA reproduces the paper's sign", "as the paper does" or "close to".
- **DO NOT** re-type a Roadmap citation, add one the README does not already hold, or narrow a Planned line's
  citations (that happens when it moves to Built); no nMAP, `Eta_Scripts` or thesis reference in the
  Eta-TSOpt line.
- **DO NOT** gate on, or call "expected", the GFN2 outcome: it is reported, expected vs actual (L-8).
- **DO NOT** read `spec/archive/` except through `publish_scrub.py export`; never read `tests/candidate_outputs/`.
- **DO NOT** push, tag or promote.

## Proof contract

- [ ] Version diff and CHANGELOG `[0.10.2]` block, with the Phase 3 record (requirement 1).
- [ ] The README Roadmap diff, quoted, with each copied citation's source line at `d3df4ca` (requirement 2).
- [ ] DISCREPANCIES diff, the SOURCES.md diff and the two polish notes (requirement 3).
- [ ] The tutorial diff and the ΔE grep hits with their rulings (requirement 4).
- [ ] Export commands, the `.pdf` hit count and the scrub exit (requirement 5).
- [ ] Suite commands, `job run` lines, exits and counts; the record's E2E skips (requirement 6).

## Source material

- Mission §5 R17–R18, R21–R22, Finding dispositions, Slice rules; slice 02's `proof/01-execute.md` and
  `proof/04-qa.md`; `missions/release-0.10.1/slices/07-verdict/SPEC.md`
  (the precedent); README at `d3df4ca`; `docs/prd/v0.10.2/ACCEPTANCE_RESULT.json`; the mission NOTES.md archive
  paths.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.2.2 (audited; it depends on OPR.0.10.2.4). External: TJ's Phase 3 answer.
