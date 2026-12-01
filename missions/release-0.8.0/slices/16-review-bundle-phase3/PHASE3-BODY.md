# eta-rxncat v0.8.0 Phase 3: your review batch

Nothing under `tests/candidate_outputs/v0.8.0/` is promoted; only you promote (ADR-0027). Every
ΔG, ΔG‡ and ΔΔG‡ below is quasi-RRHO: Grimme, *Chem. Eur. J.* **2012**, 18, 9955, DOI
10.1002/chem.201200497. Reference structures, window and barriers: Liu, Paton, Kim, Liang, Houk,
*J. Am. Chem. Soc.* **2013**, 135, 15642, DOI 10.1021/ja408437u. All values are from
`docs/prd/v0.8.0/ACCEPTANCE_RESULT.json`, derived from the candidate files.

**Open the bundle:** double-click `<home>/PROJECTS/eta-rxncat/tests/candidate_outputs/v0.8.0/review/index.html`,
then each row's link (20 rows). Offline, no server. Root manifest sha256
`721fb84b706cbfbbe3a2360c39de0be70c26cb5d01664da3868bf4fa2f58e13a`. Checked: manifests verify; no
host data; M12 in Chrome 158 and Firefox 159 from `file://`: 0 CSP violations, no console error,
no network request, 280 of 280 TS modes animate, 678 of 678 trajectories play, 68 of 68 network
nodes drawn. (The driver's "frequency options" check failed 40 times on list order only; the counts
are equal. The same check failed before in v0.7.0 and slice 12.)

Three things differ from the v0.7.0 page, one line each:
- unit names carry the plan's node and, where a node ran at several levels, the level (the DFT run has two);
- the network table shows absolute G in Eh per level (relative energies are per cycle);
- a stalled sample reads `missing` with its stall code.

## Items (each: path, what you accept, answer; the Recommended one is marked)

**1. Visual audit of the bundle** (`tests/candidate_outputs/v0.8.0/review/`). You accept that each TS
has one imaginary mode that moves the forming bonds, each optimization path is sensible, and the
network view reads right. Static tables show all 20 runs; no run declares a catalytic cycle, so the
cycle ring and table are shown only on slice 12's stub and toy runs, not on real data (the computed
cycle waits for v0.9.0). Nothing checks the ring against the cycle's state order: the bundle check
reads the cycle table's rows (tested on stub cycles), and the ring is drawn in the browser.
- A. The audit holds. **Recommended** if your visual check finds nothing.
- B. Findings: list run and TS or trajectory; nothing is promoted.
- C. Hold, with reasons.

**2. Tier 4, G10** (`t4_unmapped.xtb`, `t4_pruned.xtb`, `t4_unmapped.uma`, `t4_pruned.uma`). You
accept four runs that equal your promoted v0.6.0 files within TJ's bounds. ΔΔG‡ (run / promoted),
kcal/mol, endo major in all four: GFN2 unmapped 3.977290 / 3.977290; GFN2 pruned 1.753225 /
1.753224; UMA unmapped 4.601910 / 4.601971; UMA pruned 1.410256 / 1.410169. GFN2 pruned prunes
`downstream_exo_minor` (`ddG_dagger_above_threshold`); UMA computes it
(`ddG_dagger_not_above_threshold`).
- A. Promote all four. **Recommended**: every gate passes and the audit reproduced them.
- B. Promote the ones you list.
- C. Hold.

**3. Finding on item 2: one excluded sample.** In `t4_unmapped.xtb` one endo sample is excluded as
`pre_relax_failed:CoreDisplacementError` where v0.6.0 had `ts_search_failed:no_reaction_mode`
(`t4_unmapped.uma` shows `ts_search_failed:no_reaction_mode`). Members and energies are equal and the
audit rerun reproduces it. It is not attributed to the 4-thread cap, because no bounded value moved.
- A. Accept as reported. **Recommended**: members, energies and ΔΔG‡ are inside the bounds.
- B. Ask for an attribution rerun.
- C. Hold item 2.

