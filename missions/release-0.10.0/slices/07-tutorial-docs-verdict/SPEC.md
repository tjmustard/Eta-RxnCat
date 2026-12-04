---
id: OPR.0.10.0.7
slice: 07-tutorial-docs-verdict
mission: release-0.10.0
status: active
stage: wip
verified: "2026-12-03 against scaffold (hyper_scope slice create)"
created: "2026-12-03"
intent: "After TJ's Phase 3 answer, write the openconf tutorial and its GFN2 E2E, the citations, version 0.10.0, CHANGELOG Breaking, README Known issues and the CREST roadmap line, the DISCREPANCIES and the scrubbed design export, and close on a verdict."
depends_on: [OPR.0.10.0.6, OPR.0.10.0.12]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: audit_failed
node_id: null
parent: null
hacf_touches: ["docs/**", README.md, CHANGELOG.md, pyproject.toml, uv.lock, src/eta_rxncat/__init__.py, "tests/e2e/**", tests/unit/test_references.py, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Tutorial, citations, docs and the v0.10.0 verdict

## Intent

After TJ's Phase 3 answer, write the openconf tutorial and its verbatim-block E2E on GFN2, add the
release's citations, set version 0.10.0, write the CHANGELOG (with its **Breaking** section) and README
(features, Known issues, References, the v0.11.0 option C and CREST roadmap lines), mark the
DISCREPANCIES, export the
scrubbed design documents, and close the release on a verdict from real check runs (mission R19, R20,
R21; G6; TJ Q-N2 B, Q-T1b A, Q-T2 B, Q-R2; red-team L-b, L-c, L-d). **Widened by replan 6** (mission
R33, R34; G10; TJ CREST Q1 A, Q6 A): the CREST citations, a CREST section in the tutorial, CHANGELOG
`Added`, the README feature and the rewritten CREST roadmap line, and pinned-bounds recorded as dropped
(DV-05).

Context the builder needs:
- **Gate (refuse to start otherwise):** TJ's Phase 3 answer to slice 06's row, **including slice 12's
  appended CREST blocks** (replan 6 order: 06 → 10 → 11 → 12 → TJ Phase 3 → 07), recorded verbatim in
  the proof. If TJ held or rejected anything, stop and tell the lead. Tutorial prose may be drafted
  while slices 05–06 and 12 run (R20, R34); nothing is committed before the gate.
- **CREST citations (R33, replan 6):** CREST as software: github.com/crest-lab/crest, v3.0.2, commit
  `af7eb99`, LGPL-3.0-or-later. Pracht, P.; Bohle, F.; Grimme, S. *Phys. Chem. Chem. Phys.* **2020**,
  *22*, 7169–7192, DOI `10.1039/C9CP06869D`. Pracht, P.; Grimme, S.; Bannwarth, C.; Bohle, F.; Ehlert,
  S.; Feldmann, G.; Gorges, J.; Müller, M.; Neudecker, T.; Plett, C.; Spicher, S.; Steinbach, P.;
  Wesołowski, P. A.; Zeller, F. *J. Chem. Phys.* **2024**, *160*, 114110, DOI `10.1063/5.0197592` (the
  binary's primary citation). Re-verify both on Crossref before commit. Both in README `### References`,
  re-cited in the tutorial's CREST section and in the CREST E2E docs (slices 10–12's test docstrings or
  README notes; SR-6). GFN-FF and GFN2-xTB are cited only if the tutorial names them as methods, with
  DOIs verified first.
- **Tutorial CREST section (R34):** in `docs/tutorials/openconf-conformers.md`: provisioning (the asset
  `crest-gnu-12-ubuntu-latest.tar.xz`, its sha256 `8e5bd18b…554d` in full, `ETA_RXNCAT_CREST`);
  `sampler: crest` and `crest_method`; the runtime knobs (threads, timeout, memory cap) and that they are
  not keyed; why the cache exists (a stochastic search, replayed from the store); the approximate
  freeze and that eta places, resets and checks every conformer; slice 12's measured result (from its
  acceptance rows); the loose-pucker finding with TJ's decision to keep his frozen-atom definition (TJ
  CREST Q2 A). Its CREST block shows slice 12's recorded result and is marked **not run by the tutorial
  E2E** (UMA-only), like the Cu minimum.
