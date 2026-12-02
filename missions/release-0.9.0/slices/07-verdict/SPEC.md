---
id: OPR.0.9.0.7
slice: 07-verdict
mission: release-0.9.0
status: active
stage: wip
verified: "2026-12-01 against scaffold (hyper_scope slice create)"
created: "2026-12-01"
intent: "After TJ's Phase 3 answer and the v0.8.0 merge, set version 0.9.0, write the CHANGELOG and README with the stalled-conformer retry note, export the scrubbed design documents and close on a verdict from real suite runs."
depends_on: [OPR.0.9.0.6]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: null
parent: null
hacf_touches: [pyproject.toml, uv.lock, src/eta_rxncat/__init__.py, README.md, CHANGELOG.md, "docs/prd/v0.9.0/**", docs/prd/PLAN_DISCREPANCIES.md, tests/e2e/acceptance_record_v090.py, tests/unit/test_identity.py, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Verdict — merge gate, 0.9.0, CHANGELOG, README, the stalled-retry doc note and the design export

## Intent

After TJ's Phase 3 answer and with the released v0.8.0 merged in, set version 0.9.0, write the
CHANGELOG and README in TJ's README standard, add the stalled-conformer retry note, mark the
DISCREPANCIES, export the scrubbed design documents, and close the release on a verdict from real
suite runs (mission R26–R28; G7; US-011; amendment 3; red team H-4c).

Context the builder needs:
- **Gates (refuse to start otherwise):** (1) TJ's Phase 3 answer to slice 06's row; record it
  verbatim. If he held anything, stop and tell the lead. (2) **Stacked base:** the released v0.8.0 is
  merged into `feature/eta-rxncat-v0.9.0` by the lead — `git merge-base --is-ancestor <v0.8.0 release
  sha> HEAD` exits 0 and that sha is on `origin/main`; record both in the proof.
- **Version:** 0.9.0 in `pyproject.toml`, `src/eta_rxncat/__init__.py`, `uv.lock` (`uv lock`), and every
  place `tests/unit/test_identity.py` checks (after the merge they say 0.8.0).
- **README standard (TJ, pinned by `test_identity.py`):** v0.9.0 bullet last in the pitch; one
  `### … (v0.9.0)` Features subsection (topology audit, `eta-rxncat summary`, bundle views, Tier 5 and
  the five-tier harness); Built line; the `##` sections and their order unchanged. References: the
  Cheong & Houk 2004 entry (DOI 10.1021/ja0464746) is present (slice 02); rerun `test_references`.
- **Amendment 3 (R28, doc only):** where the README describes v0.8.0's refinement chain (the
  refinement-levels passage at `README.md:312` after the merge `d14af12`; re-derive if it moved), add
  a short note: after a `reoptimize` level, a conformer whose re-optimisation stalled is
  retried by a later `single_point` level, because stalls are not cached (eta's existing retry rule,
  kept by TJ). If no such passage exists, put it in the v0.8.0 orchestrator Features subsection.
  CHANGELOG `[0.9.0]` gets a Documentation entry. No code change.
- **CHANGELOG `[0.9.0]`:** added/changed per slice; the **`topology_policy: gate` default** and its
  effect (H-4c; cite slice 06's exclusion list); TJ decisions (Q-C1…Q-C7, Q-R1, Q-R2, Part C, Tier 5
  Decisions 1 and 2); the Phase 3 answer; Known issues:
  - the carry-forwards in mission §3 Out of scope;
  - (mission T16) Tier 5's proline O/N selectivity is report-only. UMA gets the sign wrong at the SI
    geometries, and neither UMA nor GFN2 finds an O-attack saddle from the SI O-Anti-10, which at
    B3LYP/6-31G(d) is a stationary point whose imaginary mode is not the C–O formation (cite the
    acceptance record);
  - the per-pair forming-distance window for C–N/C–O (slice 08), with its values as TJ confirmed
    them;
  - (mission T17) the selectivity runner's downstream species call (`run_species` in
    `orchestrator/selectivity.py`) catches no failure: an empty ensemble or an embedding failure
    there still ends the run, unlike scheduler nodes (slice 09). This predates v0.9.0, and Tier 4
    passes.
  Every claim cites its test or record; any ΔG cites Grimme 2012.
- **DISCREPANCIES:** mark each DV row of `docs/prd/v0.9.0/DISCREPANCIES.md` with its resolving slice.
- **Design export (R27):** `python3 tools/publish_scrub.py export <archived Draft_PRD>
  docs/prd/v0.9.0/design/Draft_PRD.md` and the same for the RedTeam_Report (one file per call; the
  archive path is the one `archive_specs.py` printed at compile, given in the brief — the export reads
  it as a source; no stage work reads the archive). v0.8.0's N1 fix (GitHub-safe placeholders) arrived
  with the merge: `github_safe` at `tools/publish_scrub.py:265`, used by `export` at `:688` (mission
  T13). Confirm the two exported files contain no bare `<seat>`/`<home>`/`<queue-item>`; if they do,
  stop and ask the lead (the tools owner fixes it); do not patch the tool in this slice.
