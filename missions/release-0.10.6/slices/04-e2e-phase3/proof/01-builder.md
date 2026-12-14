---
slice: OPR.0.10.6.4
candidate_sha: 63fa001
artifact_type: guard
verdict: CLEAR
money_evidence: Ir four TSs one member each, V1 pass +3.492; S_N2 UMA 14.202,
  GFN2 10.60; all 7 stop rules clear; staging check exit 0; suites exit 0, 0 Ir
  or NHC skips
---

# Builder evidence: OPR.0.10.6.4, the Ir run with four TSs, both S_N2 plans, and the Phase 3 body

Start `ca40e5173b92089195295c66cbf21378d6bd06d5`, candidates commit `ea1c64a`, records commit `63fa001`. No `src/` or `tests/` code change.
Builder evidence, not a QA verdict. No third-party code read, no dependency added. **No Ir coordinate or displacement is in this file.**
`<scratch>` is the builder's scratch folder, `<local-runs>` the private Ir run folder under the SI directory, `<planning>` the lead's drafts.

Method citations: every free energy is quasi-RRHO (Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497). Ir: Faiges et al.,
Organometallics 2021, 40, 3424, DOI 10.1021/acs.organomet.1c00450. S_N2: Parthiban, de Oliveira, Martin, J. Phys. Chem. A 2001, 105, 895,
DOI 10.1021/jp0031000.

## 1. Jobs

Each: `hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb <N> -- bash <slot.sh>`, in-slot `hostcheck.py` first, no `--gpu`.
None was resubmitted; no 75 or 3.

| Job | N | Job exit | Wall | Peak RSS (kB) | Line tree peak (MB) |
|---|---|---|---|---|---|
| `eta-0106-04-ir` 11:21:06Z | 11776 | 0 | 7:28.32 | 5,418,028 | 12,745 (**over budget**) |
| `eta-0106-04-sn2-uma` 11:29:27Z | 11776 | 0 | 0:30.70 | 5,415,328 | 10,779 |
| `eta-0106-04-sn2-gfn2` 11:30:08Z | 4096 | **1** | 0:03.29 | 157,256 | 270 |

- Ir: `timeout 2400 uv run --no-sync pytest -m e2e -p no:cacheprovider tests/e2e/test_case_studies.py -k ir-ps-hydrogenation-faiges2021
  --basetemp <local-runs>/basetemp --junitxml <local-runs>/junit.xml -rs`, `TMPDIR=<local-runs>/tmp`: 1 passed, 7 deselected, skips 0.
- S_N2 UMA: the same form, `-k sn2-cl-identity-parthiban2001`, `timeout 900`: 1 passed, 7 deselected, skips 0.
- **S_N2 GFN2, the deviation.** `run` exit 0 (2.72 s) and `summary` exit 0 (0.27 s); `case compare` exit 1, `error: FileNotFoundError`.
  Cause: my script globbed `basetemp/*/summary-uma/summary.json`, which also matches pytest's `current` symlink, so the path argument held
  two lines. A script bug, after the engine run had finished. I ran **only** `case compare` again, by hand and outside the host line
  (no engine, 0.29 s, the same store, summaries and arguments but the one path): exit 0. `walls.json` holds that second compare; the first is
  kept in `<scratch>/sn2-gfn2/walls.first.json`. No engine ran twice.

## 2. Start → end records, before the junit, the summary and the comparison

`case_ts_review.py` on a copy of each store (exit 0), then `<scratch>/record.py` (geometry and the frequency from eta's mode check on the
stored Hessian; no overlap, score, energy or gate). Written: Ir **11:29:14Z**, S_N2 UMA **11:30:03Z**, S_N2 GFN2 **11:30:26Z**.
sha256: Ir `11208ddc…`, UMA `c359ac3f…`, GFN2 `c8a0b0b2…`.

Every TS: one member, converged, exactly one imaginary mode, `h_relabel` empty, no spectator bond changed.

