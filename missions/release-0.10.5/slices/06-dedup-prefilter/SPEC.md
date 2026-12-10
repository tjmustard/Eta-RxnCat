---
id: OPR.0.10.5.6
slice: 06-dedup-prefilter
mission: release-0.10.5
status: active
stage: wip
verified: "2026-12-10 against scaffold (hyper_scope slice create)"
created: "2026-12-10"
intent: "A principal-moment pre-filter at 0.061 (2x PM-D1's largest merged-pair spread) in front of the exact pairing, plus a profiled, bit-identical speedup of the pairing; merge lists byte-identical on the replayed blocks and the dedup shares reported as measured (TJ Q-K2 A + C)."
depends_on: [OPR.0.10.5.5]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_conformers
parent: null
hacf_touches: [src/eta_rxncat/conformers/pairing.py, src/eta_rxncat/core/selectivity_models.py, src/eta_rxncat/orchestrator/ts_ensemble.py, "tests/unit/**", "docs/prd/v0.10.5/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0044, ADR-0097, ADR-0098, ADR-0106]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the principal-moment pre-filter and a profiled pairing (TJ Q-K2 "A + C (Rec)")

`depends_on`: slice 05 (OPR.0.10.5.5). Slices 04, 05 and this slice all edit `conformers/pairing.py` /
`EnsemblePairing`, and only one builder works at a time. Node: `eta_rxncat_conformers` (the blast radius also
reaches `eta_rxncat_selectivity` for `DedupPairingRecord`, and `eta_rxncat_scheduler` for the TS-ensemble seed
site). CPU only. Every replay and the profile run through the host line (`--ram-mb 4096`).

## Intent

Make dedup cheaper without changing one merge. Two parts, both ordered by TJ:
- **A:** a principal-moment pre-filter in front of the exact pairing.
- **C:** profile the pairing and speed it up.

TJ, Q-K2 (12-10 ~04:20–04:40Z): **"A + C (Rec)"**. The moments pre-filter is set at 2× tolerance, and the pairing
is profiled and sped up (about +3 h). TJ's conditions:
- With no speedup, the shares are reported as measured, never tuned.
- Energy is never a skip. ADR-0097 and ADR-0044 stand.
- **A null profiling result is a pass with a report.** This slice passes its audit without a speedup, provided the
  profile is written and the shares are reported.

Mission R-9; red team M-6 (dispositions: no runtime guard, the offline replay is the proof, and an ADR amends
ADR-0098 decisions 4 and 7). ADR-0106 (PROPOSED at compile) is the decision this slice builds.

### Why (v0.10.4's numbers, and resolve's PM-D1)

- In v0.10.4, the sampler pre-dedup took 6.5 % of Ru's job wall time, 14.9 % of NHC's and 29.7 % of CPA's (v0.10.4
  Phase 3 body §6; an upper bound, replay wall over job wall).
- **PM-D1** (resolve, 12-10, job `eta-pmd1`, worktree at `ee61631`, private store copies opened read-only):
  - It reproduced all six v0.10.4 sampler blocks exactly (distinct starts, merge counts, searched set). The blocks
    are CPA major/minor, Ru cis/trans and NHC RR/SS.
  - It also took the 40 TS-ensemble merges (CPA 13, Ru 7, NHC 20) from the members' stored `ts_opt` geometries.
  - **The largest relative moment difference over every merged pair (2,041 sampler + 40 ensemble) is 0.0306**
    (NHC sampler; Ru 0.0271, CPA 0.0184; the ensemble merges are all ≤ 0.00018).
  - **At 2 × 0.0306 = 0.0612, the filter skips no merged pair.** It skips 58.8 % (Ru), 19.7 % (NHC) and
    32.7 % (CPA) of the compared pairs.
  - The projected shares are **Ru 2.5 %, NHC 12.0 %, CPA 17.4 %**. A alone misses the 10 % line on NHC and CPA.
  - The pairing costs 23 ms (Ru), 29 ms (NHC) and 49 ms (CPA) per compared pair on average (max 106 ms). The moments
    cost 0.2 ms per pair. That pairing cost is C's target.
  - **Not measured:** the minima (species) dedups. PM-D1 could not map their merge records to stored geometries
    with certainty, so this slice replays them through `dedup.py` itself (below).

### A. The pre-filter (amends ADR-0098 decision 4)

