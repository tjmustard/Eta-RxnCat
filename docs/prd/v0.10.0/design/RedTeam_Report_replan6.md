---
hacf_schema: 1
hacf_type: RedTeamReport
target: spec/active/Draft_PRD.md
target_sha256: 15ae5ac04d6414589bce8f9a096adef376e1f443cb57d7fe01ca999dc129c07e
base: feature/eta-rxncat-v0.10.0 @ 8e2aa4c20ca135dd2f88c3002a5c9f33ddf322fd
date: 2026-12-04
for: /hyper-resolve (the amendment of mission release-0.10.0 with CREST as an opt-in TS sampler)
counts: {high: 3, medium: 9, low: 11}
---

# Red Team Report: the CREST amendment to v0.10.0

## What this is for

This report is for `/hyper-resolve`. It covers the Draft that adds CREST v3.0.2 as `sampler: crest`
(slices 10–12 and a widened 07). I judged it against the code at `8e2aa4c`, the mission SPEC and
slice SPECs, the lore graph (`hyper_lore.py list --json`, 86 nodes), the ledger
(`spec/compiled/architecture.yml`, read only), and the probe record (`<planning>/crest-ts-conformers/PLAN.md`
§3 and §6). I challenge the design, not TJ's six answers. Where one of his choices creates a risk, I
name it as a finding, and the lead decides whether to ask him again.

**Method.** I searched the code with `grep` and read the cited lines directly. I did not run
`hyper_codegraph.py`. I ran nothing heavy and wrote no file apart from this one.

**Verified as the Draft states (at `8e2aa4c`).** `TSSampler` and `SamplerUsedName`
(`core/selectivity_models.py:100/114`), `TSEnsembleOptions` (`:196`), `ts_openconf_settings`
(`ts_sampler.py:413`), `_kabsch` (`:371`), the sampling call (`orchestrator/ts_ensemble.py:625`),
`falls_through` (`ts_fallback.py:83`), the geometry payload carrying charge and multiplicity
(`store/keys.py:52–60`), and `xtb_subprocess.resolve_binary` (`:51`). The PLAN §3 licence table and
the §6 numbers match what the Draft quotes.

## Findings register

