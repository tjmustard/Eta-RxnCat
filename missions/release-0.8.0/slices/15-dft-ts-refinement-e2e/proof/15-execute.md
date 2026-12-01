---
slice: OPR.0.8.0.15
candidate_sha: 65e58ea
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: three DFT E2E commands exit 0, G9 gate
  status pass, all-hit rerun built no engine; full pytest 3839 passed; ruff,
  format oracle, mypy exit 0"
---

# Execute proof: OPR.0.8.0.15 DFT TS refinement E2E on TS1a_n

Builder record, not a QA verdict. Start `e3f7bc7`; candidates commit `67a69bb`; code commit
`65e58ea`. The engine commands ran at HEAD `e3f7bc7` with the two test files uncommitted; their
content at `65e58ea` differs from what command 1 ran only by the GPU-process rule (below), which
was in place for commands 2 and 3.

Free energies, and every ΔG‡ below, are quasi-RRHO: Grimme, Chem. Eur. J. 2012, 18, 9955,
DOI 10.1002/chem.201200497. Reference structures, energies, barriers and window: Liu, Paton, Kim,
Liang, Houk, J. Am. Chem. Soc. 2013, 135, 15642, DOI 10.1021/ja408437u.

## Commands (proof contract 1)

Each: `.venv-accept-uma/bin/python -B -m pytest tests/e2e/test_v080_dft.py::<node> -m e2e
-p no:cacheprovider -s` under `timeout 5400` and `/usr/bin/time -v`; commands 2 and 3 inside
`systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0`. Command 1 ran uncapped at the
12 GiB floor (its peak RSS is above 6 GiB). `TMPDIR`, `ETA_RXNCAT_XTB`,
`ETA_RXNCAT_ACCEPTANCE=1`, `PYTHONFAULTHANDLER=1` set; BLAS thread variables unset. Each host
check was its own call just before the launch.

| command | host check (UTC; verdict) | free VRAM before | wall (time -v) | max RSS KiB | cgroup peak B; oom_kill | own VRAM peak B | device peak B | exit |
|---|---|---|---|---|---|---|---|---|
| 1 `test_dft_command_uma` | 17:59:09; avail 14G, gpu_apps 0, heavy 0, eta 0, floor 12G; FREE | 5856 MiB | 2:19.37 | 6959716 | uncapped | 1581252608 | 3523215360 | 0 |
| 2 `test_dft_command_dft` | 18:12:31; avail 13G, gpu_apps 0, heavy 0, eta 0, floor 8G; FREE | 5792 MiB | 6:25.50 | 1827908 | 2086084608; 0 | 1998585856 | 3792699392 | 0 |
| 3 `test_dft_command_rerun` | 18:29:09; avail 13G, gpu_apps 0, heavy 0, eta 0, floor 8G; FREE | 5803 MiB | 0:03.27 | 189860 | 258174976; 0 | 0 | 1993342976 | 0 |

VRAM budget 6,979,321,856 B. No cap kill, GPU OOM, CPU fallback or timeout. Command 1 built one
`UMADirectEngine`; command 2 one `PySCFEngine` and no UMA engine; command 3 none.

**An earlier command 1 attempt failed in the harness** (host check 17:49:16 FREE, exit 1, 2:05.55,
max RSS 5951332 KiB): `run_plan` returned, then the harness read `GraphNodeResult.reason` (the
field is `reason_code`). The fault was the new test code's. Its store and logs were moved aside
unused; command 1 was fixed and rerun once on a fresh store, same size. The harness now saves the
record before any analysis.

Waits: host checks that were not free were repeated each 60 s; every launch came within 45 min of
its first refusal. Other jobs on the host and, before the first launch, MemAvailable 10-11 GiB
caused them. No floor was lowered.

## G9 gate table (proof contract 2): status `pass`

