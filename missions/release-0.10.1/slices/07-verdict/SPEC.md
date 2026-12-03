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
hacf_status: executing
node_id: eta_rxncat_scaffold
parent: null
hacf_touches: [pyproject.toml, src/eta_rxncat/__init__.py, uv.lock, README.md, CHANGELOG.md, "docs/prd/v0.10.1/**", tests/e2e/data/cases/cpa-aza-cope-falcone2021/SOURCES.md, docs/tutorials/cpa-aza-cope.md, docs/case-studies/POLICY.md, docs/licence-inventory.md, src/eta_rxncat/orchestrator/run_plan.py, spec/compiled/architecture.yml]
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
  Known issues: Q-V1's value and basis, K2's status (T9), the audit items of requirement 13, anything
  TJ's Phase 3 answer names. ΔG claims cite Grimme 2012.
- **Audit doc and record fixes (lead scope amendment 12-03; slices 01–06 PASSED).** Documentation
  and one docstring only; no product behaviour changes, and no committed record or candidate output
  changes. No test pins any of the changed sentences (checked 12-03: `licence_note`, "cited printed
  values", "2.48" and "quasi-RRHO" occur in no test as these strings).
  1. **SOURCES confirmation:** `tests/e2e/data/cases/cpa-aza-cope-falcone2021/SOURCES.md` § Transcription
     (`:67`) still says the values stay `unconfirmed` until the person confirms them. Replace it with
     the state of `case.yaml` (66afb9c): TJ confirmed every printed value (E1) and the four structures
     with their index lists (E2) on 2026-12-03; derived and check rows are confirmed through their SI
     inputs (E1); L3 keeps its Q-S1 confirmation and stays a known mismatch; L4 (read from a figure)
     and L8 (experimental) are confirmed but never gate.
  2. **Quasi-RRHO scope (slice 04 audit N1):** `SOURCES.md` § Citations (`:84`) and the tutorial
     (`docs/tutorials/cpa-aza-cope.md` "Reading the comparison", `:155`) say every ΔG of this case is
     quasi-RRHO (Grimme 2012). That holds for eta's values only. Say so: eta's ΔG, ΔG‡ and ΔΔG‡ are
     quasi-RRHO (Grimme 2012, DOI kept); the literature values follow the paper's own method (its
     M06-2X thermal corrections, as the next paragraph of the tutorial states).
  3. **The tutorial's −2.48 (slice 05 audit; resolve's choice: reword).** No committed record holds
     −2.48, and a new derived record would need two new SI energies (TS-1-minor-5, TS-1-major-3),
     each with a fresh two-way transcription and a confirmation TJ has not given (E1 covered the values
     then in `case.yaml`). So reword the "Selectivity is reported, not gated" paragraph
     (`:186-191`) to cite `case.yaml` values only: keep −0.20 at these structures (row L5, −0.198),
     drop the number −2.48, and say only that the supporting information's gas-lowest TS-1 conformers
     also favour the minor TS, a pointer that no row compares. Every other number in the paragraph
     must already be in a committed record (L1, L2, L8, the PM record's +2.64).
  4. **Licence line repeat (slice 06 audit, builder item 9).** Tutorial block 5 (`:133`) appends " and
     the cited printed values" to `licence.committed`, whose last entry is already "the cited printed
     energies and values in case.yaml". Fix the source: drop the appended phrase so the line joins
     `licence.committed` as written. Do **not** rebuild the committed v0.10.1 candidate bundle: per
     the slice 06 audit it carries the repeated phrase, but a rebuild would need TJ to look again and
     promotion follows his Phase 3 answer. Record the repeat as a Known issue (requirement 13). The
     tutorial's blocks still extract and its `case check` block still passes offline
     (`tests/unit/test_tutorial_runner.py`).
  5. **POLICY NFC sentence (slice 02 audit N1):** `docs/case-studies/POLICY.md` gains mission R6's
     sentence that a quote's sha256 is of its NFC UTF-8 bytes, beside the quote definition (`:46`).
  6. **Licence inventory opening (slice 04 audit N2):** `docs/licence-inventory.md`'s opening says
     "None is vendored, copied, committed or imported by the core", which predates § Third-party data
     (`:18`). Scope it: the external components are not vendored, copied, committed or imported by
     the core; the published data that the repository does commit is listed under Third-party data.
  7. **`run_plan` docstring:** `src/eta_rxncat/orchestrator/run_plan.py:3-8` says `bind_plan` refuses
     "seven more" and the set is "twelve codes"; after slice 03 they are eight and thirteen. Correct
     the two words from the code (count the refusals `bind_plan` raises and the
     `PlanBindingError.code` values; the audit counted 8 and 13). Docstring only.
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
6. `SOURCES.md` states the E1/E2 confirmation of 2026-12-03 (L3 Q-S1; L4, L8 never gate); no
   "unconfirmed" claim about the case's values remains (`grep -n unconfirmed` shown).
7. `SOURCES.md` and the tutorial scope quasi-RRHO to eta's values; the literature follows the
   paper's method; the Grimme 2012 DOI stays in both; `test_references` green.
8. The tutorial no longer prints −2.48; its selectivity paragraph names only numbers held by a
   committed record and says "the gas-lowest TS-1 conformers" (`grep -n '2\.48'` empty).
9. Tutorial block 5 no longer repeats the phrase; blocks extract and `case check` passes offline;
   the committed candidates are unchanged (`git diff --stat` names no `tests/candidate_outputs/`
   path).
10. `POLICY.md` carries the NFC UTF-8 sha256 sentence.
11. `docs/licence-inventory.md`'s opening is scoped to external components and points to Third-party
    data.
12. `run_plan.py`'s docstring counts match the code; `git diff` of the file is docstring lines only.
13. CHANGELOG `[0.10.1]` Known issues include, each in its own bullet:
    - GFN2 `seed:ts_search_failed:no_reaction_mode` on both TSs: at the first P-RFO step the initial
      forming-stretch overlap is below 0.60 (`prfo.py:513`); deterministic; report-only (T10). It is
      not `wall_time_exceeded`.
    - No TS topology records exist under the seeds-only plan; R20's "four structures" over-asked;
      identity validation applies to the TSs instead.
    - The third figure of reported-only rows varies between GPU runs (the rerun gave K3 2.09 and
      ee 94.3 % against 2.08 and 94.2 %).
    - The v0.10.1 candidate case page repeats "and the cited printed values" in its licence line;
      the tutorial source is fixed and the next run's page reads once (requirement 9).

## 3. Implementation Plan (Task List)

- [x] Index; version files and lock.
- [x] README, CHANGELOG (Known issues per requirement 13), DISCREPANCIES.
- [x] Audit doc fixes: SOURCES, tutorial (quasi-RRHO, −2.48, block 5), POLICY, licence inventory,
  `run_plan` docstring (requirements 6–12).
- [x] Design export; scrub.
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
- [ ] The diffs of the five audit-fix files with the greps of requirements 6 and 8, the tutorial
  runner test, and `git diff --stat` showing no candidate path (requirements 6–12); the Known issues
  bullets (requirement 13).

## Source material

- Mission §5 R21, R22, Discrepancies; the mission NOTES.md archive paths;
  `missions/release-0.9.0/slices/07-verdict/SPEC.md` (pattern only).

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.1.6 and TJ's Phase 3 answer.