- **Citations (R19, SR-6):** openconf as software: Wagen, C. openconf (Rowan), version 0.0.21,
  github.com/rowansci/openconf, commit `fdc1af5`, MIT; no paper. Guba, Meyder, Rarey, Hert, *J. Chem.
  Inf. Model.* **2016**, *56*, 1–5, DOI `10.1021/acs.jcim.5b00522`. Halgren, *J. Comput. Chem.* **1999**,
  *20*, 720–729, DOI `10.1002/(SICI)1096-987X(199905)20:7<720::AID-JCC7>3.0.CO;2-X`. Re-cited in the
  tutorial: Riniker & Landrum 2015, Halgren 1996, Rappé 1992, Cheong & Houk 2004 (DOIs taken from README
  References and verified). The Cu TS cites no paper (its SOURCES says why). Any ΔG, ΔG‡ or ΔΔG‡ cites
  Grimme 2012, DOI 10.1002/chem.201200497. Every DOI verified on Crossref before commit; never invent
  one; no PDFs. All in README `### References`; `tests/unit/test_references.py` green.
- **Tutorial (R20):** `docs/tutorials/openconf-conformers.md`, GFN2, small `openconf_max_out`. Covers:
  the openconf default and `sampler: etkdg`; the recorded ETKDG fallback (organic only; metal inputs
  fail clearly, T7); frozen atoms in TJ's definition (Q-O5), worked on proline_N, declaring only atoms
  a source names and saying proline's acid O/H are already in `N_Anti_12`'s `constrained_core` (L-d);
  frozen atoms held in sampling and pre-/graft relaxation, never in P-RFO (L-c); a metal species with
  `identity: perceived_graph`; the Cu TS and the Cu minimum; limits: FF energies select openconf's
  output but are never reported or used; the `diene_v1` torsion supplement, why it exists (PM10) and
  what it does not cover (mission R5a); proline_N's result as measured (from
  the acceptance record). An E2E runs its GFN2 blocks verbatim through the SR-2 line (`--ram-mb
  4096`; mission R20, SR-2). The Cu minimum is UMA-only (R14b): the tutorial shows its command and slice
  05's recorded result, and that block is marked not run by the E2E.
- **Version:** 0.10.0 in every place the repository pins it (re-derive from the version tests), lock
  updated with `uv lock` per SR-5's allowed sync rules (ask the lead if a re-lock is needed).
- **CHANGELOG `[0.10.0]` (R21):** **Breaking** (opened by slice 01): Python 3.11 dropped; default
  conformer search changed to openconf (minima and TS ensembles); results differ from v0.9.0, including
  TS ensembles shrinking to 1–5 members per template and every selectivity moving (Q-T2 B). Notes:
  the s-cis finding as the explanation (openconf's torsion rule `crystalff_205` allowed that rotor only
  180°; the cause was that rule, not energy: s-cis sits 1.31 kcal/mol above s-trans under MMFF; PM10)
  and the default `diene_v1` supplement that restores it (TJ Q-T1b A). No "s-cis lost" Known issue for
  dienes the supplement covers. Added/changed per slice; TJ decisions by id; the Phase 3 answer; Known
  issues. Every claim cites its test or record. **Replan 6:** `Added`: CREST 3.0.2 as an opt-in TS
  sampler (`sampler: crest`), not Breaking because the default is unchanged (TJ CREST Q1 A). Notes:
  pinned-bounds ETKDG dropped, from v0.10.0 and from the v0.10.2 slot (TJ CREST Q6 A).
- **README (R21):** features for v0.10.0 (openconf default, `sampler_used`, frozen atoms and
  `selectivity_atoms`, `identity: perceived_graph`, the tutorial, and the opt-in CREST TS sampler,
  replan 6); Known issues (what `diene_v1` does
  NOT cover, from slice 02's coverage audit and mission R5a, with R16b's row; proline_N as measured); References (R19).
  Under `## 🧭 Roadmap` → "Planned, not yet built", two lines after the whole v0.10.x family list
  (v0.10.1–v0.10.6) and before v1.0.0 (TJ Q-C1 A, "v0.11.0, before CREST"):
  - **v0.11.0**: TS validation with human verdicts (option C; TJ Q-P4, Q-C1…Q-C8). An automatic first
    pass checks each TS's geometry, its one imaginary mode and what that mode moves, and its
    bond-distance changes. TJ confirms or rejects on a review page or by the CLI, and TJ's verdict
    wins, with both recorded. One reaction step per case. Confirmed TSs set that case's rules (an
    envelope from verdicts), which are advisory until 3 are confirmed and then gate, with a human
    override. The global gate stays. Screening TSs are reviewed when flagged, plus a 5% sample.
    v0.10.0's Phase 3 page already carries a confirm/reject line per gated TS (Q-C8).
  - **CREST (replan 6, R34):** "CREST opt-in TS sampler in v0.10.0; CREST as a general fallback for all
    molecules (TJ Q-R2) in a later release". It replaces the old "v0.12.0, CREST as a future fallback
    release" line; no README or CHANGELOG text names v0.12.0 as CREST's release.
