# Red Team Report: eta v0.10.0 (openconf conformer search)

- **Input:** `Draft_PRD.md` rev 0, sha256 `fed866d10fb9cc372c6edeeb0283077963c80f15850fe2412ca2fedf4e2ea4ea`
  (checked with `sha256sum`: match). Also read: `licence-verification.md`, `CONFLICTS.md`, `README.md`, and
  the advisor row `<queue-item>` (treated as testimony).
- **Base:** every code fact is from `git show 2f7b09c:<path>` (v0.9.0). The paused v0.10.1 tree was not read.
- **Red team, 2026-12-03.** Lore: `hyper_lore.py list --json` gives 49 CANON, 24 PROPOSED, 5 SUPERSEDED and
  1 RETIRED, which matches the draft. ADR text was read from `lore/ADRs/` (`hyper_lore.py show` is blocked
  in this permission mode).
- **Own scratch:** `<home>/.cache/eta-rxncat-tmp/rt-v0100/` holds two py3.12 venvs, `venv-a` (numpy 2.5.5) and
  `venv-b` (numpy 2.4.6), each with openconf 0.0.21 and **eta's locked rdkit 2026.9.2**. The venvs were
  removed after the run. Scripts `scripts/smoke{,2,3}.py` and outputs `out-a.json`, `out-b.json` and
  `out2.json` remain for the record. Everything ran on the CPU, with no engine and no GPU; the probes
  took seconds each. The architect's scratch was not used.
- **Disclosure:** one `git grep` with a path filter printed some `tests/candidate_outputs/` **file names**
  (it was hunting `max_research`). None were opened or used. Later greps exclude that path.

## Status after TJ's answer (lead, 16:05Z, row `<queue-item>`)

TJ decided four things:
- openconf becomes the **default** sampler, with Tier 1–5 reruns.
- v0.10.3's TM plan work is pulled into this release.
- The TM example is openconf's Cu TS.
- The frozen set is the TS active atoms plus the selectivity/outcome atoms.
- The proline_N test decides pinned-bounds.

As the lead asked, this report is finished for rev 0 and the byte-equal/opt-in parts are dropped. Each
finding's standing is below; the delta pass on rev 1 rechecks them.

| Finding | Standing |
|---|---|
| H-1 | **Superseded.** Byte-equal is no longer the goal. One residue for rev 1: the reruns change ~100 committed fixture/plan files that dump `TSEnsembleOptions`, so they are Phase 3 deltas for TJ. Choose deliberately whether to omit `sampler` at its default or let every plan digest move. |
| H-2 | **Holds.** The schema cannot carry nested openconf options, and `ensemble_options` applies to the whole plan. Neither depends on the default. |
| H-3 | **Holds** (determinism): seed 0, and the mutated global RNG. |
| H-4 | **Holds, and is sharper.** As the default, openconf drops ADR-0025's s-cis diene class on *every* minima run unless the pool is a union. Q-N2 now decides the default pool. |
| H-5 | **Partly holds.** The evidence that proline_N gets only 1 sample stands, and it is the test TJ chose to decide pinned-bounds. Rev 1's gate must count openconf-sourced members, not the seed. The CREST half (Q-N1) is TJ's to keep or drop. |
| H-6 | **Holds, and is sharper.** Pulling in v0.10.3's TM plan work makes the automorphism cap a plan-crashing path. The 95-atom Cu TS has many methyl/aryl H automorphisms (see M-9). |
| M-1 | **Superseded** (the Ru example is not used). The same wording applies if v0.10.3 data comes in. |
| M-2, M-3, M-4, M-6, M-8 | **Hold.** |
| M-5 | **Superseded in form.** TM plan work is in scope now. Rev 1 must specify how metal TS nodes build the openconf mol (DetermineBonds fails on d-block). |
| M-7 | **Superseded.** The v0.10.1 rebase reruns everything anyway. |
| M-9 (new) | **Cu TS provenance**, below. |
| L-1 to L-7 | **Hold.** L-3 and L-4 are the forks and Python answers the lead asked for. |

### M-9: openconf's Cu TS as the TM example (provenance)

- **Checked:**
  - `gh api repos/rowansci/openconf/contents/tests/data/hydrocupration_ts.xyz?ref=v0.0.21`
  - its commit history
  - the repo licence
- **What the file is:**
  - It has 95 atoms: C49 H43 P2 Cu, neutral, singlet.
  - Comment line: "hydrocupration transition state structure optimized with OMol25's eSEN conserving
    small".
  - It was added once, in commit `73090f0` (2026-05-13, "fix metal complex decomposiiton"). It is a test
    fixture, not a curated benchmark.
  - The repo is MIT (GitHub SPDX `MIT`). The file is not in the wheel.
