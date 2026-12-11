---
id: OPR.0.10.5.7
slice: 07-verdict
mission: release-0.10.5
status: active
stage: wip
verified: "2026-12-10 against scaffold (hyper_scope slice create)"
created: "2026-12-10"
intent: "After TJ's Phase 3 answer, set version 0.10.5, write the CHANGELOG with expected vs actual per slice (the Q-K4 metal-bond move to v0.10.7, the single-atom optimiser backlog, the 162/181 mirror coverage gap, the dedup shares as measured), move v0.10.5 to Built in the README with verified citations, export the design documents, and hand back for the push gated on TJ's approval of ADR-0102..0106."
depends_on: [OPR.0.10.5.1, OPR.0.10.5.2, OPR.0.10.5.3, OPR.0.10.5.4, OPR.0.10.5.5, OPR.0.10.5.6]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_scaffold
parent: null
hacf_touches: [pyproject.toml, src/eta_rxncat/__init__.py, uv.lock, README.md, CHANGELOG.md, "docs/prd/v0.10.5/**", docs/tutorials/charged-sn2.md, tests/e2e/data/cases/sn2-cl-identity-parthiban2001/SOURCES.md, tests/unit/test_dump_stability.py, tests/unit/test_package.py]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0102, ADR-0103, ADR-0104, ADR-0105, ADR-0106]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Verdict: version 0.10.5, CHANGELOG (with the Q-K4 move), README status and Roadmap, design export

`depends_on`: slices 01–06 (OPR.0.10.5.1 … OPR.0.10.5.6). Node: `eta_rxncat_scaffold`. CPU only; no engine and no
replay.

## Intent

Close v0.10.5 after TJ's Phase 3 answer:
- set the version to 0.10.5;
- write the CHANGELOG with every expected vs actual, including TJ's Q-K4 move;
- move v0.10.5 from Planned to Built in the README, with verified citations;
- add the backlog lines TJ marked;
- export the design documents;
- run the suites and hand back for the push.

**Gate before starting:**
- TJ's Phase 3 answer exists for slice 03's batch (the S_N2 candidates and the Q-C8 TS table).
- Also any TJ page items the earlier slices raised: a raised noise band (slice 02, R-4), CX₃ merge changes (slice
  05), hard-case findings (slice 05), the pre-filter floor and shares (slice 06).
- Any promotion has been copied by the operator and committed by the lead (SR-3).

**The push gate is TJ's approval of ADR-0102, ADR-0103, ADR-0104, ADR-0105 and ADR-0106.**
- This slice does not wait on them. It states each one's state (PROPOSED or CANON, read from `lore/MAP.md` at the
  commit) in the hand-back.
- **Red team (its §5.7–§5.12 analysis):** the verdict must not cite an unapproved node as built. The CHANGELOG and the
  README name each ADR with the state it has at this slice's commit, never as CANON ahead of TJ.

### Version (as v0.10.4's verdict)

- `pyproject.toml`, `src/eta_rxncat/__init__.py` and `uv.lock` move to 0.10.5. In `uv.lock`, only the project's own
  version line changes (SR-5: no new dependency).
- `tests/unit/test_package.py` asserts the version.

### CHANGELOG `[0.10.5]`

One entry per slice, with expected vs actual, each value derived from that slice's proof and records (SR-4), never
from this spec:
- **01:** charged closed-shell runs. Each refusal with its closed code (`open_shell_run_not_supported_v0105`,
  `level_engine_neutral_only`, `charged_ts_sampling_not_supported_v0105`,
  `charged_graph_sampling_not_supported_v0105`, `graph_key_charge_conflict`, bind-time
  `charged_run_not_supported_v070`). `charged_run_not_supported_v080` is still readable but no longer raised.
  `seed:no_anchor` falls through. Neutral plans are byte-unchanged.
- **02:** G-E, opt-in, in its own module. `prfo.py` is unchanged. The values 0.85 / 0.70 / 0.02 come from TJ's mark,
  12-10 ~03:50Z. Give the noise band's re-measure and TJ's ruling if it was raised. State that the values are a
  regression guard and the energy check is the independent test (advisor note).
- **03:** the S_N2.
  - UMA ΔE‡_cent(cpx → ts) against 13.61 kcal/mol, with sign and deviation, citing Parthiban, de Oliveira & Martin,
    *J. Phys. Chem. A* 2001, 105, 895–904, doi 10.1021/jp0031000.
  - GFN2 is report-only.
  - Any ΔG cites Grimme, *Chem. Eur. J.* 2012, 18, 9955–9964, doi 10.1002/chem.201200497.
  - TJ's Phase 3 verdict on the TS.
- **04:** the mirror check on the pairing. Give the replay result, and **the coverage gap stated: 162 of 181 stored
  entries** (13 have no store, 6 are `perceived_graph` and out of scope; TJ's mark-page note 12-10 ~03:50Z).
  `PairingError` is now a recorded outcome.
- **05:** the hard-case verdicts, with any CANON-vs-chemistry finding and TJ's ruling. The CX₃ rule (TJ Q-K5 B,
  against the recommendation, with the risk the ADR records). Bondi, *J. Phys. Chem.* 1964, 68, 441–451, doi
  10.1021/j100785a001. The CX₃ replay's result. The import ban.
