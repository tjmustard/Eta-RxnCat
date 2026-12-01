---
id: OPR.0.8.0.17
slice: 17-verdict
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Set version 0.8.0, write the CHANGELOG and README in TJ's README standard with the References check rerun, and close the release on a verdict generated from real suite runs and the acceptance record."
depends_on: [OPR.0.8.0.16]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_scaffold
parent: null
hacf_touches: [pyproject.toml, uv.lock, src/eta_rxncat/__init__.py, README.md, CHANGELOG.md, tests/unit/test_identity.py, tests/unit/test_references.py, tests/e2e/acceptance_record_v080.py, docs/prd/v0.8.0/ACCEPTANCE_RESULT.json, docs/prd/v0.8.0/DISCREPANCIES.md, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Verdict, docs, README standard and the 0.8.0 bump

## Intent

Set version 0.8.0, write the CHANGELOG and README for v0.8.0 in TJ's README standard with the
References check rerun, and close the release on a verdict derived from real suite runs and the
acceptance record (mission R46, R49; G15, G16; US-012, US-014).

Context the builder needs:
- **Gate:** TJ's Phase 3 (slice 16's row) is answered before this slice starts; record his verbatim
  answer and its row id. If he held anything, stop and tell the lead.
- **Version:** `pyproject.toml`, `src/eta_rxncat/__init__.py` (`__version__`), `uv.lock` (via
  `uv lock`), and every place `tests/unit/test_identity.py` checks. DV-12 (starter `ruff>=0.8.0`)
  not adopted.
- **README standard (R46; TJ 11-27, pinned by `tests/unit/test_identity.py`):** the pitch is an
  intro plus one bullet per released version — add the v0.8.0 bullet as the **last** bullet (it
  must equal the project version); `## ✨ Features` gets one `### … (v0.8.0)` subsection (the
  orchestrator, energetic span, out-of-process optimizer, network view, `eta-rxncat run`);
  Roadmap's Built list gains the bold v0.8.0 line and Planned loses it. Keep the eight `##` sections
  and their order. The HACF v0.6.9 shared README checker is not installed: do not adopt it.