- **DISCREPANCIES:** mark each DV row of `docs/prd/v0.10.0/DISCREPANCIES.md` (DV-01…DV-05 and any later
  row) with its resolution and resolving slice. DV-05 (replan 6): pinned-bounds dropped by TJ CREST Q6 A.
- **Design export (R21):** the scrubbed export of the Draft_PRD and both red-team reports (rev 0 and
  the rev 1 delta), and of replan 6's Draft_PRD and RedTeam_Report, to `docs/prd/v0.10.0/design/`, as
  v0.9.0's slice 07 did. The archived source paths are in the mission NOTES (the lead names them); the
  export is the one sanctioned read of those five files (mission R21); nothing else in `spec/archive/` is
  read.
  Confirm the exported files contain no bare `<seat>`/`<home>`/`<queue-item>`; if they do, stop and ask
  the lead; do not patch the tool here.
- **Verdict:** ruff check, the format oracle, mypy, pytest exit 0, the tutorial E2E green, scrub exit 0
  (G6). Counts go into `ACCEPTANCE_RESULT.json` through its generator (never hand-edited), fail-closed.
- **Seat rules (mission §5 SR-1…SR-7 are normative):**
  - **SR-1 Publish:** `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise
    without a lead ruling; proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>`; commit messages
    carry no queue ids, seat addresses or home paths.
  - **SR-2 Heavy:** heavy work only through `hacf-host.py job run --job <name> --rig eta-rxncat-hacf
    --ram-mb <N> -- bash -c '<host check> && timeout <s> <command>'`; GFN2 `--ram-mb 4096` inside
    `systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0`; CPU suites `--ram-mb 4096`; UMA
    `--ram-mb 6144` (8 GiB admission floor), `device: cuda`; no `--gpu` flag (M-e); host check first,
    blocking; exit 75 = resubmit; cap kill or timeout = stop-and-report; `TMPDIR` on disk;
    `ETA_RXNCAT_XTB` set (else the xtb E2E silently skips); `PYTHONFAULTHANDLER=1` for UMA; 60% weekly
    ceiling: pause at a slice boundary, reported.
  - **SR-3 Candidates:** never read `spec/archive/` or `tests/candidate_outputs/`; only TJ promotes.
  - **SR-4 Determinism:** seed ≥ 1 under openconf, `num_threads=1`, RNG restored; doc claims derived
    from records; unit-suffixed keys.
  - **SR-5 Process:** main checkout `uv run --no-sync`; worktrees `PYTHONPATH=<wt>/src` with the main
    `.venv` python; Task 1 index; updater `--from-diff <start> --apply` once after the commit
    (re-index first); format oracle with `--extend-exclude spec/archive --extend-exclude spec/process`;
    Write/Edit; literal `rm -f`; stage named files; no push, tag or promote; never touch older missions
    or `PRDs/`; no new dependency; machine git identity, the two footer lines, no co-author trailer,
    never `--no-verify`; ledger description ≤ 2000 chars.
  - **SR-6 Citations:** as above; openconf cited as software (repo + version + commit).
  - **SR-7 Clean room:** never open Eta_Scripts or nMap; geomeTRIC a black box.

## 1. The Confidence Mandate

**Score: 9/10.** Docs and verdict over finished records; the references test and scrub gate exist.
Residual risks:
1. The GFN2 tutorial E2E's wall with the Cu TS block (it runs through the SR-2 line).
2. TJ's Phase 3 answer may hold items, which stops the slice.

## Mini-requirements

1. TJ's Phase 3 answer recorded verbatim; nothing held, or the slice stopped.
2. Tutorial covers every R20 item; its E2E runs the blocks verbatim on GFN2 and is green.
3. R19 citations in README References, re-cited in the tutorial, DOIs Crossref-verified;
   `test_references` green.
