---
slice: OPR.0.10.5.7
candidate_sha: 3a67d2fd3115a6a99bc50a95610d5af8c97d48ba
artifact_type: guard
verdict: CLEAR
money_evidence: version 0.10.5; CHANGELOG/README/tutorial from records; design
  export shas = mission SPEC; ruff/format/mypy/scrub 0; suites extras 5903p/1s,
  no-extras 5900p/4s exit 0; ADR-0102..0106 CANON
---

# Builder evidence: OPR.0.10.5.7, the verdict: version 0.10.5, CHANGELOG, README, tutorial, design export

Start `7109551` (slice 06's audit close-out). This is builder evidence, not a QA verdict. The lead's lore commit
`d459d60` (TJ approves ADR-0106; `lore_hypergraph.yml`, `lore/CANON.md`, `lore/MAP.md`, `lore/canon/ADR-0106.md`)
sits inside Start..commit and is not this slice's work. No engine ran; no src behaviour changed. `spec/archive/` and
`tests/candidate_outputs/` were not read. `<scratch>` is `<home>/.cache/eta-rxncat-tmp/x0105-07/`.

## Gates before starting

- TJ's Phase 3 for slice 03 (2026-12-10 ~16:24Z): "1 confirm · 2 confirm · P: A · G: A". Promotion commit `40ac927`
  (38 files under `tests/fixtures/v0.10.5/`; slice 03's audit matched all 38 blobs to `30d2fec`); counts commit
  `6d51b37`.
- Slice 05's CX₃ chain finding: TJ "A: approve + limit note (Rec)" (2026-12-10 ~20:20Z); the limit note is `a594a82`.
- Slice 06's floor and shares: TJ "B: approve + revisit item (Rec)" (2026-12-11 ~04:45Z).
- Slice 02's noise band: **not raised** (slice 02 proof: 10 × 0.00159 = 0.0159 ≤ 0.02, the band holds), so there was
  no TJ ruling on it.

## 1. Version

`pyproject.toml` line 7, `src/eta_rxncat/__init__.py` line 3, `uv.lock` line 589 (the project's own version line
only; `git diff -U0 uv.lock` shows that one line) and `tests/unit/test_package.py::test_version`: 0.10.4 → 0.10.5.
No dependency changed.

## 2. CHANGELOG `[0.10.5]` (dated 2026-12-11, the UTC date of the rulings it cites)

Sections: intro with the ADR states, Results (S_N2 rows), TJ's Phase 3, Expected against actual (slices 01–06 plus
the Q-K4 move and the `[0.10.3]` signed-vector item), Stop-and-report events and rulings, Added, Changed,
Documentation, Known issues, Notes. Sources of each value:

| Value | Source |
|---|---|
| K1/K2 14.202, +0.592, pass; K1g missing | `tests/fixtures/v0.10.5/sn2-cl-identity-parthiban2001.uma/comparison.csv` (`eta_value_kcal_mol`, `delta_kcal_mol`, `verdict`) |
| UMA ts −439.2 cm⁻¹, C–Cl 2.3204 Å, signed overlap 0.929, per-bond 0.805/0.805, band 0.02 | same run, `ts_review/ts_review.json` (`imaginary_frequency_cm1`, `distances_angstrom.end`, `bond_motion.signed_overlap`, `bond_motion.bonds[].score`, `bond_motion.noise_band`) |
| GFN2 ts refused `seed:face_undetermined` | `tests/fixtures/v0.10.5/sn2-cl-identity-parthiban2001.gfn2/ts_review/ts_review.json` (`failed_reason`) |
| GFN2 saddle −432.0 cm⁻¹, C–Cl 2.2111 Å | slice 03 `proof/01-builder.md` §3 (the builder's record; not in a committed run file) |
| slice 01 codes; 105 plans + 76 stage keys, sha256 `68d48e73…` | slice 01 `proof/01-builder.md`, `02-qa.md` |
| slice 02 `prfo.py` sha `897c4e19…`, 102 keys, noise 0.00159 / 0.0159 | slice 02 `proof/01-builder.md`, `02-qa.md` |
| slice 04 0 of 362, 252/110, 162/181 (13 no store, 6 perceived_graph), 9 partners not replayable, 0 refusals, PM-D2 22 | slice 04 `proof/01-builder.md` §2, `02-qa.md` |
| slice 05 chain finding numbers; replay 6 blocks, 71,821 pairs, 40 merges, 0 candidates, 0 refusals, 0 changed; licences | slice 05 `proof/01-builder.md` §1, §3, §4 |
| slice 06 0.061, ≈1,042 W, 0 pre-filtered (17,767 / 21,515 / 32,539), 83 % profile, per-pair ms, shares 25.9→7.1, 6.4→2.5, 14.7→4.4 | `docs/prd/v0.10.5/dedup_prefilter.md` (the builder's fix-round-2 replay at `51cac1e`); the audit's 7.2 / 2.5 / 4.5 from slice 06 `proof/04-qa.md` |
| floor fix rounds | loop record history (iteration 1 FAIL 10 amu·Å², iteration 2 FAIL M r²/0.061, iteration 3 PASS) and slice 06 `proof/03-builder.md` (rulings 12-11 01:5xZ option A, 01:56Z) |

Known issues, each checked in the code at Start before writing (all still true):
- mixed-halogen CX₄: `conformers/pairing.py` `_cx3_halogens` takes three X of one element and any non-H fourth
  neighbour, so CF₃Cl / CCl₃F pass;
- 4-bond exclusion untested: `cx3_chain(` is called only with `"F"` (`git grep`), no four-bond refusal pin;
- docstring: `tests/unit/conformers/test_pairing_hard_cases.py:138` says "four bonds";
- `orchestrator/species.py:987` still catches `DedupCappedError` and its docstring (line 979) still names
  `dedup_capped`;
- `ConformerOptions.max_automorphisms` (`conformers/options.py:72` "reaching it is an error"): read in `src` only
  by `review/export.py:192` (the options digest) and thermo;
- A6: `tests/unit/orchestrator/test_charged_v0105.py:278` puts `single_point` only on node `S`;
- O2: `scheduler.py:993` writes `min_bond_motion_score` for a fallback attempt, while `run_candidate_node`
  (`:1275-1297`) passes `min_overlaps` but no G-E;
- the ADR-0105 limit note (TJ 12-10).

## 3. README

- Status list: a v0.10.5 line; release badge v0.10.5.
- Features: `### Charged species, G-E and dedup follow-ups (v0.10.5)`, citing Parthiban 2001, Grimme 2012,
  Vásquez-Pérez 2026 and Bondi 1964.
- Roadmap: the v0.10.5 bullet moved from "Planned, not yet built" to "Built" and rewritten to what was built
  (moments-only pre-filter with its 0-pair result; the runtime line as the measured shares); it keeps Vásquez-Pérez
  2026 and adds Parthiban 2001, Grimme 2012 (free energies named) and Bondi 1964. The v0.10.7 Pd bullet gains "the
  labile metal-bond declaration (moved from v0.10.5, TJ Q-K4 A)", no new citation. A `**Backlog** (from v0.10.5)`
  list with three lines and no citation: the face descriptor fix (v0.10.6), the pre-filter revisit (TJ B, v0.10.6),
  the single-atom optimiser skip. The v0.10.8 line now reads "on v0.10.5's charged species".
- References: Parthiban 2001, Grimme 2012 and Bondi 1964 were already there (slices 03, 05); nothing added twice.
- `docs/ROADMAP.md`: **left untracked** (lead's ruling); not created, staged or committed.

## 4. Tutorial and SOURCES

`docs/tutorials/charged-sn2.md`: ADR-0102 PROPOSED → CANON; a released-run paragraph (values and files as in §2's
table: `comparison.csv` K1/K2, `ts_review.json` ν, distances, G-E) and TJ's confirmation; the GFN2 section states the
v0.10.5 refusal as a defect with its v0.10.6 fix (the fixture's `failed_reason`; 2.211 Å and −432.0 cm⁻¹ from slice
03's proof). Parthiban 2001 and Grimme 2012 stay cited. `tests/e2e/data/cases/sn2-cl-identity-parthiban2001/SOURCES.md`
is unchanged: TJ's answer does not change what it records. (Its line 69 still says "ADR-0103, PROPOSED"; left for
the lead, see deviations.)

## 5. DISCREPANCIES and COUNTS

No `docs/prd/v0.10.5/DISCREPANCIES.md` was opened by any slice. No promotion after `40ac927`, whose counts slice 03
already set (`COUNTS` 74 / 29 / 87 / 29, commit `6d51b37`), so `COUNTS` is unchanged;
`tests/unit/test_dump_stability.py` passes (targeted run below).

## 6. Design export

`sha256sum` of the planning copies before copying: `Draft_PRD.md` `35ef3343948f6e45859f9c0e8bc49c09ea71c35fa2f06b8299b22cb7507a805a`,
`RedTeam_Report.md` `3b628032551d9bd0b5b72b8bcba17b8ffe639259d2aa672c34cd9069ffd69849`: both equal the mission
SPEC's recorded shas. Exported with `python3 tools/publish_scrub.py export SRC DEST` (exit 0 each; it rewrote
home_path 2, queue_id 1, rig_address 1 in the draft and queue_id 1 in the report) to
`docs/prd/v0.10.5/design/Draft_PRD.md` (`57bb27dd…`) and `RedTeam_Report.md` (`2d9e8e66…`).

## 7. Commands

| Command | Exit | Result |
|---|---|---|
| `python3 .agents/scripts/hyper_codegraph.py index` | 0 | `index: ok` (start, and again before the updater) |
| `python3 .agents/scripts/hyper_gates.py mode` | 0 | interactive |
| `python3 .agents/scripts/hyper_spec.py resolve <slice> --json` | 0 | no errors or warnings |
| `hyper_spec.py progress --slice <slice> --event executing --detail-file …` (Start, `escape_tracking: v1`) | 0 | executing |
| `uv run --no-sync pytest -q -p no:cacheprovider tests/unit/test_package.py tests/unit/test_references.py tests/unit/test_doc_refs.py tests/unit/test_publish_scrub.py tests/unit/test_dump_stability.py tests/unit/casestudy/test_sn2_tutorial.py tests/unit/test_media.py tests/unit/test_identity.py` (SI set) | 0 | 662 passed |
| `uv run --no-sync ruff check .` | 0 | All checks passed |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1622 files already formatted |
| `uv run --no-sync mypy` | 0 | no issues in 116 source files |
| `hyper_ledger.py ensure-node --from-spec <slice>/SPEC.md` | 0 | `eta_rxncat_scaffold: written`: appended `docs/tutorials/charged-sn2.md`, no entry dropped (`git diff` of the ledger); skipped the glob `docs/prd/v0.10.5/**`, `SOURCES.md` (species_runner) and `test_dump_stability.py` (core) |
| `hypergraph_updater.py --from-diff 7109551 --apply --slice OPR.0.10.5.7 --json` (once) | 0 | dirty `eta_rxncat_cli`, `eta_rxncat_scaffold`; radius 2; code_graph ok; `lore_stale_candidates` []; lore files sha-identical before/after; `unmapped` 127: `spec/process` 83, `spec/archive` 32 (untracked), `.claude` 3, `d459d60`'s 3 lore paths, 3 mission records, the ledger, `tests/test_hacf_readme.py`, `uma_LICENSE.txt` |
| `python3 <rig spec>/bin/hacf-host.py job run --job exec0105-07-suite --rig eta-rxncat-hacf --ram-mb 4096 --wait-s 3600 -- bash <scratch>/suite.sh` (host check first and blocking: ok, MemAvailable 15,186 MiB; HEAD `d459d60`, the two design exports staged, the rest of the slice in the work tree; CUDA not hidden; SI, xtb and TMPDIR set) | 0 | job wall 2242 s |
| — extras fork (main `.venv`, numpy 2.4.6): `uv run --no-sync pytest -q -p no:cacheprovider -rs` | 0 | 5903 passed, 1 skipped (`test_cli.py:229`, torch installed), 272 deselected; 20:20; peak RSS 2,760,384 kB |
| — no-extras fork (`<home>/.cache/eta-rxncat-tmp/x0105-04/noextras`, `uv export --frozen` + editable install of this checkout; imports `eta_rxncat` 0.10.5 from the checkout, numpy 2.5.5): `python -m pytest -q -p no:cacheprovider -rs` | 0 | 5900 passed, 4 skipped (fairchem absent), 272 deselected; 17:02; peak RSS 2,070,820 kB |
| `python3 tools/publish_scrub.py` (before the suites, with the exports staged) | 0 | 5152 tracked files: 0 violations; rerun after this proof, before the commit |

## Deviations for the auditor

1. **`d459d60` inside Start..commit** is the lead's lore commit (ADR-0106 CANON), not this slice's.
2. **CHANGELOG date 2026-12-11**, the UTC date of the rulings it cites (the local date at the commit is 12-10).
3. **`SOURCES.md` line 69 says "ADR-0103, PROPOSED"**; ADR-0103 is CANON. The SPEC allows a `SOURCES.md` edit only if
   TJ's answer changes what it records, so it is left; one-word fix for the lead to rule.
4. **The `ensure-node` "before" list** was read from the committed ledger (`git diff`), not from `hyper_ledger.py
   show` (that call used a wrong flag and exited 2 before `ensure-node` ran).
5. **Licence inventory:** `docs/licence-inventory.md` has no row for Parthiban 2001 (slice 03 audit observation); the
   file is outside this slice's touches, so it is not added.

## 8. Follow-up (second commit): stale PROPOSED states inside the touches

On the lead's ruling for deviation 3 (12-11 08:1xZ): TJ's approval of ADR-0103 (`cba62c8`) changed what `SOURCES.md`
records, so it says CANON now. Start stays `7109551`; the first slice commit is `d214ee7`.

- **No pin covers the file.** `SOURCES.md`'s sha256 `e0e145f1…` appears in no tracked file (`git grep` of its first
  16 hex characters, `:!tests/candidate_outputs :!spec/archive`). The case manifest pins only the xyz, quote and
  measurement shas. In `src`, only `casestudy/si.py` reads a case's `SOURCES.md` (the DOI and the SI hint).
- **`git grep -n -E 'ADR-010[2-6].{0,40}PROPOSED|PROPOSED.{0,40}ADR-010[2-6]' -- ':!tests/candidate_outputs'
  ':!spec/archive' ':!lore'`.** The three hits inside 07's touches were fixed, one word each (PROPOSED → CANON):
  - `tests/e2e/data/cases/sn2-cl-identity-parthiban2001/SOURCES.md:69` (ADR-0103);
  - `docs/prd/v0.10.5/dedup_prefilter.md:3` (ADR-0106);
  - `docs/prd/v0.10.5/dedup_prefilter.json:467`, `decision` (ADR-0106). No test reads the file, and it still parses.
    A rerun of slice 06's doc generator would write PROPOSED back.
- **Outside the touches, listed and not edited:**
  - `src/eta_rxncat/core/models.py:38` (ADR-0102), a docstring;
  - `src/eta_rxncat/orchestrator/ts_fallback.py:81` (ADR-0102), a comment;
  - `tests/e2e/data/cases/sn2-cl-identity-parthiban2001/plans/uma.plan.yaml:6` and `gfn2.plan.yaml:7` (ADR-0103),
    comments in pinned plan files;
  - `tests/unit/orchestrator/test_charged_v0105.py:3` (ADR-0102), a docstring;
  - `spec/compiled/architecture.yml:557` (ADR-0106), a ledger description; only `apply-review` writes it;
  - the earlier slices' SPECs and proofs, which are records of their own time ("PROPOSED at compile").
- **Checks:**

| Command | Exit | Result |
|---|---|---|
| extras fork: `uv run --no-sync pytest -q -p no:cacheprovider tests/unit/casestudy tests/unit/test_dump_stability.py tests/unit/test_references.py tests/unit/test_doc_refs.py tests/unit/test_publish_scrub.py` (SI set) | 0 | 742 passed |
| no-extras fork: `<home>/.cache/eta-rxncat-tmp/x0105-04/noextras/bin/python -m pytest -q -p no:cacheprovider` on the same targets | 0 | 742 passed |
| `uv run --no-sync eta-rxncat case check tests/e2e/data/cases/sn2-cl-identity-parthiban2001/case.yaml` | 0 | `OK` |
| `python3 tools/publish_scrub.py` | 0 | 5153 tracked files: 0 violations; rerun after this section |

The full suites were not rerun: the edit is one word in each of three docs. `git grep SOURCES` over `tests/` and
`src/` finds no test that reads this case's `SOURCES.md`, and `git grep dedup_prefilter` finds none that reads the
two docs. The case-level tests above cover the case directory.

## 9. Follow-up (third commit): README line 572 on the lead's ruling of 12-11 09:0xZ

- **The line.** `README.md:572` read "refused by a defect fixed in v0.10.6", as if the fix had landed. It now reads
  "refused by a known defect; its fix is a committed v0.10.6 item." (two lines, 572–573), matching the CHANGELOG
  ("a committed v0.10.6 fix") and `README.md:853` ("a committed v0.10.6 item").
- **Other wording.** `grep -nE "v0\.10\.6"` over `README.md`, `CHANGELOG.md` and `docs/tutorials/charged-sn2.md`:
  no other line claims the fix landed (`charged-sn2.md:225` says "planned for v0.10.6"; the CHANGELOG lines say
  "committed"). Nothing else edited.
- **Checks:**

| Command | Exit | Result |
|---|---|---|
| extras fork: `uv run --no-sync pytest -q -p no:cacheprovider tests/unit/casestudy tests/unit/test_references.py tests/unit/test_doc_refs.py tests/unit/test_publish_scrub.py tests/unit/test_identity.py tests/unit/test_media.py` (SI set) | 0 | 643 passed |
| no-extras fork: `<home>/.cache/eta-rxncat-tmp/x0105-04/noextras/bin/python -m pytest -q -p no:cacheprovider` on the same targets | 0 | 643 passed |
| `python3 tools/publish_scrub.py` | 0 | 5154 tracked files: 0 violations; rerun after this section |
| `python3 .agents/scripts/hyper_spec.py lint missions/release-0.10.5/slices/07-verdict` | 0 | `lint: ok`; rerun after this section |

No progress event is recorded: the slice stays `audited`; this is a doc follow-up on the lead's ruling.