- **References (R49):** rerun `tests/unit/test_references.py`; every paper slices 01–16 relied on is
  in `### References`; any `(to check)` entry still open is listed in the handoff (the lead files one
  `question-for-tj` row). Wherever the verdict, the CHANGELOG or the README reports a ΔG, ΔG‡ or
  ΔΔG‡, it re-cites the quasi-RRHO treatment behind it: Grimme 2012, DOI `10.1002/chem.201200497`
  (README References; TJ's citation rule; mission R67).
- **CHANGELOG `[0.8.0]`:** added/changed/fixed per slice, the TJ decisions (Q-B1…Q-B4, Q-PM1,
  Q-PM6, the citation rule), the Phase 3 answer, and **Known issues** carried: the deferred rows
  of mission §5 "Carry-forwards" (R44 scanner residuals; `_ts_recipe`/`_member_gates` home;
  multi-site forming bonds; `+` in entry ids; the R14 mace import-order limit; `PLAN_VERSIONS`
  lacks v0.10.x; the red frequency-failure box; `PotentialResult` strictness), and remove the
  v0.7.1 known issues v0.8.0 fixed (HF-13 cure, R41 edge cases, R35 join, the Cartesian-d Hessian
  routing, the two tests/e2e items). Every claim cites its test or record. Carry slice 06's R56
  "Changed" entry into `[0.8.0]`: worker-default results can differ from v0.7.1's inline runs at
  host threads, keys are unchanged, and `worker_blas_threads` marks a worker row. State it once
  in the README where the geomeTRIC worker is described.
- **DISCREPANCIES:** mark each DV row of `docs/prd/v0.8.0/DISCREPANCIES.md` with its resolving
  slice.
- **Verdict:** run `uv run ruff check .`, the format oracle, `uv run mypy`, `uv run pytest` (exit 0),
  the integration Tier X command, and the E2E suite skip check under `ETA_RXNCAT_ACCEPTANCE=1`
  (skips = 0); write the counts into `docs/prd/v0.8.0/ACCEPTANCE_RESULT.json`'s verdict block via
  the slice-16 generator (extend it; never hand-edit), failing closed. Candidate commits contain
  candidates only (`git show --stat` on each).
- **Ledger:** scaffold (≤ 1700 after slice 01), cli; `hyper_ledger.py validate` and acyclic.
- **Seat rules (every slice):**
  - Set `TMPDIR=/home/tjmustard/.cache/eta-rxncat-tmp` (never /tmp). Run every framework script with
    `python3`.
  - Task 1 is `python3 .agents/scripts/hyper_codegraph.py index`, which must print `index: ok`.
  - Run `hypergraph_updater.py --from-diff <Start> --apply` **once** after the commit, re-indexing
    first. A rerun needs `git restore spec/compiled/architecture.yml` first and a disclosure.
  - Never edit `spec/compiled/architecture.yml` by hand. Never read `spec/archive/` or
    `tests/candidate_outputs/` (slices 14–16 write candidates there; they never read other seats'
    candidates).
  - The ruff format oracle is only
    `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`.
  - Commit under this machine's git identity, ending with exactly
    `Agentic-Assistant: OpenRig (Claude Code harness) · model <model-id>` and
    `Agentic-Framework: HACF v<version> (OpenRig)`, the version read from
    `.agents/hacf-manifest.json` at commit time. No co-author trailer, never `--no-verify`.
  - Stage named files only. No push, tag or promote. Never touch `missions/release-0.7.1/`, older
    missions or `PRDs/`. Plain literal `rm -f` only, and never `rm -rf` on a computed path.
  - Ledger caps (mission R21): a description word in a node above 1700 chars is compressed for
    first, with the before and after counts in the proof. `apply-review` refuses over 2000.
  - Citations (mission R49): a paper this slice relies on for a number, equation or oracle that is
    not yet in README `### References` is added in this slice, and `tests/unit/test_references.py`
    stays green (from slice 01 on).
- **Clean room (hard rule):** never open, clone, fetch or search Eta_Scripts or nMAP. Read no
  TS-optimizer or conformer-search source (the installed `geometric` package, Sella, pysisyphus).
  geomeTRIC runs only as a black box through eta's own wrapper, making only the calls eta makes
  today (ADR-0024).
- **Licence:** no new Python or JS dependency (Cytoscape.js 3.35.0 is a vendored output asset, slice
  12); the core stays MIT/BSD.

## 1. The Confidence Mandate

**Score: 9/10.** The README standard is pinned by an existing test and the record generator exists
from slice 16. Residual: TJ's Phase 3 answer, which gates the slice by construction.

## Mini-requirements

1. Version 0.8.0 everywhere `test_identity.py` checks; `uv.lock` updated.
2. README: v0.8.0 last pitch bullet, one Features subsection, Built line; sections unchanged.
3. `test_references.py` passes; open `(to check)` entries listed.
4. CHANGELOG `[0.8.0]` with known issues placed and every claim cited.
5. The verdict block is generated from real runs and fails closed; every required check exits 0;
   E2E skips = 0.

## 3. Implementation Plan (Task List)

- [x] Index; record TJ's Phase 3 answer.
- [x] Version bump; README; CHANGELOG; DISCREPANCIES marks.
- [x] Suite runs (heavy-run rule for Tier X/E2E); verdict generation.
- [x] Required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** push or tag (the lead pushes on the verdict).
- **DO NOT** hand-edit the record, or claim anything the record does not show.
- **DO NOT** change a README `##` section or its order.

## Proof contract

- [x] `test_identity.py` and `test_references.py` passing (requirements 1–3).
- [x] The CHANGELOG diff with citations (requirement 4).
- [x] The suite counts, skips and the generated verdict (requirement 5).

## Source material

- Mission R46, R49, R56, §5 Carry-forwards; TJ README standard (11-27); CHANGELOG [0.7.1].

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.8.0.16 (Phase 3 answered).