| item | result | evidence |
|---|---|---|
| TS converged | pass | P-RFO 4 steps, no failed reason |
| exactly one imaginary mode | pass | 1; -380.42 cm⁻¹ |
| TS identity core (`validate_transition_state`) | pass | active-core KE 0.907; forming-stretch overlap 0.731 (threshold 0.5); in phase; full identity also passed (reported) |
| VRAM within budget or recorded CPU fallback | pass | 1,998,585,856 B; 19 of 19 DFT evaluations `cuda`, no fallback |
| `hessian_method` per Hessian call | pass | `ts_opt` list `[analytic]` for 1 call; TS frequency and both reactant frequencies `analytic`; 4 of 4 observed Hessians |
| one DFT Hessian job on the host | pass | host check gpu_apps 0, eta 0; no other engine process on the GPU during the run |
| UMA all cache hits in command 2 (R36, R47) | pass | 9 UMA tasks cached, 0 calls, 0 rows, 0 UMA engines |
| all-hit rerun | pass | 17 of 17 tasks cached, 0 rows, 0 engine calls, **0 engines constructed**, projection byte-equal to command 2 |

Step walls in command 2 against 3 × PM4 (none over): P-RFO 232.9 s (limit 654), TS frequency
85.1 s (264), cyclopentadiene opt+freq 52.5 s (72), cyclopropene 11.2 s (24).

## Reported values (proof contract 3; not gated)

Full JSON: `tests/candidate_outputs/v0.8.0/dft_ts1a_n/report.json`. 298.15 K, quasi-RRHO
(Grimme 2012).

| value | this run | Liu 2013 | difference |
|---|---|---|---|
| ΔG‡(1 M), kcal/mol | 16.997 | 17.742 | -0.745 |
| ΔG‡(1 atm), kcal/mol | 18.891 | 19.637 | -0.746 |
| \|ΔE\| TS, Eh (kcal/mol) | -310.5591890 | -310.559154 | 3.50e-5 (0.022) |
| \|ΔE\| cyclopentadiene | -194.0047307 | -194.004692 | 3.87e-5 (0.024) |
| \|ΔE\| cyclopropene | -116.5625576 | -116.562552 | 5.56e-6 (0.0035) |

Window [10.7, 24.7] kcal/mol: inside.

**Member differs from PM4's.** The lowest UMA member is index 10 (`perturb:8`), the only member of
the ensemble (one sample excluded as `ts_search_failed:no_reaction_mode`); PM4 refined the inline
seed search (index 0). PM4: ΔG‡(1 M) 16.86, 1 atm 18.75 (quasi-RRHO, same citation), 4 P-RFO
steps, DFT ν -380.42 cm⁻¹. This is neither a failure nor a pass. Parent BLAS thread variables
unset; geomeTRIC worker at 4 threads.

Projected ensemble cost: 1 member x 318.0 s TS refinement + 63.7 s reactants = 381.8 s.

## Candidates committed alone (proof contract 4)

`git show --stat 67a69bb`: 14 files, 6099 insertions, all under
`tests/candidate_outputs/v0.8.0/dft_ts1a_n/`. Unverified; not promoted.

## Required checks

Run after the code was written, with `TMPDIR` and `ETA_RXNCAT_XTB` set, all exit 0:
`uv run ruff check .`; `uv run ruff format --check . --extend-exclude spec/archive
--extend-exclude spec/process` (1048 files); `uv run mypy` (102 files); `uv run pytest` (3839
passed, 4 skipped, 226 deselected). `python3 tools/publish_scrub.py` exit 0 before each commit.

## For the auditor

1. The GPU rule: `nvidia-smi` lists desktop clients (browser, file manager, remote desktop and
   others) as compute apps. The gate counts processes matching the host check's own pattern
   (`python|xtb|torch|uma|metis`, on the program path), per the lead ruling that desktop use is
   display. Every listed PID and its peak is kept in the evidence.
2. Command 1's `host_check.uma.json` predates that rule: it has `n_gpu_compute_apps` (all listed,
   6) where the later two have `n_gpu_compute_apps_listed` and `n_engine_gpu_apps`. Likewise
   `command.uma.json` has no `other_engine_compute_pids`; command 1 gates nothing on it.
3. The candidates' host checks keep time, memory, GPU, counts and verdict, and drop every process
   line, so that no home path or other job's arguments are published. The raw files are on the host
   outside the repository.
4. `ensure-node` reported `no change`: the glob touches are covered by the node's `tests/e2e/**`
   and `tests/candidate_outputs/v0.8.0/**`; the ledger path is skipped as owned elsewhere. No
   description changed; no new paper, so README References are unchanged.
