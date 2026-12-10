---
slice: OPR.0.10.5.3
candidate_sha: 680fd26ea7aaade480e7040314f54267a35af040
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: UMA E2E 1 passed (peak 4326100 kB), ts
  -439.2 cm-1, G-E 0.929/0.805 pass, K1+K2 14.202 (+0.592) pass; GFN2 ts refused
  face_undetermined (R-12, saddle -432.0); suites extras 5820p/1s, no-extras
  5817p/4s exit 0"
---

# Builder evidence: OPR.0.10.5.3, the charged S_N2 E2E (Cl⁻ + CH₃Cl), gated against Parthiban 2001

Builder evidence only; the verdict is the auditor's. Start `b61badab9862686640c78bc64e1b55321c0832d0`. The replan
commit `662d3b1` (resolve; mission R-12, lead ruling 12-10 12:05Z, option A) sits inside Start..HEAD and is not
builder work. Candidates commit `30d2fec` (candidates only). `<scratch>` is the builder's scratch directory.
Two occupants: the first built tasks 1–4 and checkpointed; the successor ran the jobs and everything after.

Benchmark: Parthiban, S.; de Oliveira, G.; Martin, J. M. L. J. Phys. Chem. A 2001, 105, 895–904, DOI
10.1021/jp0031000 (Table 4, Cl, W1′, 13.61 kcal/mol). Every ΔG is quasi-RRHO: Grimme, Chem. Eur. J. 2012, 18,
9955, DOI 10.1002/chem.201200497. Atom indices are 0-based, AddHs order Cl0, C1, Cl2, H3–H5.

## 1. Seeds, case, pins

| File | sha256 |
|---|---|
| `seeds.py` | `82766ce736fae8a5c483ccad6e4577b9a90676b7e5c0b21e8d0cf2e60758a0ec` |
| `xyz/cpx.xyz` | `e7a87f5ca1240727a0e7b791af5c022c616bdab7c26de4e918a4cbc38d35b30b` |
| `xyz/ts.xyz` | `ff373a90fa20e9c82576aec41ae3157fdddbf8c017949fa69d69f12c19752ec3` |
| `measurements/PMC1.json` | `6dad42eddb8c7c8b28f24084d8942051f3cf9468de72dd48f9e835589597c205` |
| `plans/uma.plan.yaml` | `af757f5fb8f42fc21d49fae389f2c234a85a6f6826f2a8aaeccda6f550101073` |
| `plans/gfn2.plan.yaml` | `02a3d0a92942dd07fd1ac108bb9d771c281523ed7a45d525734509d689c37c67` |
| `case.yaml` | `112d4f1340af2f171e849f87d42275e3262b8893353cb73ade86cb54fc607ff4` |

- Construction check: `uv run --no-sync python <case>/seeds.py --check` exit 0; seed coordinates byte-equal to
  PM-C1's `seed_cpx` / `seed_ts` (first occupant, `tail -n +3` diff); tests `test_the_seed_script_reproduces_the_
  committed_files`, `test_the_cpx_seed_is_the_recorded_construction`, `test_the_ts_seed_is_the_recorded_construction`.
- `uv run --no-sync eta-rxncat case check <case>/case.yaml`: `OK`, exit 0.
- Plan pins: entries added to `tests/unit/casestudy/test_case_dump_pins.py` and `tests/unit/test_dump_stability.py`
  (additions only). Plan digests uma `c215aaaa78407ba8`, gfn2 `328534c33331cef1`.
- Transcription: quote "Cl W1′ 10.54 3.07 13.61", sha256_a == sha256_b `bca70c99…`; Crossref check of
  10.1021/jp0031000: title, authors, volume, pages match; no licence listed.

## 2. Runs (requirement 2)

Each: `hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb <N> -- bash <slot.sh>`; no `--gpu`; the
host check runs first and blocking inside the slot (exit 3 refuses); `ETA_RXNCAT_XTB` set; one attempt each.

| Job | N | Times (UTC) | job exit | Wall | Peak RSS |
|---|---|---|---|---|---|
| `eta-0105-03-uma` | 7168 | 12:00:18–12:00:54 (queued behind another rig's job from 11:36) | 0 | 0:35.64 | 4,326,100 kB |
| `eta-0105-03-gfn2` | 4096 | 12:02:00–12:02:03 | 0 | 0:03.52 | 155,540 kB |

- UMA slot: `timeout 900 uv run --no-sync pytest -m e2e -p no:cacheprovider "tests/e2e/test_case_studies.py::
  test_the_case_tutorial[sn2-cl-identity-parthiban2001]" --basetemp <scratch>/runs/uma/basetemp --junitxml ... -rA`
  under `/usr/bin/time -v`: 1 passed in 34.66 s.