- **06:** the pre-filter at 0.061 and the profile.
  - **The shares per case before → after, against 10 %, stated plainly** (TJ Q-K2: reported as measured, never
    tuned; NHC and CPA above 10 % is a stated result, not a failure).
  - The speedup, or "null".
- **Every stop-and-report** of the version, and how TJ or the lead ruled (cite by date and time, never by queue id:
  SR-1).

**Known issues / moved (each a line):**
- **TJ Q-K4 "A: with Pd v0.10.7 (Rec)"** (12-10 ~04:20–04:40Z): the labile metal-bond declaration moves to v0.10.7,
  with Pd.
  - `[0.10.3]`'s Known issue said "planned with charged-species support, v0.10.5". The `[0.10.5]` section states
    the move. The released `[0.10.3]` text is not rewritten.
- `[0.10.3]`'s Known issue on the signed reaction vector for breaking bonds is answered by G-E (built, opt-in). Say
  so in `[0.10.5]`.
- Still refused at bind: open-shell runs, charged sampled TSs, charged graph-species sampling and charged
  enumeration (the run-time refusal).
- `perceived_graph` species keep mirror g = 1 (a known limit, ADR-0104).
- G-E's weighting for three-centre steps (Ni) is decided at Ni's planning. The remaining difference to TJ's 12-08
  rule (one global cutoff with per-TS overrides; dropping the two-sided rule) is for v0.11.0 (mission R-2).
- **Backlog (TJ's mark-page note, 12-10 ~03:50Z):** skip the optimiser for a single-atom species. A lone `[Cl-]`
  fails geomeTRIC, while its Hessian, modes and thermo run (PM-C1). That is why the S_N2 case has no separated
  reactants.
- **Known issue (mission R-12, lead ruling 12-10 12:05Z): the face descriptor near the perception cutoff.**
  - `forming_bond_configuration` (`conformers/ts_sampler.py`) reads the TS's own perceived graph. A breaking partner
    inside the cutoff (the GFN2 S_N2 `ts`, C–Cl 2.211 Å < 2.23 Å) becomes a collinear "other", so the TS is refused
    `seed:face_undetermined` although its saddle is right. Give slice 03's recorded numbers and TJ's Phase 3 verdict.
  - The candidate fixes, not built in v0.10.5: exclude a declared breaking-bond partner from the "others", or use
    the template start graph.
  - **TJ's conditions (Phase 3, 12-10, "G: A"; mission R-13):** the CHANGELOG calls it a **defect** that removed
    the report-only GFN2 number; the fix is a **committed v0.10.6 item**, with the GFN2 barrier re-run then; the
    promoted GFN2 fixture records the refusal and is expected to fail once the fix lands (a new Phase 3 review).
  - **For v0.10.6 (Ir) planning:** a form/break TS with a declared bond near a cutoff may hit it.
  - Add it as a backlog line beside the single-atom optimiser skip (README Roadmap), with no citation.

### README

- The status section names v0.10.5.
- **Features:** a `### Charged species, G-E and dedup follow-ups (v0.10.5)` section, written in the same style as
  v0.10.4's, with every claim derived from the records.
- **Roadmap:**
  - Move the v0.10.5 bullet from "Planned, not yet built" to "Built" (TJ 12-04: citations move with items).
  - Rewrite it to what was built:
    - each Planned line that shipped becomes its built form;
    - the "energy and rotational-constant pre-filter" line becomes the moments-only filter (energy is never a
      skip), with the measured shares;
    - the "runtime scaling" line becomes the measured shares.
  - It keeps Vásquez-Pérez 2026 and adds Parthiban 2001, Grimme 2012 (where a ΔG is named) and Bondi 1964.
  - The v0.10.7 Pd bullet gains "the labile metal-bond declaration (moved from v0.10.5, TJ Q-K4 A)", with no new
    citation.
  - Add the single-atom optimiser skip as a backlog line, with no citation.
- **Citations: verified DOIs only.** Parthiban 2001, Grimme 2012 and Bondi 1964 were verified at Crossref at the
  compile. Every paper relied on is in README References, where slices 03 and 05 add theirs. Check that they are
  there rather than adding them twice. `tests/unit/test_references.py` green.
- `docs/ROADMAP.md` is **untracked** in the main checkout. Do not create, stage or commit it without the lead's
  ruling; say in the proof which you did.

### Tutorials and SOURCES

- `docs/tutorials/charged-sn2.md` (slice 03): fill any value that waited on TJ's Phase 3 answer from the promoted
  records. Re-cite Parthiban 2001 and Grimme 2012 (SR-6). Its offline test stays green.
- `tests/e2e/data/cases/sn2-cl-identity-parthiban2001/SOURCES.md`: only if TJ's answer changes what it records.

### DISCREPANCIES and counts

- If any slice opened `docs/prd/v0.10.5/DISCREPANCIES.md`, mark each row a slice audit satisfied (as v0.10.4's
  verdict did). Otherwise state that none was opened.
- After a promotion commit, run `tests/unit/test_dump_stability.py`. If the promotion added committed
  `plan.json`/`run_data.json`/`scheduler_run.json`/`summary.json` files, update `COUNTS` to the new committed totals,
  naming each increment by file. That is the only pin this slice moves.

### Design export

- Export the design documents to `docs/prd/v0.10.5/` as v0.10.4's verdict did (`docs/prd/v0.10.4/design/`), and
  scrub them.
- **The source is the planning copy**, `<planning>/v0.10.5-charged/Draft_PRD.md` and `RedTeam_Report.md`, never
  `spec/archive/` (SR-3). Verify both by sha256 against the mission SPEC's recorded shas (`35ef3343…805a`,
  `3b628032…9849`) before copying. A mismatch is a stop.

