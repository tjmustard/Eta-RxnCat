---
id: OPR.0.10.1.1
slice: 01-ledger-architecture-path-chore
mission: release-0.10.1
status: active
stage: wip
verified: "2026-12-03 against scaffold (hyper_scope slice create)"
created: "2026-12-03"
intent: "Remove spec/compiled/architecture.yml from the files of the cli, core, hw_probe, scaffold and store ledger nodes through hyper_ledger.py ensure-node, and show with a dry updater run that a ledger-only diff no longer flags them."
depends_on: []
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: null
parent: null
hacf_touches: [spec/compiled/architecture.yml]
hacf_oracle: [[python3, ".agents/scripts/hyper_ledger.py", validate], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Ledger chore — architecture.yml out of five nodes' files

## Intent

Remove `spec/compiled/architecture.yml` from the `files:` of `eta_rxncat_cli`, `eta_rxncat_core`,
`eta_rxncat_hw_probe`, `eta_rxncat_scaffold` and `eta_rxncat_store` through the ledger writer, so an
updater run over a slice commit no longer flags those five nodes for the ledger file itself (mission
R0; G0; TJ C2 "A: Small chore slice (Rec)").

Context the builder needs:
- **Why:** each slice commit carries the updater's ledger write, and these five nodes list the ledger
  file, so every slice dirties them (v0.9.0 NOTES field note, slice 03). The file is the graph, not
  code those nodes own.
- **How (never a hand edit):** for each node, read its current `files:` list, then run `python3
  .agents/scripts/hyper_ledger.py ensure-node --id <node> --files <the list minus
  spec/compiled/architecture.yml, in the same order> --allow-shared` (`--files` replaces the list;
  `--allow-shared` keeps paths other nodes share, e.g. `docs/prd/v0.1.0/DISCREPANCIES.md`,
  `pyproject.toml`). Check per node that the glob count drops by exactly one and nothing else in the
  node changes (diff the node before/after; counts at `2f7b09c`: scaffold 39, core 7, store 5,
  hw_probe 5, cli 7). Then `python3 .agents/scripts/hyper_ledger.py validate` → ok.
- **The proof of effect:** before the edits, run (no `--apply`) `python3
  .agents/scripts/hypergraph_updater.py --from-diff 2f7b09c~1..2f7b09c --json` and keep the node list
  (the v0.9.0 closing commit touched the ledger and mission files: all five nodes are expected in it).
  After the edits, run the same command again: none of the five may appear. Both outputs go in the
  proof, with the commands and exit codes. If the "before" run does not list them, stop and report
  (the premise is wrong).
- **No other ledger change.** Do not touch other nodes or their statuses; the compile already added
  `eta_rxncat_casestudy`.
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

**Score: 10/10.** Five `ensure-node` calls with fully known lists; the effect is checked by a dry
updater run before and after. No code.

## Mini-requirements

1. The five nodes' `files:` no longer contain `spec/compiled/architecture.yml`; each count is exactly
   one lower; every other field unchanged.
2. `hyper_ledger.py validate` ok.
3. The dry updater run over `2f7b09c~1..2f7b09c` lists all five before and none after.

## 3. Implementation Plan (Task List)

- [x] Index; record the five nodes' current `files:` lists and the "before" dry run.
- [x] Five `ensure-node --files … --allow-shared` calls; per-node before/after diff; validate.
- [x] The "after" dry run; proof; commit (named files only); updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** edit `architecture.yml` by hand, or use `--from-spec` (it replaces node files).
- **DO NOT** run the updater with `--apply` for the before/after proof runs.
- **DO NOT** change any other node or any source file.

## Proof contract

- [x] The five nodes' lists before and after, with counts (requirement 1).
- [x] `validate: ok` (requirement 2).
- [x] Both dry updater outputs with commands and exit codes (requirement 3).

## Source material

- Mission §5 R0, G0; `spec/compiled/architecture.yml`; `.agents/scripts/hyper_ledger.py ensure-node
  --help`; `.agents/scripts/hypergraph_updater.py --help`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- none
