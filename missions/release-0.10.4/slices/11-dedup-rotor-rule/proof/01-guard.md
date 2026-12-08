---
slice: OPR.0.10.4.11
candidate_sha: 9665dcb8ad3b9c740f1fa3b6e77251a560389742
artifact_type: guard
verdict: CLEAR
money_evidence: counts 51/17/24/13, lower end 0.5073, agostic refused by
  contact; 52 targeted + 5557 full pytest passed
---

# Builder evidence: OPR.0.10.4.11 the free-rotor rule (ADR-0098 decision 8, TJ b')

Start c0f2642. Builder evidence, not a QA verdict. The measurements below ran on the FINAL `pairing.py` (sha256 `b1cae4b5135a860e99a8b0a00d3db85617a02a99d587e6602021fbfccea75eb9`, unchanged through the suites).

## The rule against decision 8, clause by clause

| Clause | Where |
|---|---|
| Candidate: C, N or Si, exactly four neighbours, three H bonded only to it, one non-H | `free_rotor_hydrogens` (`ROTOR_CENTRES`; `neighbours[h] == {centre}`) |
| Contact test: any other atom within r_cov sum + `PERCEIVER_MARGIN` of any rotor H, in every structure given | same, refusal `contact` with H, atom, distance, cutoff |
| Fail-safe: centre or any H in the uncertain set | same, refusal `uncertain` |
| Count first: below two structures, empty, nothing read | same (`test_the_rotor_set_is_empty_below_two_structures_and_nothing_is_evaluated`) |
| Effect: H out of partition, assignment, fit, RMSD, displacement; original numbering | `RotorFreeGraph` builds on the reduced structure; `moved_atom` and `mapping` mapped back; removed H map to themselves |
| No rotor set: byte-identical | `test_no_rotor_set_leaves_the_pairing_byte_identical`; slice 08/10 tests unchanged and passing |

No difference from the canon found.

## Measurements (final code, host line job `exec11-measure`, exit 0)

`measure.py rotor <block>` x4, `ends`, `rules`; measure.py sha256 `be36d094...a3e` (full: `be36d0942ce3a36c82de8804bb2c10d46bda5deadc65c565590fba23ca618a3e`).

| Block | Rotors accepted | Refused | Kept | Lower end |
|---|---|---|---|---|
| NHC TS5RR | 4 (46, 47, 48, 100) | none | **51** (76 without the rule, 45 today's code) | 0.426 |
| CPA TS-1-major | 0 | none | **17** | **0.5073** (pair 41/53, RMSD 0.1237, atom 82) |
| Ru TS_cis | **7** (15, 16, 35, 38, 55, 58, 61) | centre 41, `uncertain` | **24** | none under 0.125 |
| Ru TS_trans | 8 | none | **13** | none under 0.125 |

Upper end 1.026 A (agostic opened, refused by contact: Ti-H 1.85 A < 2.36 A, unchanged, different). Hydride 30 deg 0.766 (same), 45 deg 1.132 (different), OH 1.625 (different), Ir-CH3 turned 60 deg 0.000 (same; 1.020 / different without the rule). Formula midpoint 0.767 A; D stays 0.781 (TJ). No contact refusal on any block; stop rules not triggered.

Input rows sha256 (`after_<block>_r.json`): NHC `0355fcf3...fd81`, CPA `c8a4ea0f...e10f0`, Ru cis `d50430eb...168c`, Ru trans `941402fe...f2`. Guarded no-rule rows unchanged from slice 08/10 (`338328c9`, `617077be`, `268b09b1`, `3154c8fc`).

## Deviation: Ru TS_cis shows 7 rotors, not 8

The SPEC table lists 8 rotor centres (15, 16, 35, 38, 41, 55, 58, 61). Centre 41 (a C) is refused `uncertain` by the fail-safe (decision 8 second clause, decision 5): it is in the block's guard set because the heavy pair Ru0-C41 lies 2.78-2.82 A from the perceiver cutoff 2.670 A, within B = 0.3063 A (page section 5, Ru TS_cis, atom 41, "heavy_pair (0, 41) ..."). The SPEC itself says the fail-safe refuses it and Ru cis keeps 24 either way; the 8 in the table is the pre-guard count. Not a contact refusal. The page states it in section 3 (Ru TS_cis free-rotors line) and section 5. Lead ruled it a deviation, not a stop (01:11Z).

## Page

`DEDUP_BODY_08.md`: old (slice 10) sha256 `0973e350a852bc32759eb984d1cbe57e88e1bbdb903478d052dbe6c4888faf06`, new `383ccb0b28677626484d4a077b6969e59d8041d43a5db5e5ac5fbd5633419b52`; regenerates byte-identically. Changed: section 2 (rotor rule, b' verbatim, ends 0.507 / 1.026, D 0.781, formula 0.767, neutral 6-atom sentence), section 3 (rule column, rotors and refusals per block), section 6.1 (rotor hard cases), section 7 provenance line (rest carried over), section 8, Appendix A column (58 of 86 merge; 28 split by RMSD alone 0.125-0.166 A, largest displacement 0.597 A). body.py sha256 `eab9c60f431eed2c...`.

## Commands and exits

- Targeted: `.venv/bin/python -m pytest tests/unit/conformers/test_pairing.py`: 52 passed (26 new).
- Through the line (`hacf-host.py job run --rig eta-rxncat-hacf --ram-mb 4096`, exit 0; host check ok, no foreign engines): `uv run --no-sync ruff check .` 0; `ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` 0; `mypy` 0 (113 files); `pytest` 5557 passed, 2 skipped, 271 deselected, exit 0 (867 s).
- Mutations are the auditor's (SPEC); not run here.