- **Consequences:**
  1. The licence is fine for committing with attribution (MIT, Rowan). There is no paper, no reference
     energy and no imaginary-mode data. So there is no literature value to compare against, and R15 cites
     it as software data only.
  2. It is a TS **on eSEN-small**, not on UMA or GFN2. Rev 1 must first re-locate it on eta's engine
     (P-RFO plus the eta TS gates) before it can be a seed. Its "active atoms" have to be derived by eta,
     because the file names none.
  3. The structure was produced with a Meta OMol25 eSEN model. Whether that model's licence puts terms on
     its outputs is **unknown**; I did not read it. eta already holds the UMA licence; resolve reads the
     eSEN/OMol25 model terms once and records them in SOURCES.
  4. At 95 atoms with phenyl/methyl-rich phosphines, H-6's automorphism cap applies.
- **Resolution:**
  - A SOURCES entry: repo URL, tag v0.0.21, commit `73090f0`, MIT, generating model.
  - Re-locate the TS on UMA and GFN2 as a measured step (PM).
  - Derive the frozen set from eta's own located TS.

## Summary (rev 0 as written; read with the status table above)

| Rank | Count |
|---|---|
| Critical | 0 |
| High | 6 |
| Medium | 8 |
| Low | 7 |

| Id | Rank | Finding (one line) | Proposed resolution |
|---|---|---|---|
| H-1 | H | "Keyed only when set" cannot work for `TSEnsembleOptions` the way R7 says ("as R4"). It is a serialised model inside every plan and every `TSEnsembleResult`, and about 100 committed fixture/plan files carry it. | A digest-neutral `model_serializer` omission, plus a byte-equality test over every committed plan and fixture. The ADR must say it widens ADR-0041. |
| H-2 | H | The plan schema cannot carry R4's nested `openconf` object: `conformer_options` is `dict[str, ScalarValue]`. Also, `ensemble_options` applies to the whole plan, not to one node, so US-4 is false for TS nodes. | Flat scalar keys. State that the scope is plan-wide. Specify exactly what the `t5.*.openconf` variants flip. |
| H-3 | H | Determinism holes. (a) Seed 0 is nondeterministic: openconf uses `random_seed or -1`. (b) openconf reseeds the process-global `random` and `np.random`. | Seed must be `ge=1`. Save and restore the global RNG state around each call. Document that it is not thread-safe. Unit-test both. |
| H-4 | H | `sampler: openconf` for minima loses the s-cis diene class that CANON ADR-0025's second pass exists to sample: 0 s-cis members found at both energy windows. | Default to a union pool (eta's two-pass ETKDG plus openconf), or supersede that part of ADR-0025 explicitly with TJ (new Q-N2). |
| H-5 | H | proline_N: the frozen-pose search returns 1 sample, and R14's TS gate passes on the seed alone. So the gate is vacuous, and "CREST superseded" rests on openconf's own Cu TS, not on eta's case. | Gate on ≥ 1 **openconf-sourced** validated member. Defer the CREST decision to the verdict (new Q-N1, changes Q-O6). |
| H-6 | H | The TM examples (~100 atoms) run eta's automorphism dedup in R10. They hit the known uncaught 100k-automorphism cap, or a silent `maxMatches` truncation. The draft defers this carry to v0.10.3/5 (§9.3), but v0.10.0 hits it first. | Slice 04 owns it: cap → recorded outcome, a dedup rule for metal inputs, and an automorphism count in PM3. |
| M-1 | M | Q-O4 A licence wording: the coordinates come from the SI, which states **no licence**. Only the article is CC BY 4.0. | SOURCES and the question text say "SI: no licence stated; v0.10.1 Q-D2 A default rule applies". |
| M-2 | M | Force-field energies still steer the result: openconf's Metropolis acceptance, its energy window and the `max_out` truncation all use MMFF/UFF energies. For metals these are meaningless UFF energies. | Record the pool size before truncation. For metals, `max_out = pool_max` or report "truncated by FF energy". Reword the negative constraint. |
| M-3 | M | R10's topology audit on metal inputs is undefined. `perceive_bonds` (Rcov sum + 0.45 Å) can flip dative and η contacts, so members drop spuriously. It also leans on ADR-0074, which is PROPOSED with `origin: agent` (context only). | For metal inputs, the audit is record-only, or measured in PM3/PM4 with drop counts reported. |
| M-4 | M | `OpenconfOptions` → `ConformerConfig` can raise at run time: `max_out > pool_max` raises `OpenConfValueError` (seen). The draft also gives the minima path two seeds (`ConformerOptions.seed` and `OpenconfOptions.seed`). | The adapter derives or validates `pool_max` and maps the error to a closed code. Use one seed. |
| M-5 | M | Metal **TS** nodes in plans under R7 are unspecified. `_fragment_mol` falls back to single bonds on Ru, and the negative constraint covers only the species path. | State it: R7 refuses metal TS nodes in v0.10.0 (closed code), or allows them with a test. Recommended: refuse. |
| M-6 | M | Mission rules missing or inconsistent. There is no `uv run --no-sync`. PM5 has no host check. PM1–PM3 say "main `.venv` python", which cannot import openconf. | Add SR-3 (`uv run --no-sync`, worktree rules) and fix the PM command shapes. |
| M-7 | M | The v0.10.1 rebase claim of "no fixture delta" is only as good as H-1 and PM6. Whether v0.10.1's CPA fixtures embed ensemble options is **unknown** (not read, by boundary). | Resolve greps the v0.10.1 branch for `max_research` in fixtures before claiming it. The rebase reruns gates anyway. |
| M-8 | M | Speed and cost: UMA on CPU (no `--gpu`) over ~100-atom TM members, with up to `max_out` = 100 (`transition_metal` preset), is unbounded in the draft. | The heavy-slice plans set an explicit small `--max-out` (from PM4). The tutorial uses GFN2. Merge slice 05 into 04 (6 slices). |
| L-1 | L | Licence closure confirmed independently at eta's locked rdkit 2026.9.2 and both numpy forks: only openconf, numpy, rdkit and pillow. | None; record rdkit 2026.9.2 (not 2026.9.3) in the inventory row. |
| L-2 | L | The bundled torsion data is derived from RDKit's BSD-3 CrystalFF file. openconf's JSON does not carry RDKit's copyright notice. That matters only if eta ever vendors it. | Vendoring fallback, if used, carries RDKit's BSD notice and openconf's MIT notice. |
| L-3 | L | Cross-fork determinism (PM2) is answered for the organic case: byte-equal coordinates under numpy 2.4.6 and 2.5.5 at seed 42. | Keep the unit test; PM2 can shrink to the TM case. |
| L-4 | L | The 3.11 claim is true: CI never ran 3.11. Dropping it strands no locked user, because pip resolves 3.11 users to eta 0.9.0. | Q-O1 A stands. CHANGELOG "Breaking". Regenerate the lock in the same commit (`uv sync --locked` in CI). |
| L-5 | L | A mol built without `SetNoImplicit(True)` silently gains 12 H (37 → 49 atoms) in the pose search, with no openconf error. | Make `NoImplicit` part of the adapter's input contract and test it. `openconf_atom_order_changed` stays as the backstop. |
| L-6 | L | The R5 stage key "first openconf member" needs a code change: `species.py:657` picks the first `etkdg`-origin member, else `members[0]`, which is a seed whenever seeds exist. | Say so in the R5 contract. |
| L-7 | L | No vendoring or exit plan is stated for a yanked or broken v0.0.x release. | One line: an exact pin plus the lock hash keeps installs working. An upgrade is its own slice. The fallback is vendoring (MIT, pure Python, 22 modules) with notices. |

