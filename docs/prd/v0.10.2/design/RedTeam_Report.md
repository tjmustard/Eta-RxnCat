---
hacf_type: RedTeam_Report
hacf_status: final
target: drafts/v0.10.2-precompile/Draft_PRD_rev1.md (sha256 8864bbedf26f071b7e3880b71dc7347b1695cdb15941c90b47554f4ebc3ef252)
also_read: CONFLICTS_rev1.md (df3763ad…2057); rev 0 Draft_PRD.md (077edc1a…) and RedTeam_Report.md (6b00ea98…), as context
for: /hyper-resolve (compile mission release-0.10.2 on a new branch from main d3df4ca)
lore_refs: [ADR-0027, ADR-0035, ADR-0040, ADR-0047, ADR-0089, ADR-0090]
---

# RedTeam Report rev 1: eta v0.10.2 (NHC case study, Wang/Qu/Wei/Lan JOC 2020)

**Red team, 2026-12-04.** Both input hashes match the brief. TJ's Q-E5 A, Q-E6 B and Q-E7 A are settled
(lead, 23:03Z), and this report treats them as given.

- **Code.** Every claim was read at `d3df4ca` with `git show` (= main = HEAD). I did not use the code graph:
  the brief keeps planning off the graph.
- **Lore.** `hyper_lore.py list --json`: 90 nodes, 49 CANON / 35 PROPOSED / 5 SUPERSEDED / 1 RETIRED, the
  same as the draft. No CANON node is contradicted. One PROPOSED wording gap: L-7.
- **Papers.** I checked them independently from TJ's copies. The article sha256 is `0395d286…` and the SI
  `4fe1bd17…`, as the draft says. I used my own column-aware `pdftotext -bbox` parser, fresh output in
  `<home>/.cache/eta-rxncat-tmp/v0102-rt/out_rev1/`. I did not open the architect's v0102-arch scratch.
- **Precompute records.** I read them directly, under `<home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.2-nhc-michael-wang2020/`.
- **No engine run.** Only parsing, plus one Crossref lookup per DOI.

## Independent checks

| Check | Result |
|---|---|
| Four structures vs the precompute inputs | M4 58, R2 46, TS5RR 104, TS5SS 104 atoms. Element order equal, **max \|Δ\| 0.0 Å, digit strings equal** for all four. So M-R1 will pass if resolve's transcription matches mine |
| SI pages, G, G corr, ν | R2 S21; M4 S34–S35; TS5RR S35–S36 (−254.83); TS5SS S39–S40 (−330.71). Every G and G corr matches the draft ✓ |
| Atom order | Each TS = M4 ⧺ R2, element by element ✓ |
| SI distances (0-based) | RR: C3–C71 2.291, O69–H86 1.089, N85–H86 1.382. SS: 2.205, 1.839, 1.033 ✓ |
| UMA PM2 final (`*.final.xyz`) | RR: C3–C71 2.182, O69–H86 **1.693**, N85–H86 **1.039** (H on N). SS: 2.182, 1.733, 1.035 ✓ |
| L4 / L5 / L6 / L6p / L7 | 5.339478 / 4.352406 / 7.183101 / 5.288773 (RT ln 24.47 = 1.894328, Δn −1) / −11.888167 ✓ |
| PM1 / PM2 from the records | PM1 ΔΔG‡ +0.487, ΔΔE‡ −1.061, thermal part **+1.548**. PM2 ΔΔG‡ +3.548, ΔΔE‡ +3.404 ✓. UMA relaxation lowers E by **8.91 (RR) vs 4.44 (SS)** kcal/mol. PM1 TS max force 0.020 / 0.021 Eh/bohr |
| Article locators | "94% ee, Scheme 2" p. B; "6.9, 10.4, 16.5, and 11.5" p. D; "4.6 kcal/mol" p. F ✓. No temperature or standard state printed in either file ✓ |
| SI S13 (L2 context) | "4.4 kcal/mol (18480 J/mol)", then the ratio "1735.3" and "99.8%". 18480 J/mol = 4.42 kcal/mol, and the ratio back-solves to T ≈ 298.0 K with R = 8.314 (L-3) |
| Licence | Article p. A: "© XXXX American Chemical Society". SI: no ©, copyright or licence string (0 hits). Crossref `license`: only the STM TDM policy URLs ✓ |
| DOIs (Crossref, 12-04) | JOC 85(13) 8437–8446 ✓. ACIE 53(25) 6506–6510, Fu/Jiang/Zhu/Torres/Chi ✓. OBC 19(16) 3656–3664, Falcone/Grayson, CC BY 3.0 ✓. Chem. Eur. J. 18(32) 9955–9964, Grimme ✓ |
| Peak RSS (`time.txt`) | UMA PM1/PM2 at 104 atoms **5.14 GiB** (5 385 652 kB max): 7168 MiB holds. GFN2 P-RFO 0.67 GiB under MemoryMax=3G ✓ |

