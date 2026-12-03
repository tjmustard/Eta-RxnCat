---
id: OPR.0.10.1.2
slice: 02-casestudy-harness-policy
mission: release-0.10.1
status: active
stage: wip
verified: "2026-12-03 against scaffold (hyper_scope slice create)"
created: "2026-12-03"
intent: "Add eta_rxncat.casestudy with the strict case.yaml schema 1 models, closed formulas and selectors, case check and case compare, the eta-rxncat case commands, POLICY.md and DISCREPANCIES.md, proven offline on synthetic cases."
depends_on: [OPR.0.10.1.1]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_casestudy
parent: null
hacf_touches: ["src/eta_rxncat/casestudy/**", src/eta_rxncat/cli.py, "tests/unit/casestudy/**", "tests/unit/cli/**", docs/case-studies/POLICY.md, docs/prd/v0.10.1/DISCREPANCIES.md, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: The case-study harness, its CLI and the literature-value policy

## Intent

Add `eta_rxncat.casestudy` (strict `case.yaml` schema 1 models, loader, closed formula set, closed
selectors, `case check` and `case compare`), the `eta-rxncat case check|compare` commands,
`docs/case-studies/POLICY.md` and `docs/prd/v0.10.1/DISCREPANCIES.md`, proven offline on synthetic
cases (mission R1–R9; G1, G2; US-001–US-004; red team C-1, H-3, M-1, M-3, M-4, M-5, M-7, L-3, L-6;
v0.10.2 carry-ins).

Context the builder needs:
- **Contracts:** mission §5 Contracts exactly, field by field: `CaseSpec`, `Citation`, `LicenceNote`,
  `CaseStructure`, `SIEnergy`, `LiteratureValue`, `Transcription`, `Derivation`, `CaseComparison`,
  `Selector`, `Gate`, `CasePlan`,
  the closed codes, `case_comparison.json` (`CASE_COMPARISON_SCHEMA = 1`), `comparison.csv`. Models
  frozen, `extra=forbid` (ADR-0003). Module files `casestudy/{__init__,models,derive,check,compare}.py`
  (ledger node `eta_rxncat_casestudy`, added at compile).
- **Imports:** pydantic, pyyaml (the project's duplicate-key-refusing loader), numpy, stdlib;
  `HARTREE_KCAL_MOL` from `eta_rxncat.engines.units` (`:11`); `eta_rxncat.thermo.constants`
  (`R_GAS`, `ATM_PA`); the standard-state rule of `orchestrator/reaction.py:81-86`; the plan digest
  rule of `orchestrator/reporting.py:209-211` with `load_run_plan`. **Never import
  `eta_rxncat.review`** (L-3).
- **Contract amendment A1 (mission §5, after Contracts; normative, supersedes this slice's earlier
  wording where they differ).** Nested `Derivation` (`formula`, `inputs: list[str | Derivation]`,
  `constants_source`, `delta_n`); `checks_id` on check rows, with `check_status`/`recomputed_value`/
  `confirmation` on the checked row; `value`/`recomputed_value`/`value_hartree` as decimal strings;
  derived rows with `quote: null` and `transcription: null`; `SIEnergy.transcription`; the closed
  code `manifest_invalid` for load-time errors; rulings a–h.
- **Formulas (R7, closed):** `difference`, `g_sp_plus_corr`, `e_opt_from_g` (H-1), `hartree_to_kcal_mol`,
  `kj_mol_to_kcal_mol`, `standard_state_shift` (H-2; `delta_n`, T, from/to state), `er_to_ddg` (needs a
  printed temperature). Inputs in order, units, result unit and sign per the A1 formula table.
- **Selectors (C-1, M-4, M-7):** `node_difference` with **lists** `from_node_ids` / `to_node_ids`
  over the `nodes` table rows at one `level_id` (`reporting.py:47-55`: columns `plan_sha256, node_id,
  status, template_id_used, level_id, g_hartree, reason_code`); `selectivity` reading
  `signed_ddG_dagger_kcal_mol[<key>]` from the run's selectivity row (JSON dict; key `<b>_vs_<a>` in
  sorted-name order, `orchestrator/selectivity.py:145-148`: `minor_vs_major` here, `ss_vs_rr` for
  v0.10.2); `cycle` (`cycle_id`, `delta_g_rxn_kcal_mol|energetic_span_kcal_mol`). The run is the one
  whose `plan_sha256` equals the recomputed digest of the row's case plan; none → `missing` with
  `plan_run_missing`. A gated `missing` is a `fail`.
- **Checks (R3, A1 G2/b/c):** a check row's recomputed value is compared with the `value` of the row
  its `checks_id` names, at half the last digit of that value string, which must equal a token of its
  quote (0.05 for "21.9", 0.005 for "1.26"); never typed or widened. A derived row's stated `value` is
  checked against its own recomputation at its own digits (`derivation_mismatch`). The checked row's
  `known_mismatch` needs exactly one check row, `recomputed_value` equal to that check row's `value`
  and `confirmation.status: confirmed`, else `known_mismatch_unconfirmed`; a stale `known_mismatch`
  is `check_mismatch`; plausibility runs on the quantities present (`implausible_energy`);
  `doi_not_in_readme` reads README `### References`.
- **Gates (R8):** on eta's value; refuse `gate_on_experimental`, `gate_on_gfn2`, `gate_on_figure`,
  `gate_on_known_mismatch`, `gate_without_basis`, `margin_below_1`, `basis_outside_window` (a `sign`
  gate needs a basis of non-zero same-sign values, A1 d; `gate_on_gfn2` also reads the selector's
  level, A1 e); compare
  downgrades an unconfirmed gate to `reported` with `unconfirmed_not_gated`. The basis record format:
  a JSON file with `values_kcal_mol` keyed by comparison id (list of basis values); `case check`
  verifies its sha256 and that every value lies inside the window by ≥ the margin.
- **Determinism:** canonical JSON (sorted keys, floats by `report_text`, NaN refused), stdlib `csv`
  with `lineterminator="\n"`, fixed columns; byte-equal across two writes and any argument order.
- **CLI:** `eta-rxncat case check CASE` and `eta-rxncat case compare CASE SUMMARY_JSON... --out DIR`
  as a `case` subparser group beside `summary` (`cli.py:73-87`, dispatch `:247-248`).
- **Synthetic cases (G1):** at least two data-only cases under `tests/unit/casestudy/data/`: one
  exercising every formula, a nested derivation at least three deep (the L3′ shape), a Δn ≠ 0
  `standard_state_shift` row in each direction, a two-number quote, a value with a trailing zero, a
  `known_mismatch` with its check row, a `sign` gate, a `cycle` row and a `minor_vs_major` selectivity
  row; mutated copies prove each closed code fires once (including `manifest_invalid` for a YAML float
  `value`, a broken `checks_id` and an input cycle). Synthetic
  `summary.json` inputs are built from the real writer (`orchestrator/reporting.py`) on fake records,
  never hand-typed JSON.
- **POLICY.md (R5–R9):** classes; the column-aware transcription procedure exactly as mission R6 (H-4;
  "never `-layout`"); quote definition and "SI text" (M-5); Q-D2's default for v0.10.2–v0.10.6
  (coordinates + cited printed values; each family's SOURCES records its licence facts; never a PDF,
  SI text or PDF file name); Q-S1's rule (a non-reproducing printed value stays `reported`, gets a
  TJ-confirmed `known_mismatch` check, never gates); window semantics ("UMA reproducibility at the
  paper's structures", T11's rule); what needs a schema bump (Boltzmann averages, a seventh family).
