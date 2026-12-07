---
slice: OPR.0.10.4.8
candidate_sha: d7d3a79e4e1fb332473cbb9e54ede1b566663c36
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence: 7 mutations caught (refinement by 22
  assertions after a hang); iRMSD equals eta on 31 of 32 block pairs; D ends
  cross (0.536 vs 0.321 A); full pytest 5531 passed; ruff, format, mypy, scrub
  exit 0"
---

# Slice 08 builder evidence (not a QA verdict)

Start a714f2e, branch feature/eta-rxncat-v0.10.4. Every heavy command went through
`hacf-host.py job run --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c '<hostcheck cpu> && <cmd>'`; no
`--gpu`; no engine ran. Nothing is wired: `conformers/pairing.py` is imported only by its tests and
the measurement scripts, and no released number moves (the nine released case plans are seeds-only,
so the pairing is never built for them; count first).

## Authorised deviations from the SPEC text

1. **Item 8, oracles (lead rulings 1 and 2, 12-07; TJ Q-O1 = B, 15:11Z).** The SPEC says pre-built
   binaries only. Ruling 1 (13:59Z) ran spyrmsd only after the stop rule fired (no pre-built iRMSD or
   molalign binary exists). Ruling 2 replaced that for **iRMSD only** with a guarded pip install in an
   isolated venv; molalign stays out. The SPEC was not edited.
2. **rustworkx 0.18.1** is accepted as a dev dependency (spyrmsd 0.9.0 needs it); spyrmsd runs on its
   networkx backend (`set_backend("networkx")` in `tests/oracle/oracle_tools.py`); graph-tool is not installed.
3. **Pre-ruled policy pin move:** `tests/unit/test_test_policy.py` `DESELECTED_MARKERS` gains
   `oracle` (old tuple: gpu, xtb, crest, mlip_mace, mlip_uma, slow, acceptance, e2e).

## Licence log (item, licence, where read, date, code opened)

| Item | Licence / terms | Where read | Date | Code opened |
|---|---|---|---|---|
| HNA (Vásquez-Pérez, JCTC 2026) | paper, DOI 10.1021/acs.jctc.6c00545 | SI pseudocode S1, S2, S3, Figure S1 (TJ-approved PDF) | 12-07 | no code; pseudocode only |
| iRMSD 0.2.0 | LGPL-3.0 | PyPI JSON metadata, before install | 12-07 | **no**: the venv's files were never opened, listed, grepped or summarised |
| iRMSD dependency numpy 2.5.5 | BSD-3-Clause | PyPI metadata (iRMSD's only base dependency) | 12-07 | no |
| molalign/conformsd | GPL-3.0 | repository licence only | 12-07 | **no**; nothing installed |
| CREST 3.0.2 / Pracht 2025 method | paper only | DOI 10.1021/acs.jcim.4c02143 | 12-07 | no code |
| spyrmsd 0.9.0 | MIT | PyPI metadata | 12-07 | no (imported as a test-only dependency, never read) |
| rustworkx 0.18.1 | Apache-2.0 | PyPI metadata | 12-07 | no |
| networkx | BSD-3-Clause | installed metadata | 12-07 | no |
| TMCONF40 (route B for hard cases) | no verifiable data licence found | paper abstract page, web search | 12-07 | nothing downloaded; route A used |
| scipy, numpy, RDKit | BSD-3-Clause | installed metadata | 12-07 | no |

The GPL and LGPL sources (iRMSD, molalign/conformsd, conformsd) were never read.

## Venv and install safety

- Isolated venv at the user's data directory, `eta-rxncat/oracles/irmsd-0.2.0/` (outside every
  repository; created with `python3 -m venv`; no uv). Pin `irmsd==0.2.0`, wheel
  `irmsd-0.2.0-py3-none-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl`, **sha256
  `3f2467ffaadc06f2077f952bbcbb0cc76f0a20aff631df9b886812d01741e4e5`** (from the PyPI JSON, enforced by
  `pip install --no-deps --only-binary=:all: --require-hashes`; exit 0), then numpy 2.5.5 (exit 0).
- The README's CLI name and usage, `irmsd compare --help` (exit 0) and the program's result line are the
  only things read. stderr goes to `/dev/null` in the harness (`irmsd_value`); a non-zero exit is
  reported as the exit code alone (`oracle failed: exit N`). Every iRMSD exit in this slice was 0.
