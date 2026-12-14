---
id: OPR.0.10.6.5
slice: 05-verdict
mission: release-0.10.6
status: active
stage: wip
verified: "2026-12-13 against scaffold (hyper_scope slice create)"
created: "2026-12-13"
intent: "v0.10.6 closes after the Phase 3 answer: version, CHANGELOG with expected against actual, README and Roadmap with Ir moved to Built, both tutorials current, and the design documents exported."
depends_on: [OPR.0.10.6.4]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_scaffold
parent: null
hacf_touches: [pyproject.toml, uv.lock, src/eta_rxncat/__init__.py, tests/unit/test_package.py, CHANGELOG.md, README.md, docs/tutorials/charged-sn2.md, docs/tutorials/ir-ps-hydrogenation-faiges2021.md, "docs/prd/v0.10.6/**", tests/unit/test_dump_stability.py, src/eta_rxncat/core/ts_models.py, tests/unit/core/test_ts_windows.py, tests/unit/thermo/test_ts_pair_windows.py, docs/case-studies/POLICY.md, docs/licence-inventory.md]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0077, ADR-0099, ADR-0107, ADR-0108, ADR-0109, ADR-0110, ADR-0111]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the verdict: version 0.10.6, CHANGELOG, README and Roadmap, design export

`depends_on`: slice 04 (OPR.0.10.6.4) and TJ's Phase 3 answer. Node: `eta_rxncat_scaffold`; `pyproject.toml` also maps to
`eta_rxncat_cli`, and the marker edits touch `eta_rxncat_core` and `eta_rxncat_thermo`. CPU only: no engine and no replay.

## Intent

Close v0.10.6 once TJ has answered Phase 3: set the version, write down what was expected and what happened, move Ir from Planned to
Built, export the design documents, and hand back for the push.

**Before you start:** TJ has confirmed or rejected each of the six TSs on slice 04's page. If TJ promoted anything, the
operator has copied it and the lead has committed it (SR-3). A rejected TS is a stop.

**The push waits on five ADRs.** TJ approved 0107, 0108 and 0109 on 12-14. ADR-0110 and ADR-0111 go to TJ after slice 04 has run, in the
sitting before the push, so that 0110 isn't approved before L1_R has held. This slice doesn't wait. Read each one's state from
`lore/MAP.md` at your commit, and write that state, never CANON ahead of TJ.

### Version

