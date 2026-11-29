# Energetic span worked examples: sources

The numbers in these JSON files were transcribed from the published papers below. Only state
energies, a few published outputs and short equation citations are kept; no figure, table layout
or passage is copied, and no PDF is committed. A value printed as a string keeps its printed
precision (`"5.3e2"` is a printed 530 with two significant figures). The tolerance of a
comparison follows from that precision: half of the last printed digit, on inputs and outputs.

Items marked `(to check)` are assumptions for TJ to confirm.

## Papers

- **ACR.** Kozuch, S.; Shaik, S. How to Conceptualize Catalytic Cycles? The Energetic Span
  Model. *Acc. Chem. Res.* **2011**, *44*, 101–110. DOI 10.1021/ar1000956. Used for eqs 6–9
  (p. 104), eq 12 (p. 106), the sum rule (p. 105) and Figure 1 (p. 102).
- **JCC.** Uhe, A.; Kozuch, S.; Shaik, S. Automatic Analysis of Computed Catalytic Cycles.
  *J. Comput. Chem.* **2011**, *32*, 978–985. DOI 10.1002/jcc.21669. Used for eqs 1–2 (p. 978),
  eqs 3a–3b and 4–5 (p. 980), the rule that a missing transition state takes the energy of the
  higher adjacent intermediate (p. 979), and Tables 1–3 (pp. 980–981).
- **CPC.** Kozuch, S.; Martin, J. M. L. The Rate-Determining Step is Dead. Long Live the
  Rate-Determining State! *ChemPhysChem* **2011**, *12*, 1413–1418. DOI 10.1002/cphc.201100137.
  Used only for its eq 16 (p. 1417): the three-step cycle with the TDTS before the TDI.
- **Singh.** Singh, S.; Sunoj, R. B. Mechanism and Origin of Enantioselectivity in Nickel
  Catalyzed Alkyl–Alkyl Suzuki Coupling Reaction. *J. Phys. Chem. A* **2019**. DOI
  10.1021/acs.jpca.9b04284. Used for path A of Table 1 and SI Table S2, from the accepted
  manuscript (pages "N of 25") and its SI.

## Files

| File | Source and page | Taken | Notes |
|---|---|---|---|
| `jcc2011_tables1_2.json` | JCC p. 980, Tables 1 and 2 | 10 state energies, ΔG_r, T = 323 K; TOF 530 h⁻¹, span TOF 610 h⁻¹, X_TOF (2 dp), TDI and TDTS | The paper computed only T2 and T5 and set the other transition states as above (p. 979); all ten values are printed. |
| `jcc2011_table3.json` | JCC p. 981, Table 3 | 16 state energies; TOF 1.6 h⁻¹, X_TOF (2 dp), TDI and TDTS | ΔG_r = −6.5 from Table 1. T = 323 K `(to check)`. |
| `acr2011_fig1.json` | ACR p. 102, Figure 1; pp. 104–106 | n = 6 labels (and n = 3, for the printed TOF ratio 1.45), ΔG_r; TOF 1.2 × 10⁻¹⁶ h⁻¹, X_TOF 0.7 and 0.3, TDI, TDTS, eq 9 case | Energies are E + ZPE read from figure labels, not G. ΔG_r = −21.6 is the shared end label. T = 298.15 K `(to check)`. The three association steps carry no transition state in the figure; they are filled by JCC p. 979's rule, which changes no published output. |
| `singh2019_path_a.json` | Singh p. 12, Table 1; p. 11; SI p. S9 | intermediates 2–6 and four transition states; δE 15.5 (TDI 2, TDTS 2–3) | Used only as a δE cross-check; T does not enter δE. Step 3 → 4 has no transition state in the table; filled by JCC p. 979's rule, which changes no result. |

## Singh: what is excluded

The cycle follows SI Table S2, whose intermediates are 2 to 6; state 7 is the end of the turnover
(ΔG_r). Two entries of Table S2 contradict the source's own equations and are excluded:

- TDI 5, TDTS 4–5 is printed −42.1; the equations give −43.1.
- TDI 6, TDTS 6–7 is printed −49.5; the transition state follows the intermediate, so the
  equations give 11.0.

Neither changes the largest value, 15.5.
