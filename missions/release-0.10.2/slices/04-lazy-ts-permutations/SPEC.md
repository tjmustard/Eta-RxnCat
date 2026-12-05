---
id: OPR.0.10.2.4
slice: 04-lazy-ts-permutations
mission: release-0.10.2
status: active
stage: wip
verified: "2026-12-05 against scaffold (hyper_scope slice create)"
created: "2026-12-05"
intent: "Build the TS ensemble's automorphism relabelling table only when a candidate can be compared with the seed, so a seeds-only ensemble never fails dedup_capped, with one high-symmetry unit test, the CHANGELOG scope-change line and no value, plan or tolerance change."
depends_on: [OPR.0.10.2.1]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_selectivity
parent: null
hacf_touches: [src/eta_rxncat/orchestrator/ts_ensemble.py, tests/unit/orchestrator/test_seeds_only_window.py, CHANGELOG.md]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: A seeds-only TS ensemble builds no relabelling table (lazy permutations)

## Intent

Stop a seeds-only TS ensemble from failing `dedup_capped` when there is nothing to compare with the seed:
`run_ts_ensemble_detailed` builds the automorphism (relabelling) table only when the ensemble can compare a
candidate with the seed (mission R19, T8; TJ Q-H1 B, 12-05). This is the one `src/` change of v0.10.2 besides
the version, about 10 lines, with one high-symmetry unit test and a CHANGELOG line. No value, plan, tolerance,
`case.yaml` or `PM.json` changes. Slice 02 (the NHC heavy run) reruns from its start after this slice is
audited.

Context the builder needs (re-derived by resolve at `99c8bfd`, 2026-12-05; re-derive any `~` line that moved):
- **The cause (slice 02 halt, mission R19).** `src/eta_rxncat/orchestrator/ts_ensemble.py` ~718-723: after
  the seed passes the chemistry, gate and face checks, `permutations_and_atoms(seed_final.symbols, seed_bonds,
  options.max_automorphisms)` enumerates every H-included automorphism of the seed graph and returns
  `fail("dedup_capped", seed_result)` past the cap. The NHC TSs have 1,990,656 (heavy atoms only: 192) against
  the default 100,000, so both UMA TS nodes stopped `stopped:dedup_capped` with converged, checked seeds.