**Harness claims at `d3df4ca`, verified:**
- `ss_vs_rr` = G_ss − G_rr for exactly two sorted pathways (`selectivity.py`), and `ee` refuses
  multi-member pathways.
- A `sign` gate in `check.py` and `compare.py` passes iff value × literature > 0. It gates only a
  **confirmed** row; otherwise the row is downgraded to `unconfirmed_not_gated`.
- `operands()` admits non-check literature rows, so C1/C2 = `difference`[L3rr, L3ss] works. The L2
  `known_mismatch` logic needs exactly one named check (C2) ✓.
- A nested `difference` over hartree rows type-checks.
- `node_difference` sums the from-list ([M4, R2]) ✓.
- The plausibility check runs only on `e_opt` rows, so it is vacuous here, as the draft says.
- G-2 holds: graph TS nodes call `run_ts_ensemble_detailed` with `seed_checks` at its default False, the
  seed's reference graph is `perceive_bonds(seed_final)`, and `run_transition_state` has no pre-relax.
- `five_tier.ts_review(out, plan, record, store)` exists as described.
- `acceptance_record_case.py` is generic and fail-closed.
- `test_case_studies.py` adds the id automatically and marks it with the tutorial plan's engines
  (`mlip_uma` + `xtb`).
- `publish_scrub.py export` exists.
- **"No `src/` change" is true**, with three test-side additions the draft under-counts (M-3).

## Lead ruling judged: 3 slices

**I agree.** ADR-0027 (CANON) is met:
- slice 02 is the record slice, audited before TJ's wait;
- slice 03 is the verdict after it.

Rev 0's H-3 (4 slices) rested on a slice spanning the wait, and on H-2's merge. Neither exists now.
Slice 01 is large but offline and test-side. I see no reason against it. One wording point is L-6.

## Findings register

**Counts: 0 C / 1 H / 4 M / 8 L.**

