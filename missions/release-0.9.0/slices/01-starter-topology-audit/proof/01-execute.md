---
slice: OPR.0.9.0.1
candidate_sha: 3f15873
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: full pytest 3917 passed 4 skipped; ruff,
  format oracle, mypy, publish_scrub, ledger validate exit 0; M1 0 of 83 minima
  differ"
---

# Slice 01 builder evidence (not a QA verdict)

Start `4fcc4c7` (v0.9.0 branch, stacked on v0.8.0 `35175bb`). Code commit and the blast-radius,
progress and proof commit are named in the handoff. Seat environment: `TMPDIR=<home>/.cache/eta-rxncat-tmp`,
`ETA_RXNCAT_XTB` set; every framework script run with `python3`.

## 1. Starter and registers (mini-requirement 1)

- `sha256sum PRDs/Eta-RxnCat-v0.9.0.zip` = `1063cacd994a7adcc232a9c77e4518ffe1864f3232422ab08c91e2d37a91160d`.
- Unzipped to `docs/prd/v0.9.0/Eta-RxnCat-v0.9.0/`: 45 files; the plan copy inside has sha256
  `ea483e29098fe9e327b71a6ae0f66ddbe4ff8c924e29e82b1bdf1148148e3cb6`, equal to `PRDs/` (no new
  `PLAN_DISCREPANCIES` table row). Gate file `.ruff.toml` (`exclude = ["*"]`) inside that directory.
- `uv run ruff check --force-exclude docs/prd/v0.9.0/Eta-RxnCat-v0.9.0/src docs/prd/v0.9.0/Eta-RxnCat-v0.9.0/tests`
  exit 0 ("No Python files found"); the same with `ruff format --check`: exit 0.
- `docs/prd/v0.9.0/DISCREPANCIES.md`: DV-01 to DV-13 from mission section 5, the 45 starter hashes,
  and DV-14 (the bond rule, below). `docs/prd/PLAN_DISCREPANCIES.md` gains "Plan-vs-code (v0.9.0)".

## 2. The bond rule (lead note; DV-14)

Probe `perceive_bonds`' engine, RDKit `DetermineConnectivity` (RDKit 2026.09.2), by bisecting the
distance at which a pair of atoms is bonded (offline, two atoms on an axis):

| pair | Rcov sum | x 1.3 | sum + 0.45 | measured | covFactor 1.0 | covFactor 2.0 |
|---|---|---|---|---|---|---|
| C-C | 1.520 | 1.976 | 1.970 | 1.9700 | 1.9700 | 1.9700 |
| C-H | 1.070 | 1.391 | 1.520 | 1.5200 | 1.5200 | 1.5200 |
| C-O | 1.420 | 1.846 | 1.870 | 1.8700 | 1.8700 | 1.8700 |
| C-N | 1.470 | 1.911 | 1.920 | 1.9200 | 1.9200 | 1.9200 |
| O-H | 0.970 | 1.261 | 1.420 | 1.4200 | 1.4200 | 1.4200 |
| N-H | 1.020 | 1.326 | 1.470 | 1.4700 | 1.4700 | 1.4700 |
| Pd-P | 2.460 | 3.198 | 2.910 | 2.9100 | 2.9100 | 2.9100 |
| Pd-C | 2.150 | 2.795 | 2.600 | 2.6000 | 2.6000 | 2.6000 |
| Cl-C | 1.780 | 2.314 | 2.230 | 2.2300 | 2.2300 | 2.2300 |

The cutoff is the covalent-radius sum + 0.45 A, `covFactor` is inert, and a hydrogen between two
carbons is bonded to the nearer one only (C 1.4 A / H / C 1.0 A gave the bond to the second carbon;
a symmetric 1.2/1.2 A case gave the first). Behaviour is unchanged. The two docstrings
(`mapping/report.py` `perceive_bonds`, `mapping/graft.py` `CONTACT_FACTOR`, which is the graft
clash factor and a separate rule) are corrected; the DV row and a lore field note on ADR-0074
(`NOTES.md`) carry the rule. No threshold in this slice uses a covFactor.

## 3. C-1: digest-neutral plan fields (mini-requirement 2)

- Pins computed at `4fcc4c7` before any field existed, with the formula `run_plan` uses
  (`sha256(canonical_json(plan.model_dump(mode="json")))`), in
  `tests/unit/orchestrator/test_plan_digest_pins.py` (6 plans):

