---
intent: 'Amend mission release-0.10.0 with CREST v3.0.2 as an opt-in, cached, keyed TS conformer sampler (sampler: crest, GFN-FF by default), its UMA reruns on Tier 5 and the Cu TS beside openconf, one reported loose-pucker diagnostic on proline_N, and the docs that follow.'
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: draft
lore_refs: [ADR-0016, ADR-0021, ADR-0035, ADR-0041, ADR-0042, ADR-0043, ADR-0044, ADR-0047, ADR-0050, ADR-0078, ADR-0080, ADR-0081, ADR-0082, ADR-0085, ADR-0086]
---

# SuperPRD: eta v0.10.0 amendment — CREST as an opt-in TS conformer sampler

## Intent

This is an **amendment to mission `release-0.10.0`** (`missions/release-0.10.0/SPEC.md`), not a new
mission. It adds CREST v3.0.2 (an external LGPL-3.0 binary, run as a subprocess) as a third value of
the existing plan-wide key `ensemble_options.sampler`. openconf stays the TS default; nothing changes
for a plan that does not set `sampler: crest`.

The amendment adds three slices and widens one:
- **Slice 10:** provisioning, options and the cache. Offline.
- **Slice 11:** wiring into the TS ensemble, with the mandatory Kabsch placement and frozen reset.
  Offline.
- **Slice 12:** UMA reruns of Tier 5 and the Cu TS with `sampler: crest`, side by side with
  openconf, plus one reported loose-pucker diagnostic. Heavy.
- **Slice 07** is widened: tutorial, CHANGELOG, README roadmap and citations.

Slice numbers are proposals; resolve compiles numbering and order. Slices 01–05, 08 and 09 are
untouched. Nothing in them depends on this amendment.

**Base.** `feature/eta-rxncat-v0.10.0` at `8e2aa4c` (slice 09's offline commit; slice 09 is still
building in the main checkout). Every code fact below was re-read at `8e2aa4c` by the architect on
2026-12-04. A slice that finds a cited line moved re-derives it and says so in its proof.