| Id | Sev | Finding | Recommended resolution |
|---|---|---|---|
| H-1 | **H** | **The sign gate is allowed and Q-E5 A is settled, but the draft's account of *why* it holds is wrong, and it would ship under TJ's name.** The draft says "both measurements favour RR, as the paper does" and "UMA reproduces the sign, not the size". The records say otherwise. (a) At the SI geometries UMA's electronics favour **SS** (ΔΔE‡ −1.061). PM1's +0.487 comes entirely from a +1.548 thermal term, and that term is evaluated at points that are not stationary on UMA's surface (TS max force 0.020 / 0.021 Eh/bohr). qRRHO there is not a reliable sign. (b) PM2's +3.548 comes from relaxation: UMA lowers TS5RR by 8.91 kcal/mol but TS5SS by only 4.44, and the extra 4.5 goes with H86 moving O69 → N85. The relaxed pair compares two N-protonated TSs. The paper compares RR(H on O) with SS(H on N). (c) So K1's pass, and the "3.5 kcal/mol cushion" in §7, depend on the E2E reproducing the proton move. The E2E runs `run_transition_state` at `d3df4ca`. PM2 ran the precompute's standalone P-RFO runner at `e946532` (157 commits earlier, `ts_ensemble.py` +351 lines, `forming_bonds_0based: []` in the record). The CPA precedent passed, but the outcome here is bimodal on one proton. | 1. Name K1 "UMA gas-phase ordering of the relaxed TS pair (H86 on N85 in both)". Never write "UMA reproduces the paper's sign", or "as the paper does", in the tutorial, page, CHANGELOG, README or SOURCES. State (a) and (b) with the numbers. 2. §7: re-rate "UMA TS5RR differs from PM2" to low–medium. The cushion holds only if the proton moves. 3. Slice 02 stop rule: read G-2's start → end record **before** judging K1. If K1 is `fail`, or H86 ends on O69, that is stop-and-report to the lead: a finding, never tuned, never re-run for a better outcome. 4. The Phase 3 proton panel (Q-E5 A) shows the 8.91 / 4.44 relaxation split, PM1's ΔΔE‡ −1.06 and the force caveat, so TJ's TS5RR confirm is informed. No new TJ question: TJ settles it at Phase 3. 5. In PM.json, SOURCES and the tutorial, name PM2 "standalone P-RFO (precompute runner, eta `e946532`)", not "the full pipeline". |
| M-1 | M | **Deferring the G-2 product fix is safe for v0.10.2, but it plants a regression trap for v0.11.0.** A test-side record is enough here: TJ sees the move at Phase 3, and the CHANGELOG lists it. But the obvious v0.11.0 fix is to run the seed check on seeds-only members, and that would break this case. `chemistry_check` protects every active atom (`protected = forming ∪ active_atom_indices`, `ts_ensemble.py` ~696), so H86's move is a real change. TS5RR would fail `seed:bond_changed:ts`, K1 would become `missing` → `fail`, and the NHC E2E would go red in v0.11.0. | The note to the lead for v0.11.0 says: "record, never exclude, a bond change within the TS's declared active set (case: nhc-michael-wang2020 TS5RR, H86 O69→N85); the NHC E2E is its regression". Add it to CHANGELOG Known issues and the CONFLICTS notes. |
| M-2 | M | **G-1 has three holes.** (a) The "CPA PM.json re-derives byte-equal" regression reads the precompute `result.json` files under `<home>/.cache/…`. They are untracked scratch (the TMPDIR rule removes scratch after use) and absent from any fresh worktree, so as a unit test it skips or fails depending on the machine. (b) The NHC records' `named_distances_*` are **error strings**, not numbers: `"O69-H86": "label mismatch (atoms are C69, N86)"`. The jobs file named 0-based labels and the runner reads 1-based ones. `_distances()` silently drops non-numeric entries, so `--distances` over these records gives an empty map and no error. (c) The released `derive()` always writes `windows_kcal_mol`. A sign basis has no window, and `test_cpa_case.py`'s pattern asserts window equality. | (a) Make byte-equality a **proof command** that the builder and the auditor both run, recording the source sha256 list, the output sha256 and the committed `PM.json` sha256. Unit-test the generalized logic on small synthetic `result.json`/`MANIFEST.json` fixtures committed under `tests/`. No skipping test. (b) Compute the proton and C3–C71 distances from geometry files: the precompute inputs for PM1, `*.final.xyz` for PM2. Use SI 0-based indices, and make a non-numeric distance in a record a `ValueError`. (c) Per basis entry, write a window only for a window gate. `test_nhc_case.py` asserts K1 has none. |
| M-3 | M | **The offline tutorial run (R9, G1) needs a test change the draft never names.** `tests/unit/test_tutorial_runner.py` is CPA-only: `CASE_ID = "cpa-aza-cope-falcone2021"`, `TUTORIAL = …/cpa-aza-cope.md`, and `toy_case()` copies the CPA case directory. Its toy is unimolecular, while the NHC blocks need a bimolecular toy (`reactant_node_ids: [M4, R2]`). G-3's offline test is meant to run on "the slice-01 fake-engine tutorial store", which this test would have to produce. | Slice 01 generalizes `test_tutorial_runner.py` (parametrized over `cases/*/case.yaml`, each case with its own toy), or adds `tests/unit/casestudy/test_nhc_tutorial.py`. Name it in US-001, R9, the blast radius and G1. A two-reactant toy proves the bimolecular path offline. |
| M-4 | M | **SR-2 omits exit 3.** It says "Exit 75 means re-submit". The host rule (brief) is "exit 75/3 means resubmit". An in-slot hostcheck refusal exits 3, so a slice following SR-2 literally would read a refusal as a run failure. | SR-2: "Exit 75 (queue) or 3 (in-slot hostcheck refusal) means re-submit, never a verdict; a chain also re-submits on 3 and wakes the lead." |
| L-1 | L | M-R4's command `eta-rxncat case check … --readme <scratch>/README.md` fails: the released CLI has no `--readme` flag (`cli.py` 90–91). | Use `uv run --no-sync python -c "from eta_rxncat.casestudy import check_case; print(check_case('<scratch>/case/case.yaml', readme=Path('<scratch>/README.md')))"`, or put the README at the scratch root (the default is the nearest README with `### References`). |
| L-2 | L | `standard_state_shift` needs the **same** `temperature_k` on the row **and** on its input (`derive.py`: "needs the same printed temperature on the row and '<item>'"). It also needs standard states 1 atm → 1 M and `delta_n` on the derivation. The draft says only "a temperature on the row". | L6: `temperature_k 298.15`, `standard_state "1 atm"`. L6p: `298.15`, `"1 M"`, `delta_n: -1`. Both carry the Q-E7 A label "assumed, not printed". |
| L-3 | L | **The L2 wording.** The SI does not only print 4.4 once: it carries it through eq. 2 (18480 J/mol = 4.42 kcal/mol; the ratio 1735.3; 99.8 % ee). Only the same sentence's "6.9 and 11.5" (difference 4.6) disagree. "The SI's own subtraction slip" (my rev 0 M-1, repeated in the draft) attributes a cause the SI does not state. Side note: the ratio back-solves to T ≈ 298.0 K (R = 8.314), which is consistent with Q-E7 A. | Tutorial and SOURCES: "the SI states 6.9 and 11.5 and then uses 4.4 (18480 J/mol); 11.5 − 6.9 = 4.6; the SI does not say where 4.4 comes from". C2 stays the `known_mismatch` check. SOURCES may record the 298.0 K back-solve as an inference supporting Q-E7 A, never as a printed value. |
| L-4 | L | **G-3 coverage.** `ts_review` skips units with no ensemble and lists members only, so a GFN2 TS that failed gets no row. Checklist 4 wants "listed with its failure reason". `ts_review` also has no H86 share of the mode's KE. | `case_ts_review.py` adds one row per failed TS unit (node, template, level, `failed_reason`, `tj_verdict` empty) from `record.ts_units` / `record.nodes`. If the page shows the H86 KE share, the helper computes it from the stored Hessian. |
| L-5 | L | **R2's XYZ comment line is not fixed.** The precompute input files carry the SI's thermo lines (SI prose) in their comment line, so copying them would commit SI text, and the pins' sha256 differs from the precompute inputs' sha256 anyway. | R2 pins `N\n<structure id>\n<El> <x> <y> <z>\n…`. In Checklist 1, the "Precompute input sha256" column is described as **not** the pin. M-R1 compares coordinates, as the draft says, never file hashes. |
| L-6 | L | **Verdict shape.** Slice 03 reads the E2E skips from the record and runs no heavy E2E. That matches v0.10.1 slice 07 but is narrower than ADR-0027's wording "a verdict slice under `ETA_RXNCAT_ACCEPTANCE=1` on a fresh store". This closes rev 0 M-5. | Slice 03 states: "per the v0.10.1 slice 07 precedent, the acceptance run is slice 02's (skips = 0 in the record); no heavy re-run". The lead confirms that precedent at compile. |
| L-7 | L | ADR-0089 (PROPOSED, agent, stale) is titled "…confirmed, **measured-window** UMA comparisons". `docs/case-studies/POLICY.md` (line 85) allows a `sign` gate, and v0.10.2 is the first case to use one. | No change in this release. Add a proposed lore note for TJ's lore session: ADR-0089's title omits the sign gate POLICY allows. |
| L-8 | L | **The GFN2 harness plan costs about 1 h of CPU for two TS rows that are expected `missing`.** TS5RR hit P-RFO's wall in the precompute, and the CPA case did the same. That is a plan, not a risk. The UMA side is comfortable: PM peak RSS 5.14 GiB against 7168 MiB. | Keep it, labelled "expected `missing`" in the Phase 3 row and CHANGELOG ahead of the run. A cap kill or timeout stays stop-and-report. A converged GFN2 TS is reported, never gated (ADR-0047). |

