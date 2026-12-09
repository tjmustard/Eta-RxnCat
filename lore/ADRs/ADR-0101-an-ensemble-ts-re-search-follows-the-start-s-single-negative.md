On a TS re-search that starts from a converged seed's core (the TS ensemble path), when the start's own rigid-projected Cartesian Hessian has **exactly one** eigenvalue below −1.0e-3 Eh/Bohr², P-RFO's first step follows that mode instead of the forming-only overlap pick. It is opt-in per plan (`TSEnsembleOptions.research_initial_mode: single_negative`), and in v0.10.4 only CPA's `uma.ens.plan.yaml` declares it. **This is interim:** v0.11.0's TS rule replaces it.

**Exception to ADR-0034 (CANON).** ADR-0034 makes the initial TS mode the maximum overlap with the forming-bond stretch, refused below 0.60. This decision is a narrow exception to it: only on the first step of an ensemble re-search whose plan declares `research_initial_mode: single_negative`, and only when the start has exactly one negative mode, that mode is followed with no overlap floor. Everywhere else ADR-0034 holds unchanged, and this exception ends when v0.11.0's TS rule supersedes this decision.

**The rule.**
- **Scope:** the first step of each re-search only. Every later step, the Bofill refresh and every P-RFO option are unchanged.
  - The seed search, refine re-optimisation and every plan that does not declare the setting keep the forming-only pick.
- **The Hessian:** the start's own, the first exact Hessian P-RFO evaluates there, so no engine call is added.
- **"Negative":** a projected eigenvalue below −1.0e-3 Eh/Bohr² (strict). This is one constant, not a plan field.
  - Basis: the reaction eigenvalue is −0.0185 (major seed TS), −0.0175 (minor seed TS) and −0.0169 (a minor member), and the next is +2.6e-5 to +3.4e-5 (the architect's `diag.json`).
  - It changes only through a new ADR.
- **Zero, or more than one,** below the bar: the forming-only pick as before, including its `no_reaction_mode` failure. The message also names the count.
- **There is no overlap floor** on the followed mode. The structure identity gate (A2) and the absolute orientation check (ADR-0100, ε 0.5 Å³) still judge every result.
- **The record:** each search records the rule used, the negative count, the followed mode and its forming overlap, and the overlap the forming-only pick would have had (`InitialModePick`, on the search result and on each ensemble member or exclusion; omitted when unset, so every existing record keeps its bytes).

**Keys.**
- The rule lives in its own module. `prfo.py`, whose bytes are the optimizer identity and key every cached `ts_opt` row of every case, is not edited.
- The setting enters only the re-search `ts_opt` key (`opt.initial_mode`, plus the new module's source sha), and only when declared.
- The seed, pre-relaxation, CREST and every other case's keys are unchanged. CPA's ensemble rerun recomputes only its re-searches (both pathways) and what follows from them.

**Why (the diagnosis, spec-architect, 12-09; `<home>/.cache/eta-rxncat-tmp/arch-cpadiag/handback.md`).**
- All 10 of CPA's TS-1-major re-searches failed `no_reaction_mode` before step 0. One deterministic failure was repeated 10 times: every start carries the converged UMA seed's frozen core.
- That TS is nearly synchronous: C5–C10 1.725 Å, C0–C1 1.728 Å, mode components +0.72/−0.71. The forming-only stretch captures 0.568 of its single negative mode, which is under the 0.60 bar; the runner-up is 0.392.
- Minor's TS is asynchronous (pick 0.74), so minor kept 5 members. Its crest:7 (86 % weight) is synchronous, and 2.41 kcal/mol below the minor seed, so it flips the ensemble ee.
- So the sign of CPA's ensemble ee hinged on major members the pick could not search.

**TJ's decision, 12-09, via the advisor, verbatim:**
- ~04:40Z: "CPA TSs are all good." (His review of every CPA start, mode and face sign found no scrambling.)
- ~04:41Z: "C: fix now (~1 day)".

The lead and the advisor recommended D. TJ chose C knowing the push slips about a day and that v0.11.0 replaces the code.

**Alternatives not taken:**
- **(A)** forming-minus-breaking stretch in the pick (major 0.799): edits `prfo.py`, so every cached `ts_opt` key in every case invalidates.
- **(B)** a lower `min_initial_overlap` for CPA: per level, so it also widens the bar for the seed and for minor.

**Replaced by:** v0.11.0's TS rule (TJ: imaginary mode only, exactly one, score all bonds; `<home>/.hacf/eta-rxncat-hacf/drafts/ts-validation-option-c/V0110-INPUTS.md` ~123-128 and ~147). When it lands, this decision is superseded and the opt-in setting is retired.

Slice: OPR.0.10.4.15. Gates the v0.10.4 push alongside ADR-0100.
