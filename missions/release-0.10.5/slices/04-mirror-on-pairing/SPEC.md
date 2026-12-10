---
id: OPR.0.10.5.4
slice: 04-mirror-on-pairing
mission: release-0.10.5
status: active
stage: wip
verified: "2026-12-10 against scaffold (hyper_scope slice create)"
created: "2026-12-10"
intent: "The mirror check (g without guard singletons, partners with the guard) moves onto the pairing, and PairingError is caught once in EnsemblePairing as a recorded fail-safe; zero changed decisions on the 162 replayed entries."
depends_on: []
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_conformers
parent: null
hacf_touches: [src/eta_rxncat/conformers/degeneracy.py, src/eta_rxncat/conformers/pairing.py, src/eta_rxncat/orchestrator/species.py, src/eta_rxncat/core/selectivity_models.py, src/eta_rxncat/core/models.py, "tests/unit/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0044, ADR-0096, ADR-0098, ADR-0104]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the mirror check moves onto the pairing; `PairingError` caught once in `EnsemblePairing` (TJ Q-D3 B, page 4A; red team M-3, M-4)

`depends_on`: none in this mission's build order (independent of 01–03; the lead may run it first). Node:
`eta_rxncat_conformers` (blast radius also `eta_rxncat_species_runner`, `eta_rxncat_selectivity`,
`eta_rxncat_crest_sampler`, `eta_rxncat_openconf_sampler`, `eta_rxncat_scheduler`). CPU only; the replay runs through
the host line (`--ram-mb 4096`).

## Intent

**The mirror check (TJ Q-D3, 12-04: "B: move it too").**
- Today `conformer_chiral` and `drop_mirror_partners` (`conformers/degeneracy.py` ~51-100) compare a conformer
  with the x-inverted image of itself or of a partner. They use the old SMILES automorphism table
  (`graph_permutations`, capped at `max_automorphisms`) and `min_rmsds`.
- ADR-0098 moved every dedup to the pairing (`conformers/pairing.py` `EnsemblePairing`), and this is one of the
  last tables (ADR-0098 l. 134).
- This slice moves both mirror decisions onto the pairing:
  - the same reference graph (`_rmsd.smiles_graph(smiles)` bonds, red team M-3);
  - proper rotations only;
  - every atom;
  - the 0.125 Å RMSD at the site's existing operator (`le`, as today);
  - D = 0.781 Å;
  - the free-rotor rule (decision 8).

**The two decisions and the guard (TJ page 4A, 12-10 ~03:50Z; mission R-6).**
- **g (`conformer_chiral`).** The pairing for the g check is built over [x, mirror(x)] **without guard
  singletons**. A structure and its own mirror image have identical interatomic distances, so perception cannot
  differ between them, and a guard singleton there can only block a true automorphism.
  - PM-D2 found that the guard's singletons caused **all 22** g changes in the replay (Tier t2 P1a_n, t4
    downstream_exo_minor; atoms [2, 4] and [2, 4, 5, 6, 7, 8]).
  - Without them, the change count is **0**.
  - `EnsemblePairing` gains a constructor option that skips the guard (uncertain set empty). It defaults off, so
    every other site is unchanged.
- **Partners (`drop_mirror_partners`).** The pairing is built once per species over every record and every record's
  mirror image, **with** the ensemble guard (ADR-0098 decision 5).
  - It visits records by (G, index), and record i is dropped if a kept k has `compare(x_k, mirror(x_i), 0.125,
    "le").same`.
  - PM-D2: 0 of 110 partner decisions change.
- `graph_achiral` (SMILES tags) is unchanged and still decides whether g can be 2. `perceived_graph` species keep
  g = 1 with no mirror enumeration (a known limit the ADR states).
- **Count first:** a graph-achiral SMILES species with one record now builds a pairing, because the mirror image
  makes two structures. PM-D2 measured this cheaper than today's table: 123 atoms, 0.07 s against 1.3–2.6 s.

