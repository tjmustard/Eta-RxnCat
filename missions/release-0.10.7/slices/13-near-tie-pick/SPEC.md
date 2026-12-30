---
id: OPR.0.10.7.13
slice: 13-near-tie-pick
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-28 against scaffold (hyper_scope slice create)"
created: "2026-12-28"
intent: "When two TS ensemble members are within a stated free-energy window of each other, eta keeps and refines the lower-index member (the seed first), so last-bit GPU noise no longer decides which TS goes on to the next level."
depends_on: [OPR.0.10.7.8]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: audit_failed
node_id: eta_rxncat_selectivity
parent: null
hacf_touches: [src/eta_rxncat/thermo/near_tie.py, src/eta_rxncat/orchestrator/ts_ensemble.py, src/eta_rxncat/orchestrator/refine.py, src/eta_rxncat/review/bundle.py, "tests/unit/**/*.py", "tests/integration/**/*.py", "tests/e2e/*.py"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0044, ADR-0093, ADR-0098, ADR-0113]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: a deterministic pick between TS ensemble members of near-equal G

`depends_on`: slice 08 (OPR.0.10.7.8), **built, not audited**. This slice builds after slice 08's last commit and before slice 08's audit. **Slice 08's audit waits for this slice**, and is done at a sha that includes it; slices 09 and 10 follow. Node: `eta_rxncat_selectivity` (`orchestrator/ts_ensemble.py`); the same rule reaches `eta_rxncat_scheduler` (`orchestrator/refine.py`) and `eta_rxncat_review` (`review/bundle.py`), and the helper's new home is in `eta_rxncat_thermo` (`thermo/near_tie.py`). CPU for the suites; GPU for the done-check runs (§6).

## Intent

When two TS ensemble members are within a stated free-energy window of each other, eta keeps and refines the lower-index member (the seed first), so last-bit GPU noise no longer decides which TS goes on to the next level.

**Why** (TJ, 2026-12-27 Pacific, via the advisor: "B": fix it inside v0.10.7, before slice 08 is audited, and accept the delay; mission T-22). The lead chose a tie-break over a reworked seed because it removes the coin flip where it happens.

### 1. The defect (slice 08's by-hand runs of `test_v080_dft`, numbers only)

- Command 1 (UMA, GPU) builds the TS1a_n ensemble. The seed (index 0) and sample 1 are the same TS, and the merge keeps the one with the lower G. Their G differ by about 4e-8 Eh (3e-5 kcal/mol).
- Which one is kept changes between runs: dft1 kept the seed; dft2 and dft3 kept sample 1. Sample 1's own G moved by 1.9e-7 Eh between dft2 and dft3, and its kept geometry differed at noise level.
- The DFT (M06-2X) P-RFO then starts from different geometries. From the seed it took 4 steps (dft1, and the Start tree). From sample 1 it took 8 steps with 4 rejections, over the 654 s wall gate (dft2), or failed with `too_many_rejections` (dft3).
- Per-evaluation time was the same in every run, so host load doesn't explain it. The step count does.

### 2. The rule

- **One named constant**, defined once: `G_TIE_WINDOW_HARTREE = 1e-5` (0.0063 kcal/mol). Every site below imports it.
- **Its home (red team F2).** A new module, `src/eta_rxncat/thermo/near_tie.py`, holds the constant and the helper and imports only the standard library. `review/` already imports `eta_rxncat.thermo` at module level (`review/export.py:100`, and `bundle.py` imports `export`), so the page builder gains no edge to `orchestrator`. The helper takes key functions for G and index, because the three member types name them differently: `_Candidate` (`g_hartree`, `index`), `TSEnsembleMember` (`G_hartree`, `index`) and the review `Member` (`gibbs_free_energy_hartree`, `member_index`).
- **Visit order, `visit_order(S)`.** Over a set S: from the members not yet visited, take the one with the **lowest index** among those whose G is at most `G_TIE_WINDOW_HARTREE` above the lowest G not yet visited. Repeat until none is left. Outside the window, this is today's order: lower G first.
- **The pick, `pick(S)` (red team F1),** is the first of `visit_order(S)` over the set the record holds: the ensemble's `members` for `_lowest` and the review page, and `kept` for `lowest_is_seed_bool`. The two sets differ only by `outside_window` members, which lie more than the energy window (3.0 kcal/mol) above the lowest G, so they never fall inside the tie window and the pick is the same over both.
- **The merge's visit order need not start with the pick.** The merge runs `visit_order` over the candidates, before any merge. If the lowest-G candidate merges away, the kept set's lowest G is up to the window higher, and another member can fall inside it. Example: index 3 at G = 0 merges into index 2 at 0.5 W, and a distinct index 1 sits at 1.4 W. The merge visits index 2 first; `pick` over the kept members is index 1. Every consumer reads the record, so every consumer uses `pick(S)` and they agree. No committed record has this case: it needs two distinct members within about 2 W of the lowest, and the one distinct pair inside W (below) is 8.1e-4 Eh above its ensemble's lowest.
- **Index** is the member index eta already records (`TSEnsembleMember.index`, the candidate index in `run_ts_ensemble`); index 0 is the seed.
- **What doesn't change:** the merge test (shape, face, `rmsd_dedup_angstrom`), the energy window, the flag at `flag_dG_kcal_mol`, the Boltzmann sum and its inputs. The kept member's own G stays its own. A merge's `dG_kcal_mol` is still the merged member's G minus the kept member's, and it can now be negative by at most the window. `abs()` already guards the flag.

