# v0.10.4 discrepancy register

The differences between the draft or compiled plan for v0.10.4 and the code, the data or the runs,
from mission `missions/release-0.10.4/SPEC.md`, its `NOTES.md` and the slice records.

**Status.** `open` means the row is logged and no audit has yet named it as satisfied. `resolved`
names the audited slice that settled it. An audit lists a row in its PASS handoff when its slice
satisfies it, and the scribe closes it at v0.10.4 docs time.

| Id | Draft or plan | Real code or data | Resolution | Slice | Status |
|---|---|---|---|---|---|
| DV-01 | `case.yaml` and the plans' TS bindings declare the same breaking bonds | The CPA case lists `breaking_bonds [[0, 1]]` on its TSs; its shipped seeds-only plans declare none | The shipped plans are exempt from `plan_bonds_differ` by name; plans added from v0.10.4 are checked; the exemption is in CPA's SOURCES.md | 02 | open |
| DV-02 | `refine.py` was outside slice 02's touches | Its refine level rebuilt the TS request from the forming bonds only, so a declared breaking pair or allowed H move was dropped there | The lead ruled it a declared outside-touch of slice 02 (12-07 00:00Z); a unit test and a mutation cover it | 02 | open |