**`PairingError` (red team M-4; mission R-7).**
- `PairingError` is raised at eight places in `pairing.py`: ~338, ~404, ~436, ~463, ~478, ~692, ~726, ~980. It is
  caught nowhere in `src/`.
- Six sites build a pairing: `dedup.py` ~92, `generate.py` ~343, `ts_sampler.py` ~776, `refine.py` ~836,
  `ts_ensemble.py` ~1205, and now the mirror path. One malformed geometry crashes the plan.
- **Catch it once, inside `EnsemblePairing`:**
  - **A refused `compare`** returns a `Comparison` with `same = False` (both structures kept, the fail-safe
    direction of ADR-0098 decision 5), counted in `pairs_refused`.
  - **A refused build** (`__init__`) yields a pairing that compares nothing: every pair is not the same, and
    `pairs_refused` counts each.
  - The record's new `DedupPairingRecord.pairs_refused` is **omitted at 0**, so every shipped record keeps its
    bytes.
  - **On the mirror path,** a refusal gives g = 1, keeps partners, and records the outcome `mirror_pairing_refused`
    on the species record (omitted when absent).
- **The mirror-method field.** The run record names the method that ran (e.g. `mirror_method: pairing`).
  - Omitting it at a default keeps old records byte-equal. If the builder finds no default that does, the pins it
    moves are listed in the proof against this slice's pre-ruling: **only the dump pins of records holding a
    graph-achiral SMILES species may move, and only by this field.** Any other pin movement is a stop.

**The replay (the slice's evidence).**
- Re-run PM-D2's replay on the built code: the 162 replayed entries, the same record set and stores, a worktree at
  the slice's commit, the host line at `--ram-mb 4096`.
- Expected: **0 changed g and 0 changed partner decisions** of 362, and 0 `PairingError`.
- Any change is stop-and-report to the lead and TJ, with RT ln 2 = 0.41 kcal/mol per changed g.
- **Coverage, stated:** 162 of 181 entries. 13 have no store; 6 are `perceived_graph` (out of scope). 9 entries'
  partner decisions are not replayable.
- PM-D2's scripts are at `<home>/.cache/eta-rxncat-tmp/r0105/pmd2/` (`scan_records.py`, `index_stores.py`,
  `index_rundata.py`, `replay.py`, `report.py`). The builder may reuse them with their own sha256s recorded. They
  exclude `tests/candidate_outputs/` and `spec/archive/`.

**Lore:** ADR-0104, the mirror-on-pairing ADR, PROPOSED at compile. Seats never approve.

## 1. The Confidence Mandate

**Score: 9/10.**

Resolve read at `ee61631`:
- `degeneracy.py` (all);
- `pairing.py` `EnsemblePairing`, `RotorFreeGraph`, `free_rotor_hydrogens`, `ensemble_guard`, every `raise
  PairingError`;
- the six build sites;
- `orchestrator/species.py` ~1043-1050 (the mirror call; `perceived_graph` keeps g = 1).

