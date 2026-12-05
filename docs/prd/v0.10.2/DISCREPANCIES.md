# v0.10.2 discrepancy register

The differences between the draft plan for v0.10.2 and the code, the data or the runs, from mission
`missions/release-0.10.2/SPEC.md` and the slice records. G-, R- and T-numbers cite that SPEC.

**Status.** `open` means the row is logged and no audit has yet named it as satisfied. `resolved`
names the audited slice that settled it. An audit lists a row in its PASS handoff when its slice
satisfies it, and the scribe closes it at v0.10.2 docs time.

| Id | Draft or plan | Real code or data | Resolution | Slice | Status |
|---|---|---|---|---|---|
| DV-01 | The precompute-record script is reusable for a new case | `tests/e2e/derive_case_pm.py` derived only the first case's record (G-1) | Generalised, test-side | 01 | resolved (slice 01) |
| DV-02 | The case page needs no new code | The case path never calls the TS review that fills the per-TS verdict table (G-3) | `tests/e2e/case_ts_review.py`, test-side | 01 | resolved (slice 01) |
| DV-03 | A bond change during a TS search is seen by the gates | A change within the TS's declared active set is neither excluded nor shown (G-2) | Shown by `case_ts_review.py`; the product record is planned for v0.11.0 | 01 | resolved test-side (slice 01); product follow-on |
| DV-04 | `case check` exits 0 before the person's transcription review | With L2 an unconfirmed known mismatch it reports `known_mismatch_unconfirmed: L2` (R-1) | The data slice gates that one finding; exit 0 after the review | 01, 02 | resolved (slices 01, 02) |
| DV-05 | No `src/` change except the version | A seeds-only TS ensemble of a graph past `max_automorphisms` failed `dedup_capped` with no value | The relabelling table is not built when there is nothing to compare (TJ, 2026-12-05) | 04 | resolved (slice 04) |
| DV-06 | The GFN2 transition-state rows read `missing` | TS5RR converged; TS5SS is `missing` (`seed:ts_search_failed:max_steps`) | Report-only; stated as expected against actual | 02, 03 | resolved (slices 02, 03) |
| DV-07 | `SOURCES.md`: every row of `case.yaml` is `unconfirmed` | The twelve literature and check rows were confirmed (`E1`, 2026-12-05) | `SOURCES.md` states the confirmed state | 03 | resolved (slice 03) |
| DV-08 | The header comment of `case.yaml` says every row is unconfirmed | The same rows record `status: confirmed` | Not changed: the file's sha256 is pinned in the release record | none | open (follow-on) |
| DV-09 | The tutorial labels `K4` a single-point ΔΔE | `K4` is a ΔΔG‡: single-point energy plus UMA's quasi-RRHO correction (Grimme 2012) | Relabelled | 03 | resolved (slice 03) |
