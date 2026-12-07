---
id: OPR.0.10.4.3
slice: 03-identity-e2e
mission: release-0.10.4
status: active
stage: wip
verified: "2026-12-06 against scaffold (hyper_scope slice create)"
created: "2026-12-06"
intent: "Re-run the shipped seeds-only plans (CPA UMA, Ru UMA, Ru GFN2, NHC's gate tutorial plan, and NHC's superseded plan as evidence) under the identity gate through the host line, show exactly the expected change per node and no other, and commit the candidates alone for TJ's one Phase 3 batch."
depends_on: [OPR.0.10.4.2]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_integration
parent: null
hacf_touches: ["tests/candidate_outputs/v0.10.4/**", "docs/prd/v0.10.4/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Identity E2E: the shipped plans re-run under the gate (the record slice for part 1)

## Intent

Re-run the shipped seeds-only plans under the identity gate:
- CPA UMA, Ru UMA, Ru GFN2 and NHC's new tutorial gate plan;
- and, as evidence only, NHC's superseded plan.

Show that each produces exactly the expected change and no other. Read every structure's start → end record before any junit, and commit the candidates alone for TJ's one Phase 3 batch (slice 06). Mission R10–R11; G2; RT-03 and RT-09; ADR-0027. Heavy: through the host line.

**Context the builder needs:**

- **Expected per node.** Anything else is stop-and-report to the lead; never tune, never re-run for a different outcome (SR-8).

  | Plan (path under `tests/e2e/data/cases/`) | How | Expected |
  |---|---|---|
  | CPA `cpa-aza-cope-falcone2021/plans/uma.plan.yaml` (tutorial) | the case E2E | Every node passes identity (A-1, B-1 `exact` vs SMILES; TS-1-major/minor `exact` vs SI, breaking C0–C1 exempt). K1 and K2 verdicts = shipped (pass). |
  | Ru `ru-metathesis-martinez2022/plans/uma.plan.yaml` (tutorial) | the case E2E | All pass. TS_cis records `metal_contacts_formed` Ru0–N25, Ru0–C33, Ru0–C40 (TJ Q-S2). K1, K2, K5 verdicts = shipped. |
  | Ru `plans/gfn2.plan.yaml` (harness) | `eta-rxncat run` + `summary` + `case compare` | int4atrans GFN2 member **excluded `identity_changed:h_count_differs`** (H79 N75 → Ru0; fixture audit Ru0–H79 1.485 Å, N75–H79 2.318 Å), so int4atrans GFN2 is `failed`. TS_cis `seed:ts_search_failed:mode_lost`, TS_trans `seed:ts_search_failed:max_steps` (as shipped), **each with `last_frame_identity` stated plainly** in the proof: the moved H with both parents, or "no H moved" (RT-03). No gated row changes (K1g was already `missing`; K2g/K3g do not exist). |
  | NHC `nhc-michael-wang2020/plans/uma.gate.plan.yaml` (tutorial, slice 02) | the case E2E | TS5RR passes with `h_move` H86 O69→N85; TS5SS passes. M4 and R2 `exact`. K1 (sign) verdict = shipped (+3.48 positive). |
  | NHC shipped `plans/uma.plan.yaml` (superseded; **evidence only**) | `eta-rxncat run` + `summary` + `case compare`, scratch only, never a candidate | TS5RR `seed:identity_changed:h_count_differs` (−O69–H86, +N85–H86) and K1 `missing`. This demonstrates T1. |

- **Baseline (RT-09).** The baseline is the shipped promoted value in `tests/fixtures/v0.10.{1,2,3}/` (read by path, never from `tests/candidate_outputs/`).
  - The proof tabulates shipped vs re-run for every gated and reported row, with the drift.
  - There is **no measured reproduction tolerance in the tree** (checked at `b438fcd`). So:
    - the gated **verdict** of every row must equal the shipped one;
    - each value's drift is reported as measured;
    - a verdict change is stop-and-report;
    - a non-zero drift is reported with its basis, and the lead rules.
  - The re-run value becomes the third column on slice 06's page.

- **Runs (SR-2).** One job per plan. Projections are from the shipped walls, timeout = 2 × projection with an 1800 s floor:

  | Job | `--ram-mb` | Timeout | Basis |
  |---|---|---|---|
  | CPA UMA | 7168 | 1800 s | v0.10.1 wall 497.9 s, peak 5,308 MiB |
  | Ru UMA | 7936 | 1800 s | v0.10.3 wall 767.8 s; UMA peaks on Ru measured 6,798 MiB |
  | NHC gate UMA | 7936 | 2100 s | v0.10.2 wall 1,031 s, peak 6,798 MiB |
  | NHC superseded UMA | 7936 | 2100 s | same |
  | Ru GFN2 | 4096, in `systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0`, `ETA_RXNCAT_XTB` set | 4600 s | v0.10.3 wall 2,294 s |

  - Case E2E command shape (from v0.10.3 slice 04): `ETA_RXNCAT_ACCEPTANCE=1 PYTHONFAULTHANDLER=1 timeout --signal=ABRT --kill-after=30 <T> uv run --no-sync pytest tests/e2e/test_case_studies.py -m e2e -k <case> -v -rs -p no:cacheprovider --basetemp=<scratch>/<job>-basetemp --junitxml=<scratch>/<job>-junit.xml`, under `/usr/bin/time -v`, with pytest output to its own file.
  - Each job line: `python3 <rig spec>/bin/hacf-host.py job run --job v0104-s03-<case>-<engine> --rig eta-rxncat-hacf --ram-mb <N> -- bash -c '<host check> && <command>'`, no `--gpu`.
  - Record each line, its exit, wall and peak RSS. A peak above the reservation, a timeout, a cap kill or an OOM is stop-and-report. Exit 75 or 3 means re-submit (3 also wakes the lead).

- **The order (v0.10.2's slip).**
  1. After each job, read only its exit, wall and peak RSS.
  2. Then, on a copy of the kept store, write each structure's start → end record to scratch with a timestamp:
     - identity verdict, reason, `h_moved`, metal contacts, `h_move`;
     - for TSs, ν, the reaction overlap, the threshold and the highest non-reaction overlap;
     - for the Ru GFN2 TSs, `last_frame_identity`.
  3. Only then read the junit, the summary and the comparison.
- **Candidates (ADR-0027, SR-3).**
  - Write `tests/candidate_outputs/v0.10.4/<case>.<engine>/` (NHC: `nhc-michael-wang2020.uma-gate/`) with `ts_review/` (`tests/e2e/case_ts_review.py`). Replace the junit `hostname`.
  - Make one bundle per case with the identity panel, and verify each manifest.
  - Commit the candidates **alone** (a candidates-only commit). Verify by sha against the builder's scratch, never by reading the directory.
  - Write the acceptance records with `tests/e2e/acceptance_record_case.py --case <case> --version 0.10.4`, fail-closed, to `docs/prd/v0.10.4/identity/`.
  - Nothing is promoted: TJ sees them in slice 06's batch.
- **Ledger.** Node `eta_rxncat_integration`. `architecture.yml` is not in touches.
- **Seat rules.** Mission §5 SR-1…SR-8 are normative. SR-2 in full: the in-slot host check reads `job status --json` and excludes `cooperating_pids`, `-m e2e`, `ETA_RXNCAT_XTB` set, `uv run --no-sync`.

## 1. The Confidence Mandate

**Score: 9/10.**
- The shipped values exist for every plan, and the identity verdict per node was measured offline on the promoted geometries: the draft's Checklist 2 (26/30 pass, 4 NHC TS5RR fails), re-checked by resolve.
- The plans bind, and the walls are known.

Residual: UMA run-to-run drift, which has no tolerance in the tree, so it is reported for the lead. The Ru GFN2 TSs' last frames are unknown until the run.

## Mini-requirements

1. Each plan's identity outcome equals the expected table, node by node, including both Ru GFN2 TSs' `last_frame_identity` stated plainly.
2. Every gated verdict equals the shipped one. The value drift is tabulated: shipped, re-run, drift.
3. The NHC superseded-plan evidence run shows TS5RR `seed:identity_changed:h_count_differs` and K1 `missing` (scratch only).
4. The candidates are committed alone and verified by sha. The bundles carry the identity panel. The acceptance records are fail-closed.
5. Each host job's line, exit, wall and peak RSS is recorded; no peak exceeds its reservation.

## 3. Implementation Plan (Task List)

- [x] Index. Set progress to `executing`. Sweep the host. Write the scratch timestamp file.
- [x] Jobs in order: CPA UMA, Ru UMA, NHC gate UMA, NHC superseded UMA, Ru GFN2. After each, exit/wall/RSS only.
- [x] The start → end records per structure (timestamped), then the junit/summary/comparison reads; the drift table.
- [x] `case_ts_review.py`, bundles, candidates (alone), acceptance records (Ru now; CPA/NHC deferred by ruling); the proof.
- [x] Commit the records/proof; run the updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change src, a plan, a window or a threshold. This slice only runs and records.
- **DO NOT** re-run a plan for a different outcome. **DO NOT** promote, and **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`.
- **DO NOT** pass `--gpu`, a syncing `uv run`, or `--wait-s` above 3600. **DO NOT** run two heavy jobs at once.
- **DO NOT** commit the NHC superseded-plan outputs as candidates.

## Proof contract

- [x] The expected-vs-observed table per node (5 plans), with identity verdicts, reasons, `h_move`, metal contacts and `last_frame_identity`.
- [x] The shipped/re-run/drift table for every gated and reported row; any verdict change reported.
- [x] Each job: the `job run` line, exit, wall, peak RSS and the host-check evidence (excluded `cooperating_pids`).
- [x] Candidate shas matched to the builder's scratch; the bundle manifests verified; the acceptance records' exits.
- [x] ruff check, the ruff format oracle, mypy, full pytest (CPU suite through the line) and the scrub, each with its command and exit.

## Source material

- The mission SPEC (§5 R10–R11, the dispositions, the resolve measurements); the draft's Checklist 2 (archived; its table is restated in mission R10).
- `tests/e2e/{test_case_studies,case_ts_review,acceptance_record_case}.py`; the case directories; `tests/fixtures/v0.10.{1,2,3}/`.

## Intent visual

N/A (non-visual slice; the identity panel rides in the bundles).

## Status

- compiled

## Dependencies

- OPR.0.10.4.2 (the NHC gate plan and the case roles must exist).