- iRMSD is run as `irmsd compare --inversion off` (its default `auto` may match a mirror image; the
  pairing never reflects). It is never imported by `src/` or any test, only run as a subprocess; the
  `oracle` marker is default-skipped and is not in the wheel.
- eta's venv: `uv add --dev --no-sync` then the sanctioned sync only. numpy **2.4.6** (unchanged),
  torch **2.13.0+cu129**, fairchem imports. `uv.lock` side effect: two `cuda_bindings 12.9.11`
  win_amd64 wheel lines were dropped by the re-lock (no version moved); new packages rustworkx and spyrmsd.

## Tests (commands and exits)

- `uv run --no-sync pytest -q -p no:cacheprovider tests/unit/conformers/test_pairing.py`: 26 passed (exit 0).
- `.venv/bin/python -m pytest -m oracle tests/oracle` with `ETA_RXNCAT_IRMSD` set: 10 passed, 1 skipped
  (the molalign test, no binary; exit 0). Without the variable the iRMSD tests skip cleanly.
- Hard cases, each with its route: OH rotamer pair (213 atoms), eta5-Cp (ring 72 deg and methyl 120 deg),
  eta2-alkene, metal hydride, agostic C-H: route A, constructed or RDKit-embedded (TMCONF40 failed
  route B: no verifiable data licence); int4atrans: the shipped Ru structure (Ru0-H79 2.215 A against
  the 2.22 A cutoff; H79 bonds N75 only). Per-case detail: `tests/unit/conformers/data/pairing/SOURCES.md`.

## Mutations (builder, in throwaway copies of `src/` through the line; the SPEC says auditor, in a worktree)

Script `s08-mutate.py` (scratch; sha256 `0db5c68a4df825852a790e8d449e03bb63d2006b2cd5ee55108ab55684050156`) copies `src/`, applies
one mutation, and runs `test_pairing.py` with `PYTHONPATH` on the copy. The checkout was never touched.

| Mutation | Tests that fail (count) | Note |
|---|---|---|
| S3 replaced by per-part Hungarian | 1: `test_h_coordinates_swapped_between_methyls_are_not_a_free_assignment` | the first run **passed everything**: the t-Bu turn test did not catch it, so this test was added |
| refinement skipped after an assignment | none by assertion: the 240 s per-run timeout (a hang) | recorded as a hang, not a catch |
| refinement reduced to atom degree | 22 | the catch for the refinement item |
| single start (no fit starts, no grid) | 8, incl. the multi-start, aryl and exact-minimum tests | |
| reflection allowed | 5, incl. `test_mirror_image_is_not_matched` | |
| displacement check dropped | 2: the OH test and `test_same_structure_operators` | |
| guard skipped | 3, incl. the near-cutoff and agostic tests | |
| count check after the guard | 1: `test_guard_is_never_built_for_one_structure` | |

The SPEC asks for each mutation to be caught by exactly one test; several are caught by more. The
unmutated run is 26 passed (exit 0). Mutation JSON/log: scratch `s08-mutations-full.json`.

## D, B, B_H, bias, cost (the page `docs/prd/v0.10.4/DEDUP_BODY_08.md`, sha256 `0e1f0a9f70bf5c2820b239ddba6732d11003dc3b9deffd35a559edc9edfb78df`)

Scripts (sha256): `common.py` 5d6b359f7f5dc289fadd9fc5144352c04d1489acafb235e5cd4e91bc59ded479,
`measure.py` 8eed3b4d1501253a423da6de3ec2822b0047c744573dc87502de7e25ec598e93,
`bench.py` afbdd21bf51c5941b2b4ce27e77b60efa8a0b0ca2e296db79ef0fa1a18051bb4,
`irmsd_blocks.py` 3e15359f2c89f00101e6f12d716ba439665dca498a2573a7580ce79811730982,
`body.py` 3eb8a3a28dfa80e4e220944ba4d38d6455b9d9d00a3dbeb4802a1858a96995a4; the chain script `s08-chain.sh`
(scratch) 8586906c5a1274380f00784d9ac7d82c39d2dbf621fd5f5e226f93b1b1f37140.

- **D has no gap.** The largest displacement of a pair under 0.125 A RMSD is 0.536 A (NHC TS5RR; CPA 0.507;
  Ru 0.000) and the smallest displacement of a really distinct hard-case pair is 0.321 A (the moved hydride).
  The ends cross, so Q-D1 A's midpoint (0.428 A) is not a separating value. The page reports both ends and
  flags it for TJ; the displacement limit is an argument, never a default.
