---
slice: OPR.0.10.0.1
candidate_sha: ce8738a
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: ruff, format oracle, mypy exit 0; pytest
  4324 (extras) and 4321 (no extras) passed via the host line; base licence gate
  14 packages 0 failures; Cu TS 7 samples worst ring 0.0255 A"
---

# Execute proof: OPR.0.10.0.1 openconf dependency, adapter, metal build and Cu TS data

Builder record, not a QA verdict. `Start` is `808522e`; the code commit is `ce8738a`. The task
ticks, field notes, progress rows, ledger flags and lore stale marks follow in the closing commit.
No push, no tag. `<home>` stands for the home directory, `<tmp>` for the seat's disk scratch.

## PM6: lock diff (requirement 1)

`uv lock` exit 0 ("Resolved 159 packages"; "Added openconf v0.0.21"; contourpy, networkx and scipy
keep only their 3.12 versions). `git diff --stat uv.lock`: `1 file changed, 69 insertions(+), 582
deletions(-)`. A parse of both lock files by (package, version):

- added: `openconf 0.0.21`; no package gained a new version;
- removed versions, each for `python_full_version < '3.12'` only: contourpy 1.3.3, networkx 3.6.1,
  scipy 1.17.1;
- resolution markers lose the `python_full_version` clause; numpy 2.4.6 / 2.5.5 forks are kept;
- wheel hashes: 421 removed (3.11 wheels); 4 added: openconf's wheel and sdist, and two
  `cuda-bindings 12.9.11` `win_amd64` wheels (cp312, cp313) at an unchanged version.

The allowed sync `uv sync --extra gpu --extra mlip-uma --extra opt-geometric` exit 0 (installed
openconf 0.0.21 and rebuilt eta-rxncat). `importlib.metadata.version("openconf")` = `0.0.21`, numpy
`2.4.6`, rdkit `2026.09.2`. `openconf` has no `__version__` attribute.

## Licence gate (requirement 1)

A runtime-only env in `<tmp>` from `uv export --frozen --no-dev`, installed with `uv pip install
--offline`, then `python -I tools/licence_gate.py --profile base`: `14 packages, 0 failures`, exit
0; `openconf 0.0.21 expression MIT pass`. The record is `docs/licences/openconf.md`.

## Adapter tests in both numpy forks (requirements 2, 4)

`tests/unit/test_openconf_sampler.py`: 23 passed, exit 0, in the extras env (numpy 2.4.6) and in
the no-extras env (numpy 2.5.5). RNG and seed tests:
`test_the_global_rng_states_are_unchanged`,
`test_the_rng_states_are_restored_when_openconf_raises`, `test_seed_zero_is_refused[0]` and
`[-1]`; determinism: `test_two_calls_are_byte_equal_and_in_the_input_atom_order`.

## Cu TS build (requirement 3)

`build_openconf_mol` returns (it sanitizes) with the perceived connectivity; 8 aromatic rings.
`search_from_pose`, frozen = Cu plus first shell `[0, 1, 78, 79, 80, 81]`, preset
`transition_metal`, window 100 kcal/mol, seed 42: 7 samples, `generated_before_truncation` 7.
Identical in both forks:

| Sample | Worst aryl ring out of plane / Å | Frozen max drift | Byte-equal |
|---|---|---|---|
| 0 | 0.0146 | 0.0 | yes |
| 1 | 0.0132 | 0.0 | yes |
| 2 | 0.0255 | 0.0 | yes |
| 3 | 0.0084 | 0.0 | yes |
| 4 | 0.0099 | 0.0 | yes |
| 5 | 0.0049 | 0.0 | yes |
| 6 | 0.0093 | 0.0 | yes |

Radical count: 2 (one on each P).

Other presets on the same pose (extras env, windows 10 / 100): rapid 1/1, ensemble 1/1,
spectroscopic 1/1, docking 2/3, analogue 1/1, macrocycle 1/1, transition_metal 3/7 samples; the
worst ring over all of these was 0.0329 Å and every frozen drift 0.0. The presets with a final
refinement return a non-finite force-field energy for this complex (recorded as `None`).

