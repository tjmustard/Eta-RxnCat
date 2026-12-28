# Red team: slice 13 (near-tie TS pick) and ADR-0113

- **Judged:** `missions/release-0.10.7/slices/13-near-tie-pick/SPEC.md` (OPR.0.10.7.13), `lore/ADRs/ADR-0113-…md`, and the T-22, scope and slice-table changes in `missions/release-0.10.7/SPEC.md`, all at `1082ca0`.
- **Red team:** spec-red-team, 2026-12-28. Our own code and committed files only. No spec/archive or tests/candidate_outputs read. Numbers only, no coordinates.
- **Path:** `spec/active/RedTeam_Report.md` belongs to the mission flow, so this report sits beside the slice (lead's instruction).
- **Verdict:** the rule is sound and the five sites are the right ones. No blocking finding. Three Medium findings need fixing in the SPEC or ADR before the build: F1, F2 and F3. F4 is Medium too, and its fix is a wider ruling on pins.

## Findings

### F1 (Medium): "the pick" is defined over one set, but the sites compute it over others

- **Evidence.** ADR-0113 decision 3 and SPEC §2 say "the pick is the first member in that order". The visit order runs over all candidates, before the merge (`ts_ensemble.py:1250`). The sites compute the pick over other sets:
  - `lowest_is_seed_bool` uses `kept` (`ts_ensemble.py:1309`);
  - `_lowest` uses the record's `members` (`refine.py:401`, called at `:293`, `:494`, `:546`, `:807`);
  - the review page uses members with a frequency row (`bundle.py:822-823`).
- **Why the two can differ.** The window is measured from the lowest G present. If the lowest-G candidate merges away, the kept set's lowest G is up to W higher, and a different member can fall inside the window. Example: idx3 at G=0 merges into idx2 at G=0.5W, and a distinct idx1 sits at G=1.4W. The visit order puts idx2 first. The helper over the kept members picks idx1.
- **Impact.** In that case `_lowest` refines idx1 while the "first in the visit order" is idx2, so MR4 cannot be stated without fixing the set. It needs two *distinct* members within about 2W. No committed record has that: my scan found no member pair in (2e-7, W], and the nearest distinct pair is 1.27e-5 Eh apart. So the risk is mainly to the definition, but MR4 and the ADR state it.
- **Fix.**
  - Define the pick as `pick(S)`, the first of `visit_order(S)` over the set the record holds (the ensemble's `members`, or `kept` for `lowest_is_seed_bool`; they differ only by `outside_window` members).
  - Say that the merge's visit order is over the candidates and need not start with the pick.
  - Add a unit test with this three-member case, asserting that `_lowest`, `lowest_is_seed_bool` and the bundle agree.
  - Amend ADR-0113 decision 3 the same way.

### F2 (Medium): the constant's and helper's home is outside `hacf_touches` and the ADR anchors

- **Evidence.**
  - SPEC §2: "the builder places it where all three files can import it without a new import cycle".
  - `review/bundle.py` imports only `review.*` at module level (`bundle.py:17-18`). Review reaches `orchestrator` only through lazy imports inside `export.py` functions (`:1095`, `:1309`, `:1663`).
  - So putting the helper in `ts_ensemble.py` adds a new module-level dependency from review to orchestrator, which pulls the engines and the pairing into the page builder. Any other home, such as `thermo/` or `core/`, isn't in `hacf_touches`, nor in ADR-0113's `anchors.files` (`lore_hypergraph.yml:7506-7509`).
- **Impact.** The audit will find a src file outside the slice's touches, or a layering change nobody decided.
- **Fix.**
  - Name the home in the SPEC. A dependency-free module under `src/eta_rxncat/thermo/` or `core/` fits.
  - Add it to `hacf_touches` and the ADR anchors, and rerun `hyper_ledger.py impact --files` for the radius line in the mission SPEC.
  - The helper takes key functions, because the three types differ: `_Candidate` has `g_hartree`/`index`, `TSEnsembleMember` has `G_hartree`/`index`, and review `Member` has `gibbs_free_energy_hartree`/`member_index`.

### F3 (Medium): "test-side copies" found by `git grep` include picks that aren't eta's pick

- **Evidence.** `git grep` over tests for a min or sort on G finds:
  - **In scope:**
    - `tests/e2e/v080_dft.py:454` (`lowest_member`, used at `:474`, `:779` and `test_v080_dft.py:259`).
    - `tests/e2e/cu_minimum.py:93` (`located_ts`). My scan shows no committed cu record whose pick changes.
    - `tests/unit/orchestrator/test_ensemble_records_v0104.py:56`: `min(..., key=lambda m: m.G_hartree)`, an exact argmin with no index tie-break, checked against `lowest_is_seed_bool`. It must move to the helper, or the test pins the old rule.
    - `tests/unit/orchestrator/test_node_energies.py:242`, `:268`.
  - **Not eta's pick:**
    - `tests/e2e/own_structures.py:488` `judge_try` is the frozen F4 protocol's choice of the structure that counts. The committed own structures were chosen with it.
    - `tests/e2e/derived.py:39` and `five_tier.py:1187` are minima.
- **Impact.** A builder told to switch "each one" would change a frozen protocol (`judge_try`) that the slice doesn't own.
- **Fix.** List the in-scope copies by name in §3. Exclude `judge_try` and the minima readers explicitly. A change to `judge_try` would be the lead's ruling.

### F4 (Medium): the pre-ruled pin class misses fields the rule moves

- **Evidence.**
  - The kept member's G is now up to W above the merged one's. That changes every member's `weight` in that ensemble (`ts_ensemble.py:1320`, `refine.py:434`).
  - It also moves the energy-window reference `lowest = min(kept G)` (`ts_ensemble.py:1277`, `refine.py:419`) by up to W. A member within W of the 3.0 kcal/mol edge can flip `outside_window`, which changes `excluded`, `members_in_window` and `excluded_by_reason`.
  - Downstream of `G_pathway_hartree` and `e_hartree`, it moves selectivity ddG and ee, energetic-span values and case-check values.
  - §5 names only the representative's own fields ("and the fields that come with it"), `G_pathway_hartree` within W, `e_hartree` and digests.
- **Impact.** A moved `weight`, ddG or ee pin "stops the slice" under §5, or turns into an audit argument over what "come with it" means. With 235 of the 514 merges keeping the other member, weight pins in mock-engine unit tests are likely to move.
- **Fix.** Extend the pre-ruled class to:
  - the `weight` of every member of an ensemble with a swapped merge or pick;
  - values computed only from `G_pathway_hartree` or a level's `e_hartree` (ddG‡, ee, ratios, energetic span), each listed with its bound;
  - an `outside_window` flip only where the member's G is within W of the energy-window edge.

  Anything else still stops the slice.

### F5 (Low): the window's edge margin is thinner than the ADR's wording suggests

- **Evidence.** I re-measured the committed JSON (`git ls-files tests/fixtures tests/data`, numbers only, script at `<scratch>/edge_scan.py`):
  - 723 merges; 703 are ≤ W.
  - The nearest to the edge are 9.415e-6 (5.8e-7 below W) and 1.0648e-5 (6.5e-7 above).
  - The claim "none within 2e-7" holds.
  - The noise figure (1.9e-7) is one member's G on one engine (UMA, GPU). A *difference* of two noisy Gs can move by up to about 3.8e-7, so the margin is about 1.5×, not the 50× quoted for the window's size.
  - I count 509 distinct |dG| values where resolve has 514. The dedup key isn't stated.
- **Impact.** None today. Every window keeps a coin flip at its edge, and the ADR doesn't say so.
- **Fix.**
  - Add one line to ADR-0113 decision 5: "a pair within noise of the edge is still decided by noise; the nearest committed merges are 5.8e-7 below and 6.5e-7 above".
  - State the dedup key behind 514.
  - The proof quotes the margin against the difference noise.

### F6 (Low): ADR-0113 amends ADR-0093 decision 1 without limiting it to TS nodes

- **Evidence.** ADR-0093 decision 1 sets the node E for every node type, species included (`refine.lowest_conformer_energy`, `refine.py:281-283`). ADR-0113's Consequences amend "ADR-0093 decision 1" without a qualifier, and only decision 6 excludes the minima.
- **Fix.** Consequences: "amends ADR-0093 decision 1 for TS nodes only. A species' E keeps the exact argmin (`ConformerEnsemble.lowest_index`)."

### F7 (Low): labels and docstrings still say "lowest-G"

- **Evidence.**
  - Page labels: `bundle.py:827` "lowest-G member {i}" and `bundle.py:534` "Lowest member is the seed".
  - Docstrings: `refine.py:233`, `:654`; `ts_ensemble.py:1406`; `selectivity_models.py:727`; `run_plan_models.py:567`, `:874`; `scheduler.py:408`; `casestudy/models.py:324`.
  - The page will name a member as "lowest-G" when it can be up to W above another.
- **Fix.**
  - Keep the page labels: changing them moves committed page pins and isn't pre-ruled.
  - Update the docstrings in the three touched files.
  - Put the out-of-touch docstrings on the backlog line.

### F8 (Low): by-hand comparators will show moved values on their next run

- **Evidence.**
  - `tests/e2e/v080.py:385-392` compares member `start_sha256` by member index against the promoted fixture.
  - `tests/e2e/acceptance_record_v070.py:281` compares `G_pathway_hartree` and `n_merges` exactly against the previous record.
  - Both report and don't gate, and neither runs in this slice.
- **Fix.** The proof lists them, so a later by-hand run's differences are put down to T-22 and not mistaken for a regression.

## Checked and clear (the lead's six questions)

1. **Missed pick site: none in `src/`.**
   - Commands:
     - `git grep -nE "(min|max|sorted|argmin|argsort)\(.*(G_hartree|g_hartree|gibbs|energy|e_hartree)|key=lambda …" -- src/`
     - `git grep -nE "argmin|argsort|lowest|nsmallest" -- 'src/**/*.py'`
   - Every TS G pick is one of the five sites:
     - `refine.py`'s `_lowest` covers `lowest_member_energy` (scheduler `:1241`, `:1340`), `_chosen`, `e_hartree` (`:546`) and `:807`.
     - `selectivity.py:152` ranks pathways.
     - Template choice is by rank (`scheduler.py:1157`, `:1234`).
     - `review/export.py:631-652` copies the members and picks nothing.
     - `tools/` has no G-keyed pick.
2. **Transitivity: well defined.**
   - The order depends only on the set of (index, G) pairs. The indices are unique: `TSEnsemble._check_ensemble` in `selectivity_models.py:986-988` checks the record's members, and the candidates are unique by construction. So the order doesn't depend on input order.
   - The reference (the lowest G not yet visited) never decreases. So a merge's dG ≥ −W always holds: the kept member was within W of a reference ≤ the merged member's G.
   - Chains (A~B, B~C, A not~C) resolve one step at a time with no growth past W. F1 is the one ambiguity, and it is about the set, not the chain.
3. **Old records: no TS model validates the pick.**
   - The checks there: `TSEnsemble._check_ensemble` (weights, unique indices, `selectivity_models.py:973-989`); `TSEnsembleMerge._distinct` (`:553-558`); `dG_kcal_mol` is `FiniteFloat` (`:544`), so a negative dG loads.
   - `ConformerEnsemble` (`ensemble_models.py:96-98`) is minima only.
   - The 2 committed picks that change (scan of all committed JSON) are both in `tests/fixtures/v0.7.0/v070_enum_npropyl_{endo,selectivity}_xtb.runrecord.numbers.json`. Their only reader is `tests/e2e/removed_originals.py`, a sha list, so nothing re-derives a pick from them.
   - The committed `run_data.json` review pages: none changes its pick. Three files have candidates with two or more members, and their lowest gaps are ≥ 1.48e-4 Eh. So the page-regen pins hold.
   - `test_dump_stability` only round-trips models.
4. **Pins and fixtures.** Apart from F4, the stop rule is tight enough. A moved fixture comparison stops the slice, and TJ promotes. The default suite doesn't replay a committed record through `_lowest`: `tests/unit/casestudy/*_tutorial.py` and `test_summary_cli.py` read the stored `e_hartree_by_level`. That is from reading the code paths, not from a run. The builder confirms it with the suite.
5. **The window.**
   - 1e-5 Eh is 0.0063 kcal/mol. Picking a member that much higher in G hides no chemical difference that matters: when two members are distinct shapes, both stay in the Boltzmann sum.
   - The real gaps between distinct members are ≥ 1.27e-5 over *all* member pairs (my scan, 118 pairs), not only the lowest two.
   - The edge margin is F5.
   - **The done-check is right in shape.** The offline replay of dft1 to dft3 is the decisive evidence for the rule, because it is deterministic on recorded Gs. The five runs mostly measure whether the DFT search from the seed is robust, which is the remaining unknown (2 of 2 so far). The 1-in-32 bound is correct for "the rule didn't reach the site". Recording the merge verdict (seed and sample 1 merged or not) per run is already required. Keep it: in a run where they don't merge, the seed is still kept, but by the pick rather than by the merge.
6. **No loosening.** No gate, window, limit or tolerance moves. The 654 s and 72 s gates and `test_v080_dft` are untouched (SPEC §4). 22528 MiB and `--gpu` are job reservations, not test limits.

## Commands run (all read-only; scratch scripts under `<scratch>/`)

- `git grep` sweeps over `src/`, `tests/` (`:!tests/candidate_outputs`) and `tools/`, as quoted above.
- `python3 -I <scratch>/tie_scan.py <committed run_data.json files>`: exit 0. No candidate's pick changes.
- `python3 -I <scratch>/tie_scan_sched.py <git ls-files tests/fixtures tests/data tests/unit *.json>`: exit 0. Two picks change, both in the v0.7.0 numbers files.
- `python3 -I <scratch>/edge_scan.py <git ls-files tests/fixtures tests/data *.json>`: exit 0. The numbers are in F5 and in item 5.
