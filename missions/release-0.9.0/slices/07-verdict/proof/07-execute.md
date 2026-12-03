---
slice: OPR.0.9.0.7
candidate_sha: 38e32d9
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: ruff, format oracle, mypy exit 0; pytest
  4301 (extras) and 4298 (no extras) passed; Tier X 6 passed; E2E acceptance 0
  skips; verdict generated"
---

# Execute proof: OPR.0.9.0.7 verdict, README, CHANGELOG, design export and the 0.9.0 bump

Builder record, not a QA verdict. `Start` is `7ac5598` (TJ's promotion commit). Commits: `cbb9429`
(version, README, CHANGELOG, DISCREPANCIES, design export), `a471b4e` (no-extras suite required by
the verdict generator), `d883d6a` (the version-pin fix), `38e32d9` (the generated verdict); the
ledger flags, progress rows, ticks and this proof follow as the closing commit. No push, no tag.
Every ΔG, ΔG‡ and ΔΔG‡ quoted is quasi-RRHO: Grimme, Chem. Eur. J. 2012, 18, 9955, DOI
10.1002/chem.201200497.

## Gates (requirement 1)

- TJ's Phase 3 answer: all of Part A = A (verbatim below).
- `git merge-base --is-ancestor 68fd553 HEAD` exit 0; `git merge-base --is-ancestor 68fd553
  origin/main` exit 0; `git branch -r --contains 68fd553` lists `origin/main`. `v0.8.0^{commit}` is
  `68fd553b34fe954f793b303b779811dd965eef58`. Merged into this branch at `d14af12`. No fetch.
- Fixtures: `git show --name-only 7ac5598` lists 118 paths, all under `tests/fixtures/v0.9.0/`.

## Verdict runs (evidence directory `verdict-090`, run sha `d883d6a`)

| Run | Exit | Seen |
|---|---|---|
| `ruff check .` | 0 | All checks passed |
| `ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1157 files already formatted |
| `mypy` | 0 | no issues in 104 source files |
| `pytest`, extras (numpy 2.4.6) | 0 | 4301 passed, 1 skipped, 248 deselected |
| `pytest`, no extras (numpy 2.5.5) | 0 | 4298 passed, 4 skipped, 248 deselected |
| Tier X `-m "integration and xtb" tests/integration`, `ETA_RXNCAT_ACCEPTANCE=1`, MemoryMax=3G scope | 0 | 6 passed, 0 skipped, 100 deselected |
| E2E skip check `pytest tests/e2e`, `ETA_RXNCAT_ACCEPTANCE=1` | 0 | 685 passed, 0 skipped, 130 deselected |
| `python3 tools/publish_scrub.py` | 0 | 0 violations before each commit |

Python commands in the main checkout were `uv run --no-sync`; `ETA_RXNCAT_XTB` set and `TMPDIR` on
disk. The main full run collected the untracked installer scaffold `tests/test_hacf_readme.py`,
which passes; it and `docs/ROADMAP.md` stay untracked. Skips: the extras one is
`test_console_script_smoke_skipped` (torch is installed); the four no-extras ones are
`test_engine_keying` fairchem tests.

Each suite ran as one host-queue job:
`python3 <hacf-host> job run --job s07-<suite> --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c
'<hostcheck> && <suite>'`, job exit 0 for all four (default 02:09Z, no extras 02:17Z, Tier X
02:23Z, E2E 02:26Z on 12-03). The in-slot host checks passed with MemAvailable 18.9 to 19.6 GiB
(floor 6 GiB); one small foreign tooling pytest was recorded.

The no-extras venv was a scratch directory outside any worktree (`uv export --locked
--no-emit-project`, `uv venv`, `uv pip install -r`, then `uv pip install --no-deps -e <root>`);
the main `.venv` was not synced (numpy 2.4.6 before and after). It is removed after the runs.

`python3 tests/e2e/acceptance_record_v090.py verdict docs/prd/v0.9.0/ACCEPTANCE_RESULT.json
<evidence>` wrote the `verdict` key (exit 0; 78 lines added, none changed): status pass, E2E skips 0.

### The red first run (evidence kept as `verdict-090-red-a471b4e`)

At `a471b4e` both default suites exited 1 with the same two failures:
`test_a_run_whose_embedding_succeeds_is_byte_equal_to_the_start_sha[default]` and `[fallback]`,
`$.eta_version: '0.9.0' differs from '0.8.0'` (extras 4298 passed; no extras 4295). The cause is
the version bump against a pinned record. Lead ruling: set `eta_version` aside in that comparison,
no re-snapshot. `d883d6a` does that: the live value must equal the package version, every other
field is compared, and the snapshots and sha256 pins are unchanged.
`test_the_record_comparison_still_catches_a_real_change` shows a moved float, a changed string and
a wrong version still fail (12 passed in each fork). No verdict was generated from the red run.

## Other requirements

- Requirements 2 and 3: `test_identity.py`, `test_references.py`, `test_package.py`,
  `test_doc_refs.py` and `test_publish_scrub.py`: 345 passed (before `cbb9429`), and all are in the
  green full suites. `uv lock` changed only the eta-rxncat version line.
- Requirement 4: CHANGELOG `[0.9.0]` states the `topology_policy: gate` default and cites slice
  06's exclusion list, has the Documentation entry and Known issues.
- Requirement 5: all 14 DV rows marked resolved with their slice. Both draft sha256 values matched
  (`7391d163…`, `b6240303…`); two `publish_scrub.py export` calls exit 0; no bare `<seat>`,
  `<home>`, `<queue-item>` or `<planning>` in either export.

## Ledger

Index `ok`. The slice's `node_id` is null, so `ensure-node` was not run.
`hypergraph_updater.py --from-diff 7ac5598 --apply --slice OPR.0.9.0.7 --json` once, after the
verdict commit, exit 0: dirty `eta_rxncat_cli`, `eta_rxncat_scaffold`,
`eta_rxncat_species_runner`; radius adds `integration`, `reporting`, `review`, `scheduler`,
`selectivity`; `lore_stale_candidates` empty. `unmapped` holds the three mission files this slice
writes and untracked files that were there before it (settings backups, `spec/archive/`,
`spec/process/`, the installer scaffold, `uma_LICENSE.txt`).

## Deviations for the auditor

1. Files outside the slice's touches: `tests/unit/test_package.py` (version string),
   `tests/unit/orchestrator/test_no_embedding_plan.py` (lead ruling above) and
   `tests/e2e/test_acceptance_record_v090.py` (the test of the generator change).
2. The generator was extended: `verdict` now also requires `default_noextras` and fails closed.
3. The design export read the byte-identical precompile drafts (sha256 checked), not the archive.
4. The README also gains an `eta-rxncat summary` row in the command table.
5. The oracle says plain `uv run`; every run used `uv run --no-sync` (lead venv rule).
6. The relay of TJ's answers lists A1 to A5, A5b and A7, not A6 (slice 06's item 6 offers no
   choice); the CHANGELOG says "all of Part A".

## TJ's Phase 3 answer, verbatim (advisor relay; the queue id is replaced by `<queue-item>`)

> # TJ answers: eta v0.9.0 review batch (all items)
>
> Answers row <queue-item>. TJ reviewed the bundle himself, then answered each item one at a time, between about 00:58Z and 01:10Z on 12-03.
>
> ## TJ's visual notes, verbatim (before the answers)
> > For eta:
> > Transition state: N_14 (sample 0, 5959f811dc0c) looks like a good TS to me.
> > Transition state: O_13 (sample 8, 0f297072d20e) is bad.
> > Transition state: O_13 (sample 10, f3fed990c6b5)  looks good to me.
> > Transition state: O_13 (sample 6, 512a1b72f208)  looks good to me
> > As for the other failures, it seems like confirmational search led to unrealistic geometries, which, when optimized, changed bonding and broke down the system before it could truly do transition state searching, I feel like better confirmational searching approaches would fix many of the problems that we're seeing here. Otherwise, the rest look really good. There are some issues with these nitrosobenzene proline transition states, but it's a known issue, I think
>
> ## Answers, verbatim option labels
> **Part A** (the release gate; all answered):
> - **A1:** "A: Audit holds, notes kept (Rec)". The visual audit holds. His notes above are recorded as observations.
> - **A2:** "A: Confirm 1.55–2.55 Å (Rec)"
> - **A3:** "A: Promote all 8 (Rec)"
> - **A4:** "A: Accept UMA result (Rec)"
> - **A5:** "A: Accept report-only (Rec)"
> - **A5b:** "A: Ship, fix next release (Rec)". The fix direction is his CREST-plan Q0 = C: pinned-bounds ETKDG, then CREST.
> - **A7:** "A: Accept, log your calls (Rec)". The exclusions stand as they are. Add to the backlog, as evidence that the connectivity check may be too strict (to look at with the conformer-search work):
>   - TJ judged TS_dma_O O_13 samples **6 (512a1b72f208)** and **10 (f3fed990c6b5)** to be GOOD TSs, though both were excluded as connectivity_changed;
>   - he judged sample **8 (0f297072d20e)** BAD, which agrees with the exclusion;
>   - N_14 sample 0 (5959f811dc0c) is good.
>   - His diagnosis: conformer search gives unrealistic geometries that change bonding on optimisation before the TS search.
>
> **Part B:** "A: Bulk session after push (Rec)". One bulk lore session with the v0.6.9 review page after the push, at a time TJ chooses. Include the ADR-0050 note in it.
>
> **Part C:**
> - **C1:** "A: 8 GiB from v0.10.1 (Rec)": `--ram-mb 6144` for builds and E2E; a cap kill means stop and report.
> - **C2:** "A: Small chore slice (Rec)": after the push, through the ledger writer, audited.
> - **C3:** "A: v0.10.x polish list (Rec)"
>
> ## Next
> Part A is complete, so promote per A3, run slice 07 (version bump, CHANGELOG, README, verdict), and push v0.9.0 under TJ's standing "push when it passes". Report the pushed refs to me. Commit the v0.6.9 kit files first, as the operator asked.