---

## Evidence for each finding

### H-1: "keyed only when set" for TS options

- `TSEnsembleOptions` is a `CoreModel` with no `as_stage_options`; its fields are dumped as is
  (`git show 2f7b09c:src/eta_rxncat/core/selectivity_models.py`, class at :93).
- It is serialised twice. `RunPlan.ensemble_options: TSEnsembleOptions` (`core/run_plan_models.py:283`)
  enters `plan_sha256`. `TSEnsembleResult.options: TSEnsembleOptions` (`selectivity_models.py:252`) enters
  every result JSON.
- Committed files containing those dumps: `git grep -l 'max_research' 2f7b09c -- tests/fixtures tests/e2e docs`
  gives 4 under v0.6.0, 15 under v0.7.0, 37 under v0.8.0, 30 under v0.9.0 and 16 under `tests/e2e/data`.
- Adding `sampler: "etkdg"` and `openconf: None` as plain fields changes every one of them. The
  draft's mechanism (R4: "as_stage_options() emits ... only when") applies only to `ConformerOptions`. R7
  says "keyed only when set (as R4)", which does not transfer.
- The precedent that does work is already in the file: `_omit_default_topology_policy` and
  `_omit_default_rings` ("omitted from the dump ... so a plan keeps its plan_sha256", `run_plan_models.py:126,
  159, 271`).
- Lore: ADR-0041 calls key-only-when-set "a narrow exception to ADR-0016". v0.10.0 widens it to two more
  option families, so the new ADRs must say they extend ADR-0041's exception, not silently reuse it (R23).
- **Resolution.**
  - Add a wrap serializer on `TSEnsembleOptions` that pops `sampler` at `"etkdg"` and `openconf` at `None`.
    `ConformerOptions.as_stage_options` gets the same rule.
  - Add a unit test that loads every committed plan and fixture JSON/YAML under `tests/fixtures/` and
    `tests/e2e/data/` and asserts the re-dump is byte-equal. That test, not the base fixture keys alone,
    is G2/G3's evidence.

### H-2: the plan schema cannot express R4, and TS options apply to the whole plan

- `SpeciesBinding.conformer_options: dict[str, ScalarValue]` (`run_plan_models.py:134`; `ScalarValue = str
  | int | float | bool`, `core/models.py:33`). It is checked by `_check_finite_options` and turned into
  `ConformerOptions` at run time (`orchestrator/run_plan.py:349`). The nested `openconf: OpenconfOptions`
  of R4 cannot be written in a plan.
