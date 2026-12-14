## Context

ADR-0077 gives each forming-bond element pair a distance window, and wants every reference distance at least 0.10 Å inside it on both
sides. ADR-0086 set the H–C window to 1.2 to 1.9 Å for every forming H–C bond. It also said that a release using the paper's L1_R
(Faiges 2021, DOI 10.1021/acs.organomet.1c00450) would need a ruling by TJ, because that structure's forming C–H is 1.2695 Å. It clears 1.2
by only 0.0695.

v0.10.6 is that release. TJ, 2026-12-13: "B: window starts at 1.15 Å". The alternative was an exception for this one structure.

## Decision

1. **`("C", "H")` in `FORMING_DISTANCE_WINDOWS_ANGSTROM` becomes (1.15, 1.9).** It applies to every forming H–C bond. The upper bound,
   the other pairs, the global window and the 0.10 Å rule don't change.
2. **A reference distance can come from a structure outside git.** The four Ir structures aren't committed (ADR-0099), but their forming
   distances are. The containment test reads those numbers, and a test that needs the SI checks them against the structures.

**A correction to ADR-0086.** It suggests a lower bound of "at most 1.17 Å". 1.17 misses the 0.10 by 0.0005 Å. The highest bound that works
is 1.1694, so 1.15 clears it by 0.0195.

## What it costs

A formed C–H bond is about 1.09 Å. The window now starts 0.06 Å above that, where it used to start 0.11 above. So a geometry with the H almost
on the carbon can pass the distance check. The checks on the imaginary mode, its overlap and its bond scores still apply to it.

## What changes today: nothing that is stored

The window only widens, so no accepted TS can be refused. A refused TS could only pass if its C–H lies between 1.15 and 1.20 Å. None of
these does:

| Set | Forming H–C bonds | Shortest |
|---|---|---|
| Committed run plans (104 of 108; the other four are NHC's, which form C–C bonds) | 10 | 1.3585 Å (Ir L2_S) |
| Committed Cu saddles | 6 | 1.5196 Å |
| TSs TJ judged (ADR-0086's census) | 8: 7 good, 1 bad | 1.2695 Å, the paper's L1_R. The bad one is at 2.07 Å |
| Ir saddles on UMA | 4 | 1.366 Å (L1_R) |

- **Not checked:** members that an earlier sampling run refused and didn't store.
- **No plan digest or stage key holds the window,** so cached stages stay valid.
- One stored record names the old window (`tests/fixtures/v0.10.0/cu_ts.uma/gate_diagnosis.json`). It says what was used then, and stays.

## Status

PROPOSED for mission OPR.0.10.6 (2026-12-13). Amends ADR-0086 (the lower bound, and its 1.17) and ADR-0077 (where a reference can live). The
v0.10.6 push waits for TJ's approval.