| Id | Sev | Finding (short) | Rests on |
|---|---|---|---|
| H-1 | High | The safety net the Draft relies on is off on the plan path: `seed_checks` is False, so clash and `bond_changed:*` never run on CREST starts | `scheduler.py:1079`, `ts_ensemble.py:492`; eta_rxncat_scheduler, eta_rxncat_selectivity |
| H-2 | High | CREST runs inside the UMA heavy job with no memory accounting or cap | SR-2; host queue rule; eta_rxncat_conformers |
| H-3 | High | Contradicts two CANON nodes without proposing a supersede: ADR-0016 (threads keyed; runtime knobs as plan keys) and ADR-0022 (a sampler in the model-family `EngineTag` set) | ADR-0016, ADR-0022 (CANON); eta_rxncat_core, eta_rxncat_store |
| M-1 | Med | Where placement happens and what is cached (raw or placed) is unstated; a live code trap would run ETKDG under `crest`; R31 re-implements placement | `ts_sampler.py:557–558`; ADR-0080 |
| M-2 | Med | SR-4 (determinism) is contradicted while "SR-1…SR-7 apply unchanged"; SR-2's scope list and the in-slot host check don't cover CREST | mission SR-2, SR-4 |
| M-3 | Med | The bind-time refusal names the wrong class and site; `seed:crest_unavailable` departs from the xtb precedent; "changed mid-run" can't be detected | `run_plan.py:1–9`, `scheduler.py:560`; ADR-0045, ADR-0050, ADR-0021 |
| M-4 | Med | Slice 12's Cu work depends on slice 09's UMA Cu outcome, which is not known yet | slice 09 PROGRESS (executing); PM4b |
| M-5 | Med | Walls: the 3960 s ceiling is stated for Cu only; Tier 5 under CREST can be up to 10× slice 05's sampling work; PM15's formula leaves out CREST's own wall | mission R14/PM5; PLAN §6 |
| M-6 | Med | Test-input provenance: the probe seeds came from "the builder's scratch candidates", so the fixtures are TJ-unreviewed outputs, and R28 pins chemistry on them | SR-3; PLAN §6 line 1 |
| M-7 | Med | Order: slice 06 and the whole Phase 3 wait on an opt-in feature that has two stop-and-report gates | Draft checklist; Q-T3 B |
| M-8 | Med | US-10 ("records byte-equal", "runs no subprocess") contradicts R29's `crest_cache_hit` and the bind-time `crest --version` call | Draft US-10, R29 |
| M-9 | Med | Audit reproducibility: a replay needs the binary, and a fresh store re-runs CREST, so the audit can't re-derive slice 12 | ADR-0080 (amended), R26 |
| L-1 | Low | The cache key has no implementation handle (argv template, environment, `--subrmsd`) | ADR-0016 (`engine_impl`) |
| L-2 | Low | The payload's argv and stdout tail can carry home and temp paths (SR-1) | SR-1 |
| L-3 | Low | CREST energies are in Eh; `ff_energy_kcal_mol` is persisted and documented as openconf's | `run_plan_models.py:592–607` |
| L-4 | Low | The validator treats every non-`etkdg` sampler as openconf; `_TS_ADDED_KEYS` must grow; "not at default" differs from the existing `model_fields_set` rule | `selectivity_models.py:120–128, 246–262` |
| L-5 | Low | R31's selection rule is ambiguous, and a sign test on a +2° torsion is fragile | Draft R31 |
| L-6 | Low | The blast radius leaves out scheduler.py, pyproject markers, the pinned-literal tests, `acceptance_record_v0100.py` and the licence inventory | `test_ts_models.py:181–191`, `test_core_potential_result.py:242–243` |
| L-7 | Low | The class `TSEnsembleResult` does not exist; the record is `TSEnsemble` / `TSEnsembleRun` | `ts_ensemble.py:821–851` |
| L-8 | Low | The "xtb trap" proof is underspecified: addopts deselection is not a skip, and PATH fallback is unaddressed | `pyproject.toml:100`, `tests/conftest.py` |
| L-9 | Low | A timeout kills only the direct child; temp-dir cleanup on a kill is unstated | Draft R25 |
| L-10 | Low | Is GFN-FF deterministic at `-T 1`? (This decides whether caching is the only route to reproducibility) | PLAN §6 |
| L-11 | Low | Scope: `crest_ewin_kcal_mol` is used by no run or test beyond validation | TJ CREST Q4 A (method only) |

---

## Intent / Base / Inputs Analysis

* **Clarifying Questions:**
  - The base is `8e2aa4c`, and slice 09 is `executing` (its SPEC and PROGRESS are modified in the
    working tree). Does slice 10 start only after 09's audit closes, or "in audit" (checklist)? Per
    the pipelined-audit rule, an in-audit 09 plus a building 10 means the auditor must diff the
    ledger against the judged sha before apply-review. Say which.
  - The TJ-decision rows cite `<queue-item>` without a row id per decision. Resolve should carry the
    row id for each (the mission's TJ table does this for earlier rows) so the audit can trace them.
* **What-If Scenarios:**
  - Slice 09's audit changes a file that slice 10 also touches (`selectivity_models.py`,
    `ts_ensemble.py`). Slice 10's base moves under it.
* **Points for Improvement:**
  - Make "09 audited and committed" the hard precondition for slice 10's first code commit. Offline
    design reading may start earlier.

## §1 Introduction & Goals Analysis

* **Clarifying Questions:**
  - G9 says "Tier 5 and the Cu TS with CREST". If slice 09's Cu UMA TS is *not located* (PM4b
    stop-and-report), what is G9's done-state for Cu? (M-4)
  - The probe measured CREST starts on the **GFN2** Cu seed; the heavy job uses the **UMA** Cu seed.
    T25's "17 distinct → ~3700 s" therefore has no measured basis for the UMA seed until PM15. Should
    T25 be phrased as "PM15 decides", with `max_research: 4` as a provisional value?
