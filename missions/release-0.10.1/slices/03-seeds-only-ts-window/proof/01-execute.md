---
slice: OPR.0.10.1.3
candidate_sha: 5aeb3a7
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: full suites exit 0 in both numpy forks;
  default digests, keys and records byte-equal to Start"
---

# Slice 03 builder evidence (not a QA verdict)

Code commit `5aeb3a7`, Start `7a316c4` (HEAD when execution began; the dispatch named `9f99d56`,
one slice-01 audit commit earlier). `b1fe0f7` (resolve's A1 amendment) landed during the build and
is inside `Start..HEAD`; it is not this slice's work.

## Requirements 1–2: seeds-only, with call counts

`tests/unit/orchestrator/test_seeds_only_window.py` spies on `conformers.generate._embed` and
`conformers.ts_sampler._embed_fragment`:

- species: 0 embedding calls, members exactly the seeds (ids `2n+i`); the default run makes 2; a
  seeds-only seed that fails to optimize leaves no member and still embeds nothing;
- bind: `seeds_only_without_seed:R`;
- TS: 0 fragment embeddings, no random generator built, 0 pre-relaxations, one `ts_opt` row, one
  member (`seed`).

## Requirement 3: the window

Synthetic Hessian with both C–C forming bonds at 1.75 Å: `forming_distance_out_of_window` at the
default, identity passes with [1.55, 2.55]. Covered: direct (`run_transition_state`), ensemble seed
and re-searched members, fallback (`run_ts_with_fallback`), scheduler run, scheduler refinement
recipe, and the scheduler's candidate call (`test_scheduler_wiring.py`). An element-pair entry
still wins.

## Requirements 4–5: digests, keys, records

Before any source edit, a scratch dump at Start recorded: 16 plans under `tests/e2e/data/**`, the 8
`tests/fixtures/v0.9.0/*/plan.json` (each equal to its recorded `plan_sha256`), and for the three
fake-engine toy runs (15, 17, 29 rows) the stage keys, the store payloads without wall times, the
result projection and the whole record without times. Two dumps at Start were byte-equal
(`cmp` exit 0); the dump after the change was byte-equal to them (`cmp` exit 0). It ran in the
extras fork only. Committed tests pin the 10 e2e9 digests, the 8 fixture digests and the three
stage-key digests; `test_plan_digest_pins.py` and `test_plan_compat_v090.py` pass unchanged.

## Full suites (shared host line, `--ram-mb 4096`, in-slot host check)

- `hacf-host.py job run --job exec1013-extras --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c
  '<host check> && timeout 3000 uv run --no-sync pytest -q -p no:cacheprovider'`: exit 0,
  4325 passed, 1 skipped, 248 deselected; MemAvailable 18934 MB; check ok.
- `--job exec1013-noextras`, scratch venv outside any worktree (numpy 2.5.5): exit 0,
  4322 passed, 4 skipped, 248 deselected; MemAvailable 19271 MB; check ok. The venv was built with
  `uv venv`, `uv export --locked --no-hashes --no-emit-project`, `uv pip install -r`, then
  `uv pip install --no-deps -e <root>`; removed afterwards. The main `.venv` stays numpy 2.4.6.

Both runs were on the tree later committed as `5aeb3a7`.

## Other checks

`ruff check .` 0; `ruff format --check . --extend-exclude spec/archive --extend-exclude
spec/process` 0; `mypy` 0 (104 files); `python3 tools/publish_scrub.py` 0 (3350 files, 0
violations).

An earlier targeted run (`tests/unit/{orchestrator,conformers,core}`) was exit 1: 3 failed, 1445
passed. All three were existing tests pinning the old shape (below); fixed and rerun.

## Ledger

- `hyper_codegraph.py index`: `index: ok`.
- `hyper_ledger.py ensure-node --from-spec <spec>`: exit 0. It skipped the `tests/unit/**` glob and
  8 files owned by other nodes, and appended `conformers/options.py`, `conformers/generate.py` and
  `spec/compiled/architecture.yml` to `eta_rxncat_conformers`.
- `hyper_ledger.py ensure-node --id eta_rxncat_conformers --files
  'src/eta_rxncat/conformers/**,tests/unit/conformers/**,src/eta_rxncat/conformers/ts_sampler.py'`:
  exit 0; the list is as before (3 entries) and `git diff` of the ledger was empty. Reason: slice 01
  removed the ledger path from node file lists.
- `hypergraph_updater.py --from-diff 7a316c4 --apply --slice OPR.0.10.1.3 --json`: exit 0, run
  once. Dirty: conformers, core, scaffold, scheduler, selectivity, species_runner. Radius: 19
  nodes. Code graph `ok`. `unmapped`: mission files, `.claude` backups, `spec/archive/**`,
  `spec/process/**`, `tests/test_hacf_readme.py`, `uma_LICENSE.txt`. Scaffold is flagged by the
  untracked `docs/ROADMAP.md` (known single-revision behaviour); no tracked scaffold file changed.
- Lore stale hook: `ADR-0089`, `ADR-0090` marked stale (no copy-aside grant, so the write stands).

## Deviations and open points for the audit to rule on

1. `sample_ts_conformers` seeds-only returns one sample, source `seed`, as the SPEC says.
   `run_ts_ensemble_detailed` does not pre-relax or search it again: member 0 already is that
   search. So exactly one TS search runs per template.
2. `review/export.py` (not in `hacf_touches`, unchanged) re-validates stored Hessians with default
   thresholds. For a windowed node the review bundle would report the TS out of window although the
   run accepted it.
3. `plan_from_candidate` does not carry a base template's window onto the grafted templates. A
   seeds-only base species binding on a substituted node would be refused at bind (no seed). The
   SPEC says nothing about either.
4. A GFN2 level gates no forming distance (ADR-0047), so the window changes no GFN2 verdict gate.
   The scheduler window test substitutes the full-identity gate for that reason.
5. Beyond the SPEC: `generate()` raises `ConformerInputError` for seeds-only with no seed (a direct
   caller, past the binder). `run_ts_with_fallback` gained the keyword `forming_windows`.
6. Existing tests changed: the closed bind-code set gains `seeds_only_without_seed`; a stub bound
   template in `test_refine_scheduler.py` gains `forming_window_angstrom=None`; the candidate wiring
   test also asserts the windows passed.
7. Process slip: one scratch helper file outside the repository was written by a shell heredoc
   (seat rule: Write/Edit only), removed unused.
8. The review export and the candidate-plan gaps are not covered by a test.

Note (rebase onto v0.10.0): when this was recorded, v0.10.1's two lore proposals had the ids
v0.10.0 then released for other decisions. They were re-proposed as ADR-0089 and ADR-0090, and
the ids above are the new ones.
