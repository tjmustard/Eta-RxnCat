---
id: OPR.0.10.7.4
slice: 04-searches
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-21 against scaffold (hyper_scope slice create)"
created: "2026-12-21"
intent: "eta finds its own 12 transition states and 11 molecules from slice 03's starts and grafts TS1b_n's start, by rules written before the first search, with a sha256 chain from start to result and every result kept as a candidate."
depends_on: [OPR.0.10.7.3]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_species_runner
parent: null
hacf_touches: [tests/e2e/own_structures.py, "tests/e2e/own_structures_*.py", "tests/unit/**/*.py", "docs/prd/v0.10.7/structures/**", "tests/candidate_outputs/v0.10.7/structures/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the searches and our own graft

`depends_on`: slice 03 (OPR.0.10.7.3), audited, **and TJ's approval of the ADR on structures of our own.** Node: `eta_rxncat_species_runner`. No `src/` change. GPU: UMA, with GFN2 steps. Not pushed before TJ's Phase 3 page.

## Intent

eta finds 12 transition states and 11 molecules from the starts of slice 03, and makes the graft that starts TS1b_n. Every rule for what counts was written before the first search. An old energy decides nothing, and no old geometry is looked at.

Everything found here is a **candidate**. Slice 05 uses the same bytes, and only TJ's confirm turns them into fixtures.

**The rules are in `tests/e2e/data/structures/RECIPE.md`** (from slice 03). This SPEC says how they're applied. If the two differ, stop.

### 1. The order

| Step | What | Level |
|---|---|---|
| 1 | The 11 molecules: optimise, frequencies, the four conditions | UMA |
| 2 | Each TS start: relax with the held atoms of the recipe frozen | GFN2 |
| 3 | Each TS: one run plan with one TS node, seeded with step 2's result | UMA |
| 4 | The graft for TS1b_n, from our TS1a_n and our cyclobutene: relax, twice | GFN2 and UMA |
| 5 | The scans on every result | CPU |
| 6 | The records, the candidates, the copy for slice 05 | CPU |

**The plan of step 3.**
- **Model:** `five_tier.t5_node_plan`, one TS node and its reactants. The reactants are our molecules from step 1.
- **Settings:** the `levels` block and the ensemble options of today's `t5.uma` and `t3.uma` plans, which are equal. No limit, window or threshold is set or changed.
- **Template:** forming bonds and held atoms from the recipe, with the held atoms as `constrained_core`. `expected_face` stays empty; the recipe's rule judges the face.
- **The three proline TSs** also declare `allowed_h_moves`: `[4, 3, 11]`, `[18, 20, 17]`, `[20, 19, 17]`. A plan without a candidate runs without `seed_checks`, so nothing has to be switched off.
- `N_14` and `N_14_prime` each get a plan of their own.

**The tooling** is one script, `tests/e2e/own_structures.py`, with a unit test on the fake engine. It renders the plans, judges the results and writes the records. It's committed **before the first engine run.**

**The result rules have one implementation** (lead, 2026-12-21). Slice 03 wrote them twice: as prose in RECIPE.md §3, "What a search result must meet", and as code in `RESULT_RULES` in `tests/unit/test_own_structures.py`.
- `RESULT_RULES` moves into `tests/e2e/own_structures.py`, or into a module beside it named `tests/e2e/own_structures_*.py`. The judge uses that one.
- `test_own_structures.py` imports it from there. Its tests stay as they are, and must pass unchanged.
- A new test checks that every TS named in RECIPE.md §3 has exactly one rule in the code, and that the code has no rule for a TS that §3 doesn't name.
- **RECIPE.md isn't edited.** It is the record committed before any start. Its line "See section 8" points at a section that doesn't exist; the proof notes this, and nothing else is done about it.

### 2. When a TS counts (R15)

A member of the ensemble counts when all of these hold:
1. eta's own gates pass: one imaginary mode, along the forming bonds, by the limits in force.
2. The bonds are those of the SMILES, by eta's identity check, with the forming bonds left out.
3. The recipe's rule for that TS holds.
4. **Proline TSs:** the acid proton is bonded to one of its two atoms and **at most 2.2 Å from the other.** A member over the limit doesn't count, whatever eta's gate says. eta has no field for this, so the script checks it.

- **`O_13`, `N_14_prime` and `N_14`:** a result on the other face is the same TS. Reflect it through the xy plane, reflect the mode with it, then judge. The record says that it was done. The proline TSs are never reflected.
- **If only a `sign` or `nearer` rule fails,** the numbers are wrong and not the chemistry. Swap the two names, record it, and don't count a try.
- **The structure is the member with the lowest free energy among those that count** (F4). The record lists every other member: its energy, its source, and the condition it failed.

**The old energy is reported and decides nothing.** The script reads it from the stored v0.10.0 summaries, and v0.5.0's for TS3a and TS4a, only after the structure is chosen. A difference of more than 0.1 kcal/mol either way is marked for TJ's page. Our `N_14` isn't compared, because we don't claim it's the same rotamer.

### 3. Two tries (R16)

A miss is a run in which no member counts. Then the second start of the recipe runs, once. **No third start, no tuning, and nobody looks at an old geometry to see what went wrong.**

| After two misses | Then |
|---|---|
| TS1a_n, TS1a_x, TS1b_n, TS1b_x, TS3a, TS4a, O_13, N_14_prime, N_Anti_12 | **Stop.** The lead asks TJ: drop that test, or allow another method |
| O_Anti_10, O_Syn_11 | Expected. The record says "no TS found". The relaxed first start goes to slice 05 |
| N_14 | Dropped. Its row disappears in slice 05 |

- An engine failure, a timeout or exit 75 or 3 isn't a miss (SR-2, SR-8).
- If one of the nine misses its first try, finish the other searches before stopping, so that the lead has the whole picture.

### 4. When a molecule counts

By the recipe's four conditions: no imaginary mode; bonds and stereochemistry of the SMILES; the `closer` rule for P1a_n and P1b_x; the named torsions. With an imaginary mode, turn the group that moves in it by 60 degrees and relax **once** more. If that fails, stop.

### 5. The graft for TS1b_n (F1, F24)

- Template: our TS1a_n. Fragment: our cyclobutene. The keep, delete and pair lists of `m1_ts1a_n_to_ts1b_n.yaml`, read from that file. Its own file names still point to the old structures and **aren't followed here**; slice 07 changes them.
- `relax_constrained_core` with geomeTRIC, atoms 1, 2, 3 and 5 held, once on GFN2 and once on UMA. At most 200 steps. If it isn't converged, continue once from the last geometry for 200 more. Then stop.
- **Nothing is read from `m1_relaxed`,** not even to compare.
- Whether the search from this graft and the search from our own TS1b_n start reach the same saddle is checked in slice 05, where the graft is searched on both engines.

### 6. The chain (R17)

`docs/prd/v0.10.7/structures/<name>.json`, one per structure and one per graft. **Numbers and sha256s, no geometry:**
- start → relaxed start → plan digest and stage keys → result file, each with its sha256;
- the engine versions and the settings;
- every try and every member, with the reason it did or didn't count;
- frequency, mode overlap, forming distances, the proton's two distances, the energy difference;
- that a result was reflected or renamed.

The auditor follows the chain by sha256.

### 7. Candidates (R18)

- `tests/candidate_outputs/v0.10.7/structures/`: the chosen geometries, modes and relaxed starts. Committed **alone**, after the code (ADR-0027).
- **Scan before anything enters that folder.** Use the scans of slice 03 on every result, relaxed start and graft: atom rows against everything, distances against the 23 paper files only. A hit stops the slice.
- The same files stay in the run folder outside the repository, with a `SHA256SUMS`. Slice 05 reads them there, matched by sha256, because no seat reads the candidates folder.

## Covers

US3, US5

## 1. The Confidence Mandate

**Score: 9/10.** For the build, every outcome of a search has a rule, and each rule was tried on starts of the right and the wrong form (architect and red team, RDKit and eta's geometry code).

**Whether the searches succeed isn't known.** None has run. Two of the twelve TSs are expected to miss. The side of the phenyl in the proline TSs is the choice most likely to cost a try.

## Mini-requirements

1. The script and its tests are committed before the first engine run.
2. Each of the 23 structures has a record with an unbroken chain, or a record of two misses.
3. Each structure that counts meets the conditions of section 2 or 4, recomputed by the auditor from the files.
4. Both grafts are converged, and their records name our two structures.
5. No scan hit, with the fingerprint counts fixed in slice 03.
6. No existing plan, fixture, pin or test changes.
7. The unit test shows that the judge refuses: a proton at 2.3 Å; the wrong face; the wrong rotamer of N_14; a lower-energy member that doesn't count.
8. The result rules exist once in code, in `tests/e2e/`. `test_own_structures.py` imports them, and its tests pass unchanged. A test matches them one to one with the TSs that RECIPE.md §3 names. RECIPE.md is unchanged.

## 3. Implementation Plan (Task List)

- [ ] Check that TJ approved the ADR. `hyper_codegraph.py index`; progress `executing`; Start sha.
- [ ] `own_structures.py`, its unit test, the rendered plans bound offline. Both suites. Commit (C1).
- [ ] Through the host line at 14336 MiB for UMA and 4096 MiB for GFN2 alone (SR-2): steps 1 to 4 of section 1, on a fresh store in scratch.
- [ ] The scans, then the records (commit), then the candidates (commit, alone).
- [ ] Scrub, the private guard on the range, the gates below. Updater once; proof; scrub again; progress `executed`; hand back. **Don't push.**

**Stop and tell the lead if:** one of the nine TSs misses twice; a molecule or a graft fails; a scan hits; the GPU time passes 2 hours.

## 4. The Negative Space (Constraints)

- **DO NOT** start before TJ has approved the ADR.
- **DO NOT** open, compare with or align to an old geometry: the 23 files, `m1_relaxed`, or any fixture that holds one. The private scans are the only exception.
- **DO NOT** let an old energy choose a member, end a search or start another.
- **DO NOT** add a try, a start, a sampler or a setting.
- **DO NOT** change a limit, a window, a threshold or `src/`.
- **DO NOT** print or log a coordinate. Don't read `tests/candidate_outputs/`.
- **DO NOT** promote. Only TJ does.
- **DO NOT** call our `N_14` the paper's N-14, or write that our saddles differ from eta's old results.

## Proof contract

- [ ] The ADR's number and TJ's approval. C1's sha, older than the first run.
- [ ] Each `job run` line with its exit, wall and peak RSS. Total GPU time.
- [ ] A table of 23: tries, result, frequency, overlap, forming distances, rule, energy difference, marked or not. No coordinate.
- [ ] The two grafts: steps, convergence, sha256s.
- [ ] The scans: fingerprint counts, files scanned, 0 hits.
- [ ] The candidates commit: file names and count, and that their sha256s equal the run folder's.
- [ ] Both suites: command, exit, totals against slice 03.
- [ ] ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit.

## Source material

- `tests/e2e/data/structures/RECIPE.md`; the ADR; ADR-0027, ADR-0040, ADR-0042, ADR-0047.
- `tests/e2e/five_tier.py`: `t5_node_plan` and `ts_review`.
- Liu 2013, DOI `10.1021/ja408437u`; Cheong 2004, DOI `10.1021/ja0464746`; Grimme 2012, DOI `10.1002/chem.201200497`, for every free energy.

## Intent visual

N/A. TJ sees the structures on slice 05's page.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 03 (OPR.0.10.7.3), audited. The ADR, approved by TJ.