* **What-If Scenarios:**
  - The organic reruns add 0 members (PLAN §6 predicts this). G9 then spends several host hours to
    confirm a negative, and the Cu block is the only informative one. That is accepted (reported,
    never gated), but see M-5 and M-7 for what it costs the release.
* **Points for Improvement:**
  - State in G9 that each outcome is a legitimate result: "no new member", "Cu not located in 09"
    and "loose pucker not reproduced".

## §2 Confidence Mandate Analysis

* **Clarifying Questions:**
  - Open item 4 leaves the bind call site to the builder. It already exists: `run_plan` calls
    `bind_plan(plan)` then `_check_plan(bound)` (`scheduler.py:1566–1567`) "before the lock and any
    engine call", and `_check_plan` raises `ValueError`. Is that the site? (M-3)
  - Open item 6 asks the red team to rule on the fixtures. My ruling is M-6: acceptable only as
    mechanism inputs; the lead or TJ decides on the Cu chemistry pin.
* **What-If Scenarios:**
  - Open item 5 (the untraced cause of the drift) is safe *only if* no path skips placement. M-1
    shows the Draft doesn't yet guarantee that.
* **Points for Improvement:**
  - Lower the score to reflect H-1 to H-3, or close them in resolve.

## §3 Scope Analysis (Out list; scope creep)

* **Clarifying Questions:**
  - TJ CREST Q4 A keys the **method**. Which TJ answer or lead ruling introduces
    `crest_ewin_kcal_mol`, `crest_threads` and `crest_timeout_s` as plan keys? None of the six
    answers or three rulings names them. (L-11, H-3)
* **What-If Scenarios:**
  - A plan author sets `crest_threads: 4` to share a host. Its `plan_sha256` and (per R26) its cache
    key change, so the cache misses and a new non-deterministic search runs (H-3).
* **Points for Improvement:**
  - Drop `crest_ewin_kcal_mol` unless a slice runs it (L-11).
  - Move threads and timeout out of the keyed plan options, to runtime (H-3).
  - Everything else in Scope stays within TJ's answers. The polish-list upstream report is correctly
    left to TJ.

## §4 User Stories Analysis

* **Clarifying Questions:**
  - US-10: "records are byte-equal", but R29 adds `crest_cache_hit: bool` (False on the first run,
    True on the second). Which fields are excluded from the equality? (M-8)
  - US-10: "runs no subprocess", but US-9's refusal runs `crest --version` (a subprocess) on every
    run. Is the claim "runs no CREST *search*"? (M-8)
  - US-9: "no stage row written". Is that also "no scheduler record and no run lock taken"? It holds
    if the check sits in `_check_plan`.