- **Verdict:** `uv run ruff check .`, the format oracle, `uv run mypy`, `uv run pytest` (exit 0), and
  the E2E skip check under `ETA_RXNCAT_ACCEPTANCE=1` (skips = 0) — any engine command under SR-2;
  write the counts into `docs/prd/v0.9.0/ACCEPTANCE_RESULT.json`'s verdict block via slice 06's
  generator (extend; never hand-edit), failing closed.
- **Seat rules (every slice; mission §5 Slice rules SR-1…SR-7 are normative):**
  - **SR-1 Publish:** `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise
    without a lead ruling. Proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>` placeholders.
    Commit messages carry no queue ids, seat addresses or home paths.
  - **SR-2 Heavy runs:** only in slice 06 (and resolve's PMs). Blocking host check in its own call,
    output in the proof; UMA 12 GiB floor; GFN2 `systemd-run --user --scope -p MemoryMax=3G -p
    MemorySwapMax=0`, 6 GiB floor; cap kill or timeout = stop-and-report, never lower a floor or retry
    larger; eta gets the host first; tell the eta lead "eta heavy run starting, ~N min" before and
    "eta heavy run done" after (the eta lead tells the HACF lead).
  - **SR-3 Candidates:** never read `spec/archive/` or `tests/candidate_outputs/`; only TJ promotes.
  - **SR-4 Lessons:** unit-suffixed keys; order-free compared lists; measured tolerances; doc claims
    derived from records; contracts exactly as mission §5 Contracts names them.
  - **SR-5 Process:** `TMPDIR` on disk (the lead's brief names it; never /tmp); every framework
    script with `python3`; Task 1 `python3 .agents/scripts/hyper_codegraph.py index` (`index: ok`);
    `hypergraph_updater.py --from-diff <start> --apply` **once** after the commit (re-index first; a
    rerun needs `git restore spec/compiled/architecture.yml` and a disclosure); never edit
    `architecture.yml` by hand; ruff format oracle only `uv run ruff format --check .
    --extend-exclude spec/archive --extend-exclude spec/process`; edits via Write/Edit; plain literal
    `rm -f`, never `rm -rf` on a computed path; stage named files only; no push, tag or promote; never
    touch older missions or `PRDs/`; no new dependency. Commit under this machine's git identity,
    ending with exactly `Agentic-Assistant: OpenRig (Claude Code harness) · model <model-id>` and
    `Agentic-Framework: HACF v<version> (OpenRig)` (version from `.agents/hacf-manifest.json` at
    commit time); no co-author trailer; never `--no-verify`. Ledger description cap 2000 chars
    (compress above 1700, counts in the proof).
  - **SR-6 Citations:** any ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012, DOI 10.1002/chem.201200497;
    every paper relied on is in README `### References` and re-cited in E2E docs; verified DOIs only;
    `tests/unit/test_references.py` green.
  - **SR-7 Clean room:** never open, clone, fetch or search Eta_Scripts or nMAP; geomeTRIC stays a
    black box through eta's wrapper.

## 1. The Confidence Mandate

**Score: 9/10.** The README standard, the reference check and the record generator exist. Residual:
TJ's Phase 3 answer and the v0.8.0 merge, both gated by construction.

## Mini-requirements

1. Both gates recorded (Phase 3 answer; v0.8.0 release sha an ancestor and on `origin/main`).
2. 0.9.0 everywhere `test_identity.py` checks; `uv.lock` updated.
3. README: v0.9.0 pitch bullet last, one Features subsection, Built line, the amendment-3 note;
   `test_references` passes.
4. CHANGELOG `[0.9.0]` with the `gate` default, the Documentation entry and Known issues, cited.
5. DISCREPANCIES marked; design export of both documents; `publish_scrub.py` exit 0.
6. Verdict block generated from real runs, fail-closed; every required check exits 0; E2E skips = 0.

## 3. Implementation Plan (Task List)

- [ ] Index; record both gates.
- [ ] Version bump; README; amendment-3 note; CHANGELOG; DISCREPANCIES.
- [ ] Placeholder check; design export (two calls); scrub gate.
- [ ] Suite runs; verdict generation; required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** start before both gates hold.
- **DO NOT** push or tag (the lead pushes on the verdict).
- **DO NOT** change refinement code for amendment 3 (doc only).
- **DO NOT** hand-edit the record, or change a README `##` section or its order.

## Proof contract

- [ ] The gates (requirement 1).
- [ ] `test_identity.py` and `test_references.py` passing (requirements 2–3).
- [ ] CHANGELOG and README diffs with citations (requirements 3–4).
- [ ] Export files and the scrub gate exit (requirement 5).
- [ ] Suite counts, skips and the generated verdict (requirement 6).

## Source material

- Mission base paragraph, §5 R26–R28, H-4c; amendment 3; TJ README standard; CHANGELOG `[0.8.0]`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.9.0.6 (Phase 3 row), TJ's Phase 3 answer, and the v0.8.0 release merged in.
