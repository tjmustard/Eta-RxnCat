On a P-RFO TS search on a `pyscf_gpu_cpu` level, a step whose predicted **and** actual energy changes are both smaller than `ENERGY_NOISE_FLOOR_HARTREE = 5e-6` Eh (0.0031 kcal/mol) is accepted iff the unprojected Cartesian gradient norm at the trial point is no larger than at the current point. Such an accepted step leaves the trust radius unchanged. Every other step, and every search on any other engine, keeps ADR-0033's test as it is.

**Exception to ADR-0033 (CANON).** ADR-0033 rejects a step on ρ < 0 or ρ > 3, with ρ the ratio of the actual to the predicted energy change. This decision is a narrow exception to it, applied only inside the noise band and only to TS searches that the scheduler builds for a `pyscf_gpu_cpu` level. Outside the band the ratio test, the 1e-8 `ratio_floor_hartree`, the trust update and every other P-RFO rule are unchanged.

**The rule.**
- **The band:** |predicted| < F and |actual| < F. If the predicted change is under F but the actual change is not, the energy moved by more than noise, and the ratio test judges the step.
- **In the band:** accept iff ‖g_trial‖₂ ≤ ‖g‖₂, using the gradient convergence is judged on. A rejected step in the band is a rejection as today (trust × 0.25, the rejection count, an exact Hessian).
- **F** is one module constant. It changes only through a new ADR.

**Keys.**
- The rule lives in its own module, `optimize/prfo_noise_aware.py`. `prfo.py` is not edited, so the optimizer identity (`src-` + sha256 of `prfo.py`) that keys every `ts_opt` row of every level is unchanged. That is the precedent of ADR-0101 and ADR-0103.
- The rule enters the key only of a `ts_opt` on a `pyscf_gpu_cpu` level, through `stage_key_options` (`opt.accept_test` and the module's sha). Every UMA and xtb key is unchanged.
- G-E (ADR-0103) and ADR-0101's re-search on such a level are refused, never silently dropped.

**Why 5e-6 Eh (measured, v0.10.7 slice 13 run r1 and slice 08's runs dftb and dft1 to dft3; TS1a_n at M06-2X/6-31G(d)).**
- The run-to-run noise of one DFT energy is 1e-7 to 5e-7 Eh, so a difference of two energies is at most 1e-6. The engine already treats 1e-6 Eh as DFT energy noise (`stability_noise_eh`).
- F is 5 times that difference bound. At |predicted| = F, noise moves ρ by at most 0.2.
- From the same start (max |dx| 3.1e-7 Å), dft1 accepted step 2 (ρ 0.652) and converged in 4 steps. r1 rejected it, rejected 6 in a row and failed `too_many_rejections` after 780 s, over the 654 s gate. Both runs' predicted and actual changes there were about 1e-7 Eh, while the gradient fell from 4.86e-4 to 3.1e-5 Eh/Bohr in both. dft1's step 3 was accepted only because its predicted change was under the 1e-8 floor.

**TJ's decision, 2026-12-28 PM Pacific, via the advisor, verbatim:** "A" (make the DFT TS search noise-aware inside v0.10.7, before slice 08's audit).

**Consequences.** Only the DFT TS refinement of `t3_ts1a_n_dft` is reached today. Its `ts_opt` key and the keys that follow from it move. No fixture is re-taken. UMA and xtb P-RFO keep the energy-only test. If UMA noise turns out to matter, that needs a new decision.
