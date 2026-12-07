---
slice: OPR.0.10.4.3
candidate_sha: b8880ad
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: 5 heavy jobs exit 0; every gated verdict equals shipped (max drift 0.079 kcal/mol, accepted); identity outcomes as expected; candidates b8880ad alone; Ru acceptance record written, CPA/NHC deferred by ruling"
---

# Slice 03 builder evidence (not a QA verdict)

Start 45625b1. Candidates committed alone as b8880ad (103 files under `tests/candidate_outputs/v0.10.4/`,
sha256 matched against the builder's scratch list, 0 mismatches). Nothing promoted.

## Expected vs observed, per node

| Plan | Expected | Observed |
|---|---|---|
| CPA UMA | all nodes pass identity; K1, K2 pass | A-1, B-1 kept; TS-1-major and TS-1-minor members, nu -229.1 and -226.7 cm-1; no chemistry reason; K1, K2 pass |
| Ru UMA | all pass; TS_cis records Ru0-N25/C33/C40 | int4atrans kept; TS_cis member with metal_contacts_formed Ru0-N25 2.607, Ru0-C33 2.177, Ru0-C40 2.346 A (reference 2.821, 2.912, 3.448); TS_trans member; K1, K2, K5 pass |
| NHC gate UMA | TS5RR passes with h_move H86 O69->N85; TS5SS passes; M4, R2 exact | M4, R2 kept; TS5RR member, h_move [H86, O69, N85], nu -484.7; TS5SS member, nu -445.9; K1 pass (+3.554 vs shipped 3.476) |
| Ru GFN2 | int4atrans excluded identity_changed:h_count_differs (H79 N75 -> Ru0); TS_cis mode_lost, TS_trans max_steps, each with last_frame_identity | int4atrans excluded, h_moved H79 N75 -> Ru0; TS_cis `seed:ts_search_failed:mode_lost`, TS_trans `seed:ts_search_failed:max_steps`; last frame of BOTH: H79 moved N75 -> Ru0 (h_count_differs); no gated row changes |
| NHC superseded UMA (scratch evidence only) | TS5RR seed:identity_changed:h_count_differs, K1 missing | TS5RR fell through `seed:identity_changed:h_count_differs`, bonds_broken [[69,86]], bonds_formed [[85,86]]; K1 gated `fail` (`plan_run_missing`), K3 and K4 `missing`; K1g/K3g unchanged. Lead ruling 12-07 02:07Z: expected. |

## Jobs (each through `hacf-host.py job run ... --rig eta-rxncat-hacf`, no `--gpu`, host check first inside the slot, ok every time; cooperating_pids excluded and recorded in the chain log)

| Job | --ram-mb | Exit | Wall | Peak RSS (time -v) |
|---|---|---|---|---|
| v0104-s03-cpa-uma | 7168 | 0 | 7:58 | 5,303 MiB |
| v0104-s03-ru-uma | 7936 | 0 | 13:06 | 5,290 MiB |
| v0104-s03-nhc-gate-uma | 7936 | 0 | 16:43 | 5,296 MiB |
| v0104-s03-nhc-superseded-uma | 7936 | 1 (case compare 'fail: K1', expected; run 949.9 s, summary exit 0) | 15:51 | 6,820 MiB |
| v0104-s03-ru-gfn2 | 4096, MemoryMax=3G scope | 0 | 38:30 | not measured (see Deviations) |

Junit: 1 passed, 0 skipped for each of the three case E2Es. The GFN2 plan really ran (xtb 6.8.0, 38 min).

## Deviations for the auditor and the lead

1. **Acceptance records (RULED, lead 12-07 03:15Z, option A).** As found: `acceptance_record_case.py` (a) keys each
   directory by `<case>.<engine>` and so wants `nhc-michael-wang2020.uma`, where the SPEC names `...uma-gate`;
   (b) requires a directory for every non-superseded plan, including the CPA and NHC GFN2 harness plans, which
   this slice does not run; (c) requires one bundle at `review/` of the candidate root, not one per case. The
   Ru record does write in a scratch root with its bundle at the root (exit 0, scratch only). CPA and NHC
   cannot be written under this slice as specified. 
2. **Ru GFN2 peak RSS** is the `systemd-run` wrapper's (188 MiB); xtb ran in the scope, outside `time -v`.
   The cap (MemoryMax=3G) was not hit.
3. **Export drops `last_frame_identity`.** For the failed GFN2 TS candidates `export_scheduler_run` emits none
   (and so the bundle does not show it) although the run record holds it in `ts_units[*].ensemble`. The values
   above are the run record's. No src was changed (negative space).
4. The superseded job's driver treated `case compare` exit 1 as a failure and stopped the chain; Ru GFN2
   was resubmitted alone afterwards. It had not run before, so SR-8 is not engaged.

## Shipped vs re-run, every row (drift in kcal/mol; eta_value shown)

### CPA UMA

| row | shipped verdict | re-run verdict | shipped eta value | re-run eta value | drift |
|---|---|---|---|---|---|
| K1 | pass | pass | 27.2681 | 27.2713 | +0.0032 |
| K1g | missing | missing |  |  |  |
| K2 | pass | pass | -6.3846 | -6.3844 | +0.0002 |
| K2g | missing | missing |  |  |  |
| K3 | reported | reported | 2.0820 | 2.0811 | -0.0009 |
| K3g | missing | missing |  |  |  |
| K4 | reported | reported | 27.2681 | 27.2713 | +0.0032 |
| K4g | missing | missing |  |  |  |
| K5 | reported | reported | -6.3846 | -6.3844 | +0.0002 |
| K5g | missing | missing |  |  |  |
| K6 | reported | reported | 4.2517 | 4.2495 | -0.0022 |

Row sets equal: True. Every verdict equal: True.

### Ru UMA

| row | shipped verdict | re-run verdict | shipped eta value | re-run eta value | drift |
|---|---|---|---|---|---|
| K1 | pass | pass | 5.3468 | 5.3829 | +0.0361 |
| K1g | missing | missing |  |  |  |
| K2 | pass | pass | 15.9168 | 15.8800 | -0.0367 |
| K3 | reported | reported | 21.2635 | 21.2629 | -0.0006 |
| K4 | reported | reported | 4.7952 | 4.8316 | +0.0364 |
| K5 | pass | pass | 2.4242 | 2.4243 | +0.0001 |
| K6 | reported | reported | 17.1186 | 17.1187 | +0.0001 |

Row sets equal: True. Every verdict equal: True.

### NHC gate UMA

| row | shipped verdict | re-run verdict | shipped eta value | re-run eta value | drift |
|---|---|---|---|---|---|
| K1 | pass | pass | 3.4759 | 3.5538 | +0.0779 |
| K1g | missing | missing |  |  |  |
| K3 | reported | reported | 3.5690 | 3.4973 | -0.0717 |
| K3g | missing | missing |  |  |  |
| K4 | reported | reported | 2.8717 | 2.9503 | +0.0786 |

Row sets equal: True. Every verdict equal: True.

### Ru GFN2 harness

| row | shipped verdict | re-run verdict | shipped eta value | re-run eta value | drift |
|---|---|---|---|---|---|
| K1 | pass | pass | 5.3468 | 5.3829 | +0.0361 |
| K1g | missing | missing |  |  |  |
| K2 | pass | pass | 15.9168 | 15.8800 | -0.0367 |
| K3 | reported | reported | 21.2635 | 21.2629 | -0.0006 |
| K4 | reported | reported | 4.7952 | 4.8316 | +0.0364 |
| K5 | pass | pass | 2.4242 | 2.4243 | +0.0001 |
| K6 | reported | reported | 17.1186 | 17.1187 | +0.0001 |

Row sets equal: True. Every verdict equal: True.

Largest drift: 0.0786 kcal/mol (NHC gate UMA K4).

## Start -> end records (written before any junit, summary or comparison was read)

### cpa-uma (written 2026-12-07T01:02:43Z)

- minimum `A-1` geometry_opt: kept, reason None, chemistry null
- minimum `B-1` geometry_opt: kept, reason None, chemistry null
- TS `TS-1-major`: stop None, members 1
  - member  chemistry null; nu -229.12263846813502, reaction overlap 0.5106648831425191, threshold None, highest non-reaction overlap None
- TS `TS-1-minor`: stop None, members 1
  - member  chemistry null; nu -226.73745267522997, reaction overlap 0.6537038494356392, threshold None, highest non-reaction overlap None

### ru-uma (written 2026-12-07T01:20:40Z)

- minimum `int4atrans` geometry_opt: kept, reason None, chemistry null
- TS `TS_cis`: stop None, members 1
  - member  chemistry {"metal_contacts_formed": [{"atoms": ["Ru0", "N25"], "distance_found_angstrom": 2.607189915526483, "distance_reference_angstrom": 2.820880032467783}, {"atoms": ["Ru0", "C33"], "distance_found_angstrom": 2.1770831724095, "distance_reference_angstrom": 2.9124357064653417}, {"atoms": ["Ru0", "C40"], "distance_found_angstrom": 2.346093431608027, "distance_reference_angstrom": 3.4476530079180456}]}; nu -346.4830527329885, reaction overlap 0.5188017809710886, threshold 0.35, highest non-reaction overlap 0.20584099439156245
- TS `TS_trans`: stop None, members 1
  - member  chemistry null; nu -347.2626199968091, reaction overlap 0.41994579713231533, threshold 0.35, highest non-reaction overlap 0.28297961292490437

### nhc-gate-uma (written 2026-12-07T01:50:32Z)

- minimum `M4` geometry_opt: kept, reason None, chemistry null
- minimum `R2` geometry_opt: kept, reason None, chemistry null
- TS `TS5RR`: stop None, members 1
  - member  chemistry {"h_move": [["H86", "O69", "N85"]], "h_moved": [["H86", "O69", "N85"]]}; nu -484.73458189605674, reaction overlap 0.8323788319561471, threshold None, highest non-reaction overlap None
- TS `TS5SS`: stop None, members 1
  - member  chemistry null; nu -445.8793539196121, reaction overlap 0.8538429891099923, threshold None, highest non-reaction overlap None

### ru-gfn2 (written 2026-12-07T02:45:45Z)

- minimum `int4atrans` geometry_opt: excluded, reason identity_changed:h_count_differs, chemistry {"h_moved": [["H79", "N75", "Ru0"]], "reason_code": "h_count_differs"}
- TS `TS_cis`: stop all_templates_failed, members 0
  - fell_through seed:ts_search_failed:mode_lost chemistry null; nu None, reaction overlap None, threshold None, highest non-reaction overlap None
- TS `TS_trans`: stop all_templates_failed, members 0
  - fell_through seed:ts_search_failed:max_steps chemistry null; nu None, reaction overlap None, threshold None, highest non-reaction overlap None

### nhc-super (written 2026-12-07T02:07:05Z)

- minimum `M4` geometry_opt: kept, reason None, chemistry null
- minimum `R2` geometry_opt: kept, reason None, chemistry null
- TS `TS5RR`: stop all_templates_failed, members 0
  - fell_through seed:identity_changed:h_count_differs chemistry null; nu -484.7213433657788, reaction overlap 0.8323925917753702, threshold None, highest non-reaction overlap None
- TS `TS5SS`: stop None, members 1
  - member  chemistry null; nu -445.91020895900914, reaction overlap 0.8538625966292127, threshold None, highest non-reaction overlap None

### Ru GFN2 last_frame_identity (from the run record `ts_units[*].ensemble`)

- ts_units[0] TS_cis: last_frame_identity {"h_moved": [[79, 75, 0]], "reason": "h_count_differs"} (H79 moved N75 -> Ru0; reason h_count_differs)
- ts_units[1] TS_trans: last_frame_identity {"h_moved": [[79, 75, 0]], "reason": "h_count_differs"} (H79 moved N75 -> Ru0; reason h_count_differs)

## Gates

```
Heavy line: job run --job v0104-s03-gates --rig eta-rxncat-hacf --ram-mb 4096 (CPU host check first inside the slot, ok; cooperating_pids excluded and recorded); job exit 0.
uv run --no-sync ruff check .                                   exit 0  All checks passed
uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process
                                                                exit 0  1451 files already formatted
uv run --no-sync mypy                                           exit 0  no issues in 112 source files
python3 tools/publish_scrub.py                                  exit 0  4666 tracked files, 0 violations
uv run --no-sync pytest -q -p no:cacheprovider -rs              exit 0  5372 passed, 1 skipped, 257 deselected (14:23)
```

## Rulings and the Ru acceptance record (lead 12-07 03:15Z)

- **Drift accepted.** Every gated verdict equals the shipped one and the row sets are equal; max |drift| 0.079 kcal/mol (NHC), 0.037 (Ru), <= 0.003 (CPA). Basis: UMA run-to-run float nondeterminism; no plan or src change on the gated path. The re-run values are slice 06's third column.
- **Ru record written fail-closed, exit 0** to `docs/prd/v0.10.4/identity/ACCEPTANCE_RESULT.ru-metathesis-martinez2022.json`. Scratch root: a copy of `ru-metathesis-martinez2022.{uma,gfn2}` from the committed candidates (byte-equal), with the UMA bundle moved to `<root>/review/`. Command: `uv run --no-sync python tests/e2e/acceptance_record_case.py --case ru-metathesis-martinez2022 --version 0.10.4 <scratch root> docs/prd/v0.10.4/identity/ACCEPTANCE_RESULT.ru-metathesis-martinez2022.json` (printed `wrote ...; stall_count 0`).
- **CPA and NHC records: deferred, not waived.** Three tool limits: the directory key is `<case>.<engine>`; it requires the directories of plans this slice does not run (the CPA and NHC GFN2 harness plans); it reads a single `<root>/review/` bundle. A SPEC amendment is routed through resolve: slice 05 makes the tool take the plans actually run and the per-case layout; slice 06 writes the CPA and NHC identity records from the committed candidates, with no re-run.
- **Ru GFN2 RSS** (188 MiB) is the `systemd-run` wrapper's: a measurement gap; xtb is bounded by the MemoryMax=3G scope, which was not hit.
- `export_scheduler_run` dropping `last_frame_identity` for failed TSs: backlog (lead). The values above are the run record's.
- Process note: the driver stopped the chain on the expected `case compare` exit 1.
- Updater: see the handoff.