## Rev 0 findings: closed or carried

| Rev 0 | Status | Where |
|---|---|---|
| H-1 proton / active set / PM1 + PM2 | **Closed** (active set [3, 69, 71, 85, 86]; PM2 measured; Q-E5 A). Residual framing → **H-1**, regression → **M-1** | Checklist 1–2 |
| H-2 stacked base | **Closed** (base d3df4ca, not stacked) | Checklist 6 |
| H-3 4 slices (ADR-0027) | **Closed** (3 slices still meet ADR-0027; I agree) | Checklist 6 |
| M-1 C1 / known mismatch | **Closed** (C1/C2 `difference`; the code path verified). The wording is corrected in **L-3** | Checklist 1 |
| M-2 carry-in triage | **Closed** (all shipped or dropped at d3df4ca) | Checklist 2 |
| M-3 gate naming / experiment gap | **Closed** ("close to" dropped; the 2.06 kcal/mol gap stated). The gate's meaning is sharpened by **H-1** | Checklist 4 |
| M-4 byte format / quotes / pages | **Closed**, except the comment line → **L-5** | R2 |
| M-5 verdict heavy runs | **Closed** by the v0.10.1 precedent, which should be stated → **L-6** | §6 |
| M-6 PDF names in the export | **Closed** (R18 sweep; the draft names no PDF file) | R18 |
| M-7 Chi 2014 DOI | **Closed** (10.1002/anie.201402620; I verified it at Crossref) | Checklist 1 |
| L-1 `rr`/`ss` | **Closed** (§6) | Checklist 1 |
| L-2 size | **Closed** (measured: 0.51 GB VRAM, 5.14 GiB RSS) | Checklist 5 |
| L-3 ASAP pages / stamp | **Closed** | SR-1 |
| L-4 M4 ⧺ R2 order | **Closed** (R8; verified) | R8 |
| L-5 selector source | **Closed** (summary.json) | Checklist 1 |
| L-6 conformer label / Table S1 0.7 | **Closed** (SOURCES) | R10 |

