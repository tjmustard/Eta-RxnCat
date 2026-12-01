# Candidate: DFT TS refinement of TS1a_n (v0.8.0 slice 15, OPR.0.8.0.15)

Unverified output awaiting review; not a fixture. Commands: uma, dft, rerun.
Level: M06-2X/6-31G(d), Cartesian d, density fitting; TS start: the lowest UMA ensemble member.

- `report.json`: reported values (ΔG‡ at 1 M and 1 atm, the window, |ΔE| against Liu, the
  projected ensemble cost). Nothing in it is gated.
- `gates.json`: the G9 gated items.
- `command.*.json`, `host_check.*.json`: each command's host check, wall time, RSS and VRAM peaks,
  engine constructions and calls.
- `plan.json`, `scheduler_run.json`, `run_data.json`: the full plan's run (the DFT command).
- `ts1a_n.m062x.xyz`: the refined transition state.

Free energies, and so every ΔG‡ here, use the quasi-RRHO treatment of Grimme, Chem. Eur. J.
2012, 18, 9955, DOI 10.1002/chem.201200497.

References:

- Structures, window, reference energies and barriers: Liu, Paton, Kim, Liang, Houk, J. Am. Chem.
  Soc. 2013, 135, 15642, DOI 10.1021/ja408437u (Supporting Information).
- M06-2X: Zhao, Truhlar, Theor. Chem. Acc. 2008, 120, 215, DOI 10.1007/s00214-007-0310-x.
- 6-31G(d): Hehre, Ditchfield, Pople, J. Chem. Phys. 1972, 56, 2257, DOI 10.1063/1.1677527;
  Hariharan, Pople, Theor. Chim. Acta 1973, 28, 213, DOI 10.1007/bf00533485.
- Density fitting basis: Weigend, Phys. Chem. Chem. Phys. 2006, 8, 1057, DOI 10.1039/b515623h.
- UMA: Wood et al., Adv. Neural Inf. Process. Syst. 2025, 38, 143528, DOI 10.52202/085713-4310.
- PySCF: Sun et al., J. Chem. Phys. 2020, 153, 024109, DOI 10.1063/5.0006074. GPU4PySCF: Li et al.,
  arXiv:2407.09700; Wu et al., arXiv:2404.09452.
