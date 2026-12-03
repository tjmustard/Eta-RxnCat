---
id: OPR.0.10.0.1
slice: 01-openconf-dependency-adapter
mission: release-0.10.0
status: active
stage: wip
verified: "2026-12-03 against scaffold (hyper_scope slice create)"
created: "2026-12-03"
intent: "Add openconf 0.0.21 as a core dependency on Python 3.12+ behind a deterministic, RNG-isolated, version-guarded adapter with a per-ligand metal-molecule builder, and commit openconf's Cu TS with its provenance and model terms."
depends_on: []
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: null
parent: null
hacf_touches: [pyproject.toml, uv.lock, README.md, src/eta_rxncat/conformers/openconf_sampler.py, src/eta_rxncat/conformers/__init__.py, tests/unit/test_openconf_sampler.py, "tests/e2e/data/openconf_cu/**", "docs/prd/v0.10.0/**", "docs/licences/**", tools/licence_gate.py, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: openconf dependency, deterministic adapter, metal molecule build and the Cu TS data

## Intent

Add openconf 0.0.21 as a core dependency on Python ≥ 3.12 behind a pure, deterministic, RNG-isolated,
version-guarded adapter `eta_rxncat.conformers.openconf_sampler`, including the per-ligand
metal-molecule builder (C-1), and commit openconf's Cu TS with its provenance (mission R1, R1a–R1d;
G1; TJ Q-O1 A, Q-O4 B; red team H-3, M-4, M-9, L-1, L-2, L-4, L-5, L-7, C-1).

Context the builder needs:
- **Dependency (R1).** `pyproject.toml`: `openconf==0.0.21` in `dependencies`; `requires-python =
  ">=3.12,<3.14"`. Regenerate the lock in the same commit with `uv lock` in the main checkout (SR-5),
  then the one allowed sync `uv sync --extra gpu --extra mlip-uma --extra opt-geometric`. **PM6:**
  `git diff --stat uv.lock` plus the changed package list; only openconf and the removed
  `python_full_version < '3.12'` forks may change. Any version move on 3.12 (numpy 2.4.6 / 2.5.5
  forks included): stop and report to the lead before committing.
- **Licence (R1, L-1, L-2).** `tools/licence_gate.py --profile base` exits 0 and lists openconf 0.0.21
  MIT. The licence inventory row records the closure numpy / rdkit **2026.9.2** / Pillow and "CSD-derived
  torsion statistics as redistributed in RDKit (BSD-3)".
- **Adapter (R1a).** Public openconf names only (`generate_conformers`,
  `generate_conformers_from_pose`, `ConformerConfig`, the preset configs). `search_minimum(mol,
  settings)` / `search_from_pose(mol, frozen, settings)` return eta-order coordinates,
  `ff_energy_kcal_mol` (provenance only) and `generated_before_truncation`. Settings: `preset`,
  `max_out`, `pool_max = max(preset.pool_max, max_out)` unless set, `n_steps`,
  `energy_window_kcal_mol`, `random_seed ≥ 1`, `num_threads = 1`. RNG: save `random.getstate()` and
  `np.random.get_state()`, restore in `finally`; docstring "not thread-safe; one call at a time per
  process". Version guard via `importlib.metadata.version("openconf")` →
  `openconf_version_mismatch`. Errors → the mission's T7 closed codes (`openconf_sanitize_failed`,
  `openconf_no_conformers`, `openconf_atom_order_changed`, `openconf_ligand_bond_orders_failed`,
  `openconf_error:<Class>`). Input contract: explicit H, `NoImplicit` on every atom; a mol without it is
  refused (L-5).