- **Where:** inside `EnsemblePairing` (`conformers/pairing.py` ~1039-1133 at `ee61631`; slices 04–05 move the line
  numbers), so that every merge-deciding site gets it through one function. The merge-deciding `compare` calls at
  `ee61631` are:

  | Site | File (~line at `ee61631`) | Operator |
  |---|---|---|
  | Species dedup | `conformers/dedup.py` ~102 | `le` |
  | openconf pre-dedup | `conformers/generate.py` ~353 | `le` |
  | TS sampler pre-dedup | `conformers/ts_sampler.py` ~786 | `lt` |
  | Refine-level ensemble merge | `orchestrator/refine.py` ~846 | `lt` |
  | TS-ensemble merge | `orchestrator/ts_ensemble.py` ~1231 | `lt` |

- **Not filtered (each always pairs, with its counts as today):**
  - **The seed-RMSD measure** (`orchestrator/ts_ensemble.py` ~1205-1221). It records `rmsd_to_seed` for every
    candidate through `compare(...).pair.rmsd`. That is a recorded value, not a merge verdict, so a filtered pair
    there would lose a recorded number. This site must keep an unfiltered path, for example a separate method that
    pairs and counts exactly as `compare` does today. Every candidate keeps its `rmsd_to_seed`, bit for bit.
  - **The mirror check** that slice 04 moves onto the pairing (the g check and the partner check). Slice 04's
    replay (0 changed decisions on 162 entries) is then still valid unchanged. A conformer and its own mirror image
    have identical moments in any case.
- **The measure:**
  - Principal moments of inertia, mass-weighted (`thermo.masses.atomic_masses_amu`), about the centre of mass, over
    the pairing's own atoms: every atom except the free-rotor H (after slice 05, the free-rotor X of a CX₃ too).
    Use the same atom set as the RMSD.
  - The three eigenvalues are sorted ascending. The relative difference is max_k |I_k^a − I_k^b| / max(I_k^a,
    I_k^b).
  - `thermo/_geometry.py` `inertia_tensor` exists, and `conformers/_rmsd.py` already imports from
    `thermo._geometry`.
  - Moments are invariant to rotation, translation and atom order, so the filter needs no pairing.
- **The rule:** if the relative difference is greater than the tolerance, the pair is **not the same structure**
  and no pairing is computed. Otherwise the pairing decides, exactly as before. The filter can only turn
  "compute the pairing" into "not the same". It never makes a merge.
