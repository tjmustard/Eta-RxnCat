---
slice: OPR.0.9.0.2
candidate_sha: 10cde90
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: full pytest 3971 passed 4 skipped; ruff,
  format oracle, mypy, publish_scrub, ledger validate exit 0; 9 of 9 files
  byte-equal to pins"
---

# Slice 02 builder evidence (not a QA verdict)

Start `c38ec4c` (v0.9.0 branch, after slice 01). Code commit `10cde90`; the blast-radius, progress and
proof commit follows it. Seat environment: `TMPDIR=<home>/.cache/eta-rxncat-tmp`; every framework
script run with `python3`. The SI file was located in the planning inbox by its pinned sha256
(`637a0c0b…51e5a`, matched); its name is in no committed file.

## 1. sha256 table (requirement 1)

Independent re-transcription (R14 procedure; resolve's copy never read). All nine equal the pins on the
first run, none adjusted.

See the digest table printed by `sha256sum` below; each line was compared by the scratch
transcriber to the pin and printed `MATCH` for all nine.

```
c5a0d7307043e7b567e9a24d0965fff8d4ba233379478feb3052634a4fede2ab  dimethylamine_enamine.xyz
0988c3cd15dc9c913823544e752881ebb837d08c947de30866111bcd311174cf  N_14_prime.xyz
d8654c8696079b53314bf3f5dc1288cd891869b12c75c0f61781f54992a9a21d  N_14.xyz
8409539283a881a74e85c7045e707a79d4286a53aa29f5089cc6419b2041508e  N_Anti_12.xyz
a67a13c8ce5b6d23c82b360a3b131219ffd482a5a20444a7a2860669456bce7d  nitrosobenzene.xyz
e1c85604ba71b1a89752a0b24a0a6fd9599f0e1489e1f1ec42282cc958830319  O_13.xyz
2cd7d2049e5f22a449131957639376e5c79ec29ab8020002b5ee27bcc23c363d  O_Anti_10.xyz
37b8745e9a9478cefff0799588adef9aebdc791fc3e923d0a17815b6033b9d4a  O_Syn_11.xyz
03d92e7812a5cf79aa34cd51fc2c6bfd8a7e53c9e51e5f59fba15cf6a6efb386  proline_enamine.xyz
```

(Full digests are asserted in `tests/e2e/test_e2e9_tier5_data.py` and listed in `SOURCES.md`.)

## 2. Checker and references (requirements 2 and 3)

- `uv run pytest tests/e2e/test_e2e9_tier5_data.py tests/unit/test_references.py tests/unit/test_doc_refs.py
  tests/unit/test_publish_scrub.py tests/e2e/test_plans_e2e8.py -q`: exit 0, 258 passed.
- The checker is not marked `e2e`, so it runs in the default suite (54+ tests: sha pins, file format
  and header energies, formula, H degree 1, C degree ≥ 3, fragments, SSSR rings, TJ's active sets with
  H18 and H4, forming-bond distances, the N-14′/N-14 gap −3.47/+14.07).
- Header energies are asserted against values written in the test (not read back from the file).
  ZPE values I first typed from memory were wrong; they were replaced from the pinned files' headers
  before any run was recorded as passing.

## 3. Plans and the minimal one-pair cycle (requirement 4)

- `t5.gfn2.plan.yaml`, `t5.uma.plan.yaml`: load, bind (`bind_plan`, `_check_plan`), round-trip, no
  absolute path, equal to the builder's output (the two RDKit-embedded SMILES-only templates compared
  without coordinates, so an RDKit upgrade cannot fail the test).
- Fake-energy run: `analyze_cycle` on `minimal_one_pair_cycle` (I0 proline enamine + PhNO, T0
  `TS_proline_O`): `refused_reason` None, ΔG_r < 0, TDI = enamine, TDTS = `TS_proline_O`, span = the
  fake 0.030 Eh. Dropping the free PhNO from I0 is refused at binding with `composition_mismatch`.
  CycleSpec expresses the cycle with no proline or water node (the catalyst cancels), so no replan.

## 4. Commands and exit codes