- **DISCREPANCIES:** write `docs/prd/v0.10.1/DISCREPANCIES.md` from mission §5 Discrepancies
  (DV-01…DV-09).
- **Seat rules (every slice; mission §5 Slice rules SR-1…SR-7 are normative):**
  - **SR-1 Publish:** `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise
    without a lead ruling. Proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>`. Commit messages
    carry no queue ids, seat addresses or home paths. No PDF, PDF file name or SI text (a `quote` is
    the one printed line holding the number).
  - **SR-2 Heavy runs:** only in slice 06 (and resolve's PMs). `hacf-host.py job run --rig
    eta-rxncat-hacf --ram-mb <N> -- bash -c '<host check> && <command>'`; UMA `--ram-mb 6144` with an
    8 GiB `MemAvailable` floor (TJ C1); GFN2 `systemd-run --user --scope -p MemoryMax=3G -p
    MemorySwapMax=0`, 6 GiB floor; exit 75 = busy, re-submit; a cap kill or timeout is
    stop-and-report; never lower a floor or retry larger.
  - **SR-3 Candidates:** never read `spec/archive/` or `tests/candidate_outputs/`; only TJ promotes.
  - **SR-4 Lessons:** unit-suffixed keys; order-free compared lists; measured tolerances; doc claims
    derived from records; contracts exactly as mission §5 Contracts names them; `uv run --no-sync`.
  - **SR-5 Process:** `TMPDIR` on disk (never /tmp); every framework script with `python3`; Task 1
    `python3 .agents/scripts/hyper_codegraph.py index` (`index: ok`); `hypergraph_updater.py
    --from-diff <start> --apply` **once** after the commit (re-index first; a rerun needs `git restore
    spec/compiled/architecture.yml` and a disclosure); never edit `architecture.yml` by hand; ruff
    format oracle only `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude
    spec/process`; edits via Write/Edit; plain literal `rm -f`; stage named files only (never
    `tests/test_hacf_readme.py` or `docs/ROADMAP.md`); no push, tag or promote; never touch older
    missions or `PRDs/`; no new dependency; never a bare `uv sync`. Commit under this machine's git
    identity ending with exactly `Agentic-Assistant: OpenRig (Claude Code harness) · model
    <model-id>` and `Agentic-Framework: HACF v<version> (OpenRig)` (version from
    `.agents/hacf-manifest.json`); no co-author trailer; never `--no-verify`. Ledger description cap
    2000 chars (compress above 1700).
  - **SR-6 Citations:** any ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012, DOI 10.1002/chem.201200497;
    every paper relied on is in README `### References` and re-cited in the tutorial and E2E docs;
    verified DOIs only; `tests/unit/test_references.py` green.
  - **SR-7 Clean room:** never open, clone, fetch or search Eta_Scripts or nMAP.

## 1. The Confidence Mandate

**Score: 9/10.** Plain data plumbing on v0.9.0's `summary.json`, every column named. Residual: the
quote-digit tolerance parser must handle U+2212 and trailing zeros; cover both in tests.

## Mini-requirements

1. The models load a synthetic case strictly; unknown fields, duplicate keys and bad enums refused.
2. Every closed code fires from one mutated synthetic manifest (one test per code).
3. Every formula recomputes a synthetic value, nested derivations included; `standard_state_shift`
   matches `orchestrator/reaction.py`'s 1.8943 kcal/mol at 298.15 K, 1 M, 1 atm for Δn = 1, with
   the A1 sign in both directions; `er_to_ddg` has the `minor_vs_major` sign.
4. `node_difference` (lists), `selectivity` (signed key) and `cycle` read real-writer `summary.json`;
   absent rows give `missing`; a gated `missing` fails.
5. `case compare` writes byte-identical JSON/CSV across two writes and both argument orders; exit 1 on
   a gated fail; `references` carries Grimme 2012 with any ΔG row.
6. `eta-rxncat case check` / `case compare` work end to end on the synthetic case.
7. POLICY.md and DISCREPANCIES.md written; `test_references` green.

## 3. Implementation Plan (Task List)

- [x] Index; models and loader with strictness tests.
- [x] Formulas, checks and codes with mutated-manifest tests.
- [x] Selectors and compare on real-writer summaries; determinism tests.
- [x] CLI group; POLICY.md; DISCREPANCIES.md; required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** import `eta_rxncat.review` from `casestudy`.
- **DO NOT** add a dependency, a free-form formula, or a selector reading anything but `summary.json`.
- **DO NOT** change `reference_values`, `TierAssertion` or any summary column.
- **DO NOT** type a tolerance; derive it from the printed digits.

## Proof contract

- [ ] Strict-model and per-code tests listed with their outcomes (requirements 1–2).
- [ ] Formula and selector tests, including the 1.8943 check and gated-`missing` fail (3–4).
- [ ] Determinism sha256s for two writes and two orders; CLI run output (5–6).
- [ ] POLICY.md and DISCREPANCIES.md paths and `test_references` result (7).

## Source material

- Mission §5 R1–R9, Contracts, Discrepancies, T5, T11, T14; `orchestrator/reporting.py`,
  `orchestrator/selectivity.py`, `orchestrator/reaction.py`, `engines/units.py`,
  `thermo/constants.py`, `cli.py`, `tests/unit/test_references.py`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.1.1 (the ledger chore, so this slice's updater run flags only its own nodes).
