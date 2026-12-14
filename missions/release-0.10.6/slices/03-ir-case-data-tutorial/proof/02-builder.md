---
slice: OPR.0.10.6.3
candidate_sha: cfdec9e
artifact_type: guard
verdict: CLEAR
money_evidence: full suite 5952 passed 1 skipped (extras) and 5949 passed 4
  skipped (no extras), exit 0; case check 0; no pin moved
---

# Builder evidence: OPR.0.10.6.3 fix round 1 (text and tests)

Start `2a019df9a98ff200bba54e8ac95caa5f44cfdcbf`, fix commit `02e9bb1`. Builder evidence, not a QA verdict. No engine ran; no `src/`, case, plan, graph or pin file changed; no third-party code was read.

## 1. The reported figures, as read for this round

Sources: the article (CC BY 4.0) and its SI text, outside the repository. Nothing from either is committed beyond the figures cited below. Table 1, Scheme 1 and Figure 4 were read from rendered pages; the SI tables from `pdftotext -layout`. Positive R - S means S is favoured.

| Figure | L1 | L2 | Locator, and what it prints |
|---|---|---|---|
| Final level, article | 0.1 | 0.9 | Table 1, p. 3425: L1 re- 0.0 (S), si+ 0.1 (R); L2 re+ 0.0 (S), si- 0.9 (R) |
| Final level, SI | 0.0 | 1.2 | Tables S4 and S6, second column: TSL1/si+ B S 0,0 (footnote 0.01), TSL1/re- B S 0,0; TSL2/re+ A R 0,0, TSL2/si- A R 1,2 |
| B3LYP-D3 free energy | -1.7 | +3.2 | the same tables, first column: si+ 0,0 and re- 1,7; re+ 0,0 and si- 3,2 |
| ee, calculated | 3% S | 70% S | article Scheme 1, p. 3426; SI Tables S5 and S7 |
| ee, experiment | 2% S | 63% S | the same places |

The final level as the SI states it: PBEPBE-D2/6-311G* single points on B3LYP-D3/6-31G* free energies, quasi-harmonic (Grimme), 298.15 K. The substrate is named on p. 3425: (E)-1-(but-2-en-2-yl)-4-methoxybenzene. The article p. 3426 says the two leading L1 TSs have similar energies.

V1 (+4.248), V2 (-1.226) and V3 (+5.474) are **derived** by us from the SI's electronic energies. The paper prints none of them.

## 2. The sweep

`grep -rn -i "paper's|the paper\b|reversal|opposite hand|tetrasubst"` over the tutorial and the case directory (`*.xyz` excluded), and `paper's` on the Faiges and iridium lines of `README.md` and `docs/licence-inventory.md`. No derived value is left beside "the paper's"; the remaining uses name the paper's geometries, structures, level or reported figures. No "reversal", "opposite hand" or "tetrasubstituted" hit. README and the licence inventory needed no change.

## 3. No pin moved

`git diff --stat 2a019df..02e9bb1` over `src/`, the three pin test files, `case.yaml`, `plans/` and `graph/`: empty. The pin tests are in both suites below.

## 4. Gates

`python3 <rig spec>/bin/hacf-host.py job run --job exec0106-03-fix1 --rig eta-rxncat-hacf --ram-mb 4096 --wait-s 3600 -- bash <scratch>/gates-job.sh`: first try, exit 0, 2026-12-13T19:56Z to 20:31Z. It ran on the tree that `02e9bb1` commits; format was applied before it.

| Command | Exit | Seen |
|---|---|---|
| `uv run --no-sync ruff check .` | 0 | |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1658 files |
| `uv run --no-sync mypy` | 0 | 116 source files |
| `uv run --no-sync pytest -q -p no:cacheprovider -rs` (extras) | 0 | 5952 passed, 1 skipped, 273 deselected; 18:35 |
| `<scratch>/noextras/bin/python -m pytest -q -p no:cacheprovider -rs` | 0 | 5949 passed, 4 skipped, 273 deselected; 15:57 |
| `python3 tools/publish_scrub.py` | 0 | 5209 tracked files, 0 violations |

`eta-rxncat case check` on the case: exit 0, `OK`.

## Ledger

`hypergraph_updater.py --from-diff 2a019df --apply --slice OPR.0.10.6.3 --json`, once: exit 0, "no change" (the nodes were already flagged). Nodes `eta_rxncat_casestudy`, `_scaffold`, `_species_runner`; 9-node radius; no lore marked stale. `unmapped`: the three mission records, and untracked files (`spec/archive/`, `spec/process/`, three `.bak` settings files, `tests/test_hacf_readme.py`, `uma_LICENSE.txt`). `ensure-node --from-spec` was run again and changed nothing.

## Additions beyond the task list, for the auditor

- Tutorial: the opening sentence now says "a value derived from the energies of a published DFT study", step 4's heading is "Compare with the derived value", and the Limits bullet gives 0.9 and 0.1.
- `test_ir_case.py`: the two optional asserts were added (-244.2 against `verdict.json`; the label in both tutorial sections), and one test that the key `paper` is gone.