| TS | Steps | C–H start → end (paper) | Ir–H | H–H | Face start/paper → end | RMSD to paper (Å) | ν (cm⁻¹) |
|---|---|---|---|---|---|---|---|
| L2_S | 14 | 1.3585 → 1.3955 (1.3585) | 1.6882 → 1.6794 | 0.9302 → 0.9883 | (−1) → (−1) | 0.1163 | −405.53 |
| L2_R | 18 | 1.3851 → 1.3783 (1.3851) | 1.6807 → 1.6874 | 0.8892 → 0.9582 | (−1) → (−1) | 0.1258 | −388.92 |
| L1_S | 12 | 1.4129 → 1.4351 (1.4129) | 1.6741 → 1.6677 | 0.8755 → 0.9255 | (1) → (1) | 0.0913 | −416.56 |
| L1_R | 12 | 1.4000 → 1.3664 (1.2695) | 1.7656 → 1.7154 (1.7907) | 1.0532 → 0.9984 (1.0532) | (1) → (1) | 0.0922 (0.0919 from the start) | −244.19 |

S_N2 `ts`: both C–Cl 2.3 → 2.3204 Å (UMA, 2 steps, −439.18) and 2.3 → 2.2111 Å (GFN2, 4 steps, −431.97); face (−1) → (−1) on both.

## 3. The seven stop rules

| # | Rule | Number that cleared it |
|---|---|---|
| 1 | One member per Ir TS | 1, 1, 1, 1 |
| 2 | V1 `pass` in [2.4, 4.6] | **pass, +3.4916** |
| 3 | Overlap and scores at least 0.05 above | signed: L2_S 0.5172, L2_R 0.5103, L1_S 0.5548 (≥ 0.50), L1_R 0.4737 (≥ 0.45). C–H / Ir–H: 0.5472/0.2103, 0.5332/0.2084, 0.5950/0.2093, 0.4780/0.2174 (≥ 0.20). S_N2: UMA 0.9292, 0.8047/0.8047; GFN2 0.9047, 0.7835/0.7835 (≥ 0.90, ≥ 0.75) |
| 4 | RMSD ≤ 0.25 Å, distances within 0.15 Å, face as paper's | RMSD ≤ 0.1258; largest change C–H +0.097, Ir–H −0.075, H–H +0.069; faces (−1),(−1),(1),(1) |
| 5 | GFN2 `ts` not refused | one member, computed |
| 6 | S_N2 UMA unmoved | 14.202 kcal/mol, −439.2 cm⁻¹ |
| 7 | No timeout or kill | none |

Highest other real mode (reported): L2_S 0.3926, L2_R 0.4056, L1_S 0.3850, L1_R 0.3938; S_N2 0.0034 (UMA), 0.0163 (GFN2).

## 4. Gates and values

| Row | Value (kcal/mol) | Verdict |
|---|---|---|
| Ir V1 | +3.4916 | pass |
| Ir V2 | −0.7882 | reported |
| Ir V3 | +4.2798 | reported |
| S_N2 K1, K2 (UMA) | 14.202 | pass, pass |
| S_N2 K1g (GFN2) | 10.602 | reported (v0.10.5 had no value) |

The comparison run by the UMA tutorial alone lists K1g `missing` (`plan_run_missing`); the GFN2 compare reads both summaries.

## 5. The staging check and the Ir files

`<planning>/v0.10.6-ext-si/evidence/staging_check.py`, sha256 `da01836498c14681dec2fc3d694551eec0b8ff571d0280668e78859ff3fb17cb` (as the
SPEC names), run with `python -I`: last line **`16 files, 15 reference structures, 0 refused`**, exit 0. References: the four paper xyz, the
12-13 `start.xyz` and `saddle.xyz`, L1_R's rule start written from the graph, and the eight mode-review xyz of this run (four saddles, twice:
one per level). Staging `SHA256SUMS`: `64efb7f1…`.