- **Where the table is used.** Only the local `rmsd()` closure (~725) uses `perms`/`atoms`: at the candidate's
  `rmsd_to_seed` (~937) and in the R2 merge loop (~955). A seeds-only search returns the seed as its one sample
  (`ts_sampler.search_ts_samples` ~629-631, before the sampler's own table at ~683), so `others` is empty, no
  candidate besides the seed is appended, and the merge loop never calls `rmsd()` on a single candidate.
- **Other builds checked (no change):**
  - `conformers/ts_sampler.py` ~683: not reached under `seeds_only_bool` (early return ~629). Out of this
    slice's touches.
  - `orchestrator/refine.py` `_merge_shapes` ~721: already returns before the build with fewer than 2 members.
  - The seed's thermo symmetry (`thermo/symmetry.py`) caps to σ = 1, `sigma_provisional_reason`, never a
    failure (the mission's "σ provisional" known issue).
- **The required behaviour:**
  - `options.seeds_only_bool` true → no `permutations_and_atoms` call in the ensemble, no cap check, no
    `dedup_capped`; the ensemble has its seed member as today for a small graph.
  - Every other ensemble (a sampler runs) → the table is built **at the same point as today** (after the
    face checks, before CREST and `search_ts_samples`), so a capped graph fails `dedup_capped` before any
    sampling, exactly as today. Do **not** move the build to the first `rmsd()` call: under a sampler,
    `search_ts_samples` builds its own table on a graph without the forming bonds (at least as many
    automorphisms) and raises `DedupCappedError`, which the ensemble does not catch there, so a deferred build
    would turn today's `dedup_capped` outcome into an uncaught error.
  - The cap, its default (100000) and every option are unchanged. Keep `rmsd()` typed for mypy (for example an
    `assert` that the table exists inside it); a seeds-only ensemble that reached `rmsd()` would be a bug, and
    the assert says so.
- **The test** (one new test, amend no existing assertion): in `tests/unit/orchestrator/test_seeds_only_window.py`
  (its `surface.ensemble` toy and `SEEDS_ONLY` options), a seeds-only ensemble with `max_automorphisms: 1`
  (the toy seed has more than one automorphism; assert that in the test from `permutations_and_atoms` raising
  `DedupCappedError` at cap 1, so the premise is checked, not assumed) ends with its seed member and no
  `failed_reason`. The "with a candidate" side is the existing
  `tests/unit/orchestrator/test_frozen_atoms.py::test_a_capped_ts_seed_fails_dedup_capped` (default sampler,
  cap 1 → `dedup_capped`, `sampler_used is None`), which must stay green **unchanged**; name it in the proof.
  No 2M enumeration anywhere.
- **Mutations (the auditor runs both ways; do them first in a worktree):** (M1) the new test fails on the
  file at `99c8bfd` (`failed_reason == "dedup_capped"`); (M2) with the guard removed (always build) the new test
  fails; (M3) with the build deferred to the first `rmsd()` call, `test_a_capped_ts_seed_fails_dedup_capped`
  is expected to fail or error (resolve's reading, not run); if it passes, that is a finding
  about this spec: stop and report. Record each command and its result.
- **CHANGELOG.** Add an `## [Unreleased]` block above `[0.10.1]` (slice 03 renames it `[0.10.2]`) with one
  `### Fixed` line: a seeds-only TS ensemble no longer fails `dedup_capped` on a graph with more automorphisms
  than `max_automorphisms`, because nothing is compared with the seed; and one `### Changed` line recording the
  scope change TJ asked for: v0.10.2 was planned with no `src/` change except the version; this ~10-line fix is
  the one exception (TJ, 2026-12-05). Name the broader fix (heavy-atom-only permutations for large non-metal
  graphs) as planned for v0.11.0. No queue id, seat or home path.
- **Ledger.** `src/eta_rxncat/orchestrator/ts_ensemble.py` maps to `eta_rxncat_selectivity` (this slice's
  `node_id`; `hyper_ledger.py impact` at `99c8bfd`). `spec/compiled/architecture.yml` is **not** in
  `hacf_touches` (slice 01 field note: `ensure-node --from-spec` adds it). Updater once, after the commit.
- **Seat rules (every slice; mission §5 Slice rules SR-1…SR-7 are normative):**
  - **SR-1 Publish:** `python3 tools/publish_scrub.py` exits 0 before each commit; placeholders in proofs;
    no queue ids, seat addresses or home paths in commits.
  - **SR-2 Heavy runs:** none; no engine. The full CPU suites go through the host line:
    `python3 <rig spec>/bin/hacf-host.py job run --job v0102-s04-suite --rig eta-rxncat-hacf --ram-mb 4096 --
    bash -c '<host check> && <command>'` (6 GiB floor, no `--gpu`, `--wait-s` ≤ 3600). Exit 75 or 3 = re-submit,
    never a verdict (3 also wakes the lead). Record each `job run` line and exit.
  - **SR-3 Candidates:** never read `spec/archive/` or `tests/candidate_outputs/`.
  - **SR-4 Lessons:** `uv run --no-sync` in the main checkout; never uv in a worktree (worktree runs use the
    main `.venv` python with `PYTHONPATH=<wt>/src`).
  - **SR-5 Process:** index first; updater once after the commit; named-file staging; the two footer lines; no
    `--no-verify` / `--amend`; no push, tag or promote; ruff format oracle with the two `--extend-exclude`.
  - **SR-6 Citations:** none needed (no ΔG shown).
  - **SR-7 Clean room:** never open Eta_Scripts or nMAP.

## 1. The Confidence Mandate

**Score: 9/10.** The cause is read in code and confirmed by slice 02's stored rows; the only caller of the
table in the ensemble is the local `rmsd()`; the seeds-only path returns its one sample before the sampler's
table. Residual: a plan-level path after the ensemble that resolve did not find also enumerates the full
H-included group for a seeds-only TS; slice 02's rerun is the check, and its stop rules hold.

## Mini-requirements

1. A seeds-only ensemble calls no `permutations_and_atoms` and cannot fail `dedup_capped`.
2. A sampled ensemble builds the table where it does today; a capped graph still fails `dedup_capped` before
   sampling; cap and default unchanged.
3. One new unit test (seeds-only, cap 1, premise asserted); `test_a_capped_ts_seed_fails_dedup_capped`
   unchanged and green; mutations M1–M3 recorded.
4. CHANGELOG `[Unreleased]` Fixed + Changed lines (TJ's scope change).
5. Oracle green; CPU suites through the host line; scrub exit 0; updater once.

## 3. Implementation Plan (Task List)

- [ ] Index; re-derive the cited lines at the slice start.
- [ ] Worktree at the start: write the test; M1 (fails on old code).
- [ ] The guard in `ts_ensemble.py`; M2 and M3 in the worktree.
- [ ] CHANGELOG lines.
- [ ] Ruff, format oracle, mypy, the orchestrator unit tests; the full CPU suite via the host line; scrub.
- [ ] Commit (named files); proof; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change `max_automorphisms`, its default, any plan, `case.yaml`, `PM.json`, a tolerance or a value.
- **DO NOT** touch `ts_sampler.py`, `refine.py`, `_rmsd.py`, `species.py` or thermo symmetry.
- **DO NOT** defer the build to the first `rmsd()` call (M3).
- **DO NOT** change any existing test assertion; a red existing test is stop-and-report.
- **DO NOT** run an engine or any heavy E2E; no `--gpu`.

## Proof contract

- [ ] The `ts_ensemble.py` diff and its line count (requirements 1, 2).
- [ ] The new test's name, its pass, and M1–M3 commands with results; the unchanged capped test green
      (requirement 3).
- [ ] The CHANGELOG diff (requirement 4).
- [ ] Oracle commands and exits; the `job run` line, exit and suite counts; scrub exit; updater output
      (requirement 5).

## Source material

- Mission §5 R19, T8; slice 02's halt record (its PROGRESS `blocked` line and the mission NOTES field note
  of 2026-12-05); `src/eta_rxncat/orchestrator/ts_ensemble.py`; `src/eta_rxncat/conformers/ts_sampler.py`
  `search_ts_samples`; `src/eta_rxncat/conformers/_rmsd.py`; `tests/unit/orchestrator/test_frozen_atoms.py`;
  `tests/unit/orchestrator/test_seeds_only_window.py`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.2.1 (audited). Slice 02 depends on this slice.