**Why 1e-5 Eh.** These are measurements, not guesses (resolve, re-measured 2026-12-28 at `81a0c4e` after red team F5, from committed JSON only, `git ls-files tests/fixtures tests/data`, 660 files; numbers only). A merge is any object with `kept_index`, `merged_index` and `dG_kcal_mol`; the same merge recorded in several files counts once, keyed on (`kept_index`, `merged_index`, `dG_kcal_mol` rounded to 1e-12). That gives 726 merges and 509 distinct ones. The 514 and 499 this SPEC quoted at compile were a miscount whose key wasn't recorded; the figures below replace them.
- **Noise.** The largest run-to-run change of one member's G is 1.9e-7 Eh (sample 1, dft2 vs dft3). The window is 50 times that. A *difference* of two noisy Gs can move by about twice that, 3.8e-7 Eh.
- **Duplicates.** ADR-0044 measured the duplicate noise floor on Tier 4 at |ΔG| ≤ 0.0021 kcal/mol (3.3e-6 Eh). Of the 509 distinct merges, 494 have |ΔG| ≤ 1e-5 Eh.
- **Real gaps.** Of 24 committed ensembles with two or more members, the lowest two are either noise-equal (6, all below 6.3e-8 Eh) or at least 1.22e-5 Eh apart (18). Over all 105 member pairs, one distinct pair sits inside the window: 9.0e-6 Eh apart, ranks 2 and 3 of a five-member ensemble, 8.1e-4 Eh above its lowest. It changes no pick; the rule only orders those two by index.
- **The edge (red team F5).** The merges nearest the edge are 9.415e-6 Eh (5.8e-7 below) and 1.0648e-5 Eh (6.5e-7 above). That is about 1.5 times the difference noise, not 50 times. A pair within noise of the edge is still decided by noise; no committed merge is that close today. 133 of the 509 merges have |ΔG| ≤ 2e-7 Eh, a coin flip at the measured noise before this rule.
- **Scale.** 0.0063 kcal/mol is an eighth of ADR-0044's merge flag (0.05 kcal/mol).

**What it moves.** Replayed with this rule, 235 of the 509 distinct committed merges would keep the other member, and so would 2 of the 24 lowest-member picks (both in `tests/fixtures/v0.7.0/v070_enum_npropyl_{endo,selectivity}_xtb.runrecord.numbers.json`, read only by the sha list in `tests/e2e/removed_originals.py`). Committed records aren't replayed or re-taken here. The count bounds what a fresh run can show differently, and the proof quotes it.

### 3. The sites (all TS; resolve's sweep at `e2c0762`, `git grep` over `src/` for `min`, `sorted` or `max` keyed on G or energy)

| Site | What it does | Change |
|---|---|---|
| `orchestrator/ts_ensemble.py:1250` | merge visit order in `run_ts_ensemble`; **the defect's site** | visit order of §2 |
| `orchestrator/ts_ensemble.py:1309` | `lowest_is_seed_bool` | the pick of §2 |
| `orchestrator/refine.py:401` (`_lowest`) | the member a level refines when `only_lowest_bool`; the node's E (ADR-0093); `lowest_member_energy` | the pick of §2 |
| `orchestrator/refine.py:850` (`_merge_shapes`) | merge visit order at a refinement level | visit order of §2 |
| `review/bundle.py:823` | the TS member the review page shows as lowest | the pick of §2, so the page names the member eta refined |