- **The tolerance:** one module constant, **0.061** (ADR-0106 decision 2).
  - Its docstring gives the basis: 2 × 0.030616 (PM-D1's largest merged-pair difference) = 0.061231, written as
    0.061.
  - PM-D1's skip fractions were computed at 0.061231. The replay below re-measures them at 0.061, which may skip
    marginally more.
  - It changes only through a new ADR with a re-measure. It is not a plan option and enters no key and no digest.
- **Fail-safe for small moments (a builder addition; ADR-0106 does not name it):**
  - For a near-linear structure, the smallest moment is near zero, so its relative difference is noise and could
    exceed 0.061 for two copies of one structure.
  - A component whose max(I_k^a, I_k^b) is below a floor does not count toward the skip. The builder writes the
    floor as a constant in amu·Å² with its reason.
  - This can only make the filter skip less. It can never change a merge, so it is not a tuning of the tolerance.
  - The lead flags it to TJ with ADR-0106's approval.
- **Energy is never read** (ADR-0097 item 2, ADR-0044). The filter uses geometry only.

### B. The record (amends ADR-0098 decision 7)

- `DedupPairingRecord` (`core/selectivity_models.py` ~583) gains two fields, unit-suffixed per SR-4:
  - `pairs_prefiltered`: pairs called not the same by the filter, with no pairing computed;
  - the tolerance used: a dimensionless relative value, for example `prefilter_moment_tolerance_rel`. The builder
    names it and the proof records the name.
- **Both are omitted when `pairs_prefiltered` is 0**, through the model's existing `_omit_unset` serializer. A
  record of a run that skipped nothing keeps its v0.10.4 bytes.
- `pairs_compared` keeps its meaning: "Pairings the run computed". So does `starts` / `iterations_total` /
  `iterations_max` / `pairs_capped`. A filtered pair adds to none of them.
- The mission's contracts row 06 (`pairs_prefiltered` and the pre-filter record) is this.

### C. Profile and speed up the pairing (Q-K2 C)

- **Profile first.**
  - Run `cProfile` (stdlib) over one stored block's pre-dedup replay through the host line. Use the largest
    per-pair cost: CPA, 49 ms per pair.
  - Write the top functions by cumulative and own time into the proof and into the profile document (below).
  - PM-D1's expectation: `pair_rmsd`'s starts and alternations (`_starts`, `_best_for_start`, `assign`, `_fit`)
    dominate. The profile decides, not this expectation.
- **What a speedup may change: wall time only.** It must leave every recorded value **bit-identical**:
  - every merge list and every `DedupMergeRecord` (`rmsd_angstrom`, `max_displacement_angstrom`, `moved_atom`,
    margins, `in_gap_bool`);
  - `starts`, `iterations_total`, `iterations_max`, `pairs_capped`, `n_classes`, `largest_class`;
  - every `rmsd_to_seed`.

  Allowed in kind: vectorising, caching what is recomputed per pair (for example per-structure centring, the
  reference's per-start frames, distance matrices), and avoiding repeated allocation.
- **Not allowed here:** fewer starts, an early exit across starts, a looser iteration cap, a different assignment,
  or anything else that changes a count or a float. Each would change ADR-0098 decisions 1 or 7 (CANON). A speedup
  that needs one is a stop-and-report to the lead with its measured gain, and it is not built in this slice.
- **A null result is a pass** (TJ's rule above). If no allowed change gains measurably, the proof says so with the
  profile, and no source changes for C.

### D. The replay (the slice's proof; M-6: there is no runtime guard)

**Where it runs:**
- In the worktree `<home>/.cache/eta-rxncat-tmp/r0105/wt` (detached; resolve left it at `ee61631`), or a fresh
  worktree. Never in the main checkout.
- Check it out detached at each sha in turn: `git -C <wt> checkout --detach <sha>`. The proof records the sha
  before each run.
- PM-D1's harness is the model: the v0.10.4 slice 06 driver `ru_replay.py` (sha256 `38a87b26…`) wrapped by
  `<home>/.cache/eta-rxncat-tmp/r0105/scripts/pmd1.py`.
- The stores are PM-D1's private copies under `<home>/.cache/eta-rxncat-tmp/r0105/pmd1/stores/{cpa,ru,nhc}/`,
  opened read-only.
- The new harness goes in scratch, and its sha256 goes in the proof.

**Two runs, one job each, through the host line** (SR-2: `--ram-mb 4096`, blocking host check first, `--wait-s` ≤
3600, `TMPDIR` on disk; PM-D1 took about 39 min for all three cases):
1. **Before:** at slice 05's audited commit (this slice's parent sha).
2. **After:** at this slice's commit.

**Gates. Each is a stop-and-report on failure, never a re-tune:**
- **Byte-identical merge lists** on all six sampler blocks (`DedupMergeRecord` dumps compared as JSON bytes, in
  order), with the same distinct starts and the same searched set.
- **The 40 ensemble merges:** re-decide each TS ensemble's merges from the stored members' `ts_opt` geometries
  through the built `EnsemblePairing`, before and after. Merges and `rmsd_to_seed` must be bit-identical.
- **The minima (species) dedups:** replay every stored species dedup the builder can map to stored geometries
  through `dedup.py`, before and after, with identical merges.
  - State the search: which runs, which species, how they were mapped.
  - Give the count of those that could not be mapped (PM-D1 could not map them) as a coverage gap, never silently.
- **No merged pair above 0.061.** The proof states the largest relative moment difference over every merged pair
  in the before run (expected 0.0306, unless slice 05's CX₃ rule changed an atom set; expected 0 CX₃ candidates).
  A merged pair above the tolerance is stop-and-report to the lead and TJ (ADR-0106 decision 2).
- **Counts:** for each block, `pairs_compared(after) + pairs_prefiltered(after)` = `pairs_compared(before)`.

**Report (as measured, never tuned):**
- Per case: pairs skipped (fraction); replay wall before → after; per-pair pairing cost before → after (C's
  effect); and the share of the job's wall time before → after.
- Shares use v0.10.4's method: replay minutes over the job wall derived from v0.10.4's Phase 3 body §6, an upper
  bound. Give the 10 % line's verdict per case.
- NHC and CPA above 10 % is the expected result under A alone. It is stated plainly with its numbers.
- Write the profile and the report as `docs/prd/v0.10.5/dedup_prefilter.md`, plus a JSON beside it with the
  per-case numbers that the Markdown's numbers are derived from (SR-4: doc claims derived from records).
- Cite the pairing as the README does: Vásquez-Pérez, *J. Chem. Theory Comput.* 2026, doi 10.1021/acs.jctc.6c00545,
  already verified in README References. No new citation.

### E. Pins (SR-4; count before building)

- **Stored records never re-run,** so the v0.10.4 fixtures that hold `pairs_compared`
  (`tests/fixtures/v0.10.4/{cpa-aza-cope-falcone2021,nhc-michael-wang2020,ru-metathesis-martinez2022}.uma-ens/scheduler_run.json`)
  do not move. Their dump tests must stay green.
- **Fresh-run tests and snapshots that dedup.** At `ee61631`, `pairs_compared` appears in
  `tests/unit/conformers/{test_dedup_fallback,test_dedup_sites}.py`,
  `tests/unit/orchestrator/{test_dedup_fallback_record,test_dedup_sites_ts,test_species_dedup_records}.py` and
  `tests/unit/orchestrator/data/no_embedding_{default,fallback}_record.json`. The builder also counts
  `test_dump_stability`, `test_case_dump_pins`, `test_plan_compat_v090`, `test_no_embedding_plan` and the
  `assert_json_close` users.
- **Pre-ruled move, and the only one:** a fresh-run test whose ensemble holds a pair above the tolerance may change
  only as follows:
  - `pairs_compared`, `starts` and `iterations_total` fall by exactly that pair's amounts;
  - `iterations_max` / `pairs_capped` change only if that pair set them;
  - `pairs_prefiltered` and the tolerance field appear;
  - the identity `pairs_compared + pairs_prefiltered` = the old `pairs_compared` holds.

  Every merge, every RMSD and every other field stays byte-identical. Each moved pin is named in the proof with
  before → after.
- **Anything else that moves is a stop, not a re-pin:** a merge, an RMSD, a stage key, a `plan_sha256`, or a pin
  outside the list above.

**Lore:** ADR-0106 (PROPOSED at compile), amending ADR-0098 decisions 4 and 7. Seats never approve.

## 1. The Confidence Mandate

**Score: 9/10.**

**Settled:**
- PM-D1 measured the filter on the same six blocks and 40 merges this slice replays. At ×2, no merged pair is
  skipped, and the harness reproduces every block's record.
- Resolve read `pairing.py` (`EnsemblePairing`, `Comparison`, `pair_rmsd`), every `compare` call site,
  `DedupPairingRecord` and its serializer, and the test files that pin `pairs_compared`, all at `ee61631`.
- The one record-bearing non-merge site (the seed RMSD) is named and excluded.
- TJ ruled that a null speedup passes.

**Residuals:**
- **C's yield is unknown until profiled.** The slice passes either way, but only bit-identical speedups are in
  scope, which may leave little.
- **The minima-dedup coverage** depends on what can be mapped. The gap is stated, not hidden.
- **The small-moment floor** is a builder-measured constant that ADR-0106 does not name. It only makes the filter
  skip less.

## Mini-requirements

1. The pre-filter in `EnsemblePairing` at 0.061 on the five merge-deciding sites. The seed-RMSD measure and the
   mirror check stay unfiltered. Energy is never read.
2. The small-moment floor, a fail-safe that only reduces skips.
3. `pairs_prefiltered` and the tolerance field, both omitted when nothing was skipped. `pairs_compared` and the
   other counts keep their meaning.
4. The profile, plus any bit-identical speedup. A null result is reported as a pass.
5. The before/after replay: byte-identical merges on six blocks, 40 ensemble merges and every mappable minima dedup.
   No merged pair above 0.061. The shares reported as measured, in `docs/prd/v0.10.5/dedup_prefilter.md` + JSON.
6. Only the pre-ruled pin moves.

## 3. Implementation Plan (Task List)

- [x] Run `hyper_codegraph.py index`. Set progress to `executing`. Record the Start sha. Count the byte pins and
  fresh-run snapshot tests (SR-4), and list which hold a pair the filter would skip.
- [ ] Profile: `cProfile` on CPA's pre-dedup through the host line, at the Start sha in the worktree. Write the top
  functions into the proof.
- [x] The filter, the floor and the record fields in `pairing.py` / `selectivity_models.py`, and the seed-RMSD's
  unfiltered path in `ts_ensemble.py`.
- [ ] Any bit-identical speedup the profile supports, each with its measured per-pair gain. Any that is not
  bit-identical goes to the lead (stop-and-report).
- [ ] Tests (`tests/unit/conformers/`):
  - a pair over the tolerance: no pairing is computed (count the pair calls), `same` is false, `pairs_prefiltered`
    rises;
  - a pair under it: the pairing decides, unchanged;
  - the moments are invariant to rotation, translation and atom permutation;
  - the floor: a near-linear structure and a copy with noise in its smallest moment is not skipped, and the pairing
    merges it;
  - the seed-RMSD site gives an over-tolerance candidate its `rmsd_to_seed`;
  - the mirror path is never filtered;
  - the record: both fields are omitted at 0, and an old record round-trips to the same bytes;
  - each speedup: the pairing's outputs (permutation, RMSD, max displacement, starts, iterations) are bit-identical
    to the unmodified functions on a fixed set of structures.
- [x] Mutations, each with the test that catches it:
  - remove the filter (the skip test fails);
  - tolerance → 0.0 (the under-tolerance test fails);
  - drop the floor (the floor test fails);
  - route the seed-RMSD through the filter (the seed test fails);
  - make the filter return `same=True` on a skip (the skip test fails).
- [ ] The before and after replays through the host line. Compare. Write `docs/prd/v0.10.5/dedup_prefilter.md` +
  JSON.
- [ ] Gates through the line. Commit named files. Run the updater once. Write the proof. Hand back with the shares,
  the profile verdict and the floor value for TJ's page.

## 4. The Negative Space (Constraints)

- **DO NOT** use any energy (CREST, GFN-FF, eta's own) in a skip or a merge (ADR-0097, ADR-0044). No option B.
- **DO NOT** tune the tolerance to meet 10 %, or set it from anything but PM-D1's ×2 rule. A missed target is
  reported.
- **DO NOT** change D, the 0.125 Å RMSD thresholds, the guard, the free-rotor rules, the start set, the iteration
  cap, `MAX_ASSIGNMENT_*` or any operator. **DO NOT** build a speedup that changes a recorded count or float.
- **DO NOT** filter the seed-RMSD measure or the mirror check.
- **DO NOT** move a pin outside §E's pre-ruled move, a stage key or a `plan_sha256`. **DO NOT** make the tolerance
  a plan option.
- **DO NOT** replay in the main checkout, or open a store other than a private copy read-only.
- **DO NOT** run an engine. **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`. **DO NOT** add a
  dependency. **DO NOT** edit or approve lore.

## Proof contract

- [ ] Start sha; the pin count and the list of fresh-run tests that hold a skipped pair.
- [ ] The profile (command, job line, exit, wall, peak RSS, top functions), and each speedup with its per-pair gain
  and bit-identity test, or "null: no allowed change gains measurably".
- [ ] The tests and each mutation with the test that caught it. The floor's value and reason. The record field
  names.
- [ ] Both replays: job lines, shas, exits, walls, peak RSS. Per block: merges identical (yes/no, with byte
  counts), the count identity, and skips. The 40 ensemble merges. The minima dedups (mapped, unmapped, the search).
  The largest merged-pair moment difference.
- [ ] The shares before → after per case, against 10 %, and the document's path.
- [ ] Each pre-ruled pin move with before → after.
- [ ] ruff check, the ruff format oracle, mypy, the full suite and the scrub, each with command and exit.

## Source material

- `src/eta_rxncat/conformers/pairing.py` (~682-745 `pair_rmsd`, ~1000-1133 `Comparison` and `EnsemblePairing`);
  the five merge sites and the seed site listed in §A; `src/eta_rxncat/core/selectivity_models.py` ~583-625
  (`DedupPairingRecord`); `src/eta_rxncat/thermo/_geometry.py` (`inertia_tensor`), `thermo/masses.py`.
- ADR-0098 (CANON; decisions 1, 4, 7, 8), ADR-0097, ADR-0044, ADR-0106 (PROPOSED).
- PM-D1: `<planning>/v0.10.5-charged/resolve/PMD1.md` and `PMD1.json`; the harness and stores under
  `<home>/.cache/eta-rxncat-tmp/r0105/{scripts,pmd1}/`; the v0.10.4 slice 06 driver
  `<home>/.cache/eta-rxncat-tmp/s06/ru_replay.py`.
- `docs/prd/v0.10.4/PHASE3_BODY.md` §6 (the job walls and the share method).

## Intent visual

N/A (non-visual slice).

## Slice rules

SR-1…SR-8 as in the mission SPEC §5 "Slice rules", verbatim. SR-2 applies to the profile and both replays (CPU,
`--ram-mb 4096`).

## Status

- compiled

## Dependencies

- Slice 05 (OPR.0.10.5.5): it edits `pairing.py` last before this slice (and slice 04 before it).
- Slice 07 (verdict) depends on this slice: it quotes the shares and the profile result.