- **B = 0.3063 A** (Ru cis, pair 1-3, a forming pair; 0.1260 Ru trans, 0.0687 NHC, 0.0433 CPA) and **B_H = 0.2487 A**
  (Ru trans); rule and per-block sources on the page.
- **Before/after kept counts** (greedy first-kept, 0.125 A): NHC TS5RR 45 -> 77 (85 of the 86 before-merges that
  the pairing declines differ in a hydrogen), CPA 17 -> 19, Ru cis 24 -> 24, Ru trans 13 -> 13. NHC's 45 is today's
  code on ADR-0096's heavy-only fallback; the 77 uses the midpoint D 0.428 A only so a number exists.
- **Bias:** the unconstrained per-class Hungarian prototype's mappings are non-automorphic on 138 of 276 (Ru cis)
  and 40 of 78 (Ru trans) pairs; 0 of 13,530 (NHC) and 0 of 4,465 (CPA); 0 same/different flips at 0.125 A. The
  implemented `pair_rmsd` raises `PairingError` on a non-automorphic mapping; none was raised.
- **Cost vs M-6c:** CPA's 95-start pre-dedup with the pairing: 22.3 s, peak RSS 131 MiB, 444 pairs, 17 kept,
  against M-6c 1,987 s / 10,351 MB and slice 04's chunked 1,141.6 s / 470 MiB; today's code replayed on the CPA
  block took 613.8 s (534 MiB). Per pair 36 to 54 ms, tree 26 to 109 nodes.
- **Guard events** per block are on the page with each atom's class size k and RT ln k; the recomputed singleton
  sets equal the stored ones.

## Oracles

- spyrmsd 0.9.0, networkx backend: agrees with `pair_rmsd` to 1e-14 on 16 small sets; it cannot run on the four
  blocks, the OH pair and int4atrans (more than 5,000 automorphisms; its search is exponential).
- iRMSD 0.2.0: equals eta's RMSD to 1e-6 A on 31 of 32 block pairs (member 0 against 1 to 8 on every block);
  higher on one (Ru TS_cis member 7: iRMSD 0.7609 A, eta 0.7418 A); never lower. On small sets it is higher on
  two of CC(C)(C)O's conformers (0.314 vs 0.305 A and 0.668 vs 0.530 A). All exits 0; stderr unread.
- molalign/conformsd: could not run (no binary).
- `oracle` marker: `ETA_RXNCAT_IRMSD=<entry point> pytest -m oracle tests/oracle`, 10 passed, 1 skipped.

## Disclosures

- An inline probe on di-t-butylbenzene with a 10M automorphism cap ran past the 120 s foreground limit and was
  stopped with TaskStop; re-run on small molecules with cap 5,000 and `ulimit -v`.
- The first mutation run hit its 900 s timeout on the refinement-skipped mutation (a hang); later runs use a
  240 s limit per mutation.
- Tiny oracle pairs (about 2 s) and the 26-test file ran directly, not through the line.
- DOI check: the SPEC and ADR-0098 cite a ChemRxiv preprint DOI (10.26434/chemrxiv.10002011) that the DOI
  handle service and DataCite do not resolve; it is not cited in any file of this slice. README References gained
  three Crossref-verified entries (Vásquez-Pérez 2026, Pracht 2025, Bursch et al. 2021).
- Deviations from the paper: neighbour multiset in the refinement; deterministic starts plus a rotation grid
  (departs from the SPEC's list of starts; needed to meet exactness against `permutations_and_atoms` +
  `min_rmsds`); parts hold equal counts on the two copies.

## Suites (commands and exits)

- `ruff check .`: exit 0 ("All checks passed").
- `ruff format --check . --extend-exclude spec/archive,spec/process` (the format oracle): exit 0, 1482 files already formatted.
- `mypy`: exit 0, no issues in 113 source files.
- Full default suite through the line, `uv run --no-sync pytest -q -p no:cacheprovider`, after every code and
  README edit: **exit 0, 5531 passed, 2 skipped, 271 deselected in 918 s** (the `oracle` marker is among the
  deselected, as `crest` is). An earlier full run (909 s) had one failure, `test_every_cited_doi_is_in_the_readme_references`
  (the three papers were not yet in the README's References); fixed, and the run above is the clean one.
- `python3 tools/publish_scrub.py`: exit 0, 4709 tracked files, 0 violations (new files staged first; rerun after this proof).
