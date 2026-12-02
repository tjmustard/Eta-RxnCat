---
id: OPR.0.9.0.12
slice: 12-terminal-face-forming-bonds
mission: release-0.9.0
status: active
stage: wip
verified: "2026-12-02 against scaffold (hyper_scope slice create)"
created: "2026-12-02"
intent: "Make a forming bond with a terminal end take its face sign from the end that has two other neighbours, raising only when neither end can be judged, and make the TS sampler, the face descriptor and the ensemble's connectivity check ignore forming pairs in the perceived bonds as their contracts say, with every existing face, sample, record and projection byte-equal."
depends_on: [OPR.0.9.0.9, OPR.0.9.0.11]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_conformers
parent: null
hacf_touches: [src/eta_rxncat/conformers/ts_sampler.py, src/eta_rxncat/orchestrator/ts_ensemble.py, "tests/unit/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: A forming bond to a terminal atom has a face, and forming bonds are never bonds

## Intent

Two pre-existing defects, found by slice 06's UMA Tier 5 run, stop a sane TS from becoming an
ensemble. Both come from one assumption in v0.6.0's face check (R1, ADR-0042): that
`perceive_bonds` never sees a forming bond at a TS. That holds for C–C at ~2.2 Å. It fails for the
C–N and C–O forming bonds slice 08 admitted (1.69–1.82 Å, inside the perceiver's Rcov sum + 0.45 Å).
This slice fixes both in product code. Every existing case keeps its faces, samples, records and
projections byte-equal (mission R36, T21; lead rulings, 12-02 19:05Z).

Context the builder needs. All line numbers were read at `b32223a`.
- **Evidence (outside the repo):**
  - `<home>/.cache/eta-rxncat-tmp/exec090-06/diag-dmaO/DIAGNOSIS.md` and its `diag*.py/.out`;
  - the UMA T5 store and records under `<home>/.cache/eta-rxncat-tmp/exec090-06/cand2/t5-uma/`.
- **Defect 1 (blocking: `t5.dma_O13_ts_gate` FAILS on UMA, so `t5.dma_gap_negative` is not
  computable).** UMA's TS_dma_O seed is sane:
  - C11–O13 is 1.694 Å, inside slice 08's window;
  - it has one imaginary mode (−504.8 cm⁻¹, a C–O stretch);
  - every seed gate passed.

  Then `run_ts_ensemble_detailed` (`orchestrator/ts_ensemble.py:514-518`) calls
  `forming_bond_configuration` (`conformers/ts_sampler.py:82-119`). The nitroso O13 has one neighbour
  besides its partner (N14), so `volume()` raises `FaceDescriptorError` ("end 13 (partner 11) has 1
  other neighbours; need 2"). The node then fails `seed:face_undetermined`. This happens for every
  forming bond ending on a terminal atom, whatever the geometry. The function body is unchanged
  since v0.7.0 (`f58a8bf`); PM1 never ran `run_ts_ensemble`.
- **Defect 2 (report rows only: UMA TS_proline_N records `seed:no_embedding`).**
  - The forming C8–N10 bond (1.819 Å) is perceived as a bond, so the 37-atom complex is one
    fragment, and ETKDG cannot embed it with the core coordinate-mapped.
  - The sampler's docstring says `bonds` excludes forming bonds ("forming bonds are not bonds"), but
    `ts_ensemble.py:514/565` passes `perceive_bonds(seed_final)` unchanged.
  - The forming bond is perceived at all four UMA TSs that ran (proline_N 1.819, dma_N 1.792,
    dma_N14 1.725, dma_O 1.694 Å). dma_N and dma_N14 happened to embed anyway.
- **Every use of the face (read for this design):**
  - Writers, all through `forming_bond_configuration`:
    - the seed face and `seed:face_undetermined` / `seed:face_mismatch_pathway`
      (`ts_ensemble.py:514-520`);
    - each member's face and `face_undetermined` / `face_mismatch` (`ts_ensemble.py:655-661`);
    - the sampler's seed check and `TSSample.face` (`ts_sampler.py:333, 380`);
    - the pre-relaxed start against the pathway (`ts_fallback.py:389-396`);
    - the refined member against its opt-level member (`refine.py:626-633`).
  - Readers:
    - the dedup merge on equal faces (`ts_ensemble.py:691`, `refine.py:692`);
    - `TSEnsembleMember.face` and `PathwaySpec.expected_face`, whose validators allow only ±1
      (`core/selectivity_models.py:153`, `core/enumeration_models.py:142`);
    - `expected_face` in plans (`run_plan.py:701-733`, `scheduler.py:581, 1118`).
  - Every comparison is tuple equality on values from this one function, so one rule changed here
    stays consistent everywhere.
  - Every Tier 5 TS template has `expected_face: null` (`tests/e2e/data/e2e9/t5.*.plan.yaml`), so
    Tier 5 compares only seed against member.

## The design (normative)

1. **Face of a forming bond (`forming_bond_configuration`).** For a forming bond (i, j) and each
   end c with partner p, the "others" are c's neighbours in `bonds`, minus every forming pair, minus
   p.
   - An end with at least two others is **defined**: V_c is computed as today (the two
     lowest-index others).
   - A defined end with |V_c| < 1e-6 Å³ still raises `FaceDescriptorError` (`volume`), unchanged.
   - An end with fewer than two others is **undefined**: it has no handedness.
   - **Both ends defined:** the sign is `sign V_i · sign V_j`, exactly as today.
   - **One end defined:** the sign is that end's `sign V_c`.
   - **Neither end defined:** raise `FaceDescriptorError` naming both ends. The message keeps the
     words `need 2`.
   - **What a one-end sign means:**
     - It is that end's own handedness in the template's atom order, so a reflection flips it. A
       two-end sign stays reflection-invariant, as ADR-0042 says.
     - Within an ensemble this is enough: the core never moves, so a member that crosses to the
       other face of the defined end still fails `face_mismatch`.
     - A plan's `expected_face` entry for such a bond means the defined end's sign.
   - The docstring states all of this, and its "Raises" section is updated.
2. **The sampler's bonds (`sample_ts_conformers`).**
   - At entry, it drops every forming pair (either order) from `bonds`, keeping the order of the
     rest.
   - It uses that set for everything: the seed face check, components, anchors, fragment molecules,
     automorphisms and `TSSample.face`.
   - This is the contract its docstring already states, now enforced by the sampler itself, so every
     caller is covered (`ts_ensemble.py:565` and the E2E helpers `v070.py`, `test_v070_samples.py`,
     `test_v070_stalls.py`).
3. **The ensemble's connectivity check (`ts_ensemble.py:652`).** This is the other caller with the
   same gap.
   - Today it compares `perceive_bonds(final)` with `seed_bonds` strictly. A member whose forming
     bond crosses the perceiver cutoff, in either direction, is excluded `connectivity_changed`,
     although the forming bond is the one bond allowed to change.
   - Compare the two sets with the forming pairs removed from both sides, as `bond_changes`
     (`:258-278`) already does.
   - `seed_bonds` itself is unchanged. It still goes to the face calls (which now strip internally),
     `_orientation_signs`, `_automorphism_permutations`, the topology audits and `refine.py`'s
     `bonds`.
4. **Unchanged:**
   - every reason string, gate, row, plan field, record field and validator;
   - `perceive_bonds` and its cutoff;
   - `bond_changes`, `ts.py`'s reference connectivity, `refine.py`, `ts_fallback.py` and the
     selectivity models. They call the function and get the new rule with no edit.
   - No harness change. Slice 06 reruns Tier 5.

## Digest neutrality and the pins that cover it

The change is byte-neutral **by construction** wherever both of these hold:
- (a) no forming pair is in the perceived bonds;
- (b) every forming-bond end has two others.

Under (a), the stripped set equals the input. Under (b), the sign rule is today's. The one remaining
difference is two forming bonds that share an atom, where the other forming partner no longer counts
as a neighbour. The builder measures (a), (b) and that shared-atom case at the start sha, before any
edit (requirement 1).

The existing pins that cover the neutral cases, all of which must stay green unchanged:
- `tests/unit/conformers/test_ts_sampler.py`: endo (+1, +1), crossover (−1, −1), sorted order,
  reflection/rigid-motion invariance, zero volume, the sampler's core, order, dedup, determinism,
  digests and bond-order provenance.
- `tests/unit/orchestrator/`: `test_ts_ensemble.py`, `test_ts_ensemble_guards.py`,
  `test_ts_fallback.py`, `test_ts_fallback_seed_checks.py`, `test_refine_kinds.py`,
  `test_ts_topology_record.py`, `test_no_embedding_ensemble.py`.
- Slice 11's `json_close` snapshots: `test_plan_compat_v090.py` (3 projections) and
  `test_no_embedding_plan.py` (2).
- Slice 01's plan-digest pins.
- The offline E2E helpers: `test_t4_inputs.py` (Tier 4 faces), `test_v070_inputs.py` (faces
  `(1, 1)`), `test_v070_samples.py`, `test_v070_stalls.py`, `test_t4_flexible_helpers.py`.

One existing test changes by design: `test_under_coordinated_end_is_refused`
(`test_ts_sampler.py:135`). It strips one end only, which is now defined from the other end. It
becomes the one-end test, and a new test covers both ends undefined.

## Seat rules (every slice; mission §5 Slice rules SR-1…SR-7 are normative)

- **SR-1 Publish:**
  - `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise without a lead
    ruling.
  - Proofs use the `<home>`/`<seat>`/`<queue-item>`/`<planning>` placeholders.
  - Commit messages carry no queue ids, seat addresses or home paths.
- **SR-2 Heavy runs:** none. The Tier 5 replay in requirement 6 is CPU-only: it reads the stored
  seeds from the UMA store, opened read-only, and runs no engine. The full suites in both forks go
  through the host queue, as in slice 11.
- **SR-3 Candidates:** never read `spec/archive/` or `tests/candidate_outputs/`; only TJ promotes.
- **SR-4 Lessons:**
  - unit-suffixed keys; order-free compared lists;
  - doc claims derived from records;
  - contracts exactly as mission §5 Contracts names them;
  - any new pin on float output is a slice 11 `json_close` snapshot (`tests/json_close.py`), never a
    raw sha256 of floats.
- **SR-5 Process:**
  - Environment and scripts:
    - `TMPDIR` on disk (the lead's brief names it; never /tmp).
    - Run every framework script with `python3`.
    - In the main checkout run pytest and mypy as `uv run --no-sync …`.
    - **Never a bare `uv sync` on the main checkout.** The only allowed form is
      `uv sync --extra gpu --extra mlip-uma --extra opt-geometric`.
    - The no-extras fork is a scratch venv outside any worktree and outside `.venv`, made as slice 11
      made it (`UV_PROJECT_ENVIRONMENT=<home>/.cache/eta-rxncat-tmp/<dir>/venv-noextras uv sync
      --frozen`), and removed afterwards with a literal path.
  - Ledger and checks:
    - Task 1: `python3 .agents/scripts/hyper_codegraph.py index` (prints `index: ok`).
    - After the commit, run `hypergraph_updater.py --from-diff <start> --apply` **once** (re-index
      first; a rerun needs `git restore spec/compiled/architecture.yml` and a disclosure).
    - Never edit `architecture.yml` by hand.
    - The ruff format oracle is only `uv run --no-sync ruff format --check . --extend-exclude
      spec/archive --extend-exclude spec/process`.
  - Edits and staging:
    - Edits via Write/Edit only.
    - Plain literal `rm -f`; never `rm -rf` on a computed path.
    - Stage named files only. The working tree may hold other seats' uncommitted PROGRESS.md edits:
      leave them.
    - No push, tag or promote.
    - Never touch older missions or `PRDs/`.
    - No new dependency.
  - Commit:
    - Commit under this machine's git identity, ending with exactly these two lines (version from
      `.agents/hacf-manifest.json` at commit time):
      - `Agentic-Assistant: OpenRig (Claude Code harness) · model <model-id>`
      - `Agentic-Framework: HACF v<version> (OpenRig)`
    - No co-author trailer; never `--no-verify`.
    - Ledger description cap 2000 chars (compress above 1700, counts in the proof).
- **SR-6 Citations:** any ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012, DOI 10.1002/chem.201200497;
  `tests/unit/test_references.py` green.
- **SR-7 Clean room:** never open, clone, fetch or search Eta_Scripts or nMAP; geomeTRIC stays a black
  box through eta's wrapper.

## 1. The Confidence Mandate

**Score: 9/10.**
- The raise site, every face writer and reader, the sampler's use of `bonds` and the strict
  connectivity check were read at `b32223a`.
- The diagnosis reproduced both failures offline from the stored seeds.
- Each fix is a local rule in one function, and the neutrality argument is by construction, then
  measured.

Residual:
- Whether proline_N's two separated fragments each find a usable anchor and embed. Requirement 6
  measures it offline before any rerun.
- Whether the UMA reruns then pass the dimethylamine gate. That is slice 06's verdict, not this
  slice's.

## Mini-requirements

1. **Measure before any edit (at the start sha; numbers in the proof).**
   - For every committed TS template and TS fixture with `forming_bonds` (under
     `tests/e2e/data/**`, `tests/fixtures/**` and the unit-test seeds), record:
     - whether any forming pair is in `perceive_bonds` of its start or seed geometry;
     - whether any end has fewer than two others;
     - whether two forming bonds share an atom.
   - Expected: only the Tier 5 C–N/C–O templates perceive a forming pair or have a terminal end. No
     pinned case has a shared atom.
   - **If any pinned case violates (a) or (b), or has a shared atom: stop and report to the lead
     before editing.**
   - Also pin at the start sha, before any edit, the outputs of `sample_ts_conformers` on the
     Tier 4 and v0.7.0 unit/E2E seeds the existing tests use: source, `start_sha256` and face of
     every sample.
2. **The face rule (design 1); unit tests in `tests/unit/conformers/`.**
   - A terminal-O end: a fake or minimal molecule with a C end that has three others and an O end
     that has one. The bond gets the C end's sign, and that sign flips when the C end's face is
     inverted (reflect the C end's substituents through the forming axis or swap a, b).
   - Both ends undefined still raises `FaceDescriptorError` (`need 2`).
   - A defined end with zero volume still raises (`volume`), whether the other end is defined or not.
   - Two defined ends: today's signs. The endo/crossover/reflection tests are unchanged.
   - A forming pair present in `bonds` gives the same face as with it removed.
   - `test_under_coordinated_end_is_refused` is rewritten as the one-end case (it now returns the
     defined end's sign), with its docstring saying why.
3. **The face is consistent at every comparison; orchestrator unit tests.**
   - A toy ensemble on the fake engine whose forming bond ends on a terminal atom gets past the seed
     face (no `seed:face_undetermined`). Its members carry the seed's one-end face, and a member
     whose defined end is inverted is excluded `face_mismatch`.
   - With `expected_face` set to the opposite sign, the seed fails `seed:face_mismatch_pathway`. With
     the matching sign it passes. The same holds in `run_ts_with_fallback` (the pre-relaxed start
     check).
   - A refinement member whose defined end inverts fails `face_mismatch` (`refine.py`).
   - The existing `face_undetermined` tests still pass. They monkeypatch the function to raise.
4. **Forming bonds are not bonds (designs 2, 3); unit tests.**
   - The sampler strips forming pairs itself, so the recorder sits inside it: monkeypatch
     `ts_sampler._embed_fragment` (or `_components`) with a recorder that calls through. Then call
     the real sampler with a forming pair inside `bonds`, directly and through
     `run_ts_ensemble_detailed`. The recorder shows:
     - no forming pair in any bond set the sampler used;
     - the reactants embedded as separate fragments.
   - The same sampler call with and without the forming pair in `bonds` gives identical samples
     (source, `start_sha256`, face).
   - A proline-N-like case embeds: a small two-reactant TS fake whose forming distance is inside
     the perceiver cutoff gives `fragment_embed` samples, not `EmbeddingFailedError`.
   - In the ensemble, a member whose forming bond is perceived while the seed's is not, or the
     reverse, is **not** excluded `connectivity_changed`. A member that makes or breaks any other
     bond still is.
5. **Neutrality holds.**
   - The requirement 1 sampler pins are byte-equal after the change.
   - Every pin listed in "Digest neutrality" passes unchanged: command, exit code and counts in the
     proof.
6. **Tier 5 offline replay (CPU, read-only store, no engine).** On the stored UMA seeds of
   TS_dma_O, TS_dma_N, TS_dma_N14 and TS_proline_N (the diagnosis method, store opened read-only):
   - `forming_bond_configuration` returns a face for all four. TS_dma_O's equals the sign of its
     C11 end.
   - `sample_ts_conformers` returns a non-empty sample list for all four, with no
     `ConformerInputError` and no `EmbeddingFailedError`. Record the fragments and the anchor of
     each.
   - **A `ConformerInputError` (no usable anchor) here is stop-and-report to the lead.** Nothing
     catches it in a run.
   - Script and output go to the proof directory, with paths written as `<home>`.
7. **Both forks green (R34).**
   - The full default suite in the extras env (`uv run --no-sync pytest`) and in the no-extras
     scratch venv, each through the host queue.
   - Record numpy and scipy versions, command and exit code for each, plus ruff, format, mypy and
     scrub.

## 3. Implementation Plan (Task List)

- [ ] Index; requirement 1 measurement and sampler pins at the start sha (stop if a pinned case is
  affected).
- [ ] Face rule and its docstring; unit tests (requirement 2).
- [ ] Sampler strip and ensemble connectivity compare; unit tests (requirements 3, 4).
- [ ] Neutrality pins and listed suites (requirement 5).
- [ ] Tier 5 offline replay (requirement 6).
- [ ] Both forks, required checks, commit, updater once (requirement 7).

## 4. The Negative Space (Constraints)

- **DO NOT** relax, ungate or re-scope `t5.dma_O13_ts_gate`, `t5.dma_gap_negative` or any row. Gates
  and rows stay strict (lead ruling); no harness change.
- **DO NOT** return 0 or any value other than ±1 for a face entry, or change the face validators.
- **DO NOT** build a terminal end's sign from its neighbour's substituents (a dihedral). That would
  measure rotation about N=O, a conformation, and exclude same-TS conformers as `face_mismatch`.
- **DO NOT** treat a zero-volume defined end as undefined. Degenerate geometry still raises.
- **DO NOT** remove forming pairs from `seed_bonds` in `ts_ensemble.py`. They stay for orientation,
  automorphisms, audits and `refine.py`. Only the sampler's input, the face's neighbour lists and
  the connectivity comparison ignore them.
- **DO NOT** change `perceive_bonds`, its cutoff, `bond_changes`, any reason string, record field,
  plan field or Tier 5 plan.
- **DO NOT** catch `ConformerInputError` or `FaceDescriptorError` anywhere new.
- **DO NOT** run any engine or heavy command. Slice 06 reruns Tier 5 on both engines.

## Proof contract

- [ ] Start-sha measurement table and sampler pins (requirement 1).
- [ ] Face-rule unit tests, including the rewritten under-coordinated test (requirement 2).
- [ ] Ensemble, fallback and refinement face-consistency tests (requirement 3).
- [ ] Sampler strip, proline-N-like embed and connectivity tests (requirement 4).
- [ ] Neutrality: pins byte-equal, listed suites with command and exit (requirement 5).
- [ ] Tier 5 offline replay output (requirement 6).
- [ ] Both forks' full suites and the required checks (requirement 7).

## Source material

- Mission §5: R36, T21, Contracts (face descriptor; forming pairs are not bonds), R32/T17
  (`seed:no_embedding`), R34/T19 (both forks), T16 (Tier 5 gate/report split).
- v0.6.0 R1 and ADR-0042 (the face check), ADR-0044 (dedup on shape and face).
- The diagnosis named in Intent.
- Code: `conformers/ts_sampler.py`, `orchestrator/ts_ensemble.py`, `orchestrator/ts_fallback.py`,
  `orchestrator/refine.py`, `orchestrator/run_plan.py`, `orchestrator/scheduler.py`,
  `core/selectivity_models.py`, `core/enumeration_models.py`, `mapping/report.py`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.9.0.9 (built and audited: the `seed:no_embedding` catch at the same sampler call) and
  OPR.0.9.0.11 (audited: the `json_close` snapshots and the two-fork rule).
- **When it builds:** now. No engine run may be in progress on the main checkout while product code
  changes.
- Slice 06 reruns Tier 5 on **both** engines (all five TS nodes each), then both assembles, only
  after this slice is audited (mission checklist).