- `ensemble_options` is a single top-level plan field (`t5.uma.plan.yaml` ends with one `ensemble_options:`
  block for all five TS nodes). Setting `sampler: openconf` there switches TS_proline_O, TS_proline_N and
  the three dma TSs together. US-4 ("under a species' or TS node's conformer options") is false for TS
  nodes.
- R12 says the openconf variants "differ only by the sampler keys", but it does not say which: the species
  bindings, the ensemble, or both. If both, the run is also the H-4 minima path for all five species.
- **Resolution.**
  - Use flat scalar keys: `sampler`, `openconf_preset`, `openconf_max_out`, `openconf_n_steps`,
    `openconf_energy_window_kcal_mol`, `openconf_seed`. Each is omitted at its default and refused without
    `sampler: openconf`.
  - Say that TS sampling is selected for the whole plan.
  - R12's variants flip `ensemble_options` only, so the minima side stays ETKDG and the Tier 5 species
    stages hit the cache. The minima comparison stays in the `conformers search` command (US-1).
  - Correct US-4.

### H-3: determinism holes in openconf 0.0.21

- `openconf/propose/hybrid.py:245`: `params.randomSeed = self.config.random_seed or -1`. Seed 0 is
  therefore random in ETKDG seeding. R2 allows `seed` as an int ≥ 0.
  - Measured (`out-a.json`): seed 42 gave 34 conformers, hash `97919a92…`, on both calls.
  - Seed 0 gave 34 conformers, hash `33211790…`, on the first call, then **39**, hash `6cc0bb1b…`, on the
    second call in the same process. So the result depends on call history. The same sequence reproduced
    in a fresh process and under numpy 2.4.6 (`out-b.json`, `diff` exit 0).
- `hybrid.py:202-204`: `random.seed(config.random_seed); np.random.seed(config.random_seed)`. The
  process-global RNGs are mutated (`global_rng_mutated: true`). Sampling also draws from them (`pool.py:231,
  237`, `moves.py:318-391`).
  - eta itself seeds the global `np.random` in `_geometric_worker.py:214`. Any other code that reads the
    global RNG after an openconf call now sees openconf's stream.
  - Two openconf calls on threads would interleave the global state. Base has no threaded conformer code,
    but nothing in R2 forbids it.
- `num_threads=0` gave the same hash as 1 in this probe. That is not a licence to drop the rule (openconf
  tunes `minimize_batch_size` on `num_threads != 1`, `hybrid.py:69`).
- **Resolution.**
  - `OpenconfOptions.seed: StrictInt = Field(42, ge=1)`, with a test that seed 0 is refused.
  - The adapter saves `random.getstate()` and `np.random.get_state()` and restores them in a `finally`.
    Test: the global state is unchanged across a call.
  - The adapter docstring and R2 say "not thread-safe; one call at a time per process".

### H-4: the openconf minima path drops ADR-0025's s-cis class (binding CANON)

- ADR-0025 (CANON): the second ETKDG pass exists "because the experimental torsion preferences never sample
  the s-cis-side class of conjugated dienes (0/40 for 1,3-dimethoxybutadiene, 0/50 for butadiene; the second
  pass gives 24/40 and 26/50)".
- R5 says "ETKDG is not run" and refuses `torsion_free_pass`. openconf seeds with ETKDGv3 using the default
  experimental torsion preferences (`hybrid.py:244`), and its moves use the same CrystalFF torsion
  preferences.
- Measured (`out-a.json`, `out2.json`, `ensemble` preset, seed 42, one thread). Here `|φ| < 90°` counts as
  s-cis:

  | Molecule | openconf, window 10 | openconf, window 100 | ETKDGv3 (exp prefs) |
  |---|---|---|---|
  | butadiene | 1 member, 0 s-cis | 1 member, 0 s-cis | 0/40 s-cis |
  | 1,3-dimethoxybutadiene | 5 members, 0 s-cis | 5 members, 0 s-cis | 0/40 s-cis |

  So it is the sampling, not the window, that misses the class.
- So "everything downstream is unchanged" holds, but the pool is not equivalent: an opt-in plan silently
  loses a class that a binding decision says eta must sample.
- **Resolution (Q-N2).**
  - (A, Recommended) `sampler: openconf` on minima means **union**: eta's unchanged two-pass ETKDG pool
    (seeds first, ADR-0025 intact), then openconf members tagged `origin="openconf"`, then eta's pre-dedup.
    G5 still compares by origin after the engine.
  - (B) openconf only, with the new ADR explicitly superseding ADR-0025's two-pass requirement for that
    path, signed off by TJ.
  - Either way, slice 02 adds a diene test (butadiene s-cis present in the pool).

### H-5: proline_N gives one sample, the R14 gate is vacuous, and CREST is shelved early