- GFN2 slot: `systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0` over a driver: `run` exit 0 (2.9 s),
  `summary` exit 0 (0.3 s), `case compare` with both summaries exit 0 (0.3 s).
- The first occupant's UMA submission waited on the lock and did not survive the relaunch (no process, no exit
  line); it was resubmitted once with the same command. That is not a re-run for a number: it never ran.
- Neither run reached `ts_fallback`'s grafted path: each `ts` unit's `fallback` record lists one attempt (template
  t1, rank 1); UMA `chosen`, source `seed`; GFN2 `fell_through` (below).

## 3. Start → end records (before the junit and the comparison)

`case_ts_review.py` on a copy of each store (originals' sha256 unchanged: UMA `95c8367a…`, GFN2 `271021fe…`), exit
0 both. Records by `<scratch>/record.py` (frequencies from eta's `normal_modes` on the stored Hessian) at
12:01:49Z (UMA) and 12:02:11Z (GFN2).

**Disclosure.** At ~12:01Z, a structure dump of the UMA `scheduler_run.json` printed the two nodes'
`e_hartree_by_level` / `g_hartree_by_level` values (the filter missed the `uma` key). That was before the record was
written. The record's values are geometric and independent of them; the gate value comes from the comparison.

| Node | Engine | Status | Imag | ν (cm⁻¹) | C–Cl (Å) | Angle | Perceived graph start → end |
|---|---|---|---|---|---|---|---|
| cpx | UMA | computed | 0 | lowest 67.8 | 1.8176 / 3.1783 | Cl0–C1···Cl2 179.19°, H–C–Cl0 108.5–108.6° | [(0,1),(1,3),(1,4),(1,5)] unchanged |
| ts | UMA | computed | 1 | −439.2 | 2.3204 / 2.3204 | 180.00°, H–C–Cl 90.0° | [(1,3),(1,4),(1,5)] unchanged |
| cpx | GFN2 | computed | 0 | lowest 77.7 | 1.7724 / 2.9468 | 180.00°, H–C–Cl0 108.84° | [(0,1),(1,3),(1,4),(1,5)] unchanged |
| ts | GFN2 | **failed** `all_templates_failed` | 1 (saddle) | −432.0 | 2.2111 / 2.2111 | 180.00°, H–C–Cl 90.0° | [(1,3),(1,4),(1,5)] → [(0,1),(1,2),(1,3),(1,4),(1,5)] |

- UMA ts: G-E signed overlap 0.929 (≥ 0.85), per-bond scores 0.805 / 0.805 (≥ 0.70), noise band 0.02,
  `passed_bool` true; P-RFO-basis signed overlap 0.995; max non-reaction signed overlap 0.003. A2 (identity rule
  `exact`): status `ok`; start-vs-end audit: no changes, 3 → 3 bonds. Matches PM-C1 (−439 cm⁻¹, 2.320 Å,
  0.929 / 0.805).
- **GFN2 ts (R-12, the accepted finding).** Refusal record: `seed:face_undetermined`, attempt t1 rank 1
  `fell_through`, stop `all_templates_failed`. The saddle is PM-C1's (−432.0 cm⁻¹, 2.211 Å). Both C–Cl
  (2.2111 Å) are under the 2.23 Å cutoff, so the perceived graph gains (0,1) and (1,2); the face descriptor takes
  Cl0 as C1's first "other", the collinear Cl0–C1–Cl2 gives volume 0, and the descriptor raises (`ts_ensemble.py`
  seed path, after the identity and member gates). The saddle's xyz and mode (`<scratch>/phase3/gfn2/`, sha256
  `18001888…` / `b5ca250a…`) go on the Phase 3 page. Along the mode (±0.1 Å at the largest-moving atom),
  Cl0–C1 and C1–Cl2 move ∓0.117 Å in antiphase (UMA: the same, ±0.117 Å).