**Test-side copies of eta's pick (red team F3).** These use the helper, so they report the member eta refined:
- `tests/e2e/v080_dft.py:454` `lowest_member` (read at `:474`, `:779` and `test_v080_dft.py:259`);
- `tests/e2e/cu_minimum.py:93` `located_ts`;
- `tests/unit/orchestrator/test_ensemble_records_v0104.py:56`, an exact argmin with no index tie-break checked against `lowest_is_seed_bool`; left as it is, it pins the old rule;
- `tests/unit/orchestrator/test_node_energies.py:242` and `:268`. Their mock G gaps (1e-3 Eh, 0.5 Eh, 1 kcal/mol) are far outside the window, so their assertions hold as written.

The builder confirms the list with `git grep` over `tests/ ':!tests/candidate_outputs'` at the Start sha and sends any further copy to the lead before changing it.

**Not eta's pick; not changed:** `tests/e2e/own_structures.py:488` `judge_try` (the frozen F4 protocol's choice of the structure that counts; the committed own structures were chosen with it), and the minima readers `tests/e2e/derived.py:39` and `five_tier.py:1187`. A change to `judge_try` would be the lead's ruling, not this slice's.

**Wording (red team F7).** The docstrings that say "lowest-G" in the touched files change to name the pick: `refine.py:233`, `:654` and `ts_ensemble.py:1406`. The page labels `bundle.py:534` ("Lowest member is the seed") and `:827` ("lowest-G member {i}") stay as they are, because changing them moves committed page pins that §5 doesn't pre-rule. The docstrings outside the touches (`selectivity_models.py:727`, `run_plan_models.py:567`, `:874`, `scheduler.py:408`, `casestudy/models.py:324`) and the two labels go on the backlog line.

### 4. Not in this slice (stated, not widened)

- **The minima ensemble** (`conformers/dedup.py:91`, `degeneracy.py:166`, `ensemble.py:22`, `species.py:1078` and `:1265`) has the same pattern but separate code. `ConformerEnsemble`'s validator (`core/ensemble_models.py:96`) requires `lowest_index` to be the exact argmin of G, and old run records must keep loading (US8). So a change there needs its own decision. **Backlog**, with these sites.
- **Slice 07's pairing tie sites** (`pairing.py:518`, `:729`, `:773`, `:859`, `:1102`). This slice's site is not one of them. They pick over an RMSD, an assignment cost or a distance inside the pairing, not over G. Their matching fix is T-21's floor with the lowest index, not this window, and none showed a measured effect. They stay on the backlog.
- `orchestrator/selectivity.py:152` ranks pathways, not members, and the σ bands govern its near-ties. Values-only `min` calls (`ts_ensemble.py:1277`, `refine.py:419`, `selectivity.py:56`, `boltzmann.py:49`) pick nothing.
- **The P-RFO recover-after-rejections item stays on the backlog** unless §6 shows that a seed-kept run still fails.

### 5. Pins (SR-4, pre-ruled here)

- **Pre-ruled.** A pin may move only because a merge or pick between two members within the window now keeps the lower index. That covers:
  - `kept_index` and `merged_index` swapping, and the sign of that merge's `dG_kcal_mol`;
  - the representative's `index`, `source`, `start_sha256`, `G_hartree` and the fields that come with it;
  - `G_pathway_hartree` moving by at most the window;
  - `lowest_is_seed_bool`;
  - a level's `e_hartree` from the picked member;
  - **(red team F4)** the `weight` of every member of an ensemble with a swapped merge or pick, because the kept member's G and the window reference `min(kept G)` move (`ts_ensemble.py:1277`, `:1320`; `refine.py:419`, `:434`);
  - **(F4)** values computed only from `G_pathway_hartree` or a level's `e_hartree`, each within its bound: ddG‡ between two pathways and an energetic span by at most 2 W (2e-5 Eh, 0.0126 kcal/mol); ee and selectivity ratios only as far as the moved ddG‡ gives them, which the pin list shows by recomputing from the new ddG‡;
  - **(F4)** an `outside_window` flip only where that member's G is within W of the energy-window edge (3.0 kcal/mol above the lowest), with the same ensemble's `excluded`, `members_in_window` and `excluded_by_reason` that follow from it;
  - a sha256 or digest pin over a record that holds one of these.

  Each moved pin is listed: the test, old value, new value, the class above it falls in, and the |ΔG| of the pair that caused it. A value beyond its bound is outside the class.