- **Metal molecule build (R1c, C-1; lead ruling).** `build_openconf_mol(state, bonds)`: organic
  fragments `DetermineBonds(charge=0)`; a fragment with a metal (mission Contracts' Z set) → remove the
  metal(s), `DetermineBonds` per ligand at charge 0, then +1, then −1, first whose connectivity equals the
  perceived graph wins; metal–ligand bonds single; `NoImplicit`; an undeterminable ligand →
  `openconf_ligand_bond_orders_failed`. Never change connectivity or `perceive_bonds`.
- **Cu TS data (R1d, M-9, PM9).** Fetch `tests/data/hydrocupration_ts.xyz` from github.com/rowansci/openconf
  at tag v0.0.21 into `tests/e2e/data/openconf_cu/hydrocupration_ts.xyz`; its sha256 must be
  `09a88294cc6db72d788264a90e7a62d6a35dfbc35eab03aaa619e4247eb9a604` (else stop). `SOURCES.md`: repo URL,
  tag, commit `73090f0` (file added), sha256, the MIT notice (Rowan / Corin Wagen), "optimised with
  OMol25 eSEN-small; no paper; a reproducibility example, not a literature comparison". **PM9:** read
  the OMol25 / eSEN-small model terms at their source (the model card and licence files, not a summary);
  quote the URL and the text about outputs in SOURCES. If they restrict use or redistribution of
  outputs: stop and report to the lead before committing the xyz.
- **Determinism across forks (R1b, SR-4):** the adapter tests pass in both uv.lock numpy forks; the proof
  shows both runs (extras env 2.4.6; a no-extras scratch env 2.5.5 outside the repo).
- `docs/prd/v0.10.0/DISCREPANCIES.md` opened with the mission's DV-01..DV-04 rows.
- **Seat rules (mission §5 Slice rules SR-1…SR-7 are normative):**
  - SR-1 `python3 tools/publish_scrub.py` exits 0 before each commit; placeholders in proofs; no queue
    ids, seat addresses or home paths in commit messages.
  - SR-2 no heavy runs here; the CPU suite goes through the host line with `--ram-mb 4096` and the
    in-slot host check; exit 75 = resubmit.
  - SR-3 never read `spec/archive/` or `tests/candidate_outputs/`; only TJ promotes.
  - SR-4 seed ≥ 1, one thread, RNG restored; both numpy forks.
  - SR-5 `uv run --no-sync` always; index first; updater once after the commit; Write/Edit; named
    files; no push; commit footer `Agentic-Assistant: OpenRig (Claude Code harness) · model <model-id>`
    + `Agentic-Framework: HACF v<version> (OpenRig)`; no co-author trailer.
  - SR-6 openconf cited as software (repo, version, commit); verified DOIs only; no PDFs.
  - SR-7 clean room: never open Eta_Scripts or nMap.

## 1. The Confidence Mandate

**Score: 9/10.** The licence closure, wheel = tag, the Python constraint, organic determinism across
forks and the C-1 build's numbers are all measured (architect, red team). Residual: PM6 (a 3.12
version move would stop the slice) and PM9 (model terms not yet read).

## Mini-requirements

1. eta installs on Python 3.12–3.13 with openconf 0.0.21 pinned; the lock diff is only openconf and the
   removed `< '3.12'` forks; the licence gate exits 0 listing openconf MIT.
2. The adapter is deterministic (two calls byte-equal), leaves the global RNG unchanged, refuses seed
   0, a non-`NoImplicit` mol and `max_out > pool_max`, and maps every failure to a closed code.
3. The Cu TS built by `build_openconf_mol` sanitizes and every pose-search sample has its worst aryl
   ring < 0.1 Å out of plane with the frozen atoms byte-equal; the radical count is recorded.
4. The adapter tests pass in both numpy forks.
5. The Cu TS file is byte-exact (sha256 above) with SOURCES carrying provenance and PM9's quoted terms.

## 3. Implementation Plan (Task List)

- [x] `python3 .agents/scripts/hyper_codegraph.py index` (`index: ok`).
- [x] PM9: read the model terms; stop-and-report if restrictive.
- [x] pyproject + `uv lock` + the allowed sync; PM6 diff recorded; stop on a 3.12 move.
- [x] Licence inventory row; README Installation "Python 3.12–3.13".
- [x] `openconf_sampler.py`: settings, RNG guard, version guard, closed codes, `build_openconf_mol`.
- [x] Cu TS file + SOURCES; DISCREPANCIES opened.
- [x] Unit tests (determinism, RNG, seed 0, NoImplicit, pool_max, codes, Cu planarity) in both forks.
- [x] Required checks; scrub; commit named files; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** import openconf private modules or pass `num_threads != 1`.
- **DO NOT** change `perceive_bonds`, connectivity or any species/TS code path (slices 02–04 do).
- **DO NOT** commit the Cu TS if PM9 restricts outputs, or if its sha256 differs.
- **DO NOT** text-merge or hand-edit `uv.lock`; never a bare `uv sync`.
- **DO NOT** use openconf FF energies for anything but provenance.

## Proof contract

- [ ] PM6: the lock diff stat and changed packages (requirement 1); the licence gate output.
- [ ] Adapter test results in both numpy forks, with the RNG-state and seed-0 tests named
      (requirements 2, 4).
- [ ] The Cu TS build: sanitize result, sample count, worst ring out-of-plane per sample, frozen
      drift, radical count (requirement 3).
- [ ] PM9: the URL and quoted terms; the Cu TS sha256 (requirement 5).

## Source material

- Mission §5 R1–R1d, T7, Contracts, Measurements (PM6, PM9); red team rev 1 C-1 table; licence
  verification (architect); `src/eta_rxncat/conformers/ts_sampler.py:214` (`_fragment_mol`).

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- None (first slice). Slices 02 and 03 build on the adapter; slice 04 uses the Cu TS file.