**Lore:** none new. The five PROPOSED ADRs are the push gate. Seats never approve.

## 1. The Confidence Mandate

**Score: 9/10.**

The slice writes measured results under a pattern that has shipped four times (the v0.10.1–v0.10.4 verdicts).
Resolve read v0.10.4's verdict slice, the README Roadmap (the v0.10.5 lines and the v0.10.7 bullet), the CHANGELOG's
`[0.10.3]` Known issues, and the version files, all at the compile base.

Residual: TJ's Phase 3 answer and the ADR approvals can change what is promoted and what the CHANGELOG states. The
slice reads them from the tree and `lore/MAP.md` at its commit.

## Mini-requirements

1. The version is 0.10.5 in all three files, and `test_package.py` is green.
2. CHANGELOG `[0.10.5]`: expected vs actual per slice; the Q-K4 move; the known issues (with R-12's face
   descriptor at the cutoff, named a defect with its committed v0.10.6 fix, R-13); the single-atom and face-descriptor backlog lines; the 162/181 coverage gap; the shares as measured; each ADR's state at the commit.
3. README: status, the Features section, and v0.10.5 moved to Built with verified citations. The Pd bullet gains
   the metal-bond declaration. The backlog line. `test_references.py` green.
4. The tutorial values and citations. DISCREPANCIES marked. `COUNTS` updated only for promoted files.
5. The design export from the sha-verified planning copy. Suites green. Scrub 0.

## 3. Implementation Plan (Task List)

- [x] Run `hyper_codegraph.py index`. Set progress to `executing`. Confirm TJ's Phase 3 answer and the promotion
  commit (by sha). Read each ADR's state from `lore/MAP.md`.
- [x] Version files; CHANGELOG; README; tutorial; DISCREPANCIES; COUNTS.
- [x] Design export (sha check first); scrub; suites through the line; commit named files; updater once. Hand back
  with the five ADR states.

## 4. The Negative Space (Constraints)

- **DO NOT** change src behaviour, a plan, a gate, a tolerance or a per-TS value.
- **DO NOT** add a citation that is not a verified DOI, or cite an ADR as CANON that is PROPOSED.
- **DO NOT** rewrite a released CHANGELOG section.
- **DO NOT** promote, push or tag.
- **DO NOT** stage `tests/test_hacf_readme.py`, or `docs/ROADMAP.md` without the lead's ruling.
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/` (verify promoted files by blob sha). Never open
  Eta_Scripts/nMAP.

## Proof contract

- [x] The version diff and the CHANGELOG section.
- [x] The README diff, showing the v0.10.5 bullet moved with its citations, the Pd line, the backlog line and the
  Features section. `test_references.py` result.
- [x] Tutorial values with their record sources (file + field).
- [x] DISCREPANCIES marks (or "none opened"); the COUNTS change, if any, with each file named.
- [x] The design export's two sha256s against the mission SPEC.
- [x] ruff check, the ruff format oracle, mypy, full pytest and the scrub, each with its command and exit.
- [x] The five ADR states at hand-back.

## Source material

- The mission SPEC (§3, §5 R-2, R-9, R-10, the TJ table, the lore table, §8 row 07). Slices 01–06's proofs and
  records. v0.10.4's verdict slice (`missions/release-0.10.4/slices/07-verdict/SPEC.md`) as the pattern.
- `CHANGELOG.md` `[0.10.3]` Known issues (the metal bond rule; the signed reaction vector). `README.md` §Roadmap (the
  v0.10.5 lines; the v0.10.7 bullet).
- `<planning>/v0.10.5-charged/{Draft_PRD,RedTeam_Report}.md` (the design export's source, sha-checked).

## Intent visual

N/A (non-visual slice).

## Slice rules

SR-1…SR-8 as in the mission SPEC §5 "Slice rules", verbatim. No heavy run.

## Status

- compiled

## Dependencies

- OPR.0.10.5.1 … OPR.0.10.5.6, and through slice 03, TJ's Phase 3 answer.