- PM1-style probe on the committed seed `tests/e2e/data/e2e9/xyz/N_Anti_12.xyz` (37 atoms, from 2f7b09c):
  - Setup:
    - The mol is built as `_fragment_mol` builds it: `DetermineBonds(charge=0)` per fragment, `NoImplicit`.
      Both fragments were determined.
    - Forming bond (8, 10). The plan's `constrained_core` is [6, 7, 8, 3, 4, 10, 11].
    - Face closure per Q-O5 A gives frozen = [3, 4, 6, 7, 8, 9, 10, 11, 12].
  - Results:

    | Preset | Window | Samples | Notes |
    |---|---|---|---|
    | `analogue` | 10 and 100 | 1 | frozen drift exactly 0.0, atoms and order unchanged, free-atom RMSD to the seed 0.434 Å |
    | `ensemble` | 10 and 100 | 1 | same as `analogue` |
    | `rapid` | 10 | 2 | |
    | `rapid` | 100 | 4 | |
    | `analogue`, core only (Q-O5 B) | 100 | 1 | |

  - So PM1's mechanics pass: openconf sanitises the mol, nothing drifts, and the faces are frozen by
    construction. The *ensemble* is trivial.
- The TS ensemble always contains the seed: `orchestrator/ts_ensemble.py:497,534` (`source="seed"`). R14's
  gate "the proline_N openconf ensemble has ≥ 1 member that passes the unchanged TS gates on UMA" is met by
  the seed alone, even if every openconf sample fails.
- §9.2 / Q-O6 A shelve CREST as "superseded in purpose". The evidence is openconf's own 95-atom Cu TS in
  4 s, not an eta case. On eta's own hard case, openconf samples 1–4 geometries, and only rotors outside
  the frozen set move. The draft itself names what CREST adds (dynamics on a real PES, collective motions).
- **Resolution.**
  - R14 gates on ≥ 1 member with `source` starting `openconf:` that passes the unchanged gates. If none
    passes, that is a reported negative result, not a release failure; TJ decides on the page.
  - G5 reports per-preset sample counts on proline_N.
  - Q-N1: CREST is parked, not shelved, and decided at the v0.10.0 verdict with G5's numbers.

### H-6: the TM examples hit eta's automorphism cap in the command

- The v0.10.3 precompile `README.md:16-17` carries two items:
  - "eta's sigma step hits its 100k-automorphism cap on 100+-atom metal complexes (seen on the 128-atom Ir
    L2_S)".
  - The TS sampler's `ConformerInputError` from the same cap "is UNCAUGHT and would crash a whole plan".
- The v0.10.3 `RedTeam_Report.md:183` adds that a 100-atom SIMes complex has ≥ 3⁶ methyl-rotor
  automorphisms, and RDKit `GetSubstructMatches` stops at `maxMatches=1000`, so symmetric RMSD silently
  truncates.
- Q-O4 A's structures are that family at 100 atoms (v0.10.3 Draft :172). R10 runs "eta's proper-rotation
  dedup" on every member of `conformers search`. So v0.10.0's G4 run is the first to hit this. §9.3
  lists it only as a v0.10.3/v0.10.5 carry.
- **Resolution (slice 04).**
  - PM3 records the automorphism count of the perceived graph for both TM structures.
  - The command catches the cap and records it as an outcome (`dedup_capped`), never crashing.
  - For metal inputs, dedup uses a stated rule: heavy-atom RMSD with methyl H excluded, or automorphisms
    computed on the H-suppressed graph. It has a unit test at 100 atoms.

### M-1: Q-O4 A licence wording

- Crossref, `api.crossref.org/works/10.1021/acs.jpca.1c09336`: Martínez & Trzaskowski, *J. Phys. Chem. A*
  126, 720–732; licence URL `creativecommons.org/licenses/by/4.0/`.
- The v0.10.3 Draft (:191, :242) records "SI: no licence stated". The XYZ coordinates come from the SI.
  Q-O4's "article CC BY 4.0, coordinates only" reads as if the coordinates were CC BY.
- **Resolution.** Write "article CC BY 4.0; SI no licence stated; coordinates committed under v0.10.1 Q-D2 A
  (factual data, attributed)". This is the same text v0.10.3 will use, so the files are reused unchanged.