* **What-If Scenarios:**
  - US-14 under `ts_fallback_bool: true` (the Tier 5 plan sets it; `t5.uma.plan.yaml:653`): a CREST
    timeout on proline_N's rank-1 template stops the node, and rank 2 is never tried. That is
    intended (off ADR-0050's allow-list), but say so in US-14, because Tier 5 is the fallback plan.
* **Points for Improvement:**
  - Rewrite US-10's acceptance as "the result projection minus {`crest_cache_hit`, timings} is
    byte-equal, and no CREST search subprocess runs (counted by the fake binary)".

## §5 Trade-offs T22–T30 Analysis

* **Clarifying Questions:**
  - **T23 and R27/R28, M-1:** where is the Kabsch placement: in `_CrestSearch` (orchestrator, I/O) or
    in `search_ts_samples` (pure)? Is the cached block **raw** CREST output or **placed**? If it is
    placed, a fix to placement never invalidates a row. If it is raw and placement runs in the
    orchestrator, R31's script (step 3, "Kabsch-place and reset") is a second implementation.
  - **T24 / L-10:** the probe showed non-determinism at `-T 8`. Was `-T 1` tried? If GFN-FF is
    deterministic at one thread, ADR-0080's existing model (uncached, deterministic sampling) would
    still hold, and lore item 11 would be unnecessary.
  - **T26:** what does `_kabsch` do on a degenerate frozen set (collinear, or fewer than 3 atoms)?
    `_collinear` exists (`ts_sampler.py:280`); does the CREST path use it?
  - **T29:** "a different build of 3.0.2 runs" but keys its own rows. So upgrading to a rebuilt
    3.0.2 silently changes every CREST ensemble on the next run (cache miss, then a new stochastic
    search). Is that acceptable without a record-level warning?
* **What-If Scenarios:**
  - **The code trap (M-1).** Today `search_ts_samples` has `if used != "openconf": candidates =
    _etkdg_candidates(...)` (`ts_sampler.py:557–558`). Widening `TSSampler` to `"crest"` without
    rewriting that branch makes a CREST plan **run ETKDG silently**. R27's "no `perturb:` source"
    test catches it only if it runs through `search_ts_samples` with `sampler="crest"`.
  - **T27 vs the xtb precedent (M-3).** A missing xtb binary raises `EngineUnavailableError` and
    propagates (`xtb_subprocess.py:51–68`; ADR-0045, and ADR-0050's "a live EngineUnavailableError
    propagates"). The Draft instead turns a run-time missing CREST into a node outcome,
    `seed:crest_unavailable`. The run then continues and may report selectivity with that node
    stopped by a host fault.
* **Points for Improvement:**
  - M-1: cache the **raw** block. One pure function, `place_and_reset(block, seed, frozen) ->
    (coords, drift)`, is called inside the `crest` branch of `search_ts_samples`. Every path (fresh,
    cache hit, R31's diagnostic) then gets placed coordinates from that one call. Add a mutation pin:
    removing the call fails the Cu replay test.
  - M-3: make a run-time missing or changed binary propagate (`EngineUnavailableError`-like), as xtb
    does, or state explicitly why CREST differs and amend ADR-0050's wording in lore item 10.

## §5 R24 Options Analysis

* **Clarifying Questions:**
  - `_check_sampler` (`selectivity_models.py:246–262`) returns early only for `etkdg`. Every other
    sampler gets openconf's checks: `random_seed ≥ 1` (`openconf_seed_not_positive`) and
    `max_out ≤ pool`. Under `crest`, should `random_seed: 0` be refused with an openconf code? (L-4)
  - `openconf_option_with_crest` "not at its default" differs from the existing
    `openconf_option_with_etkdg` (`model_fields_set` and not None). Explicitly writing
    `openconf_torsion_supplement: diene_v1` under `crest` passes one rule and fails the other. Pick
    one rule for both.
* **What-If Scenarios:**
  - `_TS_ADDED_KEYS` (`:120`) is not extended. Every new key then dumps at its default, and every
    committed `plan_sha256` moves. The byte-equality test catches it, but name the tuple in R24.
* **Points for Improvement:**
  - Restructure `_check_sampler` as a match on the sampler, with one test per sampler × foreign key.

## §5 R25 External Binary and Licence Analysis

* **Clarifying Questions:**
  - "sha256 computed once per process" vs R29's "binary … changed mid-run" outcome: a memoised hash
    can't see a mid-run change. Which one holds? (M-3)
  - The GCC runtime exception and glibc's LGPL-2.1 govern **distribution** of the static binary
    (crest-lab's obligation), not running it. Should the slice still stop-and-report on them?
    Running is never restricted by either text, and saying so would keep a near-certain no-op from
    reading as a release risk. The quote in the proof stays.
  - With `ETA_RXNCAT_CREST` unset but `crest` on `PATH`, the E2E runs; it doesn't pass "silently".
    Does the "xtb trap" rule mean *the env var must be set* or *the binary must resolve*? (L-8)
* **What-If Scenarios:**
  - **Timeout (L-9).** `subprocess.run(timeout=…)` kills only the direct child. If v3.0.2 ever
    forks, the orphans keep 8 threads busy inside the heavy slot. The temp dir, with MTD
    trajectories of hundreds of MB for 88 mobile atoms, may also be left behind.
  - **TMPDIR on tmpfs (H-2).** If `TMPDIR` is unset, "a fresh directory under TMPDIR" is `/tmp`,
    which is shared tmpfs on this host. CREST's scratch then counts against RAM.
  - **The proof of the trap (L-8).** `addopts` deselects unlisted markers (`pyproject.toml:100`), and
    acceptance's skip-to-fail (`tests/conftest.py`) does not catch a *deselected* test. An acceptance
    run without `-m crest` exits 0 or 5 with nothing run.
* **Points for Improvement:**
  - `start_new_session=True` and `os.killpg` on a timeout; remove the temp dir in `finally`.
  - Refuse (or record a warning) when the temp root is on tmpfs; SR-2 sets `TMPDIR` on disk anyway.
  - Name the exact acceptance command in R25, including `-m crest`.

## §5 R26 Cache Analysis

* **Clarifying Questions:**
  - **H-3, ADR-0016 (CANON):** "runtime: threads, timeouts … are never keyed". R26 keys `threads`.
    The reason given (that `-T` changes the result) doesn't hold, because the search is
    non-deterministic at a fixed `-T` too. Keying threads only splits the cache. Either drop it or
    propose a supersede of ADR-0016 in lore item 11, by id.
  - **H-3, ADR-0022 (CANON):** "Engine tags are one per model family … the engine tag be honest
    because it is in the cache key". `crest_subprocess` is a sampler, not a model family; the model
    is `gfnff`/`gfn2`. The Draft's `lore_refs` omit ADR-0022. Propose its amendment explicitly, or
    give the stage key a non-engine tag route. The pinned test `test_core_potential_result.py:243`
    asserts the exact set and will need an amendment in any case.
  - **L-1:** what invalidates a row when eta's argv template or environment changes (for example a
    later `--noreftopo`, or `OMP_STACKSIZE`)? Only `cinp_sha256` is keyed. ADR-0016's answer for
    eta-owned behaviour is `engine_impl`.
* **What-If Scenarios:**
  - **Audit reproducibility (M-9).** The audit reruns in a worktree against a fresh store. Its
    `seed_final` (UMA on CUDA) may differ in the 5th decimal (`store/keys.py` grids coordinates at
    5 decimals), so the key misses, CREST re-runs stochastically, and the audit sees a different
    ensemble from the builder's. Also, a replay *requires* the binary (its sha is in the key, and it
    resolves at bind), so a store copied to a host without CREST cannot replay.
  - **Payload paths (L-2).** The stored argv and stdout tail contain the temp dir and binary paths
    (`<home>/.local/share/…`). If records or candidates carry them, `publish_scrub.py` (SR-1) trips,
    or a home path ships.
* **Points for Improvement:**
  - Key `crest.impl: 1` (or the argv-template sha) and not `threads`.
  - Store argv with the binary as `crest` and relative file names.
  - State how slice 12's audit verifies: by replaying the builder's **store** (by sha), not by
    re-running from scratch. Add this to lore item 11's consequences.

## §5 R27/R28 Wiring, Placement and Reset Analysis

* **Clarifying Questions:**
  - **H-1:** R27 says "everything after is unchanged: `max_research`, clash, `_PreRelax` …", and the
    risk table relies on "the shared tail's checks". On the plan path, `run_ts_node` calls
    `run_ts_ensemble_detailed` **without `seed_checks`** (`scheduler.py:1079–1092`), whose default is
    False (`ts_ensemble.py:492`). Both slice 12 plans have `candidate: null`, so they take this path.
    `find_clash`, `bond_changed:pre_relax` and `bond_changed:ts` are therefore **off** (`:640, 679,
    722`). Only the post-TS `connectivity_changed` check (`:734`) is unconditional. Which check stops
    a CREST start whose *mobile* atoms changed bonding (the probe saw 0/135 raw Cu starts keep the
    graph), or whose frozen/mobile boundary bonds were stretched by the reset (drift up to 0.27 Å)?
* **What-If Scenarios:**
  - On the UMA Cu seed (not the probed GFN2 seed), placement and reset leave some starts with a
    changed graph. Under `max_research: 4` those starts consume the CREST budget in pre-relaxation
    and P-RFO. They are excluded only after the TS search, as `connectivity_changed`, and R30's
    "eta-distinct starts" counts them as real. No wrong member enters, but the heavy run is wasted
    and the reported counts mislead.
  - The 135/135 mutation pin proves the fixture, not the run.
* **Points for Improvement:**
  - Under `crest`, after placement and reset, run a pure graph check (`perceive_bonds` vs the seed's
    bonds, forming bonds excluded) whatever `seed_checks` says. A changed start is excluded and
    recorded as `crest_bond_changed`, before the `max_research` cut.
  - Gate R30 on "every *kept* CREST start has the seed's graph", not only frozen-byte-equality and
    face. Face is equal by construction once the face-closure atoms are reset.
  - Correct R27's "clash" wording.

## §5 R29 Records and Outcomes Analysis

* **Clarifying Questions:**
  - L-7: `TSEnsembleResult` doesn't exist. Is it `TSEnsemble` (built at `ts_ensemble.py:821–838`,
    with `sampler_used`) or `TSEnsembleRun`? The fields belong on `TSEnsemble` with omit-at-None,
    like `sampler_fallback_reason`.
  - L-3: CREST's `crest_conformers.xyz` energies are in Eh. `TSSample.ff_energy_kcal_mol` flows into
    `SampleKeys` and the persisted scheduler record (`run_plan_models.py:592–607`, documented as
    "openconf's force-field energy"). Are CREST energies converted into it, given a new field, or
    left out? T30 says provenance only; name the field.
  - M-3: the existing pre-lock refusal site raises `ValueError`; `PlanBindingError` is the closed
    code set of the **pure** binder (`run_plan.py:1–9`: "Binding is pure: no engine is constructed").
    Does the Draft mean a new `PlanBindingError` code raised outside `bind_plan` (which breaks that
    module's contract), or a new error in `_check_plan`?
* **What-If Scenarios:**
  - The `crest_vs_openconf` step pairs two runs' records "per TS template". If CREST's run stops a
    node (US-14) or the openconf record lacks a template (proline_O fails before sampling), what does
    the JSON hold? Fail-closed, or a row with a reason?
* **Points for Improvement:**
  - Put the binary/version check in `_check_plan` (or a sibling called at `scheduler.py:1567`) with
    a named exception and code, and keep `bind_plan` pure.

## §5 R30–R32 Slice 12 Heavy Runs Analysis

* **Clarifying Questions:**
  - **M-5:** does the 3960 s ceiling bind the **Tier 5** CREST job? Slice 05's Tier 5 searched 1
    sample per template. dma_O gave 10 starts distinct at 0.125 Å (PLAN §6), and the Tier 5 plan has
    `max_research: 10` (`t5.uma.plan.yaml:651`). That is up to 10 UMA pre-relax + P-RFO per template
    × 4 templates. The Draft's "1–1.5 h" then becomes a 2–3 h timeout with no stated ceiling.
  - **M-5:** PM15's projection is "seed + min(distinct, `max_research`) × per-sample wall". It omits
    CREST's own wall (170 s for Cu at GFN-FF on CPU; once per template).
  - **M-4:** slice 09 is still executing. If its Cu UMA TS is not located, does slice 12 drop the Cu
    job, run CREST from the GFN2 seed, or wait?
  - Does `--ram-mb 6144` still hold with CREST running inside the UMA job? (H-2)
* **What-If Scenarios:**
  - **H-2.** The UMA model is resident in the job when the CREST child starts: the seed's TS search
    runs first and engines are released lazily. The job's real peak is then UMA plus CREST at
    `-T 8`, with 88 mobile atoms for Cu. The probe ran CREST under `MemoryMax=4G` and never measured
    its actual peak. SR-2 runs UMA without a `MemoryMax` scope, so nothing caps the child. On a
    shared host this under-declares the job to the FIFO's admission rule (`MemAvailable ≥ N + 2048`).
  - **R31 selection (L-5).** If the largest-RMSD distinct start is in the seed's pucker but another
    start is in the other pucker, step 4 says both "take the largest" and "not reproduced". The seed's
    first ring torsion is +2°, so its sign can flip with ordinary jitter.
* **Points for Improvement:**
  - H-2: PM15 measures CREST's peak RSS (`/usr/bin/time -v`) per seed. The heavy job declares
    `--ram-mb` = UMA's floor value + that peak, rounded up, and the lead confirms the number. The
    CREST child runs under its own cap (`systemd-run --user --scope -p MemoryMax=… -p
    MemorySwapMax=0` around the subprocess, or `RLIMIT_AS` via `preexec_fn`). A cap kill is
    `seed:crest_failed:exit_<n>` and stop-and-report.
  - M-5: state a ceiling for Tier 5, or set `max_research` in the Tier 5 CREST plan as T25 does for
    Cu, or split Tier 5 per template. Add CREST's wall to PM15.
  - M-4: add the branch to R30: "Cu UMA not located in 09 → the Cu CREST job is skipped and
    reported as such; G9 counts it as reported".
  - L-5: select the largest-RMSD start **among those in the other pucker**. Classify the pucker by
    the second and third torsion signs (the ±20° ones), or by the pseudorotation phase.

## §5 Fixtures and Test-Input Provenance Analysis

* **Clarifying Questions:**
  - **M-6:** PLAN §6 says the seeds were "copied read-only from the builder's **scratch
    candidates**". Those bytes are slice 05's novel outputs, committed as candidates and not
    promoted by TJ. The Draft calls them "probe scratch, never candidates", which is true of the
    copy path but not of their status. Was that the lead's intent?
  - The fixture table lists three `crest_conformers.xyz` files, but R28's placement tests also need
    each **seed** geometry. Are the seeds committed too (under what name and licence note), or only
    their digests?
  - The dma_O seed is listed in the provenance line, but no dma_O CREST file is in the fixture
    table. Is that intended?
* **What-If Scenarios:**
  - TJ rejects slice 05's GFN2 Cu TS at Phase 3. R28's "135/135 keep the seed graph" pin then sits
    in the unit suite on a geometry TJ rejected, and a later replacement of the seed forces a
    re-pin of a test that encodes chemistry.
* **Points for Improvement:**
  - Accept them as **mechanism inputs only** (parser, element order, writer, placement arithmetic,
    selection). Their SOURCES.md says "unreviewed slice 05 output, not a fixture of record", and
    each file is matched by sha to the builder's scratch, never by naming the candidates path.
  - Put the Cu "graph kept" claim in slice 12's reported numbers on the UMA seed, not in a unit pin.
    Otherwise the lead routes it to TJ. This is the lead's call.

## §5 Slice Rules, Host and Heavy-Run Analysis

* **Clarifying Questions:**
  - **M-2:** SR-4 says "seed ≥ 1 under openconf, `num_threads=1`, the global RNG saved and restored".
    CREST is stochastic at `-T 8`, so the Draft's "SR-1…SR-7 apply unchanged" is false. What is
    CREST's SR-4 clause ("reproducible from the store only")?
  - **M-2:** SR-2's scope reads "slices 05–06, PM4a, slice 07's GFN2 tutorial E2E, and their audits
    only". Slice 12, PM15 and slices 10/11's real-binary `crest` E2E (CPU, `-T 8`, an xtb-class
    E2E under the host queue rule) are not in it. Are slices 10 and 11 still "offline" if their
    acceptance run needs the line?
  - **M-2:** the in-slot host check refuses CPU suites on "any foreign xtb, pyscf or GPU engine". Does
    it recognise a foreign `crest` process? The check is not in the repo surface I examined.
* **What-If Scenarios:**
  - Another seat's CREST run (8 threads) co-runs with a CPU pytest suite or a GFN2 batch, because the
    host check doesn't know the process name. A wall-sensitive test or a timeout then flakes.
* **Points for Improvement:**
  - Amend SR-2's scope to name slice 12, PM15 and the `crest` E2E (CPU: `--ram-mb 4096` + a
    `MemoryMax` scope, like the probe), and add `crest` to the host check's heavy list.
  - Add SR-4's CREST clause.