## 4. The gate (requirement 3)

| Row | Engine | ΔE‡_cent (cpx → ts, `energy: e`) | vs 13.61 | Gate | Verdict |
|---|---|---|---|---|---|
| K1 | UMA | 14.202 kcal/mol | +0.592 | sign | pass |
| K2 | UMA | 14.202 kcal/mol | +0.592 | window [10.61, 16.61] | pass |
| K1g | GFN2 | — | — | none (report-only) | **missing** (`quantity_missing` in the GFN2 comparison; `plan_run_missing` in the UMA one): the refused GFN2 ts |

The junit (1 test, 0 failures) was opened after the record.

## 5. Candidates, record, tutorial test

- `30d2fec`: 38 files, all under `tests/candidate_outputs/v0.10.5/`; committed alone; nothing promoted; not read
  back. Assembled by `<scratch>/assemble_cand.py` (layout of v0.10.4 slice 06), the one edit being junit's
  `hostname` → `&lt;host&gt;`; no file names the home path. Per-file sha256: `<scratch>/cand-sha256.txt` (the
  install pass printed the same 37 sha256s).
- Bundle: `sha256sum -c MANIFEST.sha256` on the scratch bundle, 7 files OK.
- `uv run --no-sync python tests/e2e/acceptance_record_case.py --case sn2-cl-identity-parthiban2001 --version 0.10.5
  --bundle-plan uma <scratch>/cand/v0.10.5 <scratch>/cand/ACCEPTANCE_RESULT.json`: exit 0, stall_count 0,
  `unconfirmed_literature_ids` []. UMA nodes cpx, ts `computed`; rows pass 2, fail 0, missing 1 (K1g). Committed
  as `tests/candidate_outputs/v0.10.5/ACCEPTANCE_RESULT.json`, sha256
  `8629b863fa457cee8f316c886ea6c8309b2736f25abfdd7ad2a12775165bba79`. Its `eta_version` reads 0.10.4: the
  package version is not bumped in this slice.
- The tutorial's offline test `tests/unit/casestudy/test_sn2_tutorial.py` (5 tests) passed in both full suites
  (§6); the real tutorial ran verbatim in the UMA E2E (`tutorial_blocks.json`).

## 6. Oracle, suites, ledger

On HEAD `30d2fec` with the slice staged (tree `2fcb480b6bdd17cc8af0f93fcaaab4a40ac6d8d3`), through the host line
(`--ram-mb 4096`, host check first):