## Standing rules the mission must carry (brief list)

| Rule | In the draft | Note |
|---|---|---|
| Scrub/publish gate; design export to `docs/prd/v0.10.2/design/` | SR-1, R18 ✓ | — |
| Host queue: reservations, no `--gpu`, 75/3 = resubmit | SR-2 (reservations ✓, no `--gpu` ✓, **exit 3 missing**) | M-4 |
| Verified DOIs; every ΔG cites Grimme 2012 | SR-6, R16 ✓ (all four DOIs re-verified here) | — |
| MIT/BSD core, no new dependency | Checklist 3 ✓ | — |
| TJ 12-04 Roadmap rule in slice 03's acceptance, plus the Falcone & Grayson 2021 line | Checklist 7 ✓ (citation matches Crossref) | Yu 2025 per Q-E6 B |

## Section analyses

### Header, TJ decisions and lore Analysis
* **Clarifying Questions:** Is the Q-E5 relay to TJ amended to drop "as the paper does" before the Phase 3 page is built (H-1)?
* **What-If Scenarios:** TJ confirms TS5RR on the page without seeing that the RR advantage is the proton move. The release then says "UMA reproduces the paper", which the numbers do not support.
* **Points for Improvement:** Take Q-E5 A / Q-E6 B / Q-E7 A as settled. Fix the Q-E5 rationale text wherever it is copied (H-1). Add L-7's lore note.

### 1. Introduction & Goals Analysis
* **Clarifying Questions:** Does G1's "offline fake-engine tutorial run" name its test file (M-3)?
* **What-If Scenarios:** G1 passes on the CPA toy only, and the NHC tutorial's bimolecular blocks are first exercised in slice 02's heavy run.
* **Points for Improvement:** G1 names the generalized tutorial test and G-1's proof command (M-2, M-3).

### 2. Confidence Mandate Analysis
* **Clarifying Questions:** Does the 8/10 account for PM1's sign resting on a thermal term at non-stationary geometries (H-1)?
* **What-If Scenarios:** The d3df4ca P-RFO keeps H86 on O69, and K1 flips.
* **Points for Improvement:** Item 3 reads "the sign holds on the relaxed (N-protonated) pair; at the SI geometries only the thermal term gives it". 8/10 is fair once H-1 is written in.