## §5 Execution Checklist / Order Analysis

* **Clarifying Questions:**
  - **M-7:** the critical path is 09 → 10 → 11 → 12 → 06 → Phase 3 → 07. Slice 06 (Tiers 1–4,
    openconf only) needs nothing from CREST. Under this order, the release's Phase 3 waits on an
    opt-in feature with two stop-and-report gates (R25's runtime licences, Cu or H-2 cap kills). Was
    that weighed against TJ Q-T3 B ("ships complete")?
* **What-If Scenarios:**
  - Slice 12's Cu job cap-kills (stop-and-report). Slice 06 can't take "slice 12's part" from a proof
    that doesn't exist, so Phase 3 stalls until a lead ruling.
* **Points for Improvement:**
  - I recommend the Draft's own alternative: run 06 before 10, then slice 12 appends its CREST blocks
    to the Phase 3 row. Phase 3 for the default path is then never hostage to the opt-in path. The
    lead decides.

## §5 Blast Radius / Contracts Analysis

* **Clarifying Questions:**
  - L-6: the measured file list leaves out `orchestrator/scheduler.py` (the bind site, M-3;
    eta_rxncat_scheduler), `pyproject.toml` (marker), `tests/conftest.py` (if the trap is enforced
    there), `tests/e2e/acceptance_record_v0100.py` (three new rows), `docs/licence-inventory.md`, and
    the pinned-literal tests `tests/unit/core/test_ts_models.py:181–191` (asserts `kinds[-1] ==
    "ts_opt"` and the exact set) and `tests/unit/core/test_core_potential_result.py:242–243` (exact
    `EngineTag` set). Are these amended tests (each needs the old-vs-new mutation check)?
* **What-If Scenarios:**
  - A builder appends `ts_conformer_search` and the `kinds[-1]` assertion fails. The tempting "fix"
    is to insert the new kind before `ts_opt`, which reorders a frozen literal.
* **Points for Improvement:**
  - Re-run `hyper_ledger.py impact --files` with the full list, and name the amended tests in slice
    10.

## §5 PROPOSED Lore Analysis (items 10–11)

* **Clarifying Questions:**
  - Item 11 amends ADR-0080, which is itself PROPOSED. If TJ approves 11 but changes 0080, which wins?
  - Neither item names ADR-0016 or ADR-0022, which it contradicts (H-3), or ADR-0045 and ADR-0050,
    whose "unavailable propagates" it departs from (M-3).
* **Points for Improvement:**
  - Each item lists the CANON nodes it amends or supersedes, by id, per R23. The audit route (M-9)
    goes in item 11's consequences.

## §6 Negative Constraints Analysis

* **Clarifying Questions:**
  - "DO NOT skip the Kabsch placement or the frozen reset for any CREST conformer": which code
    structure enforces that? Without M-1's single call site it is a prose rule.
* **Points for Improvement:**
  - Add "DO NOT run a CREST start into pre-relaxation without the post-reset graph check" (H-1).
  - Add "DO NOT key runtime knobs (threads, timeout)" (H-3).

## §7 Risks & Mitigation Analysis

* **Missing risks:**
  - The seed checks are off on the plan path (H-1).
  - Memory is under-declared inside the UMA job, and TMPDIR may be on tmpfs (H-2).
  - The audit can't re-derive slice 12's results from a fresh store (M-9).
  - Slice 09's Cu outcome is unknown (M-4).
  - Phase 3 is held behind the opt-in feature (M-7).
* **Corrected mitigation:** the row "A borderline bond flips … the shared tail's checks are
  unchanged" relies on checks that are off on this path (H-1).

## §8 Success Metrics Analysis

* **Points for Improvement:**
  - G7: add "acceptance run with `-m crest` and `ETA_RXNCAT_CREST` unset fails (exit ≠ 0)", with
    the exact command (L-8).
  - G8: add the post-reset graph check and its exclusion code (H-1), the single placement call site
    with a mutation pin (M-1), and the ETKDG-trap test (`sampler="crest"` through
    `search_ts_samples` yields no `perturb:`/`fragment_embed:` source).
  - G9: add CREST's measured peak RSS and the declared `--ram-mb` (H-2); add the outcome branch for
    "Cu not located in 09" (M-4).

---

**Next step:** run `/hyper-resolve` on this report and `spec/active/Draft_PRD.md`.