## PM9 and the Cu TS file (requirement 5)

`sha256sum` of the fetched file, the committed file and the index blob:
`09a88294cc6db72d788264a90e7a62d6a35dfbc35eab03aaa619e4247eb9a604`. Terms read at
<https://huggingface.co/facebook/OMol25/resolve/main/LICENSE> and `.../README.md`, revision
`9a8827c74c0da5292f74344ed3d50d726408cce1`; the URLs, hashes and quoted passages are in
`tests/e2e/data/openconf_cu/SOURCES.md`. Builder's reading: no restriction on using or
redistributing outputs as such (acknowledgement in a publication; no presenting outputs as
human-generated or using them against third-party rights), so the file was committed.

## Full checks

| Command | Exit | Seen |
|---|---|---|
| `uv run --no-sync ruff check .` | 0 | All checks passed |
| `ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1194 files |
| `uv run --no-sync mypy` | 0 | 105 source files |
| host line job, extras (`--ram-mb 4096`, in-slot host check, `timeout 3000 ... pytest -q`) | 0 | numpy 2.4.6; 4324 passed, 1 skipped, 248 deselected |
| host line job, no extras (same, scratch venv) | 0 | numpy 2.5.5; 4321 passed, 4 skipped, 248 deselected |
| `python3 tools/publish_scrub.py` | 0 | 3358 tracked files, 0 violations |

Host line commands: `hacf-host.py job run --job exec100-01-extras|-noextras --rig eta-rxncat-hacf
--ram-mb 4096 -- bash -c '<hostcheck> && <pytest>'`. Both admitted with `hostcheck: ok`. After the
full runs, one docstring line was added to `openconf_sampler.py`; ruff, format, mypy and the 23
adapter tests (both forks) were rerun afterwards, all exit 0.

## Ledger and lore

- `ensure-node --from-spec` exit 2 (the SPEC's frontmatter has no `node_id`). The new node
  `eta_rxncat_openconf_sampler` (the mission's planned id) was registered with `--id --dimension
  Module --files ... --allow-shared --depends-on eta_rxncat_core --spec-refs OPR.0.10.0.1`, exit 0;
  `hyper_ledger.py validate` ok. The adapter file is shared with `eta_rxncat_conformers`, whose
  `conformers/**` glob covers it. The Cu data stays with `eta_rxncat_species_runner`, which owns it.
- `hypergraph_updater.py --from-diff 808522e --apply --slice OPR.0.10.0.1 --json` exit 0, run
  once. Dirty: cli, conformers, core, hw_probe, openconf_sampler, scaffold, species_runner, store.
  The radius adds energetic_span, engines, enumerator, integration, mapping, optimize, reporting,
  review, scheduler, selectivity, thermo, topology_audit. `unmapped` holds mission files and
  untracked files outside this slice; no file of the code commit is unmapped.
- Lore marked stale by the updater's hook: ADR-0078 to ADR-0084 (all PROPOSED).

## Deviations for the audit

1. The licence record is `docs/licences/openconf.md` (the SPEC's touches), not a row in
   `docs/licence-inventory.md`, which says Python wheels are not listed there.
2. `CHANGELOG.md` gained the Breaking section (mission R1); it is not in the slice's touches.
3. `generated_before_truncation`: openconf does not report its pool size. When `max_out <
   pool_max` and a cut is possible, the adapter runs the same seeded search a second time with
   `max_out = pool_max` and no final refinement, and counts. This costs a second search.
4. An organic fragment gets charge 0 only (R1c). A failure there raises
   `openconf_ligand_bond_orders_failed` instead of `ts_sampler`'s single-bond fallback. Measured: a
   free acetate anion and a Cu-bound NMe2 amide fail this way.
5. Formal charges from the ligand step are copied; radicals are not (sanitizing assigns them).
6. The ledger node was registered with explicit flags (above).
7. `pyproject.toml` also gains `openconf.*` in the mypy `ignore_missing_imports` override.
8. README `References` gained openconf as software; the paper citations stay with slice 07 (R19).
