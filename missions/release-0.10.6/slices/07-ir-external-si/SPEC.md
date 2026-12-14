---
id: OPR.0.10.6.7
slice: 07-ir-external-si
mission: release-0.10.6
status: active
stage: wip
verified: "2026-12-13 against scaffold (hyper_scope slice create)"
created: "2026-12-13"
intent: "No Ir structure stays in the repository: the case reads the user's copy of the SI (ADR-0099), a short script makes its four structures from the published file, the records and the tutorial stay, and the licence conflict is stated for Ir and for Ru."
depends_on: [OPR.0.10.6.3]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_species_runner
parent: null
hacf_touches: ["tests/e2e/data/cases/ir-ps-hydrogenation-faiges2021/**", tests/e2e/data/cases/ru-metathesis-martinez2022/SOURCES.md, tests/e2e/ir_si_to_xyz.py, tests/si_data.py, tests/unit/casestudy/test_ir_si_to_xyz.py, tests/unit/casestudy/test_ir_case.py, tests/unit/casestudy/test_ir_tutorial.py, tests/unit/casestudy/test_case_dump_pins.py, tests/unit/orchestrator/test_shipped_plan_keys_v0106.py, docs/tutorials/ir-ps-hydrogenation-faiges2021.md, docs/licence-inventory.md, docs/case-studies/POLICY.md, README.md]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0090, ADR-0099]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the Ir structures leave the repository (external SI)

`depends_on`: slice 03 (OPR.0.10.6.3), audited. Runs first of the remaining slices. Node: `eta_rxncat_species_runner` (the case files and the
plan-key pins). The tests touch `eta_rxncat_casestudy` and the docs touch `eta_rxncat_scaffold`. No `src/` change. CPU only: no engine run.

## Intent

Nothing that holds or can rebuild an Ir geometry stays in git. The numbers, the records and the tutorial stay. A user downloads the paper's
SI, runs two commands, and has the case as it is today. Without the SI, the Ir tests that need a structure skip and say why.

**What TJ decided (2026-12-13).**
- Ir: "A: keep them out (Rec)".
- Ru: "C: leave, don't ask". The Ru structures stay public, the conflict between their two licence records is written down, and nobody contacts ACS.

**The pattern exists.** ADR-0099 and v0.10.4's slice 13 did this for NHC. The resolver (`casestudy/si.py`), the skip helper (`tests/si_data.py`),
the graph builder (`tests/e2e/build_case_graph.py`) and the scrub's guard work as they are.

**This slice removes the files from the tree only.** The lead takes them out of the unpushed history after this slice's audit.

**Inputs.** `<ext-si>` is the lead's folder `drafts/v0.10.6-ext-si/` and `<ext-si-redteam>` is `drafts/v0.10.6-ext-si-redteam/`. Check the sha256s first; a
mismatch is a stop. `<private>` is resolve's folder of clones. It holds Ir structures and stays private.

| File | sha256 | What |
|---|---|---|
| `<ext-si>/evidence/proto_si_to_xyz.py` | `7c9df662f1d4d3b79654d22b287e17a0f2189ec770cc04de5728b4c7e0a01d08` | Prototype: SI file to the four xyz files |
| `<ext-si>/evidence/proto_case.py` | `722a6b589203f083eb3430a9374c6a67de8ff43e25bac4e46271a9d5ab80b59f` | Prototype: the skeleton, the pins and the checks |
| `<ext-si>/evidence/scan_ir.py` | `aa0501aff4ee8805da6965641dd7993534a06f35a11f5d087d012623492a090f` | Looks for Ir coordinates in every commit (arguments: repository, `<private>/ref.git`, `eae4f79`) |
| `<ext-si-redteam>/evidence/inv_scan.py` | `0356f70c6098ce9c6704ab760fec3f542c951299e93ca268c8a6b429df40fbd9` | The same by atom-to-atom distances, so a rotated or shifted copy is found (arguments: repository, `<private>/ref.git`) |

### 1. Where each file goes

Outside means under `$ETA_RXNCAT_SI_DIR/ir-ps-hydrogenation-faiges2021/`. On this machine the variable is
`<home>/.local/share/eta-rxncat/si`, which already holds NHC.

| File | In git | Outside |
|---|---|---|
| `xyz/L2_S.xyz`, `L2_R.xyz`, `L1_S.xyz`, `L1_R.xyz` | Removed | The same paths. `si.sha256` pins them with the sha256s `case.yaml` already has |
| `graph/ir.graph.yaml` | Removed. `graph/ir.graph.skeleton.yaml` takes its place | The same path, built by `build_case_graph.py` and pinned in `si.sha256` |
| `measurements/L1_R/start.xyz` | Removed | `local-fixtures/L1_R/start.xyz`, sha256 `98963167b0536e71b00e653653acaa077d4aa8e1fd0c8bdd63d8f3ed40c4a54d` |
| `measurements/L1_R/saddle.xyz` | Removed | `local-fixtures/L1_R/saddle.xyz`, sha256 `fa84c612f650913c964357640065b3bf8f5359d7a654996cb2912345dd7cab2a` |
| `case.yaml`, the plan, `SOURCES.md`, `V1.json`, `L1_R.json`, `scan.json`, `verdict.json` | Stay | – |