**Inputs** (architect's planning drafts, outside the repo, `<planning>/crest-ts-conformers/`):
- `PLAN.md` rev 2, with the probe record in its §6;
- `TJ-QUESTIONS-v0100.md` (Q1–Q9);
- `RESHAPE-v0100.md`;
- `HC-WINDOW-CHECK.md` (already consumed by replan 5 as PM12).

The probe scratch is `<home>/.cache/eta-rxncat-tmp/crest-probe/` (shas below).

### TJ decisions (binding; 2026-12-04, via the advisor; architect's Q numbers in brackets)

| Id | Source | Decision | Effect |
|---|---|---|---|
| Placement-CREST | `<queue-item>` (2026-12-04 01:20Z) | TJ option B: "Into v0.10.0 now" | This amendment; §3 Out loses "CREST (v0.12.0)" |
| CREST Q1 [Q1] | `<queue-item>` (2026-12-04) | **A**: opt-in keyed TS sampler `sampler: crest`; openconf stays the default; CREST vs openconf side by side on his page | R24, R27; T7's fallback chain unchanged |
| CREST Q2 [Q8] | `<queue-item>` (2026-12-04) | **A**: keep the Q-O5 frozen core for v0.10.0; ONE extra UMA TS search from the loose-pucker proline_N start, a REPORTED diagnostic only | R31; ADR-0078 unchanged |
| CREST Q3 [Q2] | `<queue-item>` (2026-12-04) | **A**: CREST reruns are the Cu TS on UMA + Tier 5 on UMA (proline_N, dma_O, dma_N, dma_N14) + the loose-pucker test. No GFN2 CREST reruns | R30, R31; slice 06 unchanged (no Tier 1–4 CREST) |
| CREST Q4 [Q3] | `<queue-item>` (2026-12-04) | **A**: GFN-FF default; GFN2-xTB as the keyed option `crest_method: gfn2` | R24 |
| CREST Q5 [Q6] | `<queue-item>` (2026-12-04) | **A**: accept the CREST v3.0.2 GNU static binary as for xtb (ADR-0021): user-downloaded, subprocess + file I/O, never vendored, sha256-pinned (`8e5bd18b…554d`), one licence-inventory row (read the two runtime licences in the slice) | R25, lore item 10 |
| CREST Q6 [Q7] | `<queue-item>` (2026-12-04) | **A**: DROP pinned-bounds, both as a v0.10.0 comparator and from the v0.10.2 slot | R17's "not handled" branch is closed (R33); §5 Conflicts updated |
| Cu page | `<queue-item>` (2026-12-04) | TJ, on Q1: the Cu TS review page comes ONCE, after the slice 09 rerun (UMA Cu TS + Cu minimum + GFN2 saddle, rotatable 3D, animated imaginary mode). No page for the failed saddle | Not built here (advisor's page). Slice 12's Cu CREST block goes on the Phase 3 page (R32), not on that page |

### Lead rulings (routine, delegated by TJ; 2026-12-04)

| Id | Ruling | Effect |
|---|---|---|
| Q4 [Q4] | **A**: a new `ts_conformer_search` stage kind caches CREST output. It is keyed on the located seed, the frozen set, CREST's options, version and binary sha256. Reruns replay it. ADR-0080 is amended for `sampler: crest` only (lore PROPOSED for TJ) | R26, lore item 11 |
| Q5 [Q5] | **A**: CREST `$fix` on exactly slice 03's frozen atoms, plus eta's Kabsch placement and frozen reset on EVERY conformer (mandatory) | R28 |
| Q9 [Q9] | **A**: one CREST block per TS template on the v0.10.0 Phase 3 page. It shows openconf vs CREST members on UMA, ΔG‡, RMSD to the seed, the `ts_review` confirm/reject row and the selectivity change | R32 |

**Lore.** Read with `python3 .agents/scripts/hyper_lore.py list --json` (2026-12-04, 86 nodes).
- CANON bound here: ADR-0016 (keying), ADR-0021 (the xtb binary precedent), ADR-0035/0047 (gate
  active core), ADR-0041 (omit at default), ADR-0042 (face check), ADR-0043 (TS sampler), ADR-0044
  (merge), ADR-0050 (fallback allow-list).
- PROPOSED nodes relied on as this mission's design (context; not yet binding): ADR-0078 (frozen
  atoms), ADR-0080 (openconf TS default, uncached sampling), ADR-0081 (sampler keys omitted at
  default), ADR-0082 (openconf failure policy), ADR-0085 (H relabel), ADR-0086 (H–C window).
- This amendment **proposes** two ADRs (§5 PROPOSED lore, items 10–11) and edits no lore node.

## 1. Introduction & Goals

**Problem (measured, slice 05, 2026-12-04).** On Tier 5 UMA, every openconf TS sample re-converged
onto its own seed's saddle:
- proline_N `N_Anti_12`, dma_O `O_13`, dma_N `N_14_prime`: 1 sample, 1 member each (RMSD to the seed
  ≤ 1.1e-5 Å);
- dma_N14 `N_14`: its sample merged into the seed;
- proline_O: its seeds fail before any sampler runs.

On the Cu TS (GFN2), openconf `transition_metal` generated 11 samples, cut to `max_out` 1; the
ensemble is the seed alone. `proline_n_openconf` reads **not handled**. openconf's frozen-pose
search proposes starts that differ from the seed only in ways the core-frozen pre-relaxation undoes.

**Probe P0 (architect, 2026-12-04; CPU through the host FIFO; PM13).** CREST v3.0.2 with slice 03's
frozen atoms:
- **Organic TSs:** no new shape. proline_N and dma_O give 0 starts distinct at 0.25 Å heavy-atom;
  every start is within 0.14–0.26 Å of the seed.
- **Cu TS:** 17 starts distinct at eta's 0.125 Å pre-dedup, 4 at 0.5 Å heavy-atom, in 170 s.
- **proline_N with N6/O3/H4 unfrozen:** CREST finds the other pyrrolidine pucker, with the acid
  H-bond kept. That is what TJ's Q8 A diagnostic tests on UMA.

**Solution.**
1. CREST becomes `sampler: crest`: opt-in, plan-wide, GFN-FF by default. The binary is user-provisioned
   and version-checked; a plan that asks for CREST without the binary is refused before any engine
   call (slice 10, slice 11).
2. CREST's search is non-deterministic at `-T 8` (probe: 38 vs 44 conformers on the same seed), so it
   is cached as a `ts_conformer_search` stage; a rerun replays it (slice 10).
3. Every CREST conformer is Kabsch-placed on the frozen atoms, then reset to the seed, before eta's
   unchanged tail. v3.0.2's freeze drifts up to 0.27 Å, and its output frame is rotated (slice 11).
4. Tier 5 and the Cu TS rerun on UMA with CREST beside slice 05/09's openconf results. One reported
   UMA search tests the loose-pucker proline_N start (slice 12).
5. The tutorial, CHANGELOG, README and citations follow (slice 07).

**Audience.**
- TJ: the CREST block per TS template on the Phase 3 page, and the loose-pucker answer.
- Plan authors: `sampler: crest` and its keys.
- The later Q-R2 release: CREST as a general fallback for all molecules.

### Goals (each gated in §8)

- **G7** CREST provisioned, licensed, version-checked and cached; its options are dump-stable (R24–R26).
- **G8** CREST wired into the TS ensemble, with placement and reset, recorded outcomes and no silent
  fallback (R27–R29).
- **G9** UMA reruns: Tier 5 and the Cu TS with CREST, the loose-pucker diagnostic, and the Phase 3
  CREST blocks (R30–R32).
- **G10** Docs: tutorial section, CHANGELOG, roadmap line, citations, and pinned-bounds recorded as
  dropped (R33–R34).

## 2. Confidence Mandate

**Score: 8/10** (buildability). What raises it:
- the seam exists: `search_ts_samples` already branches on `options.sampler` and has one shared tail;
- `build_stage_key` already keys a `StageConfig` with `frozen_atom_indices` and options, and the
  geometry payload carries charge and multiplicity (`store/keys.py:57–58`);
- the `$fix`/`$metadyn` → freeze/RMSD mapping is verified by CREST's `--dry` output;
- both v3.0.2 faults that break a naive wrapper are measured and have a tested fix;
- every licence in the static binary was read at its pinned commit except the two runtime ones.

What stays open, and where it is caught:
1. **Distinct saddles are unmeasured.** The probe counted CREST *starts*, not UMA saddles. Organic
   starts will very probably re-converge to the seed. Slice 12 reports what happens and gates nothing
   on "CREST found more".
2. **Walls of the heavy reruns** depend on how many eta-distinct CREST starts each seed gives (dma_N
   and dma_N14 were not probed). PM15 measures them on CPU before the heavy jobs. The lead confirms
   the timeouts.
3. **Cu TS wall vs slice 05's 3960 s ceiling.** 17 distinct starts at `max_research` 10 project about
   3700 s, i.e. a timeout above the ceiling. T25 proposes `max_research: 4` in the Cu CREST plan; the
   lead may instead raise the ceiling.
4. **Bind placement.** `bind_plan` is pure chemistry today. The binary check belongs in the step that
   resolves a run's engines before the first engine call. The builder names the exact call site in
   its proof (R29).
5. **The approximate freeze's cause** (the final optimisation, or another step not honouring
   `freezelist`) is untraced. It does not matter to eta, because R28's placement and reset are
   unconditional.
6. **Committed test inputs.** Slice 10's fixtures include three slice 05 run geometries copied from
   the probe scratch (the slice 08 precedent: copied from planning data, never from candidates). The
   red team may rule this differently.

## 3. Scope

**In:**
- R24–R34 in slices 10, 11, 12 and the widened 07;
- the mission SPEC amendments listed in §5 "Mission SPEC amendments".

**Out:**
- CREST for minima: `ConformerOptions.sampler` (its own `Sampler` alias in `conformers/options.py:95`)
  is not widened. TJ Q-R2's "fall back to CREST for all molecules" is a later release.
- CREST in T7's automatic fallback chain (TJ CREST Q1 A: opt-in only).
- CREST as the TS default.
- GFN2 CREST heavy reruns (TJ CREST Q3 A). `crest_method: gfn2` is built and tested offline only.
- Tier 1–4 CREST reruns (TJ CREST Q3 A); slice 06 is unchanged.
- Any change to slice 03's frozen-atom definition (TJ CREST Q2 A). The loose-pucker run is a
  diagnostic and changes no rule.
