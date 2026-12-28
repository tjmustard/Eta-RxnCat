## Context

ADR-0044 keeps the lower-G member when two TS ensemble members are one shape. ADR-0093 takes a node's electronic energy from the lowest-G member, with ties going to the lowest index. Both read "lower" exactly. In v0.10.7 slice 08, the TS1a_n seed and sample 1 were one TS whose G differed by about 4e-8 Eh, while one member's G moved by up to 1.9e-7 Eh between runs on the GPU. So noise chose the kept member, and with it the start of the DFT search: 4 steps from the seed, but 8 steps or a failure from sample 1. TJ chose "B" on 2026-12-27 (Pacific): fix it inside v0.10.7. The lead chose a tie-break.

## Decision

1. `G_TIE_WINDOW_HARTREE = 1e-5` (0.0063 kcal/mol) is one named constant.
2. **Visit order.** A TS ensemble's merge, at the sampling level (`run_ts_ensemble`) and at each refinement level (`_merge_shapes`), visits its members in this order: from those not yet visited, the lowest member index among those whose G is at most the window above the lowest G not yet visited. Outside the window, the order is by G as before.
3. **The pick.** The member a level refines under `only_lowest_bool`, the node's E (ADR-0093), `lowest_is_seed_bool` and the review page's lowest TS member are all the first member in that order. Index 0 is the seed.
4. **What stays.** The merge test, the energy window, the flag and the Boltzmann sum are unchanged. A kept member keeps its own G, and a merge's dG may be negative by at most the window.
5. **The window.** It is 50 times the largest measured run-to-run G noise (1.9e-7 Eh) and 3 times ADR-0044's duplicate floor (0.0021 kcal/mol). It sits below the smallest real gap between distinct members in committed records (1.22e-5 Eh). No committed merge lies within 2e-7 Eh of it.
6. **Minima.** The minima ensemble is not covered. `ConformerEnsemble` validates `lowest_index` as the exact argmin, so a change there needs its own decision.

## Consequences

- Inside the window, this amends ADR-0044 ("the lower-G member is kept") and ADR-0093 decision 1 ("ties broken by the lowest member index").
- Fresh runs keep the lower index where they used to flip on noise. Replayed with the rule, 235 of the 514 committed merges and 2 of the 24 lowest-member picks would change. Committed records are not re-taken.
- Old records load unchanged, because no TS model validates the pick.
