---
id: OPR.0.10.1.3
slice: 03-seeds-only-ts-window
mission: release-0.10.1
status: active
stage: wip
verified: "2026-12-03 against scaffold (hyper_scope slice create)"
created: "2026-12-03"
intent: "Add an opt-in digest-neutral seeds-only setting to the species conformer pool and the TS ensemble search and an optional per-TS-node forming-distance window that reaches every validation of the node, with every committed plan digest and default stage key unchanged."
depends_on: [OPR.0.10.1.1]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_conformers
parent: null
hacf_touches: [src/eta_rxncat/conformers/options.py, src/eta_rxncat/conformers/generate.py, src/eta_rxncat/conformers/ts_sampler.py, src/eta_rxncat/core/selectivity_models.py, src/eta_rxncat/core/run_plan_models.py, src/eta_rxncat/orchestrator/run_plan.py, src/eta_rxncat/orchestrator/species.py, src/eta_rxncat/orchestrator/ts_ensemble.py, src/eta_rxncat/orchestrator/ts.py, src/eta_rxncat/orchestrator/ts_fallback.py, src/eta_rxncat/orchestrator/scheduler.py, "tests/unit/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Opt-in seeds-only search and a per-TS-node forming window

## Intent

Add an opt-in, digest-neutral seeds-only setting to the species conformer pool and the TS ensemble
search (no ETKDG, no fragment embedding, no perturbation; only the bound seeds run), and an optional
per-TS-node forming-distance window that reaches every validation of that node, with every committed
plan's digest and every existing stage key unchanged (mission R23, R24; G3; US-005; Q-S2 A; red team
H-1; Q-V1 mechanism).

Context the builder needs:
- **Seeds-only, species:** `ConformerOptions.seeds_only_bool: bool = False`
  (`conformers/options.py`, beside `n_embed` `:24`). Flows in through `SpeciesBinding.conformer_options`
  (`core/run_plan_models.py:134`) → `ConformerOptions.model_validate` (`orchestrator/run_plan.py:349`)
  → `generate(...)` (`orchestrator/species.py:642-647`). In `generate()` (`conformers/generate.py:186`)
  skip both ETKDG passes (`:213-218`) and the zero-embedding raise (`:219-220`) when true; the
  members are exactly the validated seeds (ids as today, `:227-229`). A seeds-only binding with no
  `seed_xyz` is refused in `bind_plan` with `seeds_only_without_seed:<node>`.
- **Seeds-only, TS:** `TSEnsembleOptions.seeds_only_bool: bool = False`
  (`core/selectivity_models.py:109-118`; plan-wide `RunPlan.ensemble_options`, `:283`, read at
  `orchestrator/scheduler.py:1058,1130`). When true `sample_ts_conformers`
  (`conformers/ts_sampler.py:320`) returns the seed alone: no `_embed_fragment` (`:272-297`), no
  `n_perturb` perturbations (`:388`); `ts_ensemble` searches that one sample
  (`orchestrator/ts_ensemble.py:565-575`). `n_embed`, `n_perturb`, `max_research` keep their
  `PositiveInt` types (unused when seeds-only).
- **Window (R24):** `TSTemplateBinding.forming_window_angstrom: tuple[PositiveFiniteFloat,
  PositiveFiniteFloat] | None = None` (`core/run_plan_models.py:162-167`; validator lo < hi). When
  set, the node's `TSValidationOptions` (`core/ts_models.py:204-209`) get
  `forming_distance_min_angstrom` / `_max_angstrom` from it, in every validation of the node: the
  direct recipe (`orchestrator/ts.py:106`, built in `scheduler.py`) and the ensemble and fallback
  paths (`ts_ensemble.py`, `ts_fallback.py`). An element-pair table entry still wins for its pair
  (`forming_window_for`, `core/ts_models.py:274-287`). No value in code; the value is plan data.
- **Digest neutrality (v0.9.0 C-1):** each new field is popped from dumps at its default with the
  wrap-serializer pattern (`RunPlan._omit_default_topology_policy`, `core/run_plan_models.py:290-297`;
  `_without_empty_rings` `:108-112`), and omitted from every stage key at its default. Tests:
  `tests/unit/orchestrator/test_plan_digest_pins.py` stays green unchanged; a new test proves every
  committed plan under `tests/e2e/data/**` keeps its `plan_sha256`, and that stage keys computed for a
  default plan are byte-equal to keys computed at `2f7b09c` (pin them from a fake-engine run before
  the change, in the proof); a non-default plan round-trips and changes the digest
  (`test_plan_compat_v090.py` pattern).
- **Fake-engine tests:** a seeds-only species run makes zero embedding calls (spy/count) and returns
  exactly the seeds' members; a seeds-only TS run makes zero fragment embeddings and zero
  perturbations and searches one sample; the default path's records are byte-equal to the base; the
  window override changes a validation verdict on a synthetic Hessian whose forming distance is 1.75 Å
  (fails at the default, passes with [1.55, 2.55]) on both the direct and the ensemble path.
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

**Score: 9/10.** Every option path is named at `2f7b09c`. Residual: the stage-key builder may
serialize option models wholesale; pin keys before the change to prove byte-equality.

## Mini-requirements

1. `seeds_only_bool` on species: zero embeddings, members = seeds; `seeds_only_without_seed` at bind.
2. `seeds_only_bool` on TS: zero fragment embeddings, zero perturbations, one searched sample.
3. `forming_window_angstrom` reaches every validation of the node; table entries still win.
4. Every committed plan's digest unchanged; default stage keys byte-equal; non-default round-trips.
5. Default-path records byte-equal to the base on the fake engine.

## 3. Implementation Plan (Task List)

- [ ] Index; pin default stage keys and records from a fake-engine run at the start sha.
- [ ] Species seeds-only + bind refusal + tests.
- [ ] TS seeds-only + tests.
- [ ] Window field and its wiring on all validation paths + tests.
- [ ] Digest/key equality tests; required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change any default, threshold or the element-pair table.
- **DO NOT** let either field enter a dump or a stage key at its default.
- **DO NOT** fall back to embedding when a seeds-only seed fails.
- **DO NOT** run an engine heavier than the fake/offline test engines.

## Proof contract

- [ ] Species and TS seeds-only tests with call counts (requirements 1–2).
- [ ] Window tests on the direct and ensemble paths (requirement 3).
- [ ] Digest pins, stage-key byte-equality and default-record equality outputs (requirements 4–5).

## Source material

- Mission §5 R23, R24, T13, Contracts (Plan fields); `conformers/{options,generate,ts_sampler}.py`,
  `core/{selectivity_models,run_plan_models,ts_models}.py`,
  `orchestrator/{run_plan,species,ts_ensemble,ts,ts_fallback,scheduler}.py`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.1.1 (ledger chore).