| plan | plan_sha256 |
|---|---|
| `hf13_ts1b_x_graft.uma` | `ac534e5893f5c53dcede94f39b6d6a1aa28b022b8f6f012dcae05ff12f4c123e` |
| `t3_ts1a_n_dft` | `78af1daad63ebc1afd7fa5db1639413c5c57df5d13d2f2ce373dbaa9bca89404` |
| `t4_endo_exo_unmapped.gfn2` | `f2408075bd2204498ff946bd2be4275512fe8a39f433671ea6a37707e05bc391` |
| `t4_endo_exo_unmapped.uma` | `f4a446926deca5e2207b6bef14ddafbf2695a20266e5686321f87be3a054fa7b` |
| `t4_mapped_selectivity_pruned.gfn2` | `f5c56caf38946dcddceac1b58ff1a5e3ca1192460043439a5353fbb0efa01af9` |
| `t4_mapped_selectivity_pruned.uma` | `31f88e7fd6be1263ccad73e28fb00105e050154fa1c13b1203c1e016f55d0fc0` |

- The test passed at the base (7 passed) and passes after the fields (`RunPlan.topology_policy`,
  `SpeciesBinding.spectator_rings`, `TSTemplateBinding.spectator_rings`, each dropped from the dump at
  its default by a wrap `model_serializer`).
- `tests/unit/orchestrator/test_plan_compat_v090.py`: the `result_projection` digests of three toy
  fake-engine runs (computed before any audit existed) are unchanged; the audit list is outside the
  projection; a run in v0.8.0's shape (no `topology_audits`) and a plan with no new keys export
  (`export_scheduler_run`) to the same `RunData` as the full record; a non-default plan round-trips,
  shows the fields and moves the digest; a plan file with the new fields loads and binds; bad rings
  and an unknown policy are refused.

## 4. M1: the perceiver against declared graphs (mini-requirement 3; R8, H-3)

Run before any gate code (scratch script, read-only; `<home>/.cache/eta-rxncat-tmp/m1_measure.py`).
Minima: `perceive_bonds` against the `AddHs` SMILES graph in pool atom order. A raw seed XYZ is not
in that order (the pipeline reorders each seed with `conformers.generate._check_seed`), so seeds
were reordered the same way first. **Differing minima: 0 of 83.**

| source | structures | differing |
|---|---|---|
| promoted `tests/fixtures/v0.3.0/*.json` species records | 32 | 0 |
| `tests/e2e/data/e2e5/*.yaml` species seeds | 19 | 0 |
| `tests/fixtures/v0.3.0/e2e5_smiles.json` species | 4 | 0 |
| `tests/e2e/data/e2e8/*.plan.yaml` templates and seeds | 28 | 0 |

(Raw, unreordered seed files showed 37 differences, all one hydrogen index on another carbon, i.e.
atom order and not chemistry; recorded as a field note.) The promoted runrecords under
`tests/fixtures/v0.7.0/*.runrecord.json` hold grafted states with no declared SMILES, so no
declared graph exists to compare them with; they are listed as not measurable here, not as passing.

TSs (49 geometries: 5 e2e5 TS XYZ, 10 e2e8 plan templates, 34 promoted v0.5.0/v0.6.0 fixture
states): the perceived graph with the declared forming bonds set aside is isomorphic (element-labelled)
to the union of the reactants' SMILES graphs in all 49; the elements match in all 49; **no declared
forming bond is perceived** in any (forming distances 2.14 to 2.55 A against a C-C cutoff of 1.97 A);
bonds touching the declared active atoms in the reactant graph: 14 in 37 geometries, 13 in 7, 0 in
5 (five of the ten e2e8 template geometries carry no active atoms). No differing minimum, so nothing to stop on and the perceiver was not tuned. Tier 5 TS
perception facts are cited from mission section 5 "Tier 5 pins", not re-measured.

## 5. Ledger (all writes by `hyper_ledger.py`; counts by a read-only script)

| node | description chars before to after | files before to after | glob entries before to after | depends_on before to after |
|---|---|---|---|---|
| `eta_rxncat_topology_audit` | 781 to 1207 | 1 to 1 | 0 to 0 | 2 to 2 |
| `eta_rxncat_species_runner` | 1691 to 1691 | 18 to 18 | 11 to 11 | 7 to 8 |
| `eta_rxncat_selectivity` | 1483 to 1483 | 10 to 10 | 2 to 2 | 9 to 10 |
| `eta_rxncat_scheduler` | 1656 to 1656 | 8 to 8 | 4 to 4 | 11 to 12 |

`ensure-node --id eta_rxncat_topology_audit --description-file` (exit 0) replaces the compile-time
description, which said "covFactor 1.3"; `set-edges --add-depends-on eta_rxncat_topology_audit` on the
three nodes whose files now import the module (exit 0 each); `validate: ok`. No `--from-spec`.

## 6. Tests (mini-requirements 4 to 7)