- `restrained_pairs` or any distance-restraint concept (Q8 B, not chosen).
- UMA inside CREST. It is not in v3.0.2.
- CREST's rolling `latest` build.
- pinned-bounds ETKDG anywhere (TJ CREST Q6 A).
- The Cu TS review page, which the advisor builds after slice 09.
- v0.11.0 (option C TS validation), which is unchanged.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-8 | As a plan author, I set `ensemble_options.sampler: crest` and get CREST-sourced TS samples, with frozen atoms held | `crest:<k>` sources; frozen atoms byte-equal to the seed in every sample; record says `sampler_used: crest` with version and binary sha256 | P0 |
| US-9 | As a plan author without the CREST binary, my CREST plan is refused before any engine call, with a hint naming the asset and its sha256 | `crest_binary_unavailable` (or `crest_version_mismatch`); no stage row written | P0 |
| US-10 | As a maintainer, rerunning a CREST plan gives the same ensemble | A second run hits the `ts_conformer_search` row and runs no subprocess; the records are byte-equal | P0 |
| US-11 | As TJ, I see per TS template the openconf and CREST members on UMA side by side, with ΔG‡, RMSD to the seed, the confirm/reject row and the selectivity change | One CREST block per template (Tier 5 × 4 + the Cu TS) on the Phase 3 page | P0 |
| US-12 | As TJ, I learn whether proline_N's loose-pucker start is a distinct UMA TS, without the frozen-atom rule changing | A reported row: located or not, gates, `same_chemistry`, face, heavy RMSD to the seed TS, ΔG‡ difference | P1 |
| US-13 | As a user, the tutorial shows how to provision and turn on CREST, what the reset does, and the measured result | Tutorial section and citations; the CREST block is shown with recorded results | P1 |
| US-14 | As a plan author, a failing CREST run stops that TS node with a clear reason and never silently switches sampler | `seed:crest_failed:<code>` / `seed:crest_unavailable`; not on ADR-0050's allow-list; no ETKDG/openconf fallback | P0 |

## 5. Technical Specifications

### Resolved trade-off log (continues the mission's T1–T21)

| # | Trade-off | Decision | Why |
|---|---|---|---|
| T22 | Where CREST plugs in | A third value of `TSSampler` (`core/selectivity_models.py:100`): `Literal["openconf","etkdg","crest"]`; `SamplerUsedName` (`:114`) gains `"crest"`. The default stays `"openconf"`. The minima `Sampler` alias (`conformers/options.py`) is untouched | TJ CREST Q1 A; the seam exists (PLAN §1) |
| T23 | Purity of the sampler module | The CREST subprocess and its cache live in the orchestrator, where the store is (`orchestrator/ts_ensemble.py:625`). `search_ts_samples` stays pure: under `crest` it receives the CREST conformer block as an argument and runs the shared tail. The I/O module is new: `conformers/crest_sampler.py` (writer, runner, parser, binary resolution); its pure parts are unit-tested without the binary | The existing pure/cached split (`_PreRelax` caches; the sampler does not) |
| T24 | Non-determinism | CREST at `-T 8` is not reproducible (38 vs 44 conformers, PM13). Its block is cached under the new `StageKind` `ts_conformer_search` with the new `EngineTag` `crest_subprocess`. A hit replays it, so the ensemble is reproducible from the store. Deleting the row may change the ensemble, and the record says the sample came from a cached search | Lead Q4 A |
| T25 | Cu TS wall | The Cu CREST plan sets `max_research: 4` (an existing key) unless PM15 projects a timeout within 3960 s at a larger value. Members beyond `max_research` are counted and reported, not searched. The lead may instead raise the ceiling for this one job | PM5's Cu sizing rule (timeout ≤ 3960 s); no new `crest_max_out` key |
| T26 | Freeze | `$fix` = slice 03's `frozen_atoms` exactly; `$metadyn` = the complement; `--subrmsd`. After CREST, every conformer is Kabsch-placed on the frozen atoms onto the seed, then the frozen atoms are reset to the seed exactly. Then the shared tail. Unconditional, also when drift is 0 | Lead Q5 A; PM13: drift 0.03 Å (organic), 0.11 Å (dma_O), 0.27 Å (Cu), rotated frame; 0/135 Cu conformers keep the seed graph raw, 135/135 after placement + reset |
| T27 | Failure policy | CREST is an explicit choice, so it never falls back. Binary missing/wrong version at bind: refuse the plan. At run time: the TS node stops with `seed:crest_unavailable` or `seed:crest_failed:<code>` (closed codes, R29). Neither joins ADR-0050's allow-list, so no template fall-through. Failures are never cached | TJ CREST Q1 A ("opt-in"); ADR-0082's "no silent fallback" spirit |
| T28 | Method | `crest_method: Literal["gfnff","gfn2"] = "gfnff"`. eta re-searches every start on the plan's engine, so CREST's method only proposes starts | TJ CREST Q4 A; PM13: same distinct-shape count at about 1/17 of the wall |
| T29 | Pin | Version from `crest --version` must be `3.0.2`, else `crest_version_mismatch`. The binary's sha256 is computed, recorded and keyed. The release asset sha256 `8e5bd18b…554d` is pinned in the provisioning hint and the licence inventory. As for xtb, a different build of 3.0.2 runs, and its own sha256 keys its own cache rows | TJ CREST Q5 A; ADR-0021 precedent (xtb keys the version from `--version`) |
| T30 | CREST energies | CREST's energies select and order its output only. eta never reports, windows, weights or thermo-uses them (as openconf's FF energies, M-2) | Same rule as openconf |

### Requirements

#### Slice 10 — CREST provisioning, options and cache (offline)

