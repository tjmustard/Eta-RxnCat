# Red Team Report rev 1 (delta pass): eta v0.10.0 openconf

- **Input:**
  - `Draft_PRD_rev1.md`, sha256 `e8a50a6e3b453541f1384c689137b7fde571f4e883b38b25b60eca5605d442e4`
  - `CONFLICTS_rev1.md`, sha256 `5f44a683a0b5b6b8f80e938b7fbdc627c326615c7fc9afb78a70479f5fde4445`

  Both were checked with `sha256sum` and match.
- **Baseline:** my rev 0 report `RedTeam_Report.md` (sha256 `a8c10459…4992`), which is unchanged.
- **TJ's answers used:**
  - row `<queue-item>` (Q-O1–Q-O6);
  - the lead's 16:17Z summary of row `<queue-item>`:
    - Q-N2 **B**: openconf only for minima, with s-cis listed as a Known issue and Breaking;
    - Q-R1 **B**: relax the re-located Cu TS downhill on UMA;
    - Q-R2: automatic ETKDG fallback for **organic species**, recorded; metal species fail clearly;
    - CREST is **un-shelved** as a future external subprocess in its own later release.

  As instructed, rev 1 is judged **with these answers as given**. §4 lists what they break.
- **Base:** code facts come from `git show 2f7b09c:<path>`. `tests/candidate_outputs/` was excluded from
  every grep and never read.