| Job | Command | Exit | Result |
|---|---|---|---|
| `eta-0105-03-gates` 12:31:40Z–13:08:24Z | `uv run --no-sync ruff check .` | 0 | All checks passed |
| | `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1599 files already formatted |
| | `uv run --no-sync mypy` | 0 | no issues in 116 source files |
| | `python3 tools/publish_scrub.py check` | 0 | 5084 tracked files: 0 violations |
| | `uv run --no-sync pytest -q -p no:cacheprovider -rs` (numpy 2.4.6) | 0 | 5767 passed, 54 skipped: **`ETA_RXNCAT_SI_DIR` not set (my setup gap)**, so 53 NHC tests skipped |
| | `<scratch>/venv-none/bin/python -m pytest -q -p no:cacheprovider -rs` (numpy 2.5.5) | 0 | 5764 passed, 57 skipped (same gap) |
| `eta-0105-03-pytest-si` 13:15:18Z–13:51:37Z, `ETA_RXNCAT_SI_DIR` set | extras fork, same command | 0 | **5820 passed, 1 skipped** (torch installed), 272 deselected |
| | no-extras fork, same command | 0 | **5817 passed, 4 skipped** (fairchem absent), 272 deselected |

- No-extras venv: `uv export --frozen --no-emit-project --no-hashes`, `uv venv --python 3.12`,
  `uv pip install -r`, then `uv pip install --no-deps -e .`; `python -I -c "import eta_rxncat"` resolves to the
  checkout.
- `hyper_codegraph.py index`: ok (start, first occupant); `--if-stale` before ensure-node: re-indexed to `30d2fec`.
- `hyper_ledger.py ensure-node --from-spec <slice>/SPEC.md`: exit 0, `eta_rxncat_species_runner: written`. Files:
  the 23 entries before are all kept; `tests/e2e/test_case_studies.py` added. Skipped globs
  `tests/e2e/data/cases/sn2-cl-identity-parthiban2001/**` (covered by `tests/e2e/**`), `tests/unit/**`,
  `tests/candidate_outputs/v0.10.5/**` (not set: v0.10.2–v0.10.4 candidates are not on the node either); skipped
  `docs/tutorials/charged-sn2.md` and `README.md` (owned by `eta_rxncat_scaffold`).
- `hypergraph_updater.py --from-diff b61badab… --apply --slice OPR.0.10.5.3 --json`: exit 0, run once. Dirty:
  `eta_rxncat_casestudy`, `_core`, `_scaffold`, `_species_runner`; radius 21 nodes; `lore_stale_candidates` [];
  `unmapped` 165: the 38 candidate files, the mission record files, the ledger, and untracked local files
  (`spec/archive/`, `spec/process/`, `.claude/*.bak-*`, `tests/test_hacf_readme.py`, `uma_LICENSE.txt`).

## 7. Mutations (O1 and the schema)

First occupant, each restored after:
- M-S1: the schema-1 benchmark validator disabled → `test_case_schema2::test_schema_1_refuses_benchmark` failed.
- M-O1a: `thermo/ts.py` bond-motion check `overlap < min_overlap - 0.1` → `test_sn2_case::test_o1_…` failed.
- M-O1b: `uma.plan.yaml` 0.85 → 0.95 → `test_o1_…` and `test_both_plans_bind_…[uma]` failed.

The O1 test (`test_o1_tjs_085_passes_the_uma_saddle_and_095_fails_it`) pins TJ's 0.85: the T1 (UMA) saddle passes
at 0.85 and fails at 0.95 with exactly `forming_overlap_below_threshold`.

## 8. For the auditor to rule on

1. **D1/D2 (lead ruling 12-10 11:26Z, schema 2):** `src/eta_rxncat/casestudy/models.py` (schema_version
   Literal[1, 2], family `benchmark`, schema-1 validator) and `docs/case-studies/POLICY.md` (one paragraph) are
   outside `hacf_touches`.
2. **R-12:** the GFN2 ts refusal (§3), accepted by the replan `662d3b1`; K1g missing.
3. The energies glimpse before the record (§3 disclosure).
4. The first suite run lacked `ETA_RXNCAT_SI_DIR` (53 NHC skips per fork); both forks were re-run in full with it.
5. `ACCEPTANCE_RESULT.json` sits in the candidates root (the SPEC lists it among the candidates); earlier releases
   kept theirs under `docs/prd/v<ver>/`, outside these touches.
6. `tests/candidate_outputs/v0.10.5/**` is not on the ledger node (§6).