| Command | Exit |
|---|---|
| `python3 .agents/scripts/hyper_codegraph.py index` | 0 (`index: ok`, before and again before the updater) |
| `python3 .agents/scripts/hyper_spec.py resolve …/02-tier5-data-cycle --json` | 0 |
| `uv run ruff check .` | 0 |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 (1096 files formatted) |
| `uv run mypy` | 0 (103 source files) |
| `python3 tools/publish_scrub.py` (staged, before commit) | 0 (0 violations) |
| `hacf-host.py job run --job exec090-02-full --rig eta-rxncat-hacf --ram-mb 4096 -- bash <scratch>/fullsuite.sh` | job run 0 |
| inside the slot: host check (MemAvailable 11484 MB, floor 6144; no foreign engine; no pytest over 2 GiB), then `timeout 5400 uv run pytest -q -p no:cacheprovider` | 0: 3971 passed, 4 skipped, 226 deselected, 423.65 s |
| `python3 .agents/scripts/hypergraph_updater.py --from-diff c38ec4c --apply --slice OPR.0.9.0.2 --json` (once) | 0 |
| `python3 .agents/scripts/hyper_ledger.py validate` | 0 |

Updater: nodes marked dirty `eta_rxncat_scaffold`, `eta_rxncat_species_runner`; radius
`eta_rxncat_cli`, `eta_rxncat_integration`, `eta_rxncat_review`, `eta_rxncat_scheduler`,
`eta_rxncat_selectivity` needs_review. `unmapped` includes the new `tests/e2e/data/e2e9/**` and
`tests/e2e/test_e2e9_tier5_data.py` (no node covers them; none invented) plus untracked non-slice files.
The lore files (`lore/CANON.md`, `lore/MAP.md`, `lore_hypergraph.yml`) are byte-identical before and
after (sha256 check); no stale marks. `spec/compiled/architecture.yml` is tracked and staged in the
second commit. No `ensure-node` (the slice's `node_id` is null).

## 5. Deviations and choices for the auditor

- Selectivity: one per plan, so only `TS_proline_O`/`TS_proline_N` carry pathway labels (`regio`);
  the dimethylamine TSs are unlabelled. Slice 05 must read that gap from the two TS ensembles.
- O-Syn-11 is the rank-2 template of `TS_proline_O` (fallback only).
- Active sets for O-Syn-11, O-13 and N-14′ are my choice (pattern of TJ's two); forming bond is the
  C–heteroatom bond only.
- Species and TS templates also carry `spectator_rings`; species conformer options `n_embed 10`, `seed 42`.
- The builder lives in the checker module because `tests/e2e/plans.py` is not in the slice's touches.
- DISCREPANCIES row DV-13 (35 vs 37 atoms) is satisfied by `SOURCES.md`; I did not edit the register.
- Lore proposal: none.
- Novel output: none (no engine run, no candidate output).

## 6. Early TJ row body (requirement 5; the lead sends it)

Body for one non-blocking `question-for-tj` row, verbatim:

# eta v0.9.0 Tier 5: confirm the transcription and which dimethylamine N TS is the paper's N-14

Non-blocking. Slice 05 and the heavy run (slice 06) are the first things that use these files, so a
correction is cheapest before slice 06. Nothing waits on this row; the build continues on the data below.

## What was done

Nine structures from Cheong & Houk, *J. Am. Chem. Soc.* 2004, 126, 13912–13913 (DOI
10.1021/ja0464746), Supporting Information, were transcribed twice, independently: first by the spec
team, then by the build seat, which never read the first copy. Every file is **byte-equal** to the
sha256 the first transcription pinned. The checker (`tests/e2e/test_e2e9_tier5_data.py`) asserts the
sha256s, the printed SCF energies and G(corr) written in the test, the formula, connectivity,
fragments and rings. The Supporting Information prints thermal corrections, not totals, and states no
level of theory.

| File | SI page | Atoms | SCF E (Eh) | G(corr) | Perceived fragments |
|---|---|---|---|---|---|
| `proline_enamine` | 10–11 | 24 | −517.868176899 | 0.169482 | 1 |
| `nitrosobenzene` | 11 | 13 | −361.539779377 | 0.067192 | 1 |
| `O_Anti_10` (R) | 1 | 37 | −879.400303424 | 0.258334 | 2 (forming C–O not perceived) |
| `N_Anti_12` (R) | 5 | 37 | −879.397947055 | 0.262614 | 1 |
| `O_Syn_11` (R) | 2–3 | 37 | −879.394276680 | 0.257437 | 2 |
| `dimethylamine_enamine` | 11 | 17 | −251.879305004 | 0.123352 | 1 |
| `O_13` | 10 | 30 | −613.392845232 | 0.213138 | 1 |
| `N_14` | 10 | 30 | −613.369373235 | 0.212086 | 1 |
| `N_14_prime` | 10 | 30 | −613.399741147 | 0.214511 | 1 |

## Decision 1: which dimethylamine N TS is the paper's N-14?

The Supporting Information has two N-selective dimethylamine blocks, headed `N-14′` and `N-14`. In
gas-phase header G at 1 atm (SCF E + G(corr); ΔG per Grimme, *Chem. Eur. J.* 2012, 18, 9955, DOI
10.1002/chem.201200497):

- N-14′ − O-13 = **−3.47** kcal/mol (N lower, the paper's N-major sign, literature −3.7).
- N-14 − O-13 = **+14.07** kcal/mol (14 kcal/mol above O-13, the wrong sign).

Options:

- **A (Recommended): N-14′ is the paper's N-14.** The plans use `N_14_prime` for the N pathway;
  `N_14` stays as data only and is run nowhere.
- B: N-14 as labelled is the paper's. The plan switches to `N_14`. Tier 5 would then expect
  dimethylamine O-major, against the paper's N-major.
- C: run both. N-14 becomes a fifth TS node, one more TS ensemble in the heavy run (cost: one
  ensemble of the slice 06 wall).

Affects: `tests/e2e/data/e2e9/t5.*.plan.yaml` (node `TS_dma_N`), slice 05's dimethylamine gap
assertion, slice 06.

## Decision 2: the transcription and the choices made on it

- A (Recommended): the nine files and the choices below are right.
- B: corrections (name the file, atom index and value).
- C: defer to Phase 3, with the heavy run going ahead on this data.

Points that need your eye:

1. **Active sets** (0-based, SI file order). Yours, verbatim: O-Anti-10 `[1, 2, 3, 17, 18, 19, 20]`
   (transferring H = H18, on N20) and N-Anti-12 `[6, 7, 8, 3, 4, 10, 11]` (transferring H = H4, on
   O3). Both contain their transferring H. Chosen by the build seat by the same pattern: O-Syn-11
   `[1, 2, 3, 17, 18, 19, 20]`; O-13 `[0, 9, 11, 13, 14]`; N-14′ `[0, 1, 2, 4, 5]` (no acid in the
   dimethylamine TSs, so the enamine N and C=C plus the nitroso N and O).
2. **Forming bonds**, one per TS, carbon–heteroatom: O-Anti-10 C1…O19 (2.163 Å), N-Anti-12 C8–N10
   (1.831 Å), O-Syn-11 C1…O18 (2.159 Å), O-13 C11–O13 (1.681 Å), N-14′ C2–N4 (1.775 Å).
3. **The N-Anti-12 hydrogen remap.** The mission records your builder's index 34 as index 36 in the
   Supporting Information's atom order (the enamine C7–H). The build seat did not open your builder;
   please confirm the remap is what you intended.
4. **Your builder's O-Anti TS literal has 35 atoms; the Supporting Information's has 37**
   (C14H18N2O3). The committed file is the Supporting Information's 37.
5. **Derived SMILES** (RDKit `DetermineBonds`, 3D stereo): proline enamine
   `C/C=C/N1CCC[C@H]1C(=O)O` (S at the ring carbon); nitrosobenzene `O=Nc1ccccc1`; dimethylamine
   enamine `C/C=C/N(C)C`. SMILES-bound with no Supporting Information geometry: propanal `CCC=O` and the
   product 2-(phenylaminooxy)propanal `C[C@H](C=O)ONc1ccccc1` (R).
6. **O-Syn-11** is the rank-2 template of the proline O node (tried only if O-Anti-10 cannot be
   built), not a separate pathway.
7. **The minimal one-pair cycle** (name used everywhere): I0 = proline enamine + nitrosobenzene,
   T0 = O-Anti-10; overall propanal + nitrosobenzene → 2-(phenylaminooxy)propanal. It is not a
   full cycle: proline and water do not appear. ΔG_r is reported and never gated against the paper.
8. **Selectivity.** A plan scores one selectivity. The proline O and N TSs carry the labels, so the
   plan scores proline O against N; the dimethylamine pair is compared from its two TS ensembles'
   free energies by the harness.
