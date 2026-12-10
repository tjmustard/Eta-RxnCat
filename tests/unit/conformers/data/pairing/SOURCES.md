# Sources of the pairing hard cases (OPR.0.10.4.8)

TJ's rule (12-07): nothing third-party is read before its licence is. Route per case follows his
Q-D4 "B, if that fails A" and Q-RT4: route B is a published benchmark set whose source **and**
terms are verified permissive; route A is a structure built with the method recorded.

## Route B, checked first: TMCONF40 (and the conformsd set)

- **TMCONF40** (Bursch, Hansen, Pracht, Kohn, Grimme, *Phys. Chem. Chem. Phys.* 2021, 23, 287,
  DOI 10.1039/D0CP04696E): a web search on 12-07 found the paper (RSC, open access) and no
  licence or terms for the dataset itself. Nothing was downloaded or opened. **Route B failed for
  want of verified terms.**
- **The conformsd SI 002 data**: held by the lead until licence evidence is shown; none was
  shown. Not opened.

## Route A, per case (all constructed by `tests/unit/conformers/pairing_cases.py`)

Every geometry is written in that file from stated numbers, or embedded by RDKit (BSD) with a fixed
seed; nothing is copied from a third party.

| Case | Route | Method and geometry | Why route B was not used |
|---|---|---|---|
| OH rotamer pair (F9) | A | `oh_rotamer_pair`: n-alkanol O(CH2)70H, ETKDG embedding with random coordinates (seed 11, 213 atoms), then the O-H hydrogen turned 120 degrees about the C-O axis | TMCONF40 holds metal complexes, no long alkanol; no verified terms anyway |
| eta5-Cp | A | `cp_methyl_metal`: Fe, Cp ring (C-C 1.42 A, radius 1.208 A, 1.65 A above the metal, H radially at C-H 1.08 A), a methyl at -2.05 A; rotors turned; 0.01 A Gaussian noise; all five M-C bonds present | no verified terms |
| eta2-alkene | A | `eta2_alkene_metal`: Pd over a 1.36 A C=C at 2.10 A, both M-C bonds | no verified terms |
| Metal hydride | A | `metal_hydride`: Ir-H 1.60 A, Ir-CH3 2.05 A; M-H is its own class | no verified terms |
| Agostic C-H | A | `agostic_methyl`: Ti-CH3 with one H at 1.14 A from C and 1.85 A from Ti (gap 0.71 A) | no verified terms |
| int4atrans | shipped | `tests/e2e/data/cases/ru-metathesis-martinez2022/xyz/int4atrans.xyz` (sources cleared in the v0.10.0 case's own record; unchanged here). Ru0-H79 is 2.215 A against the 2.22 A cutoff; H79 bonds N75 (1.055 A) and Ru is its third-nearest atom | n/a |

TJ's Ir Cp*/hydride SI was not used: its licence was not verified in this slice.

## Licence evidence

- RDKit (BSD-3-Clause), numpy, scipy (BSD-3-Clause): installed metadata, project licence gate.
- spyrmsd 0.9.0 (MIT classifier, PyPI JSON, 12-07); rustworkx 0.18.1 (Apache-2.0); networkx 3.7
  (BSD-3-Clause). Only the dev group; never imported by `src/`.
- iRMSD 0.2.0 (`pprcht/irmsd`): LGPL-3.0, read from the PyPI JSON metadata (12-07) before anything
  was installed; its one base dependency is numpy (BSD-3-Clause). TJ Q-O1 B (12-07 15:11Z): an isolated
  venv outside every repo, `irmsd==0.2.0` from the manylinux x86_64 wheel with `--no-deps` and
  `--require-hashes` (sha256 `3f2467ffaadc06f2077f952bbcbb0cc76f0a20aff631df9b886812d01741e4e5`
  from the PyPI metadata), plus numpy. No file in that venv was opened, listed, grepped or
  summarised; only the published README (the CLI's name and usage), `irmsd compare --help` and the
  program's result line were read. Its stderr is discarded unread; a non-zero exit is recorded as
  the exit code alone. Never imported by `src/` or any test except as a subprocess.
- molalign/conformsd (GPL-3.0): no binary exists; nothing was installed, opened or read.

## Hard cases II and CX3 rotors (OPR.0.10.5.5)

All route A, constructed by `tests/unit/conformers/pairing_hard_cases.py` from stated numbers or
embedded by RDKit (BSD) with a fixed seed; nothing is copied from a third party. Each other
structure gets a fixed proper rigid move (seed 20261210).

| Case | Method and geometry |
|---|---|
| ML6 near-spherical | `ml6`: FeF6, Fe at the origin, six F at 2.0 A on the axes; a non-rotational relabelling of the F, and one F moved 0.2 A or 0.9 A sideways |
| BINOL atropisomers | `binol_pair`: BINOL embedded (seed 7), the C2-C1-C1'-C2' dihedral set to +70 deg, and its mirror image (-70 deg) |
| eta5 -> eta3 slip | `cp_fe_cl`: CpFeCl (the Cp geometry of `cp_methyl_metal`, Fe-Cl 2.20 A); the metal slipped 0.652 A, under the centroid of three adjacent ring carbons |
| mu-H bridge vs terminal | `mu_hydride`: (CH3)Ir(mu-H)Ir(CH3), Ir-Ir 2.90 A, the H 1.761 A from each Ir, or terminal on one Ir at 1.60 A |
| CX3 rotors | `cx3_chain` (1,1,1-trihalopentane, seed 7), `cx3_small` (CX3-CN, CF3-CH3, seed 7) in the 94-atom frame, `cx3_top` (tops for the candidate tests), `with_donor` (a water H 2.0 A from one X) |

The CX3 contact test uses RDKit's van der Waals radii (`GetRvdw`, Bondi-type; Bondi, A. *J. Phys.
Chem.* 1964, 68, 441-451, DOI 10.1021/j100785a001, checked on Crossref 12-10).

The import ban (red team L-5) is built from module names and licences only:
- `irmsd` 0.2.0: LGPL-3.0, read from its PyPI JSON licence field (12-10).
- `molalignlib`: no PyPI release; GPL-3.0, read from the GitHub repository's licence field
  (12-10). No code of either was opened.