New test files, all under `tests/unit/orchestrator/`: `test_plan_digest_pins.py`,
`test_plan_compat_v090.py`, `test_topology_audit.py`, `test_species_topology.py`,
`test_ts_topology_record.py`, `test_refine_topology.py`, `test_scheduler_topology.py`.

| requirement | evidence |
|---|---|
| 4 audit unit tests | `test_topology_audit.py`: Pd-P dissociation (spectator_broken, distances 2.3 to 3.6 A, fragments 1 to 2), ring opening (active_broken without a ring, spectator_broken with it), proton shift (spectator_* and active_* by active set), intact, declared ring, one active atom, allowed changes, fragment counts, SMILES order refusal |
| 5 species gate | `test_species_topology.py`: a changed member is dropped as `topology_changed:spectator_broken` and audited; the gate runs before dedup and the energy window (a changed member 5 Eh below the rest cannot evict the others; under `report` it does); after a push; `report` keeps; no intact member raises `SpeciesEnsembleEmptyError` with the codes and the audits; a cached rerun makes 0 calls, 0 rows and the same audits; spec rings reach the audit |
| 6 TS record only | `test_ts_topology_record.py` and `test_refine_topology.py`: the exclusion set equals the existing suite's `EXPECTED`; the audit's changes equal the symmetric difference of the gate's perceived bonds and the seed's, per sample; refined members audited, also on a gate failure |
| 7 records | `test_scheduler_topology.py`, `test_plan_compat_v090.py`: sorted, outside the projection, projections byte-equal to the base, omitted when empty |

Commands and exit codes: see section 7.

## 7. Checks

| command | exit |
|---|---|
| `uv run ruff check .` | 0 |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 (1093 files) |
| `uv run mypy` | 0 (103 source files) |
| `python3 tools/publish_scrub.py` | 0 (0 violations) |
| `python3 .agents/scripts/hyper_ledger.py validate` | 0 (`validate: ok`) |
| `hacf-host.py job run --job exec090-01-full --rig eta-rxncat-hacf --ram-mb 4096 -- bash <scratch>/exec090-01-fullsuite.sh` | job run 0 |
| inside the slot: host check (MemAvailable 12532 MB, floor 6144), then `timeout 5400 uv run pytest -q -p no:cacheprovider` | 0: 3917 passed, 4 skipped, 226 deselected, 428.84 s |

The 4 skips and 226 deselected are the suite's own marks (engine, GPU, slow, acceptance); the run
set `ETA_RXNCAT_XTB`. One earlier targeted run failed
`test_every_emitted_species_reason_is_classified` because the check names `after_push` and
`after_optimize` were string literals in the reason-emitting functions; they are module constants
now, and that test is unchanged and passes.

## 8. Deviations for the auditor to rule on

1. `BondChange`, `TopologyAudit` (and `BondChangeKind`) are defined in `core/run_plan_models.py`
   beside `TopologyAuditRecord`, not in `orchestrator/topology_audit.py`: core cannot import
   orchestrator. They are re-exported from `topology_audit.py` and `orchestrator`.
2. `BondChange.distance_start_angstrom` is `None` when no start geometry is given; the wiring always
   gives one. `audit_structure` has an extra keyword-only `start`.
3. Files outside `hacf_touches`: `mapping/report.py` and `mapping/graft.py` docstrings (lead's
   instruction, DV-14) and `missions/release-0.9.0/NOTES.md` (field notes). `orchestrator/run_plan.py`
   was not touched: the scheduler gives each species spec the plan's policy and rings
   (`_with_topology`), and a TS refinement job gets its rings in `run_refine`, so existing tests that
   build `_Scheduler.ts_job` from a namespace are unchanged.
4. `topology_changed:<kind>` is not in `SPECIES_REASONS`, so it classes as host: a species node
   whose every conformer changed stops instead of falling through. Mission names no class; lead to
   rule. The existing reason-table test is unchanged.
5. TS rings reach the audit only on the non-candidate path (`run_ts_ensemble_detailed`); the
   candidate path through `ts_fallback.py` (not in touches) records audits with no rings.
6. A `single_point` refinement level records no species audits (it re-reads the optimizations
   audited at their own level).
7. M1: the promoted v0.7.0 runrecords hold grafted states with no declared SMILES, so they could not
   be measured; the TS comparison uses the reactants' SMILES graphs (no mapped reactant graph exists
   for unmapped TSs). ADR-0035's text has no covFactor claim, so the lore note is on ADR-0074 only.
8. Seat-rule slips (no product effect): one heredoc append to a scratch probe script and two no-op
   `python3` heredocs; all file content since went through Write or Edit.
9. Two commits (code; then ledger flags, progress and proof), as v0.8.0 slice 01 did.