- Q-O4 B (openconf's `hydrocupration_ts.xyz`) is MIT through the repo, has no paper, and is Rowan/eSEN
  computed. Its licence is fine; its weakness is that it has no literature context. Q-O4 A stays Recommended.

### M-2: force-field energies still decide what eta sees

- The `transition_metal` preset has `max_out=100` and `pool_max=500` (licence-verification §4). The
  pool is truncated by FF energy before return. Metropolis acceptance and the energy window also use the
  same energies. With UFF falling back on "Unrecognized atom type: Cu+1" (architect smoke), the members
  eta re-ranks are a UFF-energy-selected subset.
- The draft's negative constraint ("DO NOT use openconf FF energies in any ranking...") is true only of
  eta's *reported* ranking.
- **Resolution.**
  - Record `generated_before_truncation` per sampler in `conformers.json`.
  - For metal inputs, default `max_out` = `pool_max` (or report "truncated by FF energy" when it is lower).
  - Reword §6: "openconf's FF energies select its output; eta never reports, weights or thermo-uses them."

### M-3: the topology audit on metal inputs

- R10 drops "a member whose bonds changed (ADR-0074 context)". ADR-0074 is PROPOSED with `origin: agent`
  (context, not binding).
- For metal input there is no SMILES graph. The reference is `perceive_bonds`, which uses covalent sum +
  0.45 Å and is purely distance-based (memory note from a v0.10.x audit; not re-measured here). Dative and
  η contacts near the cutoff flip after UMA/GFN2 relaxation, so this is a likely source of spurious drops.
- **Resolution.** For metal inputs the audit is record-only in v0.10.0, with the flipped pairs listed per
  member. Or PM3/PM4 measure the drop rate and resolve picks one. The tutorial states it.

### M-4: OpenconfOptions → ConformerConfig validity, and the two seeds

- Probe: `replace(preset_config("analogue"), max_out=200)` raised `OpenConfValueError: pool_max must be >=
  max_out (200), got 100` (`openconf/config.py:507`). Presets differ in `pool_max`.
- R4 adds `OpenconfOptions.seed` beside `ConformerOptions.seed`. That gives two seeds for one stage, and
  the key must say which one acts.
- **Resolution.**
  - The adapter sets `pool_max = max(preset.pool_max, max_out)`, or refuses `max_out > pool_max` with a
    closed code at plan validation, never at run time.
  - Use one seed: under `sampler: openconf`, `ConformerOptions.seed` feeds openconf (ge=1, H-3) and there
    is no second key.

### M-5: metal TS nodes in plans under R7

- `_fragment_mol` falls back to single bonds when `DetermineBonds` fails (`ts_sampler.py:214-260`). It
  fails on Ru: v0.10.3 Draft :174, "Atom 0 with atomic number 44 has no valences defined".
- §6 forbids metal inputs only "on the plan species path". A plan TS node with Ru plus
  `ensemble_options.sampler: openconf` is unspecified. It is also v0.10.3's case node, which is
  seeds-only by v0.10.1 R23, and that R23 is not on this base.
- **Resolution (Recommended).** R7 refuses a TS seed containing a d-block atom under `sampler: openconf`
  with a closed code (`openconf_metal_ts_in_plan`). TM TSs go through the command only (Q-O3 A). The
  v0.10.3 amendment can lift it.

### M-6: mission rules

- The draft never says `uv run --no-sync`. uv.lock carries two numpy forks: 2.4.6 under mlip-uma and 2.5.5
  otherwise (`uv.lock` numpy entries at :1671 and :1737 of the base lock). A syncing `uv run` flips the
  env.
- PM5's command shape ends in `-- ...` with no host check. PM4's has one (`<hostcheck> &&`).
- §5.8 says PM1–PM3 run with "the main `.venv` python" plus `PYTHONPATH`, and installs openconf into "a
  scratch copy of the env". The main `.venv` cannot import openconf, and copying a venv is not a supported
  operation.
- **Resolution.**
  - Add SR-3 to every slice: `uv run --no-sync`; worktree runs use `PYTHONPATH=<wt>/src`; no `uv` inside
    a worktree (ADR-0055 context).
  - PM5 gets the blocking host check.
  - PM1–PM3 use a scratch venv built from the lock (`uv sync --locked` into
    `UV_PROJECT_ENVIRONMENT=<scratch>`) plus `uv pip install openconf==0.0.21`.
- Carried correctly already: SR-1 scrub, the verdict's export to `docs/prd/v0.10.0/design/` (R17),
  candidates-only commits (ADR-0027), and Phase 3 on a page.

### M-7: the v0.10.1 rebase claim

- "No fixture delta expected" (§9.4) depends on H-1 (serializer omission) and PM6 (no 3.12 version moves).
- Whether v0.10.1's CPA fixtures embed `ensemble_options` dumps is **unknown**: the paused tree was out of
  bounds.
- **Resolution.**
  - Resolve runs `git grep -l max_research feature/eta-rxncat-v0.10.1 -- tests/fixtures tests/e2e/data`
    and lists the files the H-1 byte-equality test must also cover after the rebase.
  - The uv.lock conflict is resolved by re-locking on the rebased tree, never by a text merge.

### M-8: cost and the shortest plan

- With no `--gpu`, UMA runs on CPU over ~100-atom members (Q-O4 A). R13 runs the TM minimum and the TM TS
  on UMA and GFN2, with up to `max_out` members each. PM4 measures 5 members, but the draft sets no cap
  for the heavy run.
- **Resolution.**
  - R13's commands pass an explicit `--max-out` taken from PM4, sized so each job fits one host slot. The
    tutorial uses GFN2 and a small `--max-out`.
  - Merge slice 05 (offline data, no new code) into 04, for six slices. 02 and 03 stay independent.
  - PM1–PM3 are CPU-seconds and can run before compile. This report's probes already answer most of PM1,
    and PM2 for the organic case. Resolve then compiles with PM4/PM5 as the only queued measurements.
  - There is one heavy slice, which is right.

### L-1 to L-7 (short)

- **L-1 Closure.** In `venv-a`, `importlib.metadata.distributions()` lists exactly openconf 0.0.21 (MIT),
  numpy 2.5.5, pillow 13.0.0 (MIT-CMU) and rdkit 2026.9.2 (BSD-3-Clause). `venv-b` is the same with numpy
  2.4.6. METADATA says `Requires-Dist: numpy`, `Requires-Dist: rdkit`, `Requires-Python: >=3.12`, and the
  bounds are unpinned. Core placement is consistent with TJ's rule: everything is MIT/BSD, there is no
  copyleft, and there is no compiled code. rdkit_version is already keyed in `conformer_search`
  (`species.py:654`).
- **L-2 Bundled data.** `openconf/data/torsion_library.json` `_comment`: "Torsion angle preferences derived
  from RDKit CrystalFF torsionPreferences_v2.in, J. Chem. Inf. Model. 56, 1 (2016)". There are 365 rules,
  each `source: rdkit_crystalff_v2`.
  - These statistics are CSD-derived, but published inside RDKit under BSD-3, and eta already uses them
    through ETKDG. That is no new exposure. "No CSD-licensed data" should read "CSD-derived statistics as
    redistributed in RDKit (BSD-3)".
  - BSD-3 notice retention matters only if eta vendors the file.
- **L-3 PM2.** The organic minima and the proline_N pose search are byte-equal across numpy 2.4.6 and 2.5.5:
  `diff` of `out-a.json` vs `out-b.json` (timings stripped) exits 0.
- **L-4 Python.**
  - Every revision of `.github/workflows/ci.yml` runs `uv python install` from `.python-version` (3.12),
    with no Python matrix. README :397-398: "declares Python 3.11–3.13; development and CI use 3.12". The
    claim "never tested" is true.
  - Under Q-O1 A, 3.11 users get eta 0.9.0 from the resolver, so nothing breaks silently.
  - CI's `uv sync --locked` fails unless the lock is regenerated in the same commit as `requires-python`.
  - 57 lock lines carry `python_full_version < '3.12'`.
  - Q-O1 B needs `PROFILES` (`tools/licence_gate.py:35`) and the CI matrix extended.
  - Q-O1 A stays Recommended.
- **L-5 Implicit H.** A naive single-bond mol without `NoImplicit` came back from the pose search with 49
  atoms instead of 37, and openconf raised nothing. A `NoImplicit` single-bond mol (12 radicals) was still
  MMFF-typable, gave 1 sample, and kept the phenyl ring planar (`smoke3.py`). No defect beyond the
  contract.
- **L-6 Stage key.** `species.py:657`: `first = next((m for m in pool.members if m.origin == "etkdg"),
  pool.members[0])`. Under openconf with seeds, that is a seed, not "the first openconf member". The R5
  text needs the code change named. Under H-4 A (union) the existing line already works.
- **L-7 Exit plan.** One line in §7 covers it. Pin plus lock hash. An upgrade is its own slice and misses
  every cache (R3). The fallback is vendoring the pure-Python MIT package with its notice and RDKit's
  (L-2).

---

## Section analyses (skill format)

### §1 Introduction & Goals
- **Clarifying questions:**
  - Is G3 met when openconf returns only the seed-like sample on proline_N (H-5)?
  - Does G2 require the ADR-0025 classes (H-4)?
- **What-if:**
  - G5 shows openconf finds 1 proline_N geometry and fewer distinct minima than two-pass ETKDG. Then the
    release "ships openconf" but nothing in eta would use it by default, and CREST is already shelved.
- **Improvement:**
  - G3 is defined on openconf-sourced members.
  - G5 adds the diene case and per-preset counts.

### §2 Confidence Mandate
- **Clarifying question:**
  - Should points 1 and 3 be updated with this report's probes? Sanitisation passes on proline_N, and the
    numpy forks agree for the organic case.
- **What-if:**
  - Confidence stays at 6/10 while the real unknown moves to ensemble breadth (H-5) and TM dedup (H-6).
- **Improvement:**
  - Replace held-down reasons 1 and 3 with H-5 and H-6.

### §3 Scope / §6 Negative Constraints
- **Clarifying question:**
  - Are metal TS plan nodes in or out (M-5)?
- **What-if:**
  - A plan author sets `ensemble_options.sampler: openconf` on a plan with a Ru TS node.
- **Improvement:**
  - Add "DO NOT allow metal TS seeds under `sampler: openconf` in plans".
  - Reword the FF-energy constraint (M-2).
  - Add "seed ≥ 1; global RNG restored" (H-3).

### §4 User Stories
- **Clarifying question:**
  - US-4: is the openconf choice per node or per plan? The schema says per plan (H-2).
- **What-if:**
  - US-2 runs on a Ru complex and eta's dedup reaches the automorphism cap (H-6).
- **Improvement:**
  - Correct US-4.
  - Give US-2 an acceptance clause: "≥ 1 kept member, no crash at the cap".

### §5.1 Dependency and adapter
- **Clarifying question:**
  - Is the version guard enough when openconf's `Requires-Dist` is unpinned and rdkit point releases
    change ETKDG output? Yes, if the rdkit version is keyed on the openconf path too, as it is on the
    minima path (L-1).
- **What-if:**
  - Seed 0, threaded use, or a caller relying on the global RNG (H-3).
  - `max_out > pool_max` at run time (M-4).
- **Improvement:**
  - Adapter contract:
    - `NoImplicit` input (L-5).
    - RNG save and restore (H-3).
    - Validated `pool_max` (M-4).
    - Closed codes for each case.

### §5.2 Minima sampler
- **Clarifying question:**
  - Is openconf a replacement or an addition for the pool (H-4)?
- **What-if:**
  - A diene species under `sampler: openconf` loses its s-cis conformer and its Boltzmann share.
- **Improvement:**
  - Union pool (Q-N2 A).
  - Flat plan keys (H-2).
  - Name the stage-key change (L-6).
  - Add a diene unit test.

### §5.3 TS sampler
- **Clarifying question:**
  - Which `openconf` preset is the TS default? `rapid` gave 2–4 samples, `analogue`/`ensemble` gave 1.
- **What-if:**
  - Every openconf sample fails P-RFO, but R14 still passes on the seed (H-5).
- **Improvement:**
  - Gate on openconf-sourced members.
  - Add the serializer omission and the byte-equality test (H-1).
  - Refuse metal TS seeds (M-5).
- **Q-O5:** A's face closure is sound and costs nothing measurable here (A and B both gave 1 sample), so A
  stays Recommended.

### §5.4 Command
- **Clarifying question:**
  - Is the topology reference for an XYZ-only input the input's own perceived graph (M-3)?
- **What-if:**
  - A 100-atom Ru minimum hits the automorphism cap (H-6).
  - UFF truncation hides the engine-lowest conformer (M-2).
- **Improvement:**
  - A cap outcome.
  - A metal dedup rule.
  - `generated_before_truncation`.
  - Record-only topology for metal inputs.

### §5.5 Examples, heavy E2E, Phase 3
- **Clarifying question:**
  - Which keys do the `t5.*.openconf` variants flip (H-2)?
- **What-if:**
  - The UMA CPU runs over 100 TM members exceed a slot (M-8).
- **Improvement:**
  - Explicit `--max-out` in R13.
  - SOURCES licence wording (M-1).
  - Merge 05 into 04.

### §5.6 Docs and verdict
- All three DOIs verified on Crossref (title, volume and pages match):
  - `10.1021/acs.jpca.1c09336`
  - `10.1021/acs.jcim.5b00522`
  - `10.1002/(SICI)1096-987X(199905)20:7<720::AID-JCC7>3.0.CO;2-X`
- Software citation of openconf (repo, version, commit) with no invented paper: correct.
- Scrub gate and design export: carried.
- **Improvement:**
  - Cite Riniker & Landrum 2015 for ETKDG beside the openconf entry in the tutorial (already listed).
  - The tutorial must state the s-cis limitation if Q-N2 B is chosen.

### §9 Conflicts note
- **Pinned-bounds (Q-O6 A) carrying as v0.10.2:** agreed. The H-5 evidence strengthens it, because openconf
  does not give proline_N a real default-path ensemble.
- **CREST:** change Q-O6's CREST half to "parked until the v0.10.0 verdict" (Q-N1).
- **§9.3:**
  - Add that the v0.10.3/5 automorphism carry is hit in v0.10.0 (H-6).
  - Add that R23's seeds-only check must sit in front of both samplers. This is already said; keep it.
- **§9.4:** conditional on H-1 and PM6 (M-7).

---

## New TJ questions (each with a Recommended option)

| Id | Decision | Recommended | Changes |
|---|---|---|---|
| Q-N1 | What happens to the CREST plan now | **A:** park it (not shelve). Decide at the v0.10.0 verdict with G5's proline_N numbers: openconf gave 1–4 frozen-pose samples on eta's proline_N seed (H-5). B: shelve now, as the draft has it. | Replaces the CREST half of **Q-O6** A. The pinned-bounds half is unchanged. |
| Q-N2 | What `sampler: openconf` means for minima | **A:** union. eta's two-pass ETKDG pool (ADR-0025 unchanged) plus openconf members, compared by origin after the engine. openconf misses the s-cis diene class ADR-0025 exists for (0 s-cis on butadiene and dimethoxybutadiene; H-4). B: openconf only, and a new ADR supersedes ADR-0025's two-pass rule on that path. | Refines **Q-O2** A (the default stays ETKDG either way). Changes R5. |

**Existing questions:** Q-O1 A, Q-O3 A, Q-O4 A (with the M-1 wording) and Q-O5 A are still Recommended
after this review.

Next: `/hyper-resolve` triages these findings (the lead routes it).