- **Any other moved pin stops the slice.**
- **No committed fixture, record or `ACCEPTANCE_RESULT.json` changes.** If a test compares a fresh or replayed result with a committed fixture and needs the fixture re-taken to pass, stop and report: only TJ promotes.
- No limit, window or tolerance moves. Only the new constant is added.

### 6. The done-check runs (what goes to TJ)

**Replan of 2026-12-28 (mission T-24; TJ "A", 12-28 PM Pacific).** Run r1 hit this section's second stop: it kept the seed and still failed `too_many_rejections`, because the DFT P-RFO accept test was decided by noise. Slice 14 (OPR.0.10.7.14) makes that test noise-aware. **The five runs below move to slice 14**, which runs them once on its own commit, holding both fixes, under the same per-run record, pass rule and stop rules (slice 14 §6). This slice keeps the offline replay. Its mini-requirement 6 is met by slice 14's table, and this slice's audit waits for it. r1 stays recorded as a run of this slice and doesn't count toward the five.

- **Offline first (CPU, no engine).** The pre-fix stores of dft1 to dft3 may still be in the builder's scratch. If they are, replay command 1's TS1a_n ensemble from a copy of each store with the fix. Log every store get, and stop on a miss. Record the kept member for each. The seed is expected in all three. If the stores are gone, say so.
- **Five runs of `test_v080_dft`** on this slice's commit, run as slice 08 runs it (its marked tests, `-m e2e`). Each run is its own host-line job with `--gpu` and **22528 MiB** (lead ruling; this replaces SR-2's 14336 and "no `--gpu`" for these jobs). Each run uses a fresh store and the same tree, and nothing changes between runs.
- **Why five.** Before the fix, 2 of 3 runs kept sample 1. If the pick still followed noise, 5 of 5 keeping the seed would have a probability of at most 1 in 32 (about 3%). Five runs also give five DFT step counts from the seed, where there are two today (dftb, dft1).
- **Per run, recorded:**
  - the job line, exit, wall and peak RSS;
  - command 1: the kept TS1a_n member's index and start hash, the seed's G and sample 1's G with their |ΔG|, and the merges (kept, merged, dG);
  - command 2: DFT steps and rejections, gradient and Hessian counts, and the P-RFO stage wall against the 654 s gate and the 72 s gate;
  - command 3: its outcome;
  - each test's outcome.
- **Pass:** all 5 keep index 0, and all 5 pass the module.
- **Stop and report:**
  - a run keeps another member: the rule didn't reach the site;
  - a run keeps the seed and still fails a gate: the P-RFO item comes off the backlog by the lead's decision, not here.
- Exit 75 or 3 is a resubmit, never a run. A timeout, cap kill or OOM is stop-and-report. No sixth run for a better result (SR-8).
- **The run table goes to TJ** through the lead.

## Covers

US3

## 1. The Confidence Mandate

**Score: 9/10.** The site, the defect's numbers and the window's evidence are measured. The rule is one helper used at five sites. Unit tests and the five runs pin it.

**Not known:**
- whether the DFT search from the seed converges in every run (2 of 2 so far);
- which default-suite pins move. They are bounded by §2's counts and governed by §5.

## Mini-requirements

1. `G_TIE_WINDOW_HARTREE = 1e-5` and the helper are defined once, in `thermo/near_tie.py`, and used by all five sites of §3 and the test-side copies §3 lists. `judge_try` and the minima readers are unchanged.
2. Two members within the window give the same pick and the same visit order whatever their input order and whichever has the lower G. Two members just outside it are ordered by G.
3. In `run_ts_ensemble` and in `_merge_shapes`, a seed and a sample that merge within the window keep the seed, in both input orders.
4. `_lowest`, `lowest_is_seed_bool` and the review page name the same member, `pick(S)` over the set the record holds, including §2's three-member case where the merge's first visit is not the pick.
5. Every moved pin is in §5's pre-ruled class and listed. No fixture, limit, window or tolerance moved.
6. Five `test_v080_dft` runs: all keep index 0 and all pass, with §6's table. Since the 12-28 replan they run in slice 14, on its commit.