- **Scratch:** `<home>/.cache/eta-rxncat-tmp/rt-v0100/`:
  - a py3.12 venv (`venv-a`) with openconf 0.0.21, rdkit 2026.9.2 (eta's lock), numpy 2.5.5 and pyyaml,
    removed after use;
  - scripts `scripts/probe_rev1.py`, `probe_cu_readxyz.py`, `probe_cu_ligands.py`, `probe_t1.py`;
  - output `out_rev1.json`;
  - the Cu TS fetched from `rowansci/openconf` tag v0.0.21 (sha256 `09a88294…a604`).

  Everything ran on the CPU in seconds, with no engine.

## Counts

| Rank | New in rev 1 | Carried from rev 0 (PARTIAL / NOT) |
|---|---|---|
| Critical | 1 (C-1) | 0 |
| High | 4 (H-A, H-B, H-C, H-D) | (H-4 NOT, H-5 PARTIAL, folded into H-A and H-D) |
| Medium | 9 (M-a … M-i) | (M-2, M-5, M-7, M-8 PARTIAL, folded in) |
| Low | 4 (L-a … L-d) | — |

**Changes a TJ question:**
- **Q-T1 (new):** TJ's Q-N2 B fails Tier 1's own gate deterministically. Q-N2 B's option text did not
  say so.
- **Q-T2 (new):** with the openconf TS default, every Tier TS ensemble collapses to the seed plus 1–2
  samples.

Both are in §5.

---

## 1. Does §0 resolve the rev 0 findings?

| Rev 0 | Verdict | Evidence (one line) |
|---|---|---|
| H-1 | **PARTIAL** | Omit-at-default serializers and the re-dump byte test are specified (R4, R7). But the *meaning* of an absent key changes, so the test passes while old records misstate their sampler. See H-C. |
| H-2 | RESOLVED | Flat scalar keys in `conformer_options` and `TSEnsembleOptions`; TS selection is plan-wide; US-4 is corrected (R4, R7, §4). |
| H-3 | RESOLVED | Seed ≥ 1 refused at validation; RNG save and restore in `finally`; not thread-safe; three tests (R1). |
| H-4 | **NOT, by TJ's decision** | Q-N2 B makes openconf-only the default. Measured on **Tier 1's own species** `C=C(/C=C/OC)OC`: openconf gives 0 s-cis members in every preset (`ensemble` 2 members, `rapid` 5, `spectroscopic` 2) at windows 10 and 100. ETKDG without experimental torsion preferences gives **24/40**, exactly ADR-0025's measured number (`probe_t1.py`). See H-A and M-b. |
| H-5 | **PARTIAL** | Only `openconf:` members are counted (R17). But (b) counts members "even if merged", so one sample that re-finds the seed's own TS makes proline_N "handled". See H-D. |
| H-6 | RESOLVED, with a note | Caps are recorded, H-suppressed automorphisms are used for metals, and the tests run at about 100 atoms. Note: eta's shared `automorphisms()` already passes `maxMatches=max_automorphisms + 1` and raises (`thermo/_geometry.py:115-136`), so eta has no *silent* 1000-truncation. The Cu TS has 6144 full-graph and 128 H-suppressed automorphisms, below the 100k cap, so the example never exercises the cap path. Only the synthetic tests do. |
| M-2 | **PARTIAL** | `generated_before_truncation` is recorded, and the wording is fixed. But "for metal inputs `openconf_max_out = openconf_pool_max`" (R8) gives up to 500 members under `transition_metal` (pool_max 500), each a 95-atom UMA-CPU optimisation. R14 meanwhile says "explicit `openconf_max_out` from PM4". The precedence is unstated (M-e). |
| M-3 | RESOLVED | Topology is record-only for metal species, with flipped pairs listed (R11). |
| M-4 | RESOLVED | `pool_max` is derived, and `max_out > pool_max` is refused at validation (R1). |
| M-5 | **PARTIAL → C-1** | Metal fragments use the single-bond `NoImplicit` mol (R7). Measured: every sample then has puckered aryl rings. |
| M-6 | RESOLVED | SR-3; the PMs use a lock-built scratch venv; every heavy PM has the host check (§5.7, §5.9). |
| M-7 | PARTIAL (acceptable) | The rebase grep step is added and uv.lock is re-locked (§9). See L-b for what Q-N2 B adds. |
| M-8 | **PARTIAL** | There are 6 slices. But the heavy slice 05 is now about 13 heavy jobs, and UMA-CPU walls are unmeasured (M-e, M-f). |
| M-9 | RESOLVED | Re-location, SOURCES, PM9 for the model terms, and stop-and-report (R14, §5.9). Add the file sha256 `09a88294cc6db72d788264a90e7a62d6a35dfbc35eab03aaa619e4247eb9a604` (fetched at tag v0.0.21) to SOURCES. |
| L-1 to L-5, L-7 | RESOLVED | R1 and §0.2 rows match. |
| L-6 | RESOLVED, now on the default path | Under Q-N2 B the "key from the first openconf member" code change is the **default** path, not an option. |

## 2. Is TJ's answer set carried faithfully?

- **T1 (default plus reruns plus Phase 3):** faithful (R13, R15, R16, R18). Rev 1's union reading is now
  replaced by TJ's Q-N2 B, so R5, §6 ("DO NOT drop the ETKDG passes") and the butadiene test must flip
  (M-b).
- **T2 (py ≥ 3.12, core):** faithful.
- **T3 (GW-1 only; GW-2 stays in v0.10.4):** faithful. R11 brings in GW-1 and the carries; §6 forbids
  changing `perceive_bonds`. C-1's fix keeps that, because it changes only the bond orders of the mol handed
  to openconf, not connectivity.
- **T4 (Cu TS as a reproducibility example):** faithful and honest (R14, R19). Q-R1 B now adds a computed
  Cu minimum (M-d).
- **T5 (frozen atoms):**
  - Faithful: TJ's words are quoted verbatim, `selectivity_atoms` is a distinct field, and the lore is
    PROPOSED quoting TJ and approved by TJ.
  - One point TJ must see: he said "part of the frozen atoms in a **transition state search**". Rev 1
    freezes them in sampling, pre-relaxation and graft relaxation, **not in P-RFO** (R3's use list).
    That is chemically right, because a TS optimisation with frozen atoms does not locate a true saddle on
    the full surface. But it narrows his words, so the page should say it in one sentence (L-c).
- **T6 (proline_N decides pinned-bounds):** carried, but the "handled" criterion is too lax (H-D). Since
  CREST is now **un-shelved**, CONFLICTS_rev1, §9 and R17's "reopen CREST" wording go stale (L-b).

## 3. Findings

### C-1: metal molecules handed to openconf get chemically broken aryl rings (affects T4, Q-R1 B, GW-1)

- **Rev 1 R7 / §0.2 M-5:** "the openconf molecule for a metal fragment is the seed's perceived connectivity
  with single bonds and `NoImplicit` (as `_fragment_mol`'s fallback and openconf's `read_xyz` build it)".
- **Measured on the Cu TS** (95 atoms; Cu bound to P, P, H, C, C; frozen = Cu plus first shell; seed 42;
  one thread). The single-bond mol sanitises with **46 radical electrons**:

  | Build | Preset | Samples | Worst aryl-ring out-of-plane | Notes |
  |---|---|---|---|---|
  | seed | — | — | 0.0135 Å | — |
  | eta-style single-bond `NoImplicit` | `transition_metal` | 100 | **0.448 Å** | frozen drift 0.0 |
  | eta-style single-bond `NoImplicit` | `analogue` | 35 | **0.416 Å** | — |
  | openconf's own `io.read_xyz` (all SINGLE, 0 aromatic, 46 radicals) | pose search | 25 | 0.435 Å | **25/25** samples above 0.1 Å |
  | openconf's own `io.read_xyz` | minima API | 93 | 0.452 Å | **93/93** above 0.1 Å |
  | per-ligand bond orders, metal removed | `transition_metal` | **7** | **0.026 Å** | **0/7** above 0.1 Å; 2 radicals (the hydride H) |

  The per-ligand build uses `DetermineBonds(charge=0)` on each ligand fragment with Cu removed. The
  fragments are 78, 15 and 1 atoms, and all three were determined. Cu–ligand bonds are single.
- So the architect's smoke result ("82 conformers, metal drift 0") was mostly force-field artefacts of
  radical sp³-typed aromatic carbons. Neither drift nor count can reveal that.
- eta then optimises every member on UMA/GFN2, which may re-planarise the rings. But the conformational
  diversity eta reports is fake, and the wall cost is paid on garbage starts. Topology is record-only for
  metals (M-3), so nothing flags it.
- **Resolution:**
  - For any fragment containing a metal (R7) and for GW-1 metal species (R11), the adapter builds bond
    orders **per ligand with the metal removed**: `DetermineBonds` at charge 0, then ±1, accepted only if
    connectivity equals the perceived graph. Metal–ligand bonds are single. Connectivity and
    `perceive_bonds` are unchanged, so §6 holds.
  - A ligand that cannot be determined is a closed, recorded failure. That is "metal species fail clearly"
    under TJ's Q-R2.
  - Unit test on the Cu TS: every sample has its worst aryl ring under 0.1 Å out of plane, and frozen
    atoms are byte-equal.
  - PM3 records ring planarity and the radical count, not just samples and drift.

### H-A: TJ's Q-N2 B fails Tier 1's own gate, deterministically

- Tier 1 is 1,3-dimethoxybutadiene (`t1.<engine>.plan.yaml`, `smiles: C=C(/C=C/OC)OC`, `n_embed` 40;
  e2e9 SOURCES :151). Its gate is:

  ```python
  # tests/e2e/test_e2e5_tier1_dimethoxybutadiene.py:72-73
  assert strans and scis, f"STOP AND REPORT: a diene class is missing {classes}"
  ```

  The class rule is `derived.py:33-34` (|φ(0-1-2-3)| > 90° is s-trans).
- The only seed (`e2e5/xyz/2_dimethoxybutadiene.xyz`) is **s-trans**: its C=C–C=C dihedral is −179.9°
  (RDKit `DetermineBonds` plus SMARTS `C=C-C=C`). Seeds are never removed, but no seed supplies an s-cis
  member.
- openconf finds 0 s-cis members in every preset and window (H-4 row above). Under openconf-only minima,
  the "a diene class is missing" gate fails on GFN2 and UMA alike. The Q-R2 fallback does not trigger,
  because openconf does not *fail*; it just misses a class.
- Q-N2 B's option text ("dienes lose their s-cis conformers") did not tell TJ that Tier 1's gate fails. R16
  ("a pass that becomes a fail is a finding for TJ") would discover it only in slice 05, after the heavy
  spend.
- **Resolution:** ask TJ now (Q-T1, §5). Whatever he picks, a Tier 1 openconf arm is **reported** beside it,
  so the Known issue is shown with numbers. Until then, do not compile Tier 1's rerun as gated on the
  default.

### H-B: the openconf TS default collapses every Tier TS ensemble to the seed plus about 1

- Measured (`probe_rev1.py`, `out_rev1.json`). Frozen = core ∪ forming atoms ∪ face closure (rev 1 R2,
  with no `selectivity_atoms`); seed 42; one thread; samples per template:

  | Template | Atoms | Frozen | `analogue` | `ensemble` | `rapid` |
  |---|---|---|---|---|---|
  | t3 TS1a_n | 18 | 8 | 1 | 1 | 2 |
  | t3 TS1b_n | 21 | 9 | 1 | 1 | 2 |
  | t5 O_Anti_10 | 37 | 8 | 2 | 2 | 5 |
  | t5 O_Syn_11 | 37 | 8 | 1 | 1 | 1 |
  | t5 N_Anti_12 | 37 | 9 | 1 | 1 | 2 |
  | t5 O_13 | 30 | 6 | 1 | 1 | 3 |
  | t5 N_14_prime | 30 | 7 | 1 | 1 | 2 |
  | t5 N_14 | 30 | 7 | 1 | 1 | 2 |

  Tier 1/2 have no TS templates. The Tier 4 plans live in e2e8 and were not probed.
- v0.9.0's default generates up to `n_embed` 10 plus `n_perturb` 10 = 20 candidates per template before
  pre-dedup (ADR-0043; `ensemble_options` in t5). Rev 1 R7 drops `n_perturb` under openconf ("apply only
  to ETKDG").
- So the flip changes every TS Boltzmann sum and ΔG‡, not just proline_N. I found no E2E gate on member
  count: the acceptance records report `n_members` (`acceptance_record_v060.py:421, 485-491`). So I do not
  claim a gate failure, but the science changes everywhere.
- Rev 1 R16 reports member counts by origin, which is good. But §2 and the TJ questions treat breadth as a
  proline_N-only issue.
- **Resolution:** tell TJ before slice 05 (Q-T2). The cheap option: keep eta's seeded non-core
  perturbations (`n_perturb`; no ETKDG, deterministic, already keyed) beside openconf samples in the TS
  default.

### H-C: "omit at default" while the default changes meaning

- ADR-0041's exception holds because the meaning of an absent key never changes: "An absent key means
  spherical, permanently. Making True the default would need an `ENGINE_IMPL` bump."
- Rev 1 widens it to `sampler`, whose default **changes**:
  - An absent `sampler` in a v0.9.0 `TSEnsembleResult.options` (`selectivity_models.py:252`) or plan meant
    ETKDG.
  - Re-loaded in v0.10.0, the same bytes mean openconf.
  - R4/R7's re-dump test passes byte-for-byte while every re-loaded v0.9.0 record claims the wrong
    sampler.
  - The same `plan_sha256` now runs a different sampler. `eta_version` separates the runs in reports
    (`reporting.py:8`), but nothing in the record itself does.
- **Resolution:**
  - Records always state what ran: a new result field `sampler_used`, required on new results, with
    absent read as legacy `"etkdg"`. Or keep `"etkdg"` as the *result*-model default while the *plan*
    option defaults to `"openconf"`.
  - The ADR that widens ADR-0041 says plainly that `plan_sha256` does not identify the sampler across eta
    versions.
  - Q-R2's fallback writes `sampler_used: etkdg_fallback` plus the reason into the same field.

### H-D: the proline_N "handled" criterion would drop pinned-bounds on a near-trivial result

- R17: `handled` iff (b) ≥ 1 on UMA, where (b) counts openconf samples that re-search to a gated member
  "**even if merged**".
- Measured: proline_N gets 1 sample (`analogue`/`ensemble`) or 2 (`rapid`), with free-atom RMSD 0.43 Å
  to the seed (rev 0 H-5). One sample that P-RFOs back to the seed's own TS and merges with it gives
  "handled". The ensemble is then still the seed alone, which is exactly the failure pinned-bounds exists
  to fix (proline_N's 0/10 embed; the Tier 5 O/N pair never gated).
- **Resolution:** `handled` iff ≥ 1 **distinct, unmerged** `openconf:` member passes the unchanged gates on
  the seed's face on UMA. Report (c), whether the O/N gap becomes computable, beside it. If TJ prefers the
  lax reading, he must see that it can be met by a merged duplicate.

### Medium

- **M-a: the stage-option rule contradicts itself under the new default.**
  - R4 says `sampler: etkdg` stage options are "exactly v0.9.0's", and also that every key is "omitted at
    its default". The default is now `openconf` (Q-N2 B), so an explicit `etkdg` would be emitted, which is
    not v0.9.0's.
  - Resolution: `sampler` never enters stage options. The openconf path adds the openconf and rdkit
    versions, which discriminate the paths. The ETKDG path adds nothing. Test both.
- **M-b: ADR-0025 must now be superseded, not "kept intact".**
  - It is CANON and binding (R23). Q-N2 B removes its two-pass rule from the default path.
  - Rev 1 says "ADR-0025 stays intact" (header, R5, §2, §6).
  - Resolution: a supersede proposal naming the replaced sentence (two-pass on the default path) and
    keeping the rest (own proper-rotation dedup, mirror degeneracy, seeds never removed).
  - §6's "DO NOT drop the ETKDG passes" is deleted.
  - The butadiene test becomes a **Known-issue** test asserting 0 s-cis under `openconf` and > 0 under
    `etkdg`, so a future openconf that fixes it is noticed.
- **M-c: Q-R2's fallback scope and recording are underspecified.**
  - "Organic species" leaves TS ensembles open. Rev 1 R10 makes openconf TS faults ADR-0050 template
    faults, so a node falls through to its next template; an organic TS with one template then fails where
    v0.9.0 succeeded. ADR-0050 is CANON, so adding faults to its allow-list needs an amendment proposal.
  - "openconf fails" needs a closed list: `openconf_sanitize_failed`, `openconf_no_conformers`,
    `openconf_error:*`.
  - The `conformer_search` payload is cached under openconf stage options but would hold ETKDG members, so
    the payload must carry `sampler_used` and the reason (H-C).
  - The fallback is v0.9.0's two-pass ETKDG.
  - Ask the lead or TJ whether organic TS ensembles also fall back. Recommended: yes, to v0.9.0's
    per-fragment ETKDG, recorded the same way.
- **M-d: Q-R1 B (Cu minimum by downhill relaxation) needs a deterministic recipe.**
  - Which side: the reactant-side π/hydride complex or the alkyl-copper product?
  - The displacement: the sign of the UMA imaginary mode, chosen by which forming distance lengthens, and
    the step size.
  - UMA only, or GFN2 too?
  - Its result is a novel output, so it is a Phase 3 item.
  - The openconf minima search on it inherits C-1.
  - Its GW-1 graph comes from its own `perceive_bonds`, not the TS's.
  - It is another heavy job in slice 05, and PM4 should time it.
- **M-e: the UMA Tier plans say `device: cuda`, but SR-2 says no `--gpu`.**
  - `engine_runtime: {device: cuda}` appears at `t1.uma.plan.yaml:63`, `t2:123`, `t3:196` and `t5:541`.
    Device is recorded, not keyed (ADR-0018), so a CPU override is cache-safe, but rev 1 never says how the
    reruns get CPU.
  - PM5 times one tier on **GFN2** only. UMA-CPU walls for Tiers 1–5 and the 95-atom Cu runs are
    unmeasured.
  - M-2's metal `max_out = pool_max` (up to 500) conflicts with R14's PM4 `max_out`.
  - Resolution: state the CPU override; PM5 adds one UMA-CPU tier wall; R14/PM4's explicit `max_out` takes
    precedence over R8's rule for heavy runs.
- **M-f: heavy slice 05 is too big to audit as one.**
  - It holds about 13 heavy jobs: Tiers 1–5 × 2 engines, Cu TS × 2, and the Cu minimum (Q-R1 B). Any cap
    kill is stop-and-report for the whole slice.
  - Resolution: split it in two. 05a (T5, Cu TS, Cu minimum) is decisive; it can be paged and audited
    while 05b (Tiers 1–4) runs. That also gives the descope order a clean cut. This makes 7 slices with
    the same heavy count.
- **M-g: the descope order overrides TJ decisions.**
  - Item 1 (drop the Tier 1–4 UMA reruns) undoes part of Q-O2 B ("Tier 1-5 reruns"). Item 2 (GW-1 back to
    v0.10.3) undoes Q-O3 B.
  - Rev 1 makes these "the lead's call, said to TJ". They are TJ's call, asked before acting.
  - The `12-06T02:00Z` date appears in neither TJ row I read; name its source.
  - Shipping the default flip with v0.9.0 UMA fixtures left in place leaves stale fixtures that no Phase 3
    covered.
- **M-h: the frozen-atom change reaches further than the reruns.**
  - R3 routes frozen atoms into `mapping/relax.py` (`relax_constrained_core`), `ts_fallback.py`,
    `ts_ensemble.py` and the EnumerationPlan templates (parts 1–2).
  - The v0.7.0/v0.8.0 enumeration and graft E2Es (`acceptance_record_v070.py`, `acceptance_record_v080.py`)
    are not in R15's rerun list. Only Tier 4 (e2e8) is.
  - US-6 ("get the v0.9.0 sampler back with `sampler: etkdg`") is false: the pre-relaxation now freezes a
    larger set, so ETKDG plans no longer reproduce v0.9.0.
  - Resolution: PM7 classifies those E2Es explicitly. Either a key restores the v0.9.0 frozen set, or
    US-6 is reworded and those fixtures join the Phase 3 list.
- **M-i: metal dedup with H-suppressed automorphisms but H included in the RMSD.**
  - R10 takes automorphisms from the H-suppressed graph (Cu TS: 128 vs 6144 full).
  - `ConformerOptions.include_h_in_rmsd` defaults to True, so methyl-rotor-equivalent members then look
    distinct, and duplicates enter the Boltzmann sum.
  - Resolution: for metal inputs the RMSD is heavy-atom only (recorded), or the H permutations are
    expanded from the heavy-atom map.

### Low

- **L-a: capped σ.** The Cu TS does not reach the cap (above), so R12's `provisional` path runs only in
  synthetic tests. That is fine. Make sure `provisional` propagates to every ΔG/ΔΔG row that uses it. For
  a C1 TS, σ = 1 is usually exact anyway.
- **L-b: the v0.10.1 rebase and CREST wording.**
  - Under Q-N2 B, every rebased v0.10.1 test that runs a default (non-seeds-only) species becomes
    openconf-only and can lose classes, not just pool members.
  - CONFLICTS_rev1, §9 and R17 still say "CREST shelved". TJ un-shelved it as a future external subprocess.
    That is consistent with his licence rule, since engines may be copyleft and a binary is not a Python
    dependency the gate sees. It needs its own ADR in its release. Nothing in v0.10.0 changes except the
    wording and the roadmap line.
- **L-c: frozen atoms vs "TS search".** Add one sentence on TJ's page: frozen atoms are held in sampling
  and pre-relaxation, never in P-RFO, which stays unconstrained.
- **L-d: proline's selectivity atoms.**
  - In Cheong & Houk 2004 the acid's H-bond controls selectivity. Its O3/H4 are already in `N_Anti_12`'s
    `constrained_core` (`[6, 7, 8, 3, 4, 10, 11]`).
  - So the tutorial's "worked on proline_N with `selectivity_atoms`" can only declare atoms the source
    names, or it must say the core already holds them. §6 forbids inventing any.

## 4. What TJ's 16:17Z answers break in rev 1

| Answer | Breaks | Where |
|---|---|---|
| Q-N2 B | Tier 1 gate (H-A); "ADR-0025 intact" (M-b); §6 "DO NOT drop the ETKDG passes"; the butadiene test's direction; the R4 stage-option rule (M-a); L-6 is now the default path | header, §2, R4, R5, §6, §8 G3 |
| Q-R1 B | Needs a recipe and a Phase 3 item (M-d); depends on C-1; slice 05 grows (M-f) | R14, R15, R18 |
| Q-R2 | Reverses §6 "DO NOT fall back to ETKDG automatically"; needs `sampler_used` (H-C); scope for organic TSs and an ADR-0050 amendment (M-c) | §6, R10 |
| CREST un-shelved | Wording only (L-b) | §9, CONFLICTS_rev1, R17 |

## 5. TJ questions

### Existing

- **Q-N2:** well posed, but it was answered without the Tier 1 consequence (H-A). TJ's B stands, and Q-T1
  asks how Tier 1 lives with it.
- **Q-R1:** well posed. B is fine with M-d's recipe and C-1's fix.
- **Q-R2:** well posed. TJ's variant needs M-c's scope line.

### New

| Id | Gap | Recommended | Alternatives | Changes |
|---|---|---|---|---|
| Q-T1 | Under Q-N2 B, Tier 1's gate "both diene classes present" fails on both engines (measured: openconf 0 s-cis on Tier 1's species; seed is s-trans) | **A:** Tier 1's plans pin `sampler: etkdg`, so its v0.9.0 gate still holds, plus a **reported** openconf arm showing the Known issue with numbers | B: Tier 1 runs on the default; its fail is a Phase 3 finding, and the release ships with Tier 1 failing. C: reopen Q-N2 (union) | Follows from Q-N2 B; sets R13/R16 for Tier 1 |
| Q-T2 | The openconf TS default gives 1–2 samples per Tier TS template where v0.9.0 generated up to 20 (H-B), so every TS Boltzmann sum changes | **A:** keep eta's seeded non-core perturbations (`n_perturb`, no ETKDG) beside the openconf samples in the TS default. Breadth is cheaply restored and deterministic | B: openconf samples only, with ensemble sizes reported per tier on the page | Refines Q-O2 B for TS ensembles; changes R7 |

Next: the lead routes this report to `/hyper-resolve` along with TJ's answers.
