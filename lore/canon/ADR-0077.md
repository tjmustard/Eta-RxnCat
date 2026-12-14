Amends ADR-0035 (TS identity), mission release-0.9.0 T14, TJ Tier 5 Decision 2 "A: Default per element pair (Rec)" (12-01).

ADR-0035's default forming-distance window, [1.90, 2.90] Å, was measured on one reaction class, C–C cycloadditions (2.17–2.38 Å). eta now applies a measured default window per forming-bond element pair: `validate_transition_state` checks each forming bond against its pair's entry in `FORMING_DISTANCE_WINDOWS_ANGSTROM`, else the global default. There is no plan, binding or template field.

- C–C has no entry and keeps [1.90, 2.90] Å.
- C–N and C–O: [1.55, 2.55] Å (v0.9.0 slice 08, pending TJ's confirmation of the values), set from the Tier 5 SI forming distances 1.681–2.163 Å.
- X–H: added by v0.10.5 from its measured hydride-transfer TSs.

Each entry must be justified by measured forming distances at reference TSs, clear each by ≥ 0.10 Å on both sides, and stay inside the envelope min ≥ 1.0 Å, max ≤ 3.5 Å, width ≤ 1.0 Å. The window used and its source are recorded per bond on `TSValidation`, omitted when every bond used the default, so all-C–C runs are byte-equal. Any later change to an entry needs TJ's re-approval. The overlap, in-phase and mode-count checks stay global and unchanged: the window changes distance only.