Ir files committed (15): `SHA256SUMS`, `case_comparison.json`, `comparison.csv`, `junit.xml`, `scheduler_run.json`, `tutorial_blocks.json`,
`ts_review/ts_review.json`, `summary/summary.json` and seven CSVs (`candidates`, `cycles`, `node_energies`, `nodes`, `samplers`,
`selectivity`, `topology`; this run writes no `ensemble` or `identity`). No `walls.json` (a tutorial plan). The acceptance record was in the
staging folder for the check and went to `docs/prd/v0.10.6/`, so the committed `SHA256SUMS` has one line for a file that lives there; its
hash matches. junit's host name is replaced.

## 6. Candidates, bundles, records

- `ea1c64a`: 54 files, all under `tests/candidate_outputs/v0.10.6/` (Ir 15, S_N2 UMA 24, GFN2 15), committed alone, nothing promoted, not
  read back. The Ir and S_N2 copies equal their sources by sha256 / `diff -r`.
- Bundles: `sha256sum -c MANIFEST.sha256`, 7 files each, OK. Manifest sha256: Ir `0c00e3520552dc20d155715622831aee41763b7fef7deaf358e125fc59a29e84`
  (private), S_N2 `290b65dd58ad6dfcbfa5726b39629ee1c8a35b654b8d6fe28d5e7ff0795ee9f9` (in the UMA candidates).
- `acceptance_record_case.py --case <id> --version 0.10.6 --bundle-plan uma <private tree> <out>`: exit 0, stall_count 0, both cases.
  `ACCEPTANCE_RESULT.ir-ps-hydrogenation-faiges2021.json` `9b75887d6d81385966ffb0f0c52d483b647a2393a09182e8a1ad62c05fad5dd7`;
  `ACCEPTANCE_RESULT.sn2-cl-identity-parthiban2001.json` `dc3ff508f727158f325024b34575063ca0486e670938c91bac84dca98f35d18e`.
- `<local-runs>/SHA256SUMS` (the private files): `53eee233…`.

## 7. Phase 3 body

`<planning>/v0.10.6-phase3/body.md`: six confirm/reject lines, the columns the SPEC names, L1_R's four facts, the paper's Table 1 figures
beside all three derived rows, and three promotion questions.

## 8. Oracle and suites

`hacf-host.py job run --job eta-0106-04-suites --ram-mb 4096 --gpu`, exit 0, 11:36:28Z to 12:14:25Z (waited 213 s), tree peak 2,733 MB. HEAD
`ea1c64a` with the two records staged (`git diff --cached` sha256 `8bccf352…`, the diff committed as `63fa001`). `ETA_RXNCAT_SI_DIR` and
`ETA_RXNCAT_XTB` set.

| Command | Exit | Seen |
|---|---|---|
| `uv run --no-sync ruff check .` | 0 | |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1691 files |
| `uv run --no-sync mypy` | 0 | 116 source files |
| `python3 tools/publish_scrub.py` | 0 | 5298 tracked files, 0 violations |
| `uv run --no-sync pytest -q -rs -p no:cacheprovider`, extras | 0 | 5991 passed, 1 skipped, 273 deselected; **Ir and NHC skips: 0** |
| `<scratch>/venv-noextras/bin/python -m pytest -q -rs -p no:cacheprovider` | 0 | 5988 passed, 4 skipped, 273 deselected; **Ir and NHC skips: 0** |

The skips: torch installed (extras), fairchem absent (no extras). The suites were not run without the SI: no code changed.

## 9. Ledger

`hyper_codegraph.py index`: ok. `ensure-node --from-spec`: exit 0, `eta_rxncat_integration: no change` (files `tests/integration/**`); both
touch globs skipped and left unset, as for earlier candidate folders. `hypergraph_updater.py --from-diff ca40e51 --apply --slice
OPR.0.10.6.4 --json`, once, after the records commit: exit 0; dirty `eta_rxncat_scaffold`, radius that node alone; no lore stale mark.
`unmapped` 179: the candidate files, the mission records, and the untracked local files (`spec/archive/`, `spec/process/`, `.claude/*.bak-*`,
`docs/ROADMAP.md`, `tests/test_hacf_readme.py`, `uma_LICENSE.txt`).
