---
slice: OPR.0.10.1.2
candidate_sha: 87c02c8
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: full suites exit 0 in both numpy forks;
  case compare byte-equal across two writes and both argument orders"
---

# Slice 02 builder evidence (not a QA verdict)

Code commit `87c02c8`, Start `d1d777f`. `bf029bb` (a spec commit on slice 05) landed during the
build and is inside `Start..87c02c8`; it is not this slice's work. Built to the mission contracts and
amendment A1. Offline only.

## Requirements 1–2: strict models and codes

`tests/unit/casestudy/test_casestudy_models.py`: both synthetic cases load; 37 mutations each give
`manifest_invalid` (unknown field, bad enum, YAML number in each decimal string, broken `checks_id`,
input cycle, unknown input, arity and unit mismatches, `delta_n`, standard states, temperatures,
duplicate ids, unknown references, sign gate with a margin, unreadable XYZ, queue id); a duplicate
key and bad YAML are refused; importing `casestudy` loads no `eta_rxncat.review` module.

`test_casestudy_check.py`: every check-time code from one mutated manifest, each giving exactly that
code: `sha256_mismatch`, `formula_mismatch`, `parity_invalid`, `transcription_unequal`,
`transcription_missing`, `derivation_mismatch`, `check_mismatch`, `known_mismatch_unconfirmed`,
`implausible_energy`, `gate_without_basis`, `gate_on_experimental`, `gate_on_gfn2`, `gate_on_figure`,
`gate_on_known_mismatch`, `margin_below_1`, `basis_outside_window`, `doi_not_in_readme`.

## Requirements 3–4: formulas and selectors

All seven formulas are used by the synthetic case and checked against hand arithmetic, including a
three-deep derivation. `standard_state_shift` equals `orchestrator/reaction.py`'s shift
(1.8943 kcal/mol at 298.15 K) with the A1 sign both ways and for Δn of both signs. `er_to_ddg` is
positive. `test_casestudy_compare.py`: `node_difference` (lists), a refinement level, `selectivity`
(signed key), `cycle`, a kJ/mol literature value, all on summaries from the real writer on fake
records; absent rows give `quantity_missing` or `plan_run_missing`; a gated `missing` is a `fail`.

## Requirements 5–6: determinism and CLI

`eta-rxncat case check tests/unit/casestudy/data/formulas/case.yaml`: exit 0, `OK ...`.
`eta-rxncat case compare` on two summaries, run twice and with the arguments reversed: exit 0 each,
byte-equal.

- `case_comparison.json`: `3d700386a48a90ff9e259b654c17b6a53ba86c71b7a4edf6faf5188a55c07ca9` (3 of 3)
- `comparison.csv`: `4382ff5d5d108bb7fef871ab1d23ce61aba30403ea294d4635dc001b5f2a1b76` (3 of 3)

All values are invented synthetic data. `test_case_cli.py` covers exit 1 on a gated fail, the code
lines and `manifest_invalid`.

## Requirement 7: documents

`docs/case-studies/POLICY.md` and `docs/prd/v0.10.1/DISCREPANCIES.md` (DV-01…DV-09, all `open`).
`tests/unit/test_references.py`: 15 passed.

## Checks

- Slice tests with `test_references` on the commit: 113 passed, exit 0.
- `hacf-host.py job run --job exec1012-suites --rig eta-rxncat-hacf --ram-mb 4096 -- bash <suites.sh>`:
  job exit 0, host check ok in the slot.
  - extras fork (numpy 2.4.6), `uv run --no-sync pytest -q -p no:cacheprovider`: 4423 passed,
    1 skipped, 248 deselected.
  - no-extras fork (numpy 2.5.5, scratch venv outside any worktree built with `uv venv`,
    `uv export --locked`, `uv pip install`): 4420 passed, 4 skipped, 248 deselected.
- `ruff check .` 0; `ruff format --check . --extend-exclude spec/archive --extend-exclude
  spec/process` 0; `mypy` 0 (109 files); `python3 tools/publish_scrub.py` 0 (3375 files, 0
  violations); `hyper_spec.py lint` ok.

## Ledger

- `hyper_codegraph.py index`: `index: ok`.
- `hyper_ledger.py ensure-node --from-spec <spec>`: exit 0. It skipped the three globs, `cli.py`
  (owned by cli) and the two documents (owned by scaffold), and appended
  `spec/compiled/architecture.yml` to `eta_rxncat_casestudy`.
- `hyper_ledger.py ensure-node --id eta_rxncat_casestudy --files
  'src/eta_rxncat/casestudy/**,tests/unit/casestudy/**'`: back to the two globs it had before.
- `hypergraph_updater.py --from-diff d1d777f --apply --slice OPR.0.10.1.2 --json`: exit 0, once.
  Dirty: casestudy, cli, scaffold. Radius adds engines and species_runner. No lore stale candidates.
  `unmapped`: mission files, `.claude` backups, `spec/archive/**`, `spec/process/**`,
  `tests/test_hacf_readme.py`, `uma_LICENSE.txt`. Scaffold is also flagged by the untracked
  `docs/ROADMAP.md` (single-revision form).
- The run changed `eta_rxncat_species_runner` from `dirty` (slice 03, then in audit) to
  `needs_review` and set `provenance.last_slice` to this slice on the nodes it touched.

## For the auditor to rule on

1. `SIEnergy.transcription`, and a printed row's `transcription` and `quote`, are nullable in the
   model, so `case check` can give `transcription_missing` instead of `manifest_invalid`.
2. `transcription_unequal` compares `sha256_a` with `sha256_b` and the value with its quote's tokens.
   Neither hash is compared with a hash of the quote (slice 04 hashes a canonical JSON).
3. A ratio value must appear in its quote as a printed ratio (`97 : 3` reads `97:3`); A1 b names
   number tokens only.
4. Gate basis paths resolve against the case directory (R1). Slice 04's record under `docs/` needs a
   relative path from there.
5. The README for `doi_not_in_readme` is the nearest `README.md` with `### References` at or above the
   case directory.
6. For an unset `gate_level_id` or `energy_level_id`, `gate_on_gfn2` follows the scheduler's
   fallback level. So a `cycle` gate on a plan with a GFN2 last refinement and no energy level is
   refused.
7. Beyond the closed codes: `case compare` refuses two different records of one plan
   (`error: duplicate_run:<plan_sha256>`) and a non-summary file (`error: invalid_summary`).
8. A `confirmation_ref` containing `qitem-` is `manifest_invalid`.
9. A derived row declared `known_mismatch` gives `known_mismatch_unconfirmed`.
10. Not checked: structure atom indices against the atom count; a selector's level or node ids against
    the plan (a wrong one shows as `missing` at compare time). `case compare` does not run
    `case check`.
11. `eta_rxncat_casestudy` uses `orchestrator/reaction.py` (species_runner's file), which its
    dependency list does not name. Its description still says "planned" and "numpy" (numpy is not
    imported). The cli node's description does not mention `case`.
12. The synthetic plans are copies of the `tests/fixtures/v0.8.0/t4_pruned.*` plans, the UMA one with a
    GFN2 single-point refinement added.
13. Process: one combined shell command (commit plus reads of the ledger file) was denied by the
    permission layer and did nothing. The commit was then run alone.