### 3. Scope Analysis
* **Clarifying Questions:** Is the v0.11.0 G-2 note worded so the fix cannot exclude this case's TS5RR (M-1)?
* **What-If Scenarios:** v0.11.0 enables seed checks and the NHC E2E fails at `seed:bond_changed:ts`.
* **Points for Improvement:** M-1's wording goes into the out-of-scope line and the lead's notes.

### 4. User Stories Analysis
* **Clarifying Questions:** US-001 lists three test-side files. Is the tutorial test the fourth (M-3)?
* **What-If Scenarios:** US-004's tutorial says UMA "reproduces the sign" (H-1).
* **Points for Improvement:** US-001 adds the tutorial test. US-004 adds "why the relaxed pair favours RR (the proton move)".

### 5. Technical Specifications Analysis: Checklist 1 (case, values, provenance)
* **Clarifying Questions:** Which rows carry `temperature_k` (L-2)? What is the XYZ comment line (L-5)?
* **What-If Scenarios:** L6p fails `case check` because L6 has no temperature. A pin carries SI thermo text in its comment line.
* **Points for Improvement:** L-2, L-3, L-5. Every printed value and derived value checked out (table above).

### 5. Technical Specifications Analysis: Checklist 2 (gaps G-1…G-3)
* **Clarifying Questions:** Where do G-1's distances come from, given that the record's are error strings (M-2)? What does G-3 list for a failed TS (L-4)?
* **What-If Scenarios:** PM.json ships with an empty distance map and the test asserting it is written to match. The byte-equal test skips in the auditor's worktree.
* **Points for Improvement:** M-2 (a)–(c), L-4. G-2's code evidence is correct as cited.

### 5. Technical Specifications Analysis: Checklists 3–5 (licence, tutorial/page, cost)
* **Clarifying Questions:** Is the GFN2 hour wanted for two expected-`missing` rows (L-8)?
* **What-If Scenarios:** A GFN2 TS converges and someone gates it (ADR-0047 forbids this).
* **Points for Improvement:** The licence is confirmed (the article's © line, nothing in the SI, Crossref TDM only): commit only the XYZ files, the cited printed lines and eta's records. The page's proton panel carries H-1 (4). The cost is sound (5.14 GiB RSS, 0.51 GB VRAM).

### 5. Technical Specifications Analysis: Checklists 6–7, requirements, measurements, slice rules
* **Clarifying Questions:** Exit 3 (M-4)? M-R4's flag (L-1)? The verdict's acceptance run (L-6)?
* **What-If Scenarios:** A hostcheck refusal is logged as a run failure. M-R4 dies on `unrecognized arguments`.
* **Points for Improvement:** M-4, L-1, L-6. The R13 stop rule from H-1 (3). The 3-slice plan: agreed.

### 6. Negative Constraints Analysis
* **Clarifying Questions:** Is "re-run the E2E for a better proton outcome" forbidden?
* **What-If Scenarios:** K1 fails and the builder reruns until H86 moves.
* **Points for Improvement:** Add "DO NOT re-run a heavy job to change a TS outcome; a K1 fail or an O-bound H86 is stop-and-report" and "DO NOT write that UMA reproduces the paper's sign".

### 7. Risks & Mitigation Analysis
* **Clarifying Questions:** Is "TS5RR differs from PM2" really low, given a different code path (H-1 (c))?
* **What-If Scenarios:** The proton stays on O and K1 fails at Phase 3.
* **Points for Improvement:** Re-rate it to low–medium with H-1's stop rule. Add M-1's v0.11.0 regression row.

### 8. Success Metrics Analysis
* **Clarifying Questions:** G2: is K1 `pass` read together with the G-2 record?
* **What-If Scenarios:** G2 passes with H86 on O and an accidental sign.
* **Points for Improvement:** G2 requires `ts_review.json` to hold TS5RR's start → end record **and** the K1 verdict, read together (H-1 (3)). G1 adds M-2's proof and M-3's test.

## TJ rows

**None filed.** H-1 needs no new decision: Q-E5 A stands, and TJ settles TS5RR's identity at Phase 3 on a
page that, under H-1 (4), shows the relaxation split. Every other finding is for the lead or resolve.

**Next:** `/hyper-resolve` triages these findings and compiles mission release-0.10.2 on a new branch from
`d3df4ca`.