## 3. Implementation Plan (Task List)

- [x] `hyper_codegraph.py index`; progress `executing`; Start sha (slice 08's last commit).
- [x] The helper and constant in `thermo/near_tie.py` (standard library only, key functions for G and index); the five sites; the test-side copies of §3; the three docstrings of §3.
- [x] Unit tests (`tests/unit/`): the helper, both input orders and both G orders inside the window; a pair at 1.5 times the window, ordered by G; a three-member chain; `run_ts_ensemble` with a mock engine (seed and sample within the window, sample lower) keeping index 0 with `dG_kcal_mol` < 0; `_merge_shapes` the same; `_lowest`, `lowest_is_seed_bool` and the bundle agreeing; **§2's three-member case** (index 3 at 0 merges into index 2 at 0.5 W, distinct index 1 at 1.4 W): the three sites all name index 1.
- [x] **Mutation both ways:** the helper back to `(G, index)` fails the inside-window tests; a window of 1 Eh fails the outside-window test.
- [x] Both suites and the no-extras suite through the host line at 4096 MiB (SR-2). The pin list (§5). Commit named files.
- [x] §6: the offline replay. The five runs are slice 14's, since the 12-28 replan.
- [x] Updater once; proof; scrub again; progress `executed`; hand back. **Don't push.**

## 4. The Negative Space (Constraints)

- **DO NOT** loosen `test_v080_dft`, its 654 s or 72 s gates, or any other limit, window or tolerance.
- **DO NOT** change the minima ensemble, `pairing.py` or the P-RFO optimizer (§4).
- **DO NOT** change or re-take a committed fixture, record or `ACCEPTANCE_RESULT.json`.
- **DO NOT** put a coordinate in the slice, a log, a proof or a row. Geometries are named by hash.
- **DO NOT** run a sixth `test_v080_dft` for a better result.

## Proof contract

- [x] The site list of §3 at the Start sha, with any site found beyond it sent to the lead; the test-side copies by `git grep`.
- [x] The unit tests and both mutations, each with command and exit.
- [x] The moved-pin list of §5, each with its class, or "none".
- [x] The edge margin of §2 against the difference noise (3.8e-7 Eh), not the single-member noise (red team F5).
- [x] The by-hand comparators that will show T-22's moved values on their next run, so a difference there isn't read as a regression: `tests/e2e/v080.py:385-392` (member `start_sha256` by index against the promoted fixture) and `tests/e2e/acceptance_record_v070.py:281` (`G_pathway_hartree` and `n_merges` against the previous record). Neither gates and neither runs in this slice (red team F8).
- [x] The offline replay of dft1 to dft3 (kept member each), or the statement that the stores are gone.
- [x] Run r1's record (job line, exit, wall, peak RSS, the kept member and the failure), and a pointer to slice 14's proof for §6's five-run table.
- [x] Both suites and the no-extras suite against slice 08's last commit (passed, skipped, deselected). ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit.

## Source material

- Slice 08's by-hand runs dft1 to dft3 and the Start run (the builder's tables, in its rows to the lead, 2026-12-27 and 2026-12-28).
- ADR-0044 (the merge keeps the lower G), ADR-0093 (a node's E is the lowest-G member's) and ADR-0098. The PROPOSED decision of this replan amends the first two inside the window.
- Slice 07's proof `01-guard.md` (the pairing tie sites, T-21).
- The red team's report beside this SPEC, `redteam.md` (at `81a0c4e`), resolved in replan mode on 2026-12-28 (mission T-23): F1 to F8 all accepted, in §2, §3, §5, the mini-requirements, the plan and the proof contract; ADR-0113 amended to match.

## Intent visual

N/A.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim. For §6's runs only, UMA jobs use `--gpu` and 22528 MiB (lead).

## Status

- compiled

## Dependencies

- Slice 08 (OPR.0.10.7.8), built (its last commit). Slice 08's audit waits for this slice.
- Slice 14 (OPR.0.10.7.14) depends on this slice and runs its five-run done-check (12-28 replan, T-24).
