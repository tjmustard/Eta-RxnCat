---
slice: OPR.0.10.3.5
candidate_sha: 12ad504875c3cb4d5419aa1625519e27bc7da3fd
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: lead fix 12-05 22:30Z, metal bond rule
  to v0.10.5; 63 passed; scrub 0"
---

# Lead fix 12-05 22:30Z (builder evidence, not a QA verdict)

Fix round on slice 05 after `1fd26f4`. Text only; no engine run and no full suite (the lead's
instruction for a one-line text change).

- CHANGELOG `[0.10.3]`, Known issues: the metal bond rule "(v0.10.4)" now reads "(planned with
  charged-species support, v0.10.5)". It was planned with the charged-species work, which the
  renumbering moved to v0.10.5. The section's other old-or-new number, "Sampled conformer ensembles
  are planned for v0.10.4", is correct as it stands.
- `docs/prd/v0.10.3/DISCREPANCIES.md`: DV-12 logs the old version numbers left outside the touches
  (ADR-0094, `docs/case-studies/POLICY.md`, the mission SPEC); none changed.
- `.venv/bin/python -m pytest -q -p no:cacheprovider tests/unit/test_references.py
  tests/unit/test_package.py`: exit 0, 63 passed.
- `python3 tools/publish_scrub.py`: exit 0, 4516 tracked files, 0 violations.
- `progress --event executing` (detail with `escape_tracking: v1`) then `executed`: exit 0.
- The updater was not run again: it ran once for this slice, and the changed files are already
  covered by that run's dirty nodes or are mission records.

The verdict's suite rows are those of `55cb08a`; the tree after this fix differs from it in text
and mission records only.