PM-D2 (resolve's subagent, 12-10, worktree `ee61631`) ran exactly the new method above:
- old reproduced every stored decision;
- the 22 g changes are all guard-singleton artefacts, and the count is 0 without them;
- 0 partner changes;
- 0 `PairingError`.

Residuals:
- **The 19 uncovered entries.** A change there would be first seen in a later run. The ADR states the gap.
- **The mirror-method field's byte effect** is the builder's to settle under the pre-ruling above.

## Mini-requirements

1. **g on the pairing** without guard singletons; **partners on the pairing** with the guard. `graph_achiral`
   unchanged; `perceived_graph` g = 1.
2. **`EnsemblePairing` catches `PairingError`:** refused compare → not same; refused build → compares nothing;
   `pairs_refused` (omitted at 0). The mirror path → g = 1, partners kept, `mirror_pairing_refused`.
3. **The replay:** 0 changed decisions on the 162 entries (or stop), coverage stated.
4. **No unruled pin moves.**

## 3. Implementation Plan (Task List)

- [x] Run `hyper_codegraph.py index`. Set progress to `executing`. Record the Start sha. Count the byte pins
  (SR-4).
- [x] `EnsemblePairing`: the no-guard option; the `PairingError` catch in `build`/`__init__` and `compare`;
  `pairs_refused` (`core/selectivity_models.py` `DedupPairingRecord`, omitted at 0).
- [x] `degeneracy.py`: `conformer_chiral` and `drop_mirror_partners` on the pairing (keep the signatures the call
  sites use, or update `species.py` ~1043 with them); `mirror_pairing_refused`; the mirror-method field.
- [x] Tests:
  - **T1:** a chiral and an achiral conformer of a graph-achiral SMILES give g = 2 and g = 1.
  - **T2:** a mirror-partner pair is dropped at the lower G.
  - **T3:** a guard-singleton geometry (P1a_n-like: two atoms near the guard spread) keeps g = 1 (the page 4A case).
  - **T4:** `PairingError` forced at each of the six sites (monkeypatch the graph), and the run continues with
    both structures kept and `pairs_refused` counted.
  - **T5:** the mirror path's refusal → g = 1 + `mirror_pairing_refused`.
  - **T6:** `perceived_graph` stays g = 1.
  - **T7:** the old table is no longer called on the mirror path (a spy).
- [x] Mutations: put the guard back into the g build (T3 fails); drop the compare catch (T4 fails); flip the
  refusal to `same = True` (T4 fails).
- [ ] The replay through the host line (worktree at the slice's commit). Write the totals table in PM-D2's format.
- [ ] Gates through the line. Commit named files. Run the updater once. Write the proof. Hand back.

## 4. The Negative Space (Constraints)

- **DO NOT** change `graph_achiral`, D, the 0.125 Å RMSD, the guard's B/B_H, the free-rotor rule, or any other dedup
  site's behaviour on a geometry that does not raise.
- **DO NOT** add mirror enumeration for `perceived_graph` species.
- **DO NOT** let a refusal merge anything (refused = not the same).
- **DO NOT** move a pin outside the pre-ruling above.
- **DO NOT** run an engine; the replay reads stored geometries only (stores opened read-only, `mode=ro`).
- **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`. **DO NOT** edit or approve lore.

## Proof contract

- [ ] Each test T1–T7 with its name and result. Each mutation with the test that caught it.
- [ ] The replay: command, scripts' sha256, exit, wall; the totals table (entries, decisions compared and changed,
  coverage 162/181, `PairingError` count).
- [ ] The record fields added and their omit rules; the pins checked unchanged (or moved under the pre-ruling,
  listed).
- [ ] ruff check, the ruff format oracle, mypy, the full suite and the scrub, each with command and exit.

## Source material

- `src/eta_rxncat/conformers/{degeneracy,pairing,_rmsd,dedup,generate,ts_sampler}.py`;
  `src/eta_rxncat/orchestrator/{species,refine,ts_ensemble}.py`; `src/eta_rxncat/core/selectivity_models.py`
  (`DedupPairingRecord` ~583).
- ADR-0098 (CANON; decisions 4, 5, 7, 8; l. 134), ADR-0044, ADR-0096 (superseded by ADR-0098).
- PM-D2: `<home>/.cache/eta-rxncat-tmp/r0105/pmd2/PMD2.md` and `PMD2.json`, and the 22-row table in
  `<planning>/v0.10.5-charged/resolve/Dispositions.md` Appendix A.
- ADR-0104 (PROPOSED at compile).

## Intent visual

N/A (non-visual slice).

## Slice rules

SR-1…SR-8 as in the mission SPEC §5 "Slice rules", verbatim. SR-2 applies to the replay (CPU, `--ram-mb 4096`).

## Status

- compiled

## Dependencies

- None in v0.10.5. Builds on v0.10.4's pairing (ADR-0098).
- Slice 06 (pre-filter) depends on this slice (it extends `EnsemblePairing`).