- **Copy before you delete.** Put the files in place, check each sha256 there, and only then remove them from the tree.
- **The two L1_R files are not in `si.sha256`:** eta made them, so a user can't download them.

### 2. From the download to the case

**New: `tests/e2e/ir_si_to_xyz.py <SI file or zip> <out dir>`.**
- It finds the geometry file by its md5, `c7d4976635fe19b5d610c5233a7ba0e9`, also inside a zip. It picks the four records by the SI names in
  `SOURCES.md` and writes the four xyz files.
- It writes nothing unless all four sha256s match `si.sha256`. A wrong file gives exit 2 and a message with the DOI.
- It needs only the standard library, and prints no coordinate and no SI text.
- A unit test uses a made-up file of a few atoms: the refusal, the zip path, and nothing written.

The prototype, run on the published file, gives all four **byte for byte**. The row format is the symbol padded to 2, then three numbers as `16.8f`.

**The skeleton.** `graph/ir.graph.yaml` with each `coordinates` value replaced by `si_source: {file: xyz/<id>.xyz, order: [0, …, 127]}`. Its head comment says that the file holds no
coordinates and points to `SOURCES.md`. No number in it has three or more decimals.

**The graph.** `build_case_graph.py` builds it from the skeleton. Its layout differs from today's file, so its sha256 is new, and the head comment
changes it too. Pin the one you get (the prototype's was `877a2410ab56af577f1de52cb1cc44cff563d6549453a58e89790f7496707c21`). What matters is that **the plan's digest stays
`f8f1d8e79f7c88b9`** and `case check` finds nothing.

### 3. The texts

| Where | Change |
|---|---|
| `SOURCES.md`, "Source and licence" | The Ir facts below. What isn't in git, the two commands, and where the pins are. The attribution stays, but it **no longer says that the structures or the energies are "under CC BY 4.0"** |
| `case.yaml`, `licence` | Both labels in short form. `committed` lists only the four printed energies |
| `docs/licence-inventory.md`, the Ir row | "**No coordinates.**" and the cited values, in the form of the NHC row |
| `docs/tutorials/ir-ps-hydrogenation-faiges2021.md` | The sentence that puts the structures under CC BY 4.0 goes. A new section, "Obtaining the SI", like NHC's, gives the DOI, the two commands, the variable and what happens without it |
| `README.md`, the Faiges reference | "CC BY 4.0" goes. The citation stays |
| `docs/case-studies/POLICY.md`, "Third-party data" | One sentence: when two records give one file different licences, the person decides for that case, and its `SOURCES.md` states both |
| `tests/unit/casestudy/test_ir_case.py`, docstring | "(CC BY 4.0)" goes |
| Ru's `SOURCES.md` and inventory row | The Ru facts below. Nothing else changes there |

**The Ir facts** (read 2026-12-13, metadata only):
- ACS's figshare record of the SI's coordinate file, 16782628 (DOI `10.1021/acs.organomet.1c00450.s001`), says CC BY-NC 4.0. Its md5 is our
  source file's.
- ACS's article page and Crossref say CC BY 4.0. ACS's terms for supporting information say that the article's licence "may permit other uses".
- Because the records disagree, TJ decided to keep the structures out. **Don't say which label is right.**

**The Ru facts** (read 2026-12-13, metadata only):
- ACS's figshare record of the SI PDF, 19074058 (DOI `10.1021/acs.jpca.1c09336.s001`, md5 `b66500f40eda4ce2e523d99eedc57f98`), says CC BY-NC
  4.0.
- PubMed Central holds the same SI in a record marked CC BY (PMC8842278).
- The two disagree, and TJ decided on 2026-12-13 that the structures stay. **Don't call the conflict settled.**
- The line "no licence of its own is stated" is about the PDF's own text. Say so.

Slice 03's SPEC and proofs keep their old wording, as history.

### 4. Tests

`requires_ir` goes in `tests/si_data.py`, beside `requires_nhc`.

**Measured on a clone** with the seven files gone and the variable unset: 21 failed, 5,872 passed, 59 skipped. All 21 are in three files:

| Test | Count | Change |
|---|---|---|
| `test_ir_case.py`: `test_case_check_passes`, `test_structures_match_the_pins_and_the_printed_energies` (4), `test_the_core_follows_the_written_rule` (4), `test_l1_r_is_in_no_plan_and_no_comparison`, `test_the_plan_binds_charged_seeds_only_with_the_check_values`, `test_a_sampled_or_triplet_plan_is_refused` (2) | 13 | `requires_ir` |
| `test_ir_tutorial.py`: `test_the_real_case_check_block_passes_on_the_committed_files`, `test_every_block_runs_and_v1_reads_the_node_energies` | 2 | `requires_ir`. The test's copy of the case takes the outside files and drops `si.sha256`, as `test_nhc_tutorial.py` does. The first one's name says "committed files"; rename it |
| `test_ir_case.py`: `test_the_derived_values_are_the_si_energies_differences`, `test_the_record_calls_v2_and_v3_derived`, `test_v1_is_the_only_comparison_and_the_gate` | 3 | Keep running everywhere. `load_case` opens the structures, so validate the YAML with `CaseSpec` instead |
| `test_the_l1_r_saddle_also_meets_attempt_1s_limits` | 1 | Keeps running everywhere. `verdict.json` holds the distances |
| `test_the_record_holds_the_eight_points_and_traces_to_its_files` | 1 | Keeps running for the two JSON files. The two xyz files go to a test of their own, with `local_fixture` and `local_fixture_mark` |
| `test_shipped_plan_keys_v0106.py`: `test_shipped_plans_keep_their_frozen_atoms_and_keys` | 1 | It unsets the variable, so the Ir plan joins `NOT_BOUND`. Its row moves, **with the same three digests**, to a test of its own under `requires_ir`. `test_no_plan_left_unbound_declares_breaking_bonds` then leaves out a plan that has such a test |

Four more Ir tests skip through the shared helper without a change.

**The pins that move: one.** `CASE_DUMP_SHA256`'s Ir row, because `case.yaml`'s licence text changes. Any other pin is a stop.

**Skips.**
- **Without the SI:** the suite exits 0, and every Ir skip gives the shared reason.
- **With it:** the proof gives the number of Ir and NHC skips, and it is **0**. A missing file only skips, so exit 0 alone would hide a broken
  SI folder.
- **The one exception** is the `start.xyz` / `saddle.xyz` test. It has its own reason, and it skips for everyone but us even with the SI. On this machine it
  runs.

## 1. The Confidence Mandate

**Score: 9/10.**

- The conversion, the skeleton, the builder, the digest and `case check` ran on a clone. The red team repeated all but the conversion.
- The list of failing tests comes from a full run.

Residual: the changed tests haven't run with the SI present. The list above covers the state without it. An Ir test that fails with the SI, only because the files
moved, is yours to fix: name it in the proof. Anything else is a stop.

## Mini-requirements

1. `git ls-files` lists none of the seven files. `scan_ir.py` and `inv_scan.py`, run on the repository after the commit, find the seven old files in the
   history and nothing else. The history still holds them until the rewrite.
2. From the published SI file, two commands give a case that passes `case check`, with the plan digest `f8f1d8e79f7c88b9`.
3. Both suite states are as under "Skips".
4. Every text in the table is true, and both records are stated for Ir and for Ru.
5. One pin moves.

## 3. Implementation Plan (Task List)

- [x] `hyper_codegraph.py index`; progress `executing`; record the Start sha; check the four input sha256s.
- [x] Copy the files outside and check them there. Write `ir_si_to_xyz.py` and its test, and compare its output with the copies.
- [x] Skeleton, graph, `si.sha256`; remove the seven files; `case check` and the plan digest.
- [x] `tests/si_data.py`, the three test files, the pin.
- [x] The texts. Sweep the repository for "CC BY 4.0" beside Faiges or Ir, and for links to the removed files.
- [x] Stage the new files, then run the suites in both states (through the line, 4096 MiB). Scrub.
- [x] Commit named files; then both scans on the repository. Don't unpack the tree for them: it holds the candidates folder (SR-3).
- [x] Updater once; proof; progress `executed`; hand back.

**For the audit.**
- Make the four files yourself from the published SI file, build the graph, and run the suite in both states.
- The ledger says "Faiges 2021 Ir CC BY 4.0" for this case. The audit corrects it (limit 2000 characters); the builder doesn't touch it.

## 4. The Negative Space (Constraints)

- **DO NOT** commit, print or log a coordinate, a displacement, SI text or an SI file name.
- **DO NOT** rewrite history, expire a reflog or run `git gc`.
- **DO NOT** change a check value, V1's window, a measured number, `casestudy/si.py`, `build_case_graph.py`, the scrub or `src/`.
- **DO NOT** touch the Ru, CPA or S_N2 structures, or NHC's files.
- **DO NOT** add L1_R to the plan, or change what the texts say about its check. That is slice 06.
- **DO NOT** write in the commit message or a file that the structures are CC BY 4.0, or that either conflict is settled.
- **DO NOT** edit slice 03's SPEC or proofs.

## Proof contract

- [x] The four input sha256s. The seven files' sha256s outside the repository, taken before the removal.
- [x] The converter's run on the published file: exit, and four matching sha256s. No coordinate.
- [x] The graph's sha256, the plan digest, and `case check`'s exit.
- [x] Both suite states: command, exit, totals. With the SI: **the number of Ir and NHC skips, which is 0.**
- [x] Both scans, with their counts: the seven old files, and no other hit.
- [x] The pin that moved, and the sentence that no other did.
- [x] ruff, the ruff format oracle, mypy, pytest (both suite forks) and the scrub, each with command and exit.

## Source material

- ADR-0099, ADR-0090. `docs/case-studies/POLICY.md`.
- `missions/release-0.10.4/slices/13-nhc-si-outside-repo/SPEC.md`, and NHC's case directory, tutorial and tests as the model.
- `<ext-si>/evidence/`.

## Intent visual

N/A. The files move and no structure changes.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 03 (OPR.0.10.6.3), audited.
