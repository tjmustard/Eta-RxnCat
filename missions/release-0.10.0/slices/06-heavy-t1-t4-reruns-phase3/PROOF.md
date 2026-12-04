# PROOF - OPR.0.10.0.6 Heavy Tiers 1–4 reruns on GFN2 then UMA, Tier 1 s-cis supplement row, acceptance rows and the Phase 3 row

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

All sections are in `proof/01-execute.md`.

| Proof contract item | Where | State |
|---|---|---|
| Per-run host check, job line, exit, wall, `openconf_max_out` | §2 | shown: eight runs, no refusal, no cap kill |
| Per-run gate outcomes, pass -> fail flips | §3 | shown: two flips, one cause (t3.gfn2, t4.gfn2) |
| Eight `tier_delta.json` sha256 and summary | §4, §11 | shown |
| R16b table beside PM10 | §5, §11 | shown |
| `git show --stat` of the candidates commit | §7 | **pending the operator's commit** |
| Generated acceptance rows and generator exit | §6 | shown (`8eb39c6`) |
| Phase 3 row body | §11 | shown; not yet for TJ (slice 12 appends) |
| Required-check exits, commit sha, updater output | §9 | shown |
| TS confirm/reject table | §8, §11 | shown: 19 lines, none `mode_unavailable`; TJ's verdicts empty |

## Artifacts

- proof/01-execute.md - guard CONCERNING: Tiers 1-4 ran on both engines; two gated rows flipped on GFN2 (a TS node with no searched sample has no audit); candidates await the operator; suites 4650/4647 exit 0
- proof/02-qa.md - qa PASS: Tiers 1-4 on both engines judged: candidates e50b534 166/166 blobs = MANIFEST, record byte-equal on regeneration, 2 recorded GFN2 topology flips, 19-line TS table complete, suites 4649/4646 exit 0

## Residue / caveats

- Candidates are not committed yet and are not fixtures; only TJ promotes.
- `ts_topology_records_allowed_forming` fails on GFN2 Tiers 3 and 4 for a TS with no searched
  sample. TJ has since ruled; slice 13 (replan 7, `49a3037`) changes the row and re-judges from a
  copy of this slice's acceptance root.
- The Phase 3 row waits for slice 12's CREST blocks before TJ sees it.
- Deviations for the auditor: `proof/01-execute.md` §10.
