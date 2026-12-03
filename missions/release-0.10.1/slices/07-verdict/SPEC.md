---
id: OPR.0.10.1.7
slice: 07-verdict
mission: release-0.10.1
status: active
stage: wip
verified: "2026-12-03 against scaffold (hyper_scope slice create)"
created: "2026-12-03"
intent: "After TJ's Phase 3 answer, set version 0.10.1, write the CHANGELOG with Known issues and the README case-studies section and references, mark DISCREPANCIES, export the scrubbed design documents and close on a verdict from real suite runs."
depends_on: [OPR.0.10.1.6]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_scaffold
parent: null
hacf_touches: [pyproject.toml, src/eta_rxncat/__init__.py, uv.lock, README.md, CHANGELOG.md, "docs/prd/v0.10.1/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Verdict — v0.10.1 release files, design export and suite verdict

## Intent

After TJ's Phase 3 answer, set version 0.10.1, write the CHANGELOG with Known issues, the README
case-studies section and References, mark the DISCREPANCIES rows, export the scrubbed design documents
and close on a verdict from real suite runs (mission R21, R22; G7; US-009).

Context the builder needs:
- **Gate:** TJ's Phase 3 answer is in hand (the lead's row names it); apply its rulings on the windows
  and any reported failure exactly, recording each in CHANGELOG and the verdict.
- **Version (R21):** 0.10.1 in `pyproject.toml` (`:7`), `src/eta_rxncat/__init__.py` (`:3`) and
  `uv.lock` (the eta-rxncat package entry only; `uv lock` without upgrading anything, then check the
  diff is the version line).
- **README:** pitch/Features/Built line; a "Case studies" section linking
  `docs/tutorials/cpa-aza-cope.md`; References carry Falcone & Grayson 2021 (slice 04) and every DOI
  the tutorial cites (`test_references`).
- **CHANGELOG `[0.10.1]`:** the harness, the policy, seeds-only, the per-TS-node window, the case;
  Known issues: GFN2 TS non-convergence (T10), Q-V1's value and basis, K2's status (T9), anything TJ's
  Phase 3 answer names. ΔG claims cite Grimme 2012.
- **DISCREPANCIES:** mark DV-01…DV-09 with their resolution and slice.
- **Design export (R22):** `python3 tools/publish_scrub.py export <archived Draft_PRD> 
  docs/prd/v0.10.1/design/Draft_PRD.md` and the same for RedTeam_Report, one call each; the archived
  paths are in the mission's NOTES.md (seats do not list `spec/archive/`). Replace any PDF file name in
  the exported copies with its citation; scrub gate exit 0.
- **Verdict block:** from real suite runs on this checkout: `uv run --no-sync pytest` (counts, skips),
  the E2E acceptance record's totals (E2E skips = 0), `ruff`, `mypy`, scrub; commands, exit codes and
  shas in the proof.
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

**Score: 9/10.** The v0.9.0 verdict is the pattern. Residual: TJ's Phase 3 rulings are unknown until
they arrive.

## Mini-requirements

1. 0.10.1 in the three version files; the lock diff is the version line only.
2. README case-studies section and References; `test_references` green.
3. CHANGELOG `[0.10.1]` with Known issues; DISCREPANCIES marked.
4. Design export of both documents; scrub exit 0.
5. A verdict block from real runs.

## 3. Implementation Plan (Task List)

- [ ] Index; version files and lock.
- [ ] README, CHANGELOG, DISCREPANCIES.
- [ ] Design export; scrub.
- [ ] Suite runs; verdict block; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** start before TJ's Phase 3 answer.
- **DO NOT** upgrade any dependency in `uv.lock`.
- **DO NOT** push, tag or promote (the lead does, under TJ's standing rule).

## Proof contract

- [ ] Version diff and lock diff (requirement 1).
- [ ] README/CHANGELOG/DISCREPANCIES diffs and `test_references` (requirements 2–3).
- [ ] Export commands and scrub result (requirement 4).
- [ ] Suite commands, counts, skips and exit codes (requirement 5).

## Source material

- Mission §5 R21, R22, Discrepancies; the mission NOTES.md archive paths;
  `missions/release-0.9.0/slices/07-verdict/SPEC.md` (pattern only).

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.1.6 and TJ's Phase 3 answer.
