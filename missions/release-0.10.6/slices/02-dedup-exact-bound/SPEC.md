---
id: OPR.0.10.6.2
slice: 02-dedup-exact-bound
mission: release-0.10.6
status: active
stage: wip
verified: "2026-12-13 against scaffold (hyper_scope slice create)"
created: "2026-12-13"
intent: "The dedup pre-filter becomes an exact RMSD lower bound from the singular values of the centred coordinates, so it skips pairs on every replayed case and never one the pairing would merge; merges stay byte-identical."
depends_on: [OPR.0.10.6.1]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_conformers
parent: null
hacf_touches: [src/eta_rxncat/conformers/pairing.py, src/eta_rxncat/core/selectivity_models.py, src/eta_rxncat/orchestrator/ts_ensemble.py, README.md, "tests/unit/**", "docs/prd/v0.10.6/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0044, ADR-0097, ADR-0098, ADR-0106, ADR-0108]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: an exact RMSD bound in place of the moments pre-filter

`depends_on`: slice 01 (OPR.0.10.6.1), which edits the same package. Node: `eta_rxncat_conformers`. The change also
touches `eta_rxncat_core` (`core/selectivity_models.py`: one serializer line and docstrings) and
`eta_rxncat_selectivity` (one comment in `ts_ensemble.py`). CPU only, with no engine. Both replays and the suites run
through the host line with `--ram-mb 4096`.

## Intent

Conformer dedup pairs every two structures exactly, at 8 to 14 ms a pair. v0.10.5 put a filter in front of it to skip
hopeless pairs, but its safety floor is so high that it skips none. This slice replaces it with a filter that skips 38
to 58 % of sampler pairs and can't skip a pair the pairing would merge.

TJ, Q-L2 (12-13): **"A: replace it (Rec)"**. The decision is ADR-0108 (PROPOSED), which replaces ADR-0106.

**The bound.** Let N be the number of atoms the pairing compares (`graph.keep`; free-rotor atoms are left out). Centre
each structure on the mean of those atoms. Let σ_k be the singular values of the N × 3 coordinates, in descending
order. For every atom mapping and every rotation:

> RMSD ≥ √( Σ_k (σ_k^a − σ_k^b)² / N )

- Renumbering and rotating multiply the matrix by an orthogonal one, so they leave σ unchanged. Mirsky's inequality
  (Mirsky, L. *Q. J. Math.* **1960**, *11*, 50–59, DOI 10.1093/qmath/11.1.50) gives the rest.
- The pairing merges only when its RMSD is inside the site's limit (`lt` or `le`). A bound over the limit rules out
  every mapping, so the skip is safe at both operators.

**The rule.** Skip when `bound > rmsd_max + 1e-9` (Å). The 1e-9 covers rounding only. It is not a tolerance.

**Compute σ with `numpy.linalg.svd(centred, compute_uv=False)`, and no other way.** Square roots of the eigenvalues of
XᵀX look equivalent and are faster, but on a flat structure their error reaches 1.1e-7 Å. The red team built 4,000
nearly flat pairs just under the limit: the eigenvalue form wrongly skipped 1,442 and the SVD form none (M-1). Put this
reason in the docstring, so nobody swaps it in later.

**What changes in the code** (line numbers at `da315b1`):

| Place | Change |
|---|---|
| `conformers/pairing.py` | A function that returns the bound for two arrays of kept atoms, and a module constant for 1e-9 Å. `_skips` (:1362) uses them |
| `pairing.py:138-187`, `:1251-1266` | Remove `PREFILTER_MOMENT_TOLERANCE_REL`, `prefilter_moment_floor`, `principal_moments` and `moment_difference`. Also remove `self._masses` and the two `thermo` imports (:83, :84) that only they use |
| `pairing.py`, `record()` (:1489) | Never write `prefilter_moment_tolerance_rel` |
| `core/selectivity_models.py` (:610-614, :647-650) | Keep both fields. Leave out `prefilter_moment_tolerance_rel` **whenever it is `None`**. Today it is left out only when `pairs_prefiltered` is 0, so a new record would carry a `null`. Correct the docstrings: the tolerance is read from v0.10.5 records and no longer written |
| Docstrings of `Comparison`, `EnsemblePairing`, `build`, `_skips`, `compare`, `measure`; the comment at `ts_ensemble.py:1231` | Describe the bound and cite ADR-0108 |
| `README.md`, References, "Conformers and alignment" | One entry for Mirsky 1960. `test_references.py` fails on a DOI in `src/` that the README doesn't list. Change nothing else there |

**What must not change.**
- The filter is on at the same five merge-deciding sites (`EnsemblePairing.build`). It is off for `rmsd_to_seed`
  (`measure`) and for both mirror checks, which call the constructor directly.
- `_skips` still returns false for coordinates that aren't two finite arrays of the graph's shape, so the pairing
  refuses those as before. A refused build skips nothing.
- A skipped pair still returns `same=False`, `prefiltered=True` and the identity fit with `start="prefiltered"`.
- Every merge, RMSD, displacement and `rmsd_to_seed`. `DEDUP_RULE` stays 2, so no stage key or `plan_sha256` moves.

**The count identity.** On the same inputs, compared + refused + skipped after equals compared + refused + skipped
before. Don't drop `refused`: a skipped pair may be one that the pairing would have refused.

## 1. The Confidence Mandate

**Score: 9/10.**

- Resolve prototyped the change on a copy of `da315b1` and ran the 24 unit-test files that touch the dedup: 711
  passed, 6 skipped, 4 failed. The four are in the table of pre-ruled tests below, and no other test moved.
- With one assertion of its helper corrected, `test_no_embedding_plan.py` passes with every pin unchanged. Two sampler
  records in each run now skip 5 and 4 pairs.
- The nearly flat pair below separates the two forms: over 60 seeds, the pairing merges all 60, the SVD form skips none
  and the eigenvalue form skips 34.
- The planning replay and the red team's adversarial run found no wrong skip.

Residual: the time saved is projected (about 2 minutes per case), not measured. Any measured saving passes.

## Mini-requirements

1. **US-003, the bound is a bound:** on every pair of the property test, bound ≤ the pairing's RMSD + 1e-9 Å.
2. **A distant pair is skipped without pairing:** `RotorFreeGraph.pair` is called 0 times, `same` is false and
   `pairs_prefiltered` is 1.
3. **A close pair is decided by the pairing,** with exactly the unfiltered pairing's result and record bytes.
4. **No wrong skip at the limit:** the nearly flat pair merges. With the eigenvalue form the same test fails.
5. **The records:** a run with no skip keeps its bytes. A run with skips writes `pairs_prefiltered` and no tolerance. A
   v0.10.5 record that holds both fields loads and writes back byte for byte.
6. **Nothing else moves:** the three replayed cases give byte-identical merges, distinct starts, searched sets and
   `rmsd_to_seed`.

## 3. Implementation Plan (Task List)

- [x] Run `hyper_codegraph.py index`. Set progress to `executing`. Record the Start sha. Count the byte pins and
  fresh-run snapshot tests (SR-4).
- [x] The **before** replay at Start (see "The replay" below).
- [x] Write the skip test and the nearly flat test first. See the skip test fail at Start. Use a 6-carbon chain,
  straight and folded (`chain_xyz(6)`): its bound is 0.49 Å, and today's filter doesn't skip it. Today's filter does
  skip the 12-carbon pair, so that one wouldn't fail.
- [x] The bound, `_skips` and `record()`. Remove the old constants and functions.
- [x] The serializer line and the docstrings.
- [x] The README entry. Check the DOI, title, pages and year at Crossref, and record the check.
- [x] Update the pre-ruled tests.
- [x] The property test: at least 1,000 seeded pairs. Use random rotations, translations, atom orders that are
  automorphisms, and noise of 0.05 to 0.2 Å, some of it aimed along the principal axes, where the bound is tight. Cover
  a linear, a planar, a spherical, a generic, a four-atom and a two-atom structure. State how many pairs merged.
- [x] Mutations, one at a time (list below).
- [x] Commit the code. Run the **after** replay at that commit and compare. Write the report.
- [x] Gates through the line. Commit named files. Run the updater once. Write the proof. Hand back to the lead.

### Tests that may change (pre-ruled; any other test that moves is a stop)

| Test | Change allowed |
|---|---|
| `test_dedup_prefilter.py`: the pinned tolerance and floor | Delete |
| same: over the tolerance; under the tolerance; the moments ignore rotation and atom order | Rewrite for the bound |
| same: the near-linear copy; the band; the bowed copies; the diiodobenzene copies | Keep every structure and the assertion that the pairing merges it and the filter doesn't skip it. Drop only the assertions about moments, the floor and round 1's floor. These are the v0.10.5 audit's counter-examples |
| same: the record omits both fields at zero | Rewrite for the three record shapes of requirement 5 |
| same: mirror checks, the two bit-identity tests, the v0.10.4 round trip | No change |
| `test_dedup_prefilter_ts.py` | The toy's members lie inside the bound and the floor it patches is gone. Force `_skips` to return true instead: every member must still get the pairing's `rmsd_to_seed`, never a `prefiltered` fit |
| `test_no_embedding_plan.py` | `undo_prefilter` expects `prefilter_moment_tolerance_rel` to be `None`. `moved == []` becomes the measured list, `[(5, 25, 202), (4, 26, 210)]` in resolve's run for both parameter sets. **No pin or snapshot changes** |
| `test_dedup_sites_ts.py` | Comments, and the count assertion written with `pairs_refused`. It passed unchanged in resolve's run |

### The nearly flat pair (N = 24, carbons in a chain, limit 0.125 Å, `lt`)

1. Draw 24 random (x, y) points with a spread of 6 Å. Set z = 0 and centre them.
2. Draw a random vector z. Make it orthogonal to the ones vector and to both columns, and scale it to a root mean
   square of 1.
3. Structure A has heights 1e-7 · z and is then turned by a random rotation. Structure B has heights
   (1e-7 + 0.125 − 3e-9) · z.

Their true RMSD is 3e-9 Å under the limit. With `numpy.random.default_rng(seed)`, seeds 0, 1, 3, 4, 5, 6, 8 and 9
tripped the eigenvalue form in resolve's run (draw order: points, z, rotation by QR). Test several seeds, because one
depends on the last bits of the arithmetic and eta runs on two numpy versions.

### Mutations (each turns a named test red)

1. The filter removed.
2. The eigenvalue form in place of the SVD.
3. The division by N dropped.
4. The centring dropped.
5. All atoms used in place of the kept ones. Test it on the bound itself, with a pair that differs only by a turned
   methyl: the bound is 0 within rounding on the kept atoms, and not on all of them.
6. A skip returned as `same=True`.
7. `rmsd_to_seed` routed through `compare`.
8. The constructor's default set to filter (the mirror checks).
9. The serializer line as it is today (a `null` tolerance is written).

### The replay

- **Inputs:** the v0.10.4 stores for CPA, Ru and NHC, as private copies at
  `<home>/.cache/eta-rxncat-tmp/r0105/pmd1/stores/{cpa,ru,nhc}/`. Open them read-only. No engine runs.
- **Harness:** start from `<planning>/prefilter-raw/pf.py` (sha256 `ee257ba8…`). It wraps the driver
  `<home>/.cache/eta-rxncat-tmp/s06/ru_replay.py` (sha256 `38a87b26…`). The comparison script
  `<home>/.cache/eta-rxncat-tmp/s0106/compare.py` (sha256 `fbc22f2c…`) is the v0.10.5 model. The harness asserts an old
  import path, calls `prefilter_moment_floor` and computes the bound by the **eigenvalue** form: change all three.
- **Run it** in a detached worktree, never in the main checkout: once at Start, once at this slice's commit. Each run
  took 3 to 5 minutes per case in v0.10.5. Remove the worktree afterwards.
- **Gates.** A failure of any one is stop-and-report:
  - merges byte-identical on the six sampler blocks and the ten TS ensembles, with the same distinct starts, searched
    sets and `rmsd_to_seed`;
  - the four species dedups that map (Ru int4atrans and NHC M4, both levels) identical;
  - every skipped pair also paired in full, outside the timing, and none of them the same structure;
  - the count identity on every block;
  - some pairs skipped on all three cases.
- **Coverage gaps to state:** NHC's R2 species dedup (both levels) doesn't map to stored inputs, and the conformer pool
  pre-dedup's inputs aren't stored.
- **Report** in `docs/prd/v0.10.6/dedup_exact_bound.md`, with a JSON beside it that every number comes from. Per case:
  pairs, pairs skipped, wrong skips, replay time before and after, and the share of the v0.10.4 job before and after, by
  v0.10.5's method (`docs/prd/v0.10.5/dedup_prefilter.md`). Expect skips of about 57.8 % (CPA), 52.9 % (Ru) and 38.3 %
  (NHC). Report what you measure.

## 4. The Negative Space (Constraints)

- **DO NOT** form XᵀX or XXᵀ, or use `eigh` or `eigvalsh`, to get the bound.
- **DO NOT** widen 1e-9 or add a tolerance to make a test or a replay pass. A wrong skip means the code is wrong.
- **DO NOT** read an energy, a mass or the displacement limit D in the filter.
- **DO NOT** filter `rmsd_to_seed` or a mirror check.
- **DO NOT** change the pairing, its starts, the guard, the rotor rules, the 0.125 Å limits or an operator.
- **DO NOT** remove `prefilter_moment_tolerance_rel` from the model: it would break loading a v0.10.5 record.
- **DO NOT** add a plan option, a record field or a stage key.
- **DO NOT** change a pin, a snapshot or a test outside the table above.
- **DO NOT** edit the CHANGELOG or the README beyond the one reference entry. Slice 05 does.
- **DO NOT** replay in the main checkout, or open a store other than the private copies.
- **DO NOT** edit or approve lore. **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`.

## Proof contract

- [x] The skip test red at Start and green at the end (command, exit).
- [x] The property test: pairs, merged pairs, and the largest bound ÷ limit among the merged ones.
- [x] The nearly flat test, with its result under the eigenvalue form, in both numpy versions.
- [x] Each mutation with the test that caught it.
- [x] Every test that moved, matched to its row in the pre-ruled table. The `moved` list before and after.
- [x] Both replays: job lines, shas, exits, walls, peak RSS, harness sha256, and each gate's result per case.
- [x] The report's path, and the shares as measured.
- [x] The Crossref check of the Mirsky entry.
- [x] ruff check, the ruff format oracle, mypy, the full suite in both numpy versions (through the line) and the scrub,
  each with its command and exit.

There is no novel output in this slice: nothing goes to `tests/candidate_outputs/`.

## Source material

- `src/eta_rxncat/conformers/pairing.py` (:136-187, :592 `_centred`, :747 `pair_rmsd`, :1122 `RotorFreeGraph`, :1181
  `Comparison`, :1221 `_refused_pair`, :1251-1500).
- `src/eta_rxncat/core/selectivity_models.py` (:595-651); `src/eta_rxncat/orchestrator/ts_ensemble.py` (:1225-1240).
- The merge sites, which need no edit: `conformers/dedup.py:102`, `conformers/generate.py:353`,
  `conformers/ts_sampler.py:820`, `orchestrator/refine.py:853`, `orchestrator/ts_ensemble.py:1254`.
- `tests/unit/conformers/test_dedup_prefilter.py`; `tests/unit/orchestrator/{test_dedup_prefilter_ts,
  test_dedup_sites_ts,test_no_embedding_plan}.py`; `tests/unit/test_references.py`.
- `docs/prd/v0.10.5/dedup_prefilter.md`, and the v0.10.5 slice 06 proofs (the same replay, and the audit's
  counter-examples).
- `<planning>/PREFILTER_MEASURE.md`. The mission SPEC §5 and §7. ADR-0044, ADR-0097 and ADR-0098 (CANON); ADR-0106
  (CANON until TJ approves ADR-0108); ADR-0108 (PROPOSED).

`<planning>` is the lead's folder for this release, `drafts/v0.10.6-ir/`.

## Intent visual

N/A (non-visual slice).

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules". SR-2 applies to both replays and the suites (`--ram-mb 4096`).

## Status

- compiled

## Dependencies

- Slice 01 (OPR.0.10.6.1). Slice 04 depends on this slice, and slice 05 quotes its report.