`pyproject.toml`, `src/eta_rxncat/__init__.py` and `uv.lock` (the project's own line only) move to 0.10.6.
`tests/unit/test_package.py` asserts it.

### CHANGELOG `[0.10.6]`

Expected against actual for each slice. Take every number from that slice's proof and records, never from this spec.
- **01, the face check:** a declared breaking partner no longer counts as a face reference. The warning (R-6): a user plan that sets
  both `expected_face` and breaking bonds can change sign and be refused `face_mismatch_pathway`, and must be
  declared again. No shipped plan does this.
- **02, the dedup filter:** the share of pairs skipped per case, before and after. No merge changed. Cite Mirsky 1960.
- **03, 04, 06 and 07, the Ir case:** V1's value against its window and against +4.248. Then:
  - **Correct our own error, in plain words.** Use this text, or text as plain:
    > During development we called +4.248 kcal/mol the paper's value. It isn't. We derived it by subtracting two electronic
    > energies in the paper's supporting information. The paper's own final figure for this pair is a free-energy difference of 0.9
    > kcal/mol, which lies outside our 2.4 to 4.6 window. The window checks that eta still gives its own earlier result.
  - V1 covers one ligand pair, and its window comes from eta's own values;
  - L1_R was found on UMA three searches in: the first failed, and two from different starts found the same saddle. The shipped start is the
    paper's geometry with one hydrogen moved by a fixed rule. It is checked at 0.40. Its paper geometry has no imaginary mode on UMA, and
    L1_S's has two. Both are exceptions to ADR-0040, by TJ;
  - the Ir structures aren't shipped, because two records give the SI's file different licences. Say how a user gets them: the paper's DOI,
    the two commands and `ETA_RXNCAT_SI_DIR`. Don't say which record is right;
  - V2 and V3 are reported and gate nothing. UMA's sign differs between L1 and L2; that is not a tested gate, and the paper concludes
    S for both ligands. Beside V2 give the paper's 0.1;
  - TJ's visual verdict of 12-13: "All 4 Ir TSs look great. Even L1_R". Then TJ's Phase 3 answer, separately.
- **06, the rule change (ADR-0110), as its own entry:**
  - what was dropped: modes with positive frequencies no longer limit a check value;
  - why: TJ's 12-08 rule, moved into v0.10.6 on 12-13;
  - that no value already set and no stored result changed;
  - what it costs, from the ADR: no limit now says that the reaction mode must stand apart from the others;
  - that scan points are left out by a definition written after their numbers were known, and that TJ kept it with the numbers
    shown.
- **08, the C–H window (ADR-0111):** the forming C–H window now starts at 1.15 Å; it was 1.2. Say why (the paper's L1_R, at 1.2695 Å) and
  what it costs, from the ADR: a geometry with the H almost on the carbon can pass the distance check, so the mode checks must catch it. No
  digest, stage key or stored verdict moved. **The v0.10.0 entry keeps 1.2,** which was right for that release.
- **C–N and C–O windows:** TJ confirmed [1.55, 2.55] Å on 12-14, by approving ADR-0077. The values don't change.
- **07, Ru:** its structures stay public, and `SOURCES.md` now states both licence records. Don't call the conflict settled.
- **04, S_N2:** the GFN2 barrier that v0.10.5 could not give, report-only. The UMA plan's numbers did not move.
- **Known limits:** R-7 (planar centres) and R-8 (the orientation check), both accepted by TJ on 12-13.
- **Next:** a study of a better TS acceptance metric, for v0.10.7. It covers the parts of the 12-08 rule left out of v0.10.6. No result
  of it goes in here.
- Every stop-and-report of this version and how it was settled, cited by date.

### README

- **Status line:** v0.10.6, the Ir case.
- **Features:** a `### Ir case study and fixes (v0.10.6)` section in the style of v0.10.5's. If it gives +4.248, it says
  "derived from the SI's electronic energies" and gives the paper's 0.9 too. It says that the structures aren't shipped and links to the
  tutorial's "Obtaining the SI". It gives the new C–H window and what it costs, in a line. The v0.10.5 section's lines on the GFN2
  refusal and on the moments pre-filter get a short "fixed in v0.10.6" note.
- **Roadmap:** the v0.10.6 bullet moves from Planned to Built with its Faiges 2021 citation (TJ, 12-04: citations move with the
  item). Borràs 2015 was considered and not used, so it leaves the bullet.
- **Backlog:** the face-descriptor line and the pre-filter line go, because both are built. Add R-7, R-8 and the metric study. The
  single-atom optimiser line stays.
- **References:** check that Faiges 2021, Mirsky 1960, Parthiban 2001 and Grimme 2012 are there. Don't add one twice.

### Tutorials

- `docs/tutorials/charged-sn2.md`, "The GFN2 plan": replace the refusal with the new barrier, marked report-only, and say that
  v0.10.5 refused it and why. The old fixture path stays, as history.
- `docs/tutorials/ir-ps-hydrogenation-faiges2021.md`: fill any value that waited for slice 04, from its records.

### The C–N and C–O markers

TJ confirmed both windows on 12-14, by approving ADR-0077. Remove the markers that call them pending. Search for the text, not the line:

| File | Text |
|---|---|
| `src/eta_rxncat/core/ts_models.py` | "PENDING TJ CONFIRMATION of these two values; do not drop this marker …" |
| `tests/unit/core/test_ts_windows.py` | The comment above `PINNED_TABLE`, and the "pending" words in `test_pinned_values_need_tjs_reapproval`'s message |
| `tests/unit/thermo/test_ts_pair_windows.py` | "(pending TJ confirmation)" in the module docstring |

Write the confirmation in their place, with its date and ADR-0077. **No value and no assertion changes.** ADR-0077's own text still says
"pending", as do its copies
under `lore/`. Leave them: the ADR is approved, and only TJ's tools change it. `tests/e2e/test_e2e5_smiles_candidate.py` has an unrelated
"pending"; leave it too.

### Policy and licence inventory

- `docs/case-studies/POLICY.md`, "Third-party data", names only NHC as an external-SI case. Add Ir (v0.10.6). Say that Ir is one because its
  two records disagree and TJ decided to keep the structures out. Don't say which record is right.
- `docs/licence-inventory.md`, the Ir row, says that all the Ir files are read from the user's own copy. Correct it:
  - the four structures come from the user's copy of the SI;
  - the graph is built from them, with one hydrogen of L1_R moved by a rule;
  - the two L1_R geometries of 12-13 (a start and a saddle) were made by eta. A user can't get them, and only one test of the record reads
    them. `SOURCES.md` already says so.

### Design export

Copy `Draft_PRD.md` and `RedTeam_Report.md` from `<planning>/` to `docs/prd/v0.10.6/design/`, as v0.10.5's verdict did. Never read
`spec/archive/`. First check both sha256s against the mission SPEC's Intent (`7d2cbb97…3c67` and `a7b88dcc…2fe2`). A mismatch is a stop.
Replace home paths, seat names and queue ids with the SR-1 placeholders, and say in the proof what you replaced.

### Counts

After a promotion, run `tests/unit/test_dump_stability.py`. If `COUNTS` is off, count from the tree, update it and name each new
file in the docstring. That is the only pin this slice moves.

## 1. The Confidence Mandate

**Score: 9/10.**

This pattern has shipped five times (the v0.10.1 to v0.10.5 verdicts). Resolve read the README lines, the tutorial section and
the version files it changes, at `3d7b613`.

Residual: TJ's Phase 3 answer and the ADR approvals decide part of the text. The slice reads both at its commit.

## Mini-requirements

1. The version is 0.10.6 in all three files, with `test_package.py` green.
2. CHANGELOG `[0.10.6]` as listed, with every number traced to a record. It states the 1.15 Å bound.
3. README status, Features, Roadmap and backlog, with `test_references.py` green.
4. Both tutorials current, with their offline tests green.
5. The design export from sha-checked copies. `COUNTS` matches the tree. Scrub 0.
6. No file under `src/` or `tests/unit/` calls the C–N or C–O window pending. Only comments, docstrings and one message changed there.
7. `POLICY.md` names Ir, and the inventory's Ir row is true for the two adapted geometries.

## 3. Implementation Plan (Task List)

- [x] `hyper_codegraph.py index`; progress `executing`; record the Start sha. Confirm TJ's answer and any promotion commit. Read
  the five ADR states.
- [x] Version files; CHANGELOG; README; tutorials; markers; policy and inventory; `COUNTS`.
- [x] Design export, sha check first.
- [x] Oracle (CPU suites through the line, 4096 MiB); scrub; commit named files; updater once; proof.
- [x] Hand back with the five ADR states and what the push waits on.

**Right before the push (the lead's step, not the builder's).** After `git fetch`, run `push_range_check.py <repository> <branch> origin/main`.
**Exit 0, or no push.** It lists every object the push would send and refuses the seven old Ir files. The scrub can't replace it: it reads
only the current files, so it passes the old history. The script is `<ext-si>/evidence/push_range_check.py`, sha256
`496957680073597397df7f3b0a335595be8beeb215419e1b3b141d1b723b788e` (`<ext-si>` is the lead's folder `drafts/v0.10.6-ext-si/`).

## 4. The Negative Space (Constraints)

- **DO NOT** push, tag, promote, or approve lore. **DO NOT** edit an ADR.
- **DO NOT** commit, print or log an Ir coordinate, SI text or an SI file name. **DO NOT** say which licence record is right, for Ir or Ru.
- **DO NOT** change a window's value, or any `src/` line but the version and the marker comment.
- **DO NOT** write that the case tests the ligand effect, reproduces the paper, or gives an ee.
- **DO NOT** call V1, V2 or V3 the paper's values, or say the paper finds a reversal between the ligands.
- **DO NOT** quote TJ's 12-13 sentence as the Phase 3 answer.
- **DO NOT** leave out the correction about +4.248, or soften it.
- **DO NOT** import a result, a threshold or a plan from the metric study.
- **DO NOT** rewrite an older CHANGELOG section. **DO NOT** create, stage or commit `docs/ROADMAP.md`.
- **DO NOT** state a number that no record holds.

## Proof contract

- [ ] The version in all three files; `test_package.py`.
- [ ] A table of every number in the CHANGELOG and README Features, each with the record it came from.
- [ ] The five ADR states at the commit, as read.
- [ ] The marker sweep: the command and what is left. The diff of `ts_models.py`: comments only.
- [ ] The suite with the SI: **the number of Ir and NHC skips, which is 0.**
- [ ] The design export's source and exported sha256s, and what the scrub placeholders replaced.
- [ ] `COUNTS` before and after, if it moved.
- [ ] ruff, the ruff format oracle, mypy, pytest and the scrub, each with command and exit.

## Source material

- Mission SPEC, slices 01 to 04 and 06 to 08 and their proofs; `docs/prd/v0.10.6/`. ADR-0110 and ADR-0111.
- `docs/history-rewrite-2026-12-14.md`, for any sha from before the rewrite.
- `missions/release-0.10.5/slices/07-verdict/` (the pattern).
- `<planning>/Draft_PRD.md`, `<planning>/RedTeam_Report.md`.

## Intent visual

N/A (text only).

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 04 (OPR.0.10.6.4), audited, and TJ's Phase 3 answer.