4. Version 0.10.0 everywhere it is pinned; version tests green.
5. CHANGELOG `[0.10.0]` Breaking lists the four R21 items with TS-ensemble shrinkage; Known issues cited.
6. README features, Known issues, References, and the v0.11.0 (option C) and CREST (R34 wording)
   roadmap lines present, in that order after the v0.10.x list.
7. DISCREPANCIES marked (DV-01…DV-05); five design files in `docs/prd/v0.10.0/design/`, no bare
   placeholders.
8. Verdict generated fail-closed from real runs; every required check exits 0; scrub exit 0.
9. (Replan 6) Both Pracht DOIs in README References, Crossref re-verified, re-cited in the tutorial and
   the CREST E2E docs; the tutorial's CREST section covers every R34 item with its block marked not run;
   CHANGELOG `Added` names the opt-in sampler and the notes record pinned-bounds dropped.

## 3. Implementation Plan (Task List)

- [x] Task 1: `python3 .agents/scripts/hyper_codegraph.py index` (`index: ok`).
- [x] Record TJ's Phase 3 answer verbatim.
- [x] Verify every R19 DOI on Crossref; README References.
- [x] Write the tutorial and its verbatim-block E2E; run it on GFN2 (SR-2 shape).
- [x] Version bump; CHANGELOG `[0.10.0]`; README sections; DISCREPANCIES.
- [x] Design export (three calls); placeholder check; scrub gate.
- [x] Suite runs; verdict generation through the generator.
- [x] Required checks (ruff check, format oracle, mypy, pytest, `publish_scrub.py`), commit, re-index,
  `hypergraph_updater.py --from-diff <start> --apply` once.

## 4. The Negative Space (Constraints)

- **DO NOT** start committing before TJ's Phase 3 answer, or continue if he held anything.
- **DO NOT** promote, push or tag; the v0.10.1 rebase is not this slice.
- **DO NOT** invent a DOI, citation, `selectivity_atoms` or a paper for the Cu TS.
- **DO NOT** report openconf FF energies as results in the tutorial or README.
- **DO NOT** state any number the records do not hold; proline_N is reported as measured.
- **DO NOT** hand-edit `ACCEPTANCE_RESULT.json` or change product code.
- **DO NOT** patch `tools/publish_scrub.py` or read `spec/archive/` beyond the export sources.
- **DO NOT** edit lore; PROPOSED nodes wait for TJ's `/hyper-lore-approve`.

## Proof contract

- [ ] TJ's answer verbatim (requirement 1).
- [ ] Tutorial E2E command, host line, exit and block count (requirement 2).
- [ ] Crossref check per DOI and `test_references` result (requirement 3).
- [ ] Version test results (requirement 4).
- [ ] CHANGELOG and README diffs with citations (requirements 5–6).
- [ ] DISCREPANCIES diff; export files with sha256 and the placeholder check (requirement 7).
- [ ] Suite counts, the generated verdict and every required-check exit (requirement 8).
- [ ] The CREST Crossref checks, the tutorial CREST section and the CHANGELOG/README CREST diffs
      (requirement 9).

## Source material

- Mission `missions/release-0.10.0/SPEC.md` §5 R19–R21, R14b, R16b, R17, T7, SR-1…SR-7, Discrepancies,
  Conflicts (CREST, L-b), §6, §8 G6; TJ Q-O5, Q-N2 B, Q-T1b A, Q-T2 B, Q-R2, Q-P4, Q-C1…Q-C8; PM10.
- `docs/prd/v0.10.0/ACCEPTANCE_RESULT.json`, `docs/prd/v0.10.0/DISCREPANCIES.md`, README, CHANGELOG,
  `tests/e2e/data/openconf_cu/SOURCES.md`, slices 05–06 proofs.
- Replan 6: mission §5 R33, R34, G10; TJ CREST Q1 A, Q2 A, Q6 A; slice 12's proof and acceptance rows;
  `tests/data/crest/SOURCES.md` (slice 10).

## Intent visual

N/A (the tutorial and README are docs; the mission asks for no visual).

## Status

- compiled

## Dependencies

Depends on OPR.0.10.0.6 (06-heavy-t1-t4-reruns-phase3: its Phase 3 row and acceptance rows),
OPR.0.10.0.12 (12-heavy-crest-t5-cu: its CREST blocks appended to that row and its acceptance rows;
replan 6) and TJ's Phase 3 answer to that row.
