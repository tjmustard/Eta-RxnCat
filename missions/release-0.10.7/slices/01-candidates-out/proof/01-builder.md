---
slice: OPR.0.10.7.1
candidate_sha: 901d89b37cca81fa6705a170a6c1323c784222d4
artifact_type: guard
verdict: CLEAR
money_evidence: "1,283 files removed by name, 284 candidates unchanged; suites 6014p/1s and 5931p/84s, equal to Start; scrub 0"
---

# Builder proof, OPR.0.10.7.1: the old candidate files and the proof screenshots leave

Start `760d1e8`, code commit `901d89b`. No file under `tests/candidate_outputs/` and no screenshot was opened, hashed or printed. `<scratch>` is a folder outside the repository.

## 1. Lists before the removal

Made from names only (`git ls-tree -r -z 760d1e8`, filtered by the SPEC's rules).

| Group | Count |
|---|---|
| candidates `v0.3.0` to `v0.10.0` | 1,013 |
| candidates `v0.10.1` | 29 |
| candidates `v0.10.4/cpa-*` | 80 |
| PNGs, release-0.7.0 slices 09 / 13 / 16 / 18 | 38 / 52 / 46 / 22 |
| PNGs, release-0.8.0 slice 12 | 3 |
| total | 1,283 |

Candidates by folder: v0.3.0 10, v0.4.0 3, v0.5.0 9, v0.6.0 10, v0.7.0 74, v0.8.0 273, v0.9.0 346, v0.10.0 288, v0.10.1 29, v0.10.4 80. The 161 PNGs were all the PNGs under `missions/`.

## 2. Who removed them

The builder. `git rm -q --pathspec-from-file=<list>` ran once for each list, exit 0 both times. Nothing was refused.

## 3. The diff

`git diff --name-status --no-renames 760d1e8..901d89b`: 1,283 D, 13 M. The deleted names are exactly the two lists (`cmp` exit 0).

Modified: `CHANGELOG.md`; the five `PROOF.md` files of SPEC section 2 (one added line each); `tests/e2e/acceptance_record_v040.py`; `tests/e2e/test_accept_v040.py`; this mission's `PROGRESS.md` and `mission.yaml`, the slice's `PROGRESS.md` and `SPEC.md` (records); `spec/compiled/architecture.yml` (`ensure-node`).

## 4. What stays

284 files stay under `tests/candidate_outputs/` (`.gitkeep` 1, v0.10.2 31, v0.10.3 43, v0.10.4 117, v0.10.5 38, v0.10.6 54). Path and blob id lists at Start and after the removal are identical (`cmp` exit 0). `docs/prd/v0.4.0/ACCEPTANCE_RESULT.json` is unchanged (`git diff --quiet` exit 0).

## 5. Suites

Each ran as one host-line job: `hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb 4096 --wait-s 3600 -- bash -c '<host check> && <command>'`, `TMPDIR` on disk, `PYTHONDONTWRITEBYTECODE=1`, `ETA_RXNCAT_XTB` set, the host check first and blocking. The with-extras command first probes CUDA.

Commands:
- with extras: `ETA_RXNCAT_SI_DIR=<si> uv run --no-sync pytest -rs -p no:cacheprovider`
- no extras, as GitHub runs it: `UV_PROJECT_ENVIRONMENT=<scratch>/venv-noextras uv sync --frozen` (exit 0), then `env -u ETA_RXNCAT_SI_DIR <scratch>/venv-noextras/bin/python -m pytest -rs -p no:cacheprovider`

| job | tree | exit | passed | skipped | deselected | wall | peak RSS |
|---|---|---|---|---|---|---|---|
| `s0107-01-start-extras` | Start | 0 | 6014 | 1 | 267 | 1255.6 s | 2841 MB |
| `s0107-01-start-noextras` | Start | 0 | 5931 | 84 | 267 | 1062.8 s | 1679 MB |
| `s0107-01-final-extras` | slice | 0 | 6014 | 1 | 267 | 1311.8 s | 2288 MB |
| `s0107-01-final-noextras` | slice | 0 | 5931 | 84 | 267 | 1093.4 s | 2044 MB |

job=s0107-01-start-extras rc=0 at=2026-12-20T07:01:33Z
job=s0107-01-start-noextras rc=0 at=2026-12-20T07:19:36Z
job=s0107-01-final-extras rc=0 at=2026-12-20T07:42:22Z
job=s0107-01-final-noextras rc=0 at=2026-12-20T08:28:19Z

The skip lines at Start and on the slice are identical in both states. With the SI there are 0 `SI not supplied` skips (CPA, NHC, Ir); the one skip is the torch-installed case. The slice runs were on the staged tree; the commit differs from it only by `ensure-node`'s five ledger lines.

## 6. Gates

| check | command | exit | result |
|---|---|---|---|
| ruff | `uv run --no-sync ruff check .` | 0 | passed |
| format oracle | `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1727 files formatted |
| mypy | `uv run --no-sync mypy` | 0 | 116 source files |
| lore | `python3 .agents/scripts/hyper_lore.py validate` | 0 | `validate: ok`, with the two warnings below |
| scrub, before the commit | `python3 tools/publish_scrub.py` | 0 | 4091 tracked files, 0 violations |
| stories | `python3 .agents/scripts/hyper_stories.py --mission missions/release-0.10.7 --require` | 1 | `uncovered stories: US2, US5, US7, US8` |

The stories exit is the lead's named deviation: those stories belong to the held slices 03 to 06 (mission NOTES).

Lore warnings from this removal, not fixed here (the SPEC forbids changing an ADR): ADR-0027's anchor `tests/candidate_outputs/v0.3.0/**` now matches no path. ADR-0040's `t3_n4_unmapped.yaml` anchor is from v0.10.6 slice 10.

## 7. Ledger

- `ensure-node --from-spec` exit 0: `eta_rxncat_scaffold` files 47 to 52 (the five `PROOF.md`), none dropped. It skipped three glob touches (their files are gone) and the two e2e files other nodes own.
- `hypergraph_updater.py --from-diff 760d1e8 --apply --slice OPR.0.10.7.1 --json` exit 0, once: nodes `eta_rxncat_mapping`, `eta_rxncat_scaffold`, `eta_rxncat_species_runner` dirty; blast radius 12 nodes; `lore_stale_candidates` empty. `unmapped` holds the removed files, this slice's records and the untracked local files.
- Its code-graph part reported `status: error` ("truncated: changed_has_more, truncated"; the diff is too large), so the radius comes from the git diff and the node files only.
- `hyper_codegraph.py index` at the start: `index: ok`.

## 8. Deviations and notes for the audit

1. **SPEC defect, stated deviation (lead ruling: keep it).** SPEC section 3 lists `PROMOTED_FILES` for removal as used only by `merge`. `check()`, which stays, reads it for a `pass` record, so removing it would raise `NameError`. It stays, moved above `TOP_KEYS`. It holds three file names and looks up no commit.
2. The line added to each `PROOF.md` is the SPEC's text, dated 2026-12-14 (TJ's approval). The removal itself was 2026-12-20, which the CHANGELOG entry says.
3. The module docstring's `commands.json` sentence went with the `merge` usage lines: only `merge` read that file. Its first line no longer says "Merge".
4. The two final suite jobs were submitted to the host line at the same time, each with its own `TMPDIR`. The host ran them one after the other (07:20 to 07:42, 08:10 to 08:28).

No third-party code or data was read (SR-7: nothing to record). No push, tag, history rewrite, `git gc` or reflog change.