**4. Kill and resume, G4** (`kill_resume_mid_job.xtb`, run of record; `kill_resume.xtb`, superseded:
its kill hit the job's first evaluation, so nothing was repeated). The resumed projection is
byte-equal to the uninterrupted run; 4 extra calls, no survivor, lock free.
- A. Promote `kill_resume_mid_job.xtb` only. **Recommended**.
- B. Promote both.
- C. Hold.

**5. HF-13 cure, G11** (`hf13_01.uma` to `hf13_13.uma`). 13 of 13 commands completed; 2 stalls in 2
runs (01 and 10), 2 of 143 samples; both `pre_relax_failed:OptimizerStallError`, killed at 90.09 s
and 90.02 s, uncached, not retried; 225.2 s lost in total; largest completed gap 9.88 s
(inactivity), 0.41 s (startup). Gaps are harness-measured, not product records. Runs 02 to 09 and 11
to 13 had no stall.
- A. Promote all 13. **Recommended**.
- B. Promote the ones you list.
- C. Hold.

**6. DFT refinement of TS1a_n, G9** (`dft_ts1a_n`). M06-2X/6-31G(d), Cartesian d, 298.15 K.
ΔG‡(1 M) 16.997 kcal/mol against Liu 2013's 17.742 (difference -0.745); ΔG‡(1 atm) 18.891 against
19.637. Window [10.7, 24.7]: inside. One imaginary mode, -380.42 cm⁻¹; P-RFO 4 steps; all 8 G9
items pass; the all-hit rerun built no engine. The lowest UMA member is index 10; PM4 refined index
0 (PM4: ΔG‡(1 M) 16.86). This is reported, not gated.
- A. Promote. **Recommended**.
- B. Ask for a run at PM4's member (index 0).
- C. Hold.

**7. Transcribed energetic-span examples** (slice 03; `tests/unit/orchestrator/data/energetic_span/`).
Each reproduced within printed precision and recomputed independently by the audit:
- Kozuch & Shaik, *Acc. Chem. Res.* 2011, 44, 101, DOI 10.1021/ar1000956: Figure 1, n = 6 and n = 3 (pp. 102, 104). **Temperature 298.15 K is `(to check)`** ("room temperature").
- Uhe, Kozuch & Shaik, *J. Comput. Chem.* 2011, 32, 978, DOI 10.1002/jcc.21669: Tables 1 to 3 (pp. 980 to 981). **Temperature 323 K for Table 3 is `(to check)`**: not restated there; its own TOF (1.6 per hour) supports 323 K (298.15 K gives 0.066).
- Kozuch & Martin, *ChemPhysChem* 2011, 12, 1413, DOI 10.1002/cphc.201100137: three-step δE (p. 1417).
- Singh & Sunoj, *J. Phys. Chem. A* 2019, 123, 6701, DOI 10.1021/acs.jpca.9b04284: path A, Table 1, p. 12 (accepted manuscript); SI Table S2, p. S9. Two entries are excluded (TDI 5 and TDI 6): the recomputed values differ from the printed ones (-43.1 against -42.1; 11.0 against -49.5). Its temperature is not used by δE.
- A. Confirm all, both temperatures included. **Recommended**.
- B. Confirm the ones you list; say which temperature differs.
- C. Hold.

**8. Bundle size** (`tests/candidate_outputs/v0.8.0/review/`, listed in its `MANIFEST.sha256`). Total 40.1 MB over 20 sub-bundles; the largest is 2.8 MB, so every sub-bundle is far
under the 25 MB ceiling. No trajectory is decimated (every stride is 1). About 1 MB of each
sub-bundle is the vendored 3Dmol and Cytoscape files, repeated per run.
- A. Accept (v0.7.0's per-sub-bundle rule). **Recommended**.
- B. Share the assets across runs (a `src/` change, a later version).
- C. Hold.

**Not bundled:** `exo_start.xtb`, `exo_start.uma` (one graft relaxation each, no scheduler run).
Stall count over all 20 runs: 2 (the two HF-13 stalls); old timeout codes 0.