- **R24 Options (TJ CREST Q1 A, Q4 A; ADR-0081).** `TSEnsembleOptions` (`selectivity_models.py:196`)
  gains these keys:
  - `sampler: "crest"` as a value;
  - `crest_method: Literal["gfnff","gfn2"] = "gfnff"`;
  - `crest_threads: PositiveInt = 8`;
  - `crest_ewin_kcal_mol: PositiveFiniteFloat | None = None` (None = CREST's 6.0);
  - `crest_timeout_s: PositiveInt = 1800`.

  Each is a flat scalar, omitted from every dump at its default. The byte-equality test over every
  committed plan and fixture stays green, with no `plan_sha256` moving.
  - Validation codes:
    - `crest_option_without_crest`: a `crest_*` key not at its default without `sampler: crest`;
    - `openconf_option_with_crest`: an `openconf_*` key not at its default with `sampler: crest`,
      in the pattern of the existing `openconf_option_with_etkdg`.
  - `ts_crest_settings(options, metal)` is pure and mirrors `ts_openconf_settings`
    (`ts_sampler.py:413`). It gives the effective method, threads, ewin and timeout, and is
    unit-tested.
  - **T4 holds:** `sampler` never enters stage options; the pre-relax and P-RFO stage keys are
    unchanged. So a CREST start equal to an openconf start hits the same cache rows.
- **R25 The external binary (TJ CREST Q5 A; T29).** `conformers/crest_sampler.py` mirrors
  `engines/xtb_subprocess.resolve_binary` (`:51`).
  - **Binary resolution:** `binary=` → `$ETA_RXNCAT_CREST` → `crest` on `PATH`.
  - **`PROVISION_HINT`** names:
    - the asset `crest-gnu-12-ubuntu-latest.tar.xz` from the v3.0.2 release;
    - its sha256 `8e5bd18b06f99741ebd7bb71b3a996295f391b2f076aaeab739740f709e9554d`;
    - the install path `~/.local/share/eta-rxncat/crest/3.0.2/`.
  - **Identity:**
    - `parse_crest_version` reads `crest --version` (v3.0.2 prints "Version 3.0.2 … commit
      (af7eb99)"); anything but `3.0.2` is `crest_version_mismatch`;
    - the binary's sha256 is computed once per process and recorded. The probe's binary is
      `201db7940796c4af3652245ba7c8e1a4234767f4e19223772fbd83098d5f2142`.
  - **Run:**
    - `subprocess.run` without a shell, in a fresh temporary directory under `TMPDIR`;
    - argv `crest <seed.xyz> --gfnff|--gfn2 --cinp constr.inp --subrmsd --chrg <charge> --uhf
      <multiplicity−1> -T <threads> [--ewin <x>]`;
    - environment: `OMP_NUM_THREADS=<threads>`, `OMP_STACKSIZE=500M`, the child's stack limit raised
      as the probe did (the mechanism is tested), and `timeout = crest_timeout_s`.
  - **Input writer (the v3.0.2 parser bug, PM13):**
    - `$fix` / `atoms:` lists the frozen atoms 1-based and `$metadyn` / `atoms:` the mobile atoms,
      compressed to ranges;
    - **every `atoms:` line has at least two comma-separated items.** A single range like `8-13`
      crashes v3.0.2 at `parse_xtbinput.f90:719` ("Error allocating 2188448768777856 bytes", exit 1
      in 0 s), so `8-13` is written `8-12,13`;
    - unit tests cover a single range, a single atom and a contiguous whole-mobile list.
  - **Parser:** reads `crest_conformers.xyz` in CREST's order. The element sequence must equal the
    seed's, else `atom_order_changed`. CREST energies are kept as provenance only (T30).
  - **pytest marker `crest`:** deselected by default (added to `addopts` like `xtb`). Under
    `ETA_RXNCAT_ACCEPTANCE=1` a skip is a failure (`tests/conftest.py`). **The xtb trap is a rule:**
    an unset `ETA_RXNCAT_CREST` must not let a CREST E2E pass silently, and the proof shows the
    acceptance run failing without it.
  - **Licence:**
    - `docs/licence-inventory.md` gains one row, built from PLAN §3's table: CREST LGPL-3.0-or-later;
      tblite, gfnff, gfn0, lwoniom, dftd4 v3.4.0 and s-dftd3 v0.7.0 LGPL-3.0; toml-f MIT/Apache-2.0;
      mctc-lib v0.3.1 and multicharge v0.2.0 Apache-2.0; OpenBLAS BSD-3-Clause; no MKL.
    - The slice reads the two runtime licences the probe could not reach, at their source: GCC 12.3
      runtime (libgfortran, libgomp: GPL-3.0 with the GCC Runtime Library Exception) and glibc
      (LGPL-2.1-or-later). It quotes the relevant text in the proof.
    - If either restricts running the binary as a separate process: stop-and-report.
  - `tools/licence_gate.py` is unaffected: CREST is not a Python dependency. `tests/unit/test_package.py`
    asserts nothing in `src/` imports or vendors CREST code.
- **R26 Cache (lead Q4 A; T24; lore item 11).** `StageKind` (`core/models.py:16`) gains
  `"ts_conformer_search"`; `EngineTag` (`:21`) gains `"crest_subprocess"`. The latter is a sampler,
  not an energy engine. It is never borrowed from `xtb_subprocess`, because it would collide with
  xtb's rows.
  - **Key:** `build_stage_key(seed_final, StageConfig(kind="ts_conformer_search",
    engine="crest_subprocess", method=crest_method, frozen_atom_indices=<frozen, ascending>,
    options={effective ewin, threads, "crest.binary_sha256", "crest.cinp_sha256"}),
    EngineIdentity(name="crest_subprocess", version="crest 3.0.2"))`.
    - `seed_final` is the located seed, itself a cached, deterministic product.
    - The geometry payload already carries charge and multiplicity.
  - **Payload:**
    - the conformer block (coordinates in eta's atom order, CREST's order, CREST energies as
      provenance);
    - the `--cinp` text and argv;
    - wall time, `n_crest_conformers` and the stdout tail.
  - **Replay:** a hit runs no subprocess. The binary must still resolve, because its sha256 is in the
    key. A run that fails (R29) writes no row.
  - **Tests** use a **fake binary** (a script that writes a recorded `crest_conformers.xyz`, honours
    `--version`, and can be told to exit non-zero, time out or emit a wrong element order). They
    show: a miss runs once and stores; a second call hits without running; a changed frozen set,
    method, ewin, threads or binary sha misses; a failure stores nothing.
- **Fixtures (copied from the probe scratch, never from candidates).** They go into
  `tests/data/crest/`, with a `SOURCES.md` that names CREST 3.0.2 (commit `af7eb99`), the argv, the
  frozen list and each file's sha256.

  | File | sha256 | Bytes |
  |---|---|---|
  | proline_N GFN-FF A `crest_conformers.xyz` | `eb12b91802122da2…` | 92 378 |
  | Cu TS GFN-FF `crest_conformers.xyz` | `cb14c5447e1054d6…` | 837 135 |
  | loose proline_N `crest_conformers.xyz` | `641a85b51a1aa7ea…` | 87 516 |

  The three seeds are slice 05 run outputs, copied read-only by the probe from the builder's scratch:
  proline_N UMA `639e2605…caac`, dma_O UMA `72777bde…f589`, Cu TS GFN2 `4ec7f3dc…bbc2`. The full
  digests are in the probe scratch; the slice records them in full.

  - A real-binary E2E (marker `crest`, CPU, about 16 s) runs eta's CREST stage on the proline_N seed
    and checks the bullets below. It counts only: exact counts are not pinned (T24).
    - CREST exits 0;
    - `$fix` is honoured as R28 measures it;
    - ≥ 1 conformer is returned.

#### Slice 11 — CREST wiring (offline)

- **R27 The `crest` branch (T22, T23).** In `run_ts_ensemble_detailed`
  (`orchestrator/ts_ensemble.py:625`), under `sampler: crest`:
  1. A store-aware `_CrestSearch` (beside `_PreRelax`) gets the conformer block for `seed_final` and
     the frozen set, from the cache or by running CREST (R26).
  2. It passes the block to `search_ts_samples`, which runs the shared tail unchanged.
  3. The shared tail is: frozen reset, eta pre-dedup (`min_rmsds` over automorphisms, 0.125 Å;
     heavy-atom and H-suppressed for metal inputs, T10), face per sample, and `TSSample` list.
  4. Samples are named `crest:<k>` (k = CREST's order index).

  Everything after is unchanged: `max_research`, clash, `_PreRelax`, P-RFO, gates, `same_chemistry`
  (ADR-0085), face check (ADR-0042), merge (ADR-0044), window and weights.
  - Organic and metal seeds both run. CREST reads only XYZ, charge and multiplicity, so C-1's
    per-ligand build is not used.
  - The ETKDG candidates and openconf calls are not made under `crest`. A unit test shows a CREST
    ensemble has no `openconf:`, `perturb:` or `fragment_embed:` source.
- **R28 Placement and reset (lead Q5 A; T26).** For each CREST conformer, in this order:
  1. Kabsch-fit on the frozen atoms onto the seed (proper rotation + translation; `_kabsch` at
     `ts_sampler.py:371`) and apply the fit to all atoms.
  2. Record `crest_frozen_drift_angstrom`, the frozen-atom RMSD after the fit, before the reset.
  3. Reset the frozen atoms to the seed exactly.

  It is unconditional.
  - **Tests (replaying the slice 10 fixtures through the fake binary):**
    - proline_N: frozen atoms byte-equal to the seed in every sample; faces equal the seed's.
    - **Cu TS:** 135/135 conformers have the seed's `perceive_bonds` graph and face after placement
      and reset. Without the placement or without the reset, the test shows the raw failure (0/135
      keep the graph). This is a mutation pin.
    - The recorded drift's maximum is reported in the proof. PM13 measured 0.27 Å.
- **R29 Records and outcomes (T27).**
  - `TSEnsembleResult` gains these fields, each omitted when None:
    - `sampler_used: "crest"`;
    - `crest_version`, `crest_binary_sha256`, `crest_method`;
    - `n_crest_conformers` (CREST's raw count) and `crest_wall_s` (the original run's wall, also on a
      cache hit);
    - `crest_cache_hit: bool`;
    - `crest_frozen_drift_max_angstrom`.
  - The scheduler record, RunData v1 (additive, ADR-0049) and the bundle's TS table carry them. The
    `eta-rxncat summary` `samplers` table already prints `sampler_used` and gains nothing.
  - **Bind-time refusal (US-9).** When any TS binding's effective options say `sampler: crest`, the
    run resolves the CREST binary and its version before the first engine call. On failure it
    raises `PlanBindingError` with `crest_binary_unavailable` (the message carries
    `PROVISION_HINT`) or `crest_version_mismatch`, and writes nothing. The builder names the call
    site (§2 item 4).
  - **Run-time outcomes (closed):**
    - `seed:crest_unavailable` (binary gone or changed mid-run);
    - `seed:crest_failed:<code>`, with `<code>` ∈ {`exit_<n>`, `timeout`, `no_output`, `parse`,
      `atom_order_changed`}.
  - Neither is on ADR-0050's allow-list. A test asserts `falls_through(...)` (`ts_fallback.py:83`) is False for each, and
    that no openconf or ETKDG candidates are produced.
  - `dedup_capped` (slice 03) applies to CREST samples at the shared pre-dedup unchanged.
  - **Review:**
    - `ts_review` (R13b) rows and the bundle show `crest:<k>` sources;
    - the five-tier `tier_delta` step needs no change;
    - a `crest_vs_openconf` step (CPU only, no engine) reads two runs' records and writes
      `crest_vs_openconf.json` per TS template. It holds: members by origin, ΔG‡ per member, heavy-atom
      RMSD of each member to the seed, `identity_rule`, the Boltzmann-weighted selectivity of each run,
      and the change. It is tested offline on fake-engine records. Slice 12 runs it.

#### Slice 12 — CREST heavy runs on UMA (SR-2)

- **R30 Reruns (TJ CREST Q3 A).** Run order:
  - **Step 0 (offline, then commit):** two new plan files. No committed plan changes, so no existing
    `plan_sha256` moves.
    - `tests/e2e/data/e2e9/t5.crest.uma.plan.yaml` is the committed `t5.uma.plan.yaml` plus
      `ensemble_options.sampler: crest`.
    - `tests/e2e/data/openconf_cu/cu_ts.crest.uma.plan.yaml` is the committed `cu_ts.uma.plan.yaml`
      plus `sampler: crest`, the `openconf_*` keys removed (R24), and `max_research` per T25.
    - Their new sha256s are recorded.
  - **PM15 (CPU, through the FIFO, `--ram-mb 4096`):**
    - run eta's CREST stage on each located UMA seed (Tier 5's four TS templates from slice 05; the
      Cu TS from slice 09's UMA run);
    - count eta-distinct starts;
    - project each heavy job's wall as seed + min(distinct, `max_research`) × the per-sample wall from
      slice 05/09's records, and set timeout = 2 × projected;
    - the lead confirms the timeouts before the first heavy job.

    PM15's CREST rows are scratch and do not seed the heavy run's store.
  - **Heavy jobs:** (1) Tier 5 UMA with CREST; (2) the Cu TS UMA with CREST; (3) R31.
    - Each runs `ts_review` (R13b) and `crest_vs_openconf` (R29) against slice 05's Tier 5 UMA record
      and slice 09's Cu UMA record, taken from those slices' scratch outputs or proofs, never from
      candidates.
    - UMA runs on `device: cuda` with no `--gpu` flag (M-e). `crest_threads` 8 is the job's CPU share.
    - A cap kill or timeout is stop-and-report.
  - **Gated:**
    - every CREST sample's frozen atoms are byte-equal to the seed after the reset, and its face is
      the seed's;
    - each TS gate is unchanged from v0.10.0 (a pass that becomes a fail is a finding, never tuned);
    - the Cu CREST run re-locates its seed (as slice 09's did).
  - **Reported, never gated:**
    - CREST raw counts, eta-distinct starts, members by origin;
    - new distinct members after P-RFO (the number may be 0);
    - walls, cache hit or miss, maximum frozen drift.
  - **Candidates:** seats are denied on `tests/candidate_outputs/`.
    - Runs go to scratch. The hand-back gives the operator copy commands, a sha256 MANIFEST and a
      commit message (slice 05/09's route).
    - The builder verifies the operator's commit by sha256.
    - `ACCEPTANCE_RESULT.json` gains rows `crest_t5_uma`, `crest_cu_ts_uma` and
      `crest_loose_pucker_diagnostic` (reported), written by `acceptance_record_v0100.py`
      fail-closed. No other row changes.
- **R31 Loose-pucker diagnostic (TJ CREST Q2 A; reported only).** A script
  `tests/e2e/loose_pucker_diagnostic.py` runs as one SR-2 UMA job, in this order:
  1. **Seed.** Take proline_N `N_Anti_12`'s located UMA seed from job (1)'s run.
  2. **CREST.** Run eta's CREST stage (GFN-FF) with frozen = the forming-bond atoms ∪ the face
     closure only (R2 parts 1-without-core and 2; probe indices 7–12, 0-based), cached under its own
     key.
  3. **Place.** Kabsch-place and reset on that set (R28).
  4. **Select.** Run eta pre-dedup, then take the distinct start with the largest heavy-atom RMSD to
     the seed. It must be in the other pyrrolidine pucker by the sign pattern of the three ring
     torsions the probe used (seed +2/+23/−39°, other pucker +20/−22/+16°). If no start is in the
     other pucker: report "not reproduced" and stop. That outcome is not a failure of the slice.
  5. **Search.** Pre-relax with that loose set frozen, then the plan's UMA P-RFO and the unchanged TS
     gates.
  6. **Report.** Located or not; gate results; `same_chemistry` vs the seed TS; face; heavy-atom
     RMSD to the seed TS; the ring torsions; the H4···O11 distance; ΔG‡ difference to the seed TS
     (Grimme 2012 cited).

  - It is reported on the Phase 3 page and in the acceptance row. It never enters the Tier 5
    ensemble, the selectivity, or any gate. It changes no frozen-atom rule (ADR-0078 untouched).
  - The selection is unit-tested offline on the loose fixture (`641a85b5…`), which gives 5 distinct
    starts, 2 of them in the other pucker, the largest at 0.51 Å heavy-atom.
- **R32 Phase 3 CREST blocks (lead Q9 A).** Slice 12's Phase 3 part has one block per TS template
  (proline_N, dma_O, dma_N, dma_N14, Cu TS). Each block shows:
  - openconf members vs CREST members on UMA;
  - each member's ΔG‡ and RMSD to the seed;
  - its `ts_review` line (T16) with an empty TJ verdict;
  - the Boltzmann-weighted selectivity change;
  - the CREST raw and distinct counts.

  The R31 row sits under proline_N's block. Slice 12 derives the part from its own scratch outputs
  before the candidates commit (SR-3). The slice that writes the Phase 3 row (06) takes it from slice
  12's proof, as it does for slice 05.

#### Slice 07 — widened (tutorial, docs, verdict)

- **R33 Citations and records.**
  - **Citations:** CREST as software (github.com/crest-lab/crest, v3.0.2, commit `af7eb99`,
    LGPL-3.0-or-later), and two papers, both verified on Crossref 2026-12-04 by the architect and
    re-verified by the slice before commit:
    - Pracht, P.; Bohle, F.; Grimme, S. *Phys. Chem. Chem. Phys.* **2020**, *22*, 7169–7192, DOI
      `10.1039/C9CP06869D`;
    - Pracht, P.; Grimme, S.; Bannwarth, C.; Bohle, F.; Ehlert, S.; Feldmann, G.; Gorges, J.;
      Müller, M.; Neudecker, T.; Plett, C.; Spicher, S.; Steinbach, P.; Wesołowski, P. A.; Zeller,
      F. *J. Chem. Phys.* **2024**, *160*, 114110, DOI `10.1063/5.0197592`. The binary prints this
      one as its primary citation.

    Both go in README `### References` and are re-cited in the tutorial and the CREST E2E docs
    (SR-6). GFN-FF and GFN2-xTB are cited only if the tutorial names them as methods, with DOIs
    verified first.
  - **Pinned-bounds (TJ CREST Q6 A):** recorded as dropped, from v0.10.0 and from the v0.10.2 slot,
    in the CHANGELOG notes and DISCREPANCIES (DV-05). R17's "not handled → TJ row asks where" branch
    is closed by that answer.
- **R34 Tutorial, CHANGELOG, README.**
  - **Tutorial:** `docs/tutorials/openconf-conformers.md` gains a CREST section covering:
    - provisioning (asset, sha256, `ETA_RXNCAT_CREST`);
    - `sampler: crest` and its keys;
    - why the cache exists;
    - the approximate freeze, and that eta places and resets every conformer;
    - slice 12's measured result, and the loose-pucker finding with TJ's decision to keep his
      frozen-atom definition.

    Its CREST block is shown with slice 12's recorded result and marked as not run by the tutorial
    E2E (like the Cu minimum; UMA-only).
  - **CHANGELOG `Added`:** CREST as an opt-in TS sampler. It is not Breaking: the default is
    unchanged (TJ CREST Q1 A).
  - **README:** the features list gains the opt-in sampler.
  - **README roadmap:** R21's "**v0.12.0**, CREST as a future fallback release" line becomes "CREST
    opt-in TS sampler in v0.10.0; CREST as a general fallback for all molecules (TJ Q-R2) in a later
    release". v0.11.0 is unchanged.
  - Prose may be drafted while slice 12 runs.

### Contracts (added to the mission's list)

- **`TSEnsembleOptions` keys:** `sampler ∈ {openconf, etkdg, crest}`; `crest_method ∈ {gfnff,
  gfn2}`; `crest_threads`, `crest_ewin_kcal_mol`, `crest_timeout_s`. All are omitted at defaults.
- **Record fields:** `sampler_used` gains `crest`; `crest_version`, `crest_binary_sha256`,
  `crest_method`, `n_crest_conformers`, `crest_wall_s`, `crest_cache_hit`,
  `crest_frozen_drift_max_angstrom`.
- **Core literals:** `StageKind` gains `ts_conformer_search`; `EngineTag` gains `crest_subprocess`.
- **Codes:**
  - plan bind: `crest_binary_unavailable`, `crest_version_mismatch`;
  - validation: `crest_option_without_crest`, `openconf_option_with_crest`;
  - outcomes: `seed:crest_unavailable`, `seed:crest_failed:{exit_<n>|timeout|no_output|parse|atom_order_changed}`.
- **Sample source:** `crest:<k>`.
- **Environment:** `ETA_RXNCAT_CREST`; pytest marker `crest`.

### Measurements

| Id | Question | Where | Status |
|---|---|---|---|
| PM13 | Probe P0: CREST v3.0.2 on UMA proline_N, UMA dma_O and the GFN2 Cu TS under slice 03's frozen atoms; distinct starts; freeze drift; parser bug; run-to-run; GFN-FF vs GFN2; diagnostic arms (ewin 15; loose) | architect, 2026-12-04, CPU through the host FIFO, `--ram-mb 4096`, `-T 8`; every job exit 0 except one diagnostic arm that crashed on the parser bug and was rerun | **done** (PLAN §6): the numbers in §1 and T24/T26 |
| PM14 | Probe P0a: pinned-bounds ETKDG on the UMA proline_N seed | architect, 2026-12-04, CPU | **done**: 10/10 embedded (coordMap anchor 0/10), 4/10 keep the bond graph after reset, 3 distinct. TJ CREST Q6 A dropped pinned-bounds |
| PM15 | eta-distinct CREST starts on each located UMA seed (Tier 5 × 4, Cu) → heavy timeouts | slice 12 step 0, CPU | open; the lead confirms the timeouts |

### Blast radius (measured: `hyper_ledger.py impact --files` at `8e2aa4c`, read-only)

- **Files:** `conformers/ts_sampler.py`, `core/{selectivity_models,models}.py`,
  `orchestrator/{ts_ensemble,run_plan}.py`, `review/run_data.py`, plus the new
  `conformers/crest_sampler.py`.
- **Nodes touched:** conformers, core, review, scheduler, selectivity.
- **Blast radius adds:** cli, energetic_span, engines, enumerator, integration, mapping,
  openconf_sampler, optimize, reporting, species_runner, store, thermo, topology_audit.
- **New planned node:** `eta_rxncat_crest_sampler` (slice 10). No unmapped file.
- **`EngineTag` and `StageKind`** are frozen literals shared by the store. Their widening is additive,
  and the slice shows every committed record still loads.

### Execution checklist (proposed; resolve compiles)

| Slice | Name | Heavy | Depends on | TJ / lead needed |
|---|---|---|---|---|
| 10 | crest-provisioning-options-cache | no | 03, 09 committed (09 audited or in audit) | stop-and-report on the runtime licences (R25) |
| 11 | crest-wiring | no | 10 | — |
| 12 | heavy-crest-t5-cu | **yes** (after step 0's offline commit) | 11; slice 05's and 09's UMA records | the lead confirms PM15's timeouts; T25's Cu ceiling; the operator commits candidates |
| 06 | heavy-t1-t4-reruns-phase3 (unchanged) | yes | 05, 09, **12**'s runs done (for the Phase 3 row) | writes the Phase 3 row, including slice 12's part |
| 07 | tutorial-docs-verdict (widened) | no | 06 + TJ's Phase 3 | Phase 3 |

**Critical path:** 01 → 02 → 03 → 08 → 04 → 05 → 09 → **10 → 11 → 12** → 06 → TJ Phase 3 → 07.

**Alternative for the lead:** run 06 before 10. 06 needs nothing from CREST, and the host line is
free while 10/11 are offline. Then 12 appends its CREST part to the Phase 3 row instead of 06 taking
it from 12's proof. Either order keeps one builder and one slice at a time.

**Host time added** (RESHAPE, rough):
- CREST itself: < 0.1 h;
- Tier 5 UMA with CREST: about 1–1.5 h, which PM15 replaces with a measurement;
- Cu TS UMA with CREST: about 0.6–1 h;
- loose diagnostic: < 0.1 h;
- offline suites and audits for 10/11/12: about 1.5 h.

Total: about 3.5–4.5 h of host line, besides slice 06 as compiled. Slice 09's Cu runs are no longer
counted here; they are in slice 09.

### Slice rules

SR-1…SR-7 apply unchanged to slices 10–12. Two additions:
- **SR-2 (heavy) gains CREST:** `ETA_RXNCAT_CREST` set in every CREST job, as `ETA_RXNCAT_XTB` is,
  and `crest_threads` ≤ 8.
- **SR-5:** the "no new dependency beyond openconf" rule stays true. CREST is an external program,
  not a Python dependency.

### Mission SPEC amendments for resolve's replan

- **Frontmatter `intent`:** add "an opt-in CREST TS sampler".
- **TJ decisions table:** rows for Placement-CREST and CREST Q1–Q6, plus TJ's Cu page note.
- **Lead rulings table:** Q4, Q5 and Q9.
- **§3 In:** R24–R34 and slices 10–12.
- **§3 Out:**
  - "CREST (v0.12.0) … slices 10–12 (numbers proposed)" becomes this amendment's Out list (§3
    here);
  - "the pinned-bounds code, which R17 decides" becomes "pinned-bounds (dropped, TJ CREST Q6 A)".
- **R17:** the "Not handled → a TJ row asks where (default: the v0.10.2 slot)" sentence is closed by
  TJ CREST Q6 A.
- **R21:** the roadmap line is rewritten per R34.
- **§5 Conflicts:**
  - "Pinned-bounds: decided by R17" becomes "dropped (TJ CREST Q6 A); the v0.10.2 slot is empty";
  - "CREST: … v0.12.0 … roadmap line only" becomes "CREST opt-in here (slices 10–12); the general
    fallback stays a later release".
  - The v0.10.2 precompile drafts that hold a pinned-bounds slot need the lead's edit, outside this
    mission.
- **Measurements:** PM13–PM15.
- **Contracts and Dependencies:** "External program: CREST 3.0.2 (LGPL-3.0, user-provisioned, opt-in)".
- **Polish list:** report the v3.0.2 single-range parser crash and the approximate `$fix` upstream to
  crest-lab/crest, with PM13's numbers. TJ decides whether and when.

### PROPOSED lore (registered at compile; TJ approves with `/hyper-lore-approve`)

10. **CREST 3.0.2 accepted as a user-downloaded subprocess TS sampler; opt-in; never a fallback**
    (TJ CREST Q1 A, Q4 A, Q5 A). This is the ADR-0021 posture: LGPL parts, never vendored or linked,
    file I/O in a fresh directory. The version must be 3.0.2 and the binary sha256 is recorded. GFN-FF
    is the default with GFN2 keyed. Every conformer is Kabsch-placed and frozen-reset, because v3.0.2's
    `$fix` is approximate. Failures stop the TS node and never fall back or fall through. Proposed id
    **ADR-0087**.
11. **CREST TS search is cached as a `ts_conformer_search` stage (amends ADR-0080 for `sampler: crest`
    only)** (lead Q4 A). The key and payload are as in R26. openconf and ETKDG sampling stay uncached.
    A deleted row may change the ensemble, and the record says the samples came from a cached search.
    It adds `crest_subprocess` to the frozen `EngineTag` list as a sampler tag. Proposed id
    **ADR-0088**.

### Dependencies

- **Runtime:** unchanged (no Python dependency added).
- **External programs:** xtb 6.8.0 (ADR-0021, unchanged) and **CREST 3.0.2** (opt-in, LGPL-3.0,
  user-provisioned; asset sha256 `8e5bd18b…554d`).
- **Engines:** unchanged (`uma_direct` for the reruns).

## 6. Negative Constraints

- **DO NOT** make CREST the TS default, add it to T7's fallback chain, or widen the minima `Sampler`
  (TJ CREST Q1 A).
- **DO NOT** fall back from a failed CREST run to openconf or ETKDG, or add any CREST code to
  ADR-0050's allow-list.
- **DO NOT** skip the Kabsch placement or the frozen reset for any CREST conformer, even when the
  drift is 0 (lead Q5 A).
- **DO NOT** write a `--cinp` `atoms:` line with a single item.
- **DO NOT** report, window, weight or thermo-use CREST energies.
- **DO NOT** change slice 03's frozen-atom definition, `constrained_core` of any template, or any TS
  gate. The loose-pucker run is a reported diagnostic only (TJ CREST Q2 A).
- **DO NOT** run GFN2 CREST heavy jobs or Tier 1–4 CREST reruns (TJ CREST Q3 A).
- **DO NOT** vendor, link, import or redistribute CREST or any part of its binary. **DO NOT** track
  CREST's `latest` build.
- **DO NOT** let a CREST E2E pass with `ETA_RXNCAT_CREST` unset.
- **DO NOT** cache a failed CREST run. **DO NOT** borrow the `xtb_subprocess` engine tag.
- **DO NOT** build pinned-bounds ETKDG (TJ CREST Q6 A).
- **DO NOT** edit committed plan files (new `*.crest.*.plan.yaml` files only), touch slices 01–05,
  08 or 09's files, or read `spec/archive/` or `tests/candidate_outputs/`. Never open Eta_Scripts or
  nMap.
- **No heavy work outside SR-2. No `--gpu` flag.**

## 7. Risks & Mitigation

| Risk | Mitigation |
|---|---|
| CREST adds no distinct UMA member on the organic TSs (probe: 0 at 0.25 Å heavy) | Expected and reported, never gated; the page shows it beside openconf (US-11) |
| The Cu CREST job overruns the 3960 s ceiling | T25 (`max_research: 4`) or a lead ruling; PM15 measures first; a timeout is stop-and-report |
| A different CREST build or version changes results | Version guard; the binary sha256 keys the cache and is recorded |
| A deleted store row gives a different ensemble | Recorded as cached-search provenance (ADR-0088); the candidates are the record |
| The freeze drifts more on another system | Placement + reset are unconditional; drift is recorded per ensemble |
| A borderline bond flips in the raw output (Cu H79–C81 at 1.520 Å vs the 1.52 Å cutoff) | Placement + reset restore the seed's frozen geometry; the shared tail's checks are unchanged |
| The runtime licences restrict use | Read in slice 10; stop-and-report |
| The loose start does not reproduce (CREST is stochastic) | Reported "not reproduced"; not a slice failure; the probe fixture still tests the selection |
| CREST's MTD gets stuck at large size (88 mobile atoms) | `crest_timeout_s`; `seed:crest_failed:timeout` |
| Host-line contention with slice 06 | One builder, one slice; the order is the lead's (checklist) |

## 8. Success Metrics

| Goal | Done when |
|---|---|
| G7 | Byte-equality test green with the new keys; validation codes tested; writer test (≥ 2 items) green; fake-binary cache tests green (miss/hit/key changes/no failure row); licence-inventory row with both runtime licences read; the real-binary `crest` E2E green, and failing under acceptance without `ETA_RXNCAT_CREST` |
| G8 | Cu fixture replay: 135/135 seed graph and face after placement + reset, with mutation pins for each step; no non-CREST source under `crest`; outcome codes tested and off the allow-list; the bind refusal tested; `crest_vs_openconf` offline test green |
| G9 | PM15 recorded and the timeouts confirmed; Tier 5 and Cu CREST UMA runs exit 0 with the gates as R30; R31 reported; `ACCEPTANCE_RESULT.json` rows `crest_t5_uma`, `crest_cu_ts_uma`, `crest_loose_pucker_diagnostic`; the operator's candidate commit verified by sha256; the Phase 3 CREST blocks in the slice's proof |
| G10 | README References carry both Pracht DOIs (Crossref re-verified); tutorial CREST section; CHANGELOG Added; roadmap line rewritten; pinned-bounds recorded as dropped (DV-05); `tests/unit/test_references.py` green |
