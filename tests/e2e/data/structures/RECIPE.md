# The start recipe (v0.10.7)

How eta makes its own start structures: two starts for each of 12 transition states and one for each of
11 molecules, 35 files in all. `seeds.py` builds them from the table in this file (as data,
`recipe.json`) with RDKit alone, and `starts/` holds the result. This file and the script were
committed before any start, and before any search ran: recipe, start, search, result.

**The papers.** The reactions are those of two papers, and nothing else of them is used here.

| Paper | DOI | Here |
|---|---|---|
| Liu et al., 2013 | `10.1021/ja408437u` | The six transition states `TS1a_n`, `TS1a_x`, `TS1b_n`, `TS1b_x`, `TS3a`, `TS4a` and the eight molecules `cyclopentadiene`, `dimethoxybutadiene`, `dimethyltetrazine`, `bis_cf3_tetrazine`, `cyclopropene`, `cyclobutene`, `P1a_n`, `P1b_x` |
| Cheong et al., 2004 | `10.1021/ja0464746` | The six transition states `O_13`, `N_14_prime`, `N_14`, `N_Anti_12`, `O_Anti_10`, `O_Syn_11` and the molecules `proline_enamine`, `dimethylamine_enamine`, `nitrosobenzene` |

**What came from the 23 old structure files** (14 of Liu's, 9 of Cheong's, in the repository until
slice 10): the elements, the bonds and the atom order, and where the acid proton sits, read by a script
that prints no coordinate and no distance (section 1). **Who chose the orientations:** the plan's
architect, from the words of the papers and not from a figure or from a measurement on an old geometry.
The start distances are the round numbers of the plan TJ approved. No coordinate of either paper is in
this folder.

The sections below are the recipe as it was accepted, sections 1 to 6 of its Appendix B, unchanged.

## 1. Where each piece comes from

| Piece | Source |
|---|---|
| Elements, bonds and atom order | The 23 old files, read by `evidence/appendix_b/topology.py`. It prints no coordinate and no distance. Its output is beside it. **The ADR has to say so** |
| Where the acid proton sits | The same bond lists: on the acid O in `N_Anti_12`, on the nitroso N in `O_Anti_10` and `O_Syn_11` |
| Start distances | The plan TJ approved |
| Endo, exo, anti, syn, E, the rotamers and every angle | **Chosen by spec-architect** from the words, not from a figure and not measured on an old geometry |
| Which H of a CH2 has which number | The index lists already in the tests (H16 is the one that points away from the diene), and eta's own chain files |

**What I had read before choosing:** `e2e9/SOURCES.md` prints a few distances of the paper's Tier 5 TSs: the forming bonds (1.68 to 2.16 Å) and the acid hydrogen bonds (1.5 to 1.7 Å). None is used here. The 1.6 Å for the hydrogen bond is
the plan's number, a usual strong hydrogen bond, but it does fall in that range.

## 2. How to read the tables

- **Numbers are 0-based atom indices.** In the SMILES, the label is the index plus 1: `[C:8]` is atom 7. Every H is written.
- **Torsions** `a-b-c-d` are in degrees, IUPAC sign. "± 30" is the allowed deviation in the start.

| Rule | Meaning |
|---|---|
| `closer(A ; B ; C)` | The centroid of atoms A is at least 0.2 Å closer to the centroid of B than to that of C |
| `nearer(a ; b ; P)` | Atom a is at least 0.2 Å nearer to the centroid of P than atom b is |
| `sign(c, a, b, d)` = + or − | The sign of det[a−c, b−c, d−c], and its size is above 0.3 Å³ |
| `sameside(c, a, b ; u, w)` | u and w lie on the same side of the plane c, a, b, both by more than 0.3 Å³ in that determinant |

## 3. The 12 transition states

### Numbered SMILES

```
TS1a_n
  [C:1]1([H:9])=[C:2]([H:10])[C:7]([H:15])([H:16])[C:6]([H:14])=[C:5]1[H:13].[C:3]1([H:11])=[C:4]([H:12])[C:8]1([H:17])[H:18]
TS1a_x
  [C:1]1([H:9])=[C:2]([H:10])[C:7]([H:15])([H:16])[C:6]([H:14])=[C:5]1[H:13].[C:3]1([H:11])=[C:4]([H:12])[C:8]1([H:17])[H:18]
TS1b_n
  [C:1]1([H:10])=[C:2]([H:11])[C:7]([H:16])([H:17])[C:6]([H:15])=[C:5]1[H:14].[C:3]1([H:12])=[C:4]([H:13])[C:9]([H:20])([H:21])[C:8]1([H:18])[H:19]
TS1b_x
  [C:1]1([H:10])=[C:2]([H:11])[C:7]([H:16])([H:17])[C:6]([H:15])=[C:5]1[H:14].[C:3]1([H:12])=[C:4]([H:13])[C:9]([H:20])([H:21])[C:8]1([H:18])[H:19]
TS3a
  [C:7]1([H:12])=[C:8]([H:13])[C:9]1([H:14])[H:15].[c:1]1([C:11]([H:16])([H:17])[H:18])[n:2][n:3][c:4]([C:10]([H:19])([H:20])[H:21])[n:5][n:6]1
TS4a
  [C:7]1([H:18])=[C:8]([H:19])[C:9]1([H:20])[H:21].[c:1]1([C:14]([F:15])([F:16])[F:17])[n:2][n:3][c:4]([C:10]([F:11])([F:12])[F:13])[n:5][n:6]1
O_13
  [N:1]([C:2]([H:3])([H:4])[H:5])([C:6]([H:7])([H:8])[H:9])/[C:10]([H:11])=[C:12](\[H:13])[C:27]([H:28])([H:29])[H:30].[O:14]=[N:15][c:19]1[c:18]([H:24])[c:17]([H:23])[c:16]([H:22])[c:21]([H:26])[c:20]1[H:25]
N_14_prime
  [N:1](/[C:2](=[C:3](/[C:4]([H:16])([H:17])[H:18])[H:25])[H:15])([C:7]([H:19])([H:20])[H:21])[C:8]([H:22])([H:23])[H:24].[N:5](=[O:6])[c:12]1[c:11]([H:28])[c:10]([H:27])[c:9]([H:26])[c:14]([H:30])[c:13]1[H:29]
N_14
  [N:1](/[C:2](=[C:3](/[C:4]([H:16])([H:17])[H:18])[H:25])[H:15])([C:7]([H:19])([H:20])[H:21])[C:8]([H:22])([H:23])[H:24].[N:5](=[O:6])[c:12]1[c:11]([H:28])[c:10]([H:27])[c:9]([H:26])[c:14]([H:30])[c:13]1[H:29]
N_Anti_12
  [C@:1]1([C:2](=[O:3])[O:4][H:5])([H:6])[N:7](/[C:8](=[C:9](\[H:10])[C:33]([H:34])([H:35])[H:36])[H:37])[C:24]([H:25])([H:26])[C:27]([H:28])([H:29])[C:30]1([H:31])[H:32].[N:11](=[O:12])[c:13]1[c:14]([H:15])[c:16]([H:17])[c:18]([H:19])[c:20]([H:21])[c:22]1[H:23]
O_Anti_10
  [H:19][N+:21](=[O:20])[c:25]1[c:27]([H:31])[c:30]([H:23])[c:26]([H:24])[c:29]([H:22])[c:28]1[H:32].[H:1]/[C:2](=[C:3](\[N:4]1[C@:5]([H:10])([C:11](=[O:17])[O-:18])[C:6]([H:12])([H:13])[C:7]([H:14])([H:15])[C:8]1([H:9])[H:16])[H:33])[C:34]([H:35])([H:36])[H:37]
O_Syn_11
  [H:1]/[C:2](=[C:3](\[N:4]1[C:5]([H:10])([H:11])[C:6]([H:12])([H:13])[C:7]([H:14])([H:15])[C@@:8]1([H:9])[C:16](=[O:17])[O-:18])[H:33])[C:34]([H:35])([H:36])[H:37].[O:19]=[N+:20]([H:21])[c:22]1[c:24]([H:28])[c:27]([H:31])[c:23]([H:32])[c:26]([H:30])[c:25]1[H:29]
```

### Forming bonds, held atoms, frame and orientation

**Liu's six.** Both forming distances are 2.2 Å in the first start and 2.0 Å in the second.

| TS | Forming bonds | Held in the GFN2 step | Frame | Rules of the start |
|---|---|---|---|---|
| `TS1a_n` | 1–2; 3–5 | 1, 2, 3, 5 | 1, 2, 5 | closer(7 ; 0, 4 ; 6)<br>nearer(17 ; 16 ; 0, 1, 4, 5, 6)<br>sign(7, 2, 3, 17) = +<br>sign(6, 1, 15, 14) = + |
| `TS1a_x` | 1–2; 3–5 | 1, 2, 3, 5 | 1, 2, 5 | closer(7 ; 6 ; 0, 4)<br>nearer(17 ; 16 ; 0, 1, 4, 5, 6)<br>sign(7, 2, 3, 17) = −<br>sign(6, 1, 15, 14) = + |
| `TS1b_n` | 1–2; 3–5 | 1, 2, 3, 5 | 1, 2, 5 | closer(7, 8 ; 0, 4 ; 6)<br>sign(1, 0, 6, 2) = +<br>nearer(18 ; 17 ; 0, 1, 4, 5, 6)<br>nearer(20 ; 19 ; 0, 1, 4, 5, 6)<br>sign(6, 1, 16, 15) = + |
| `TS1b_x` | 1–2; 3–5 | 1, 2, 3, 5 | 1, 2, 5 | closer(7, 8 ; 6 ; 0, 4)<br>sign(1, 0, 6, 2) = +<br>nearer(17 ; 18 ; 0, 1, 4, 5, 6)<br>nearer(19 ; 20 ; 0, 1, 4, 5, 6)<br>sign(6, 1, 16, 15) = + |
| `TS3a` | 0–6; 3–7 | 0, 3, 6, 7 | 0, 6, 3 | closer(8 ; 4, 5 ; 1, 2)<br>sign(0, 1, 5, 6) = +<br>nearer(14 ; 13 ; 0, 1, 2, 3, 4, 5) |
| `TS4a` | 0–6; 3–7 | 0, 3, 6, 7 | 0, 6, 3 | closer(8 ; 4, 5 ; 1, 2)<br>sign(0, 1, 5, 6) = +<br>nearer(20 ; 19 ; 0, 1, 2, 3, 4, 5) |

- In words: in TS1a and TS1b, atoms 0, 1, 4, 5, 6 are the cyclopentadiene and 6 is its CH2. **Endo** puts the dienophile's other carbons under the C0–C4 bond, **exo** puts them under the CH2.
- In TS3a and TS4a, the cyclopropene CH2 (atom 8) lies over N4–N5. The other side, over N1–N2, is the same TS with other numbers, so this is only a choice of names.

**Cheong's six.** The forming distance is 2.0 Å in the first start and 1.8 Å in the second.

| TS | Forming bond | Held in the GFN2 step | Frame | Torsions of the start |
|---|---|---|---|---|
| `O_13` | 11–13 | 0, 9, 11, 13, 14 | 11, 13, 9 | 1-0-9-11 = 180 ± 30<br>5-0-9-11 = 0 ± 30<br>0-9-11-13 = 90 ± 25<br>9-11-13-14 = −60 ± 30<br>11-13-14-18 = −90 ± 30 |
| `N_14_prime` | 2–4 | 0, 1, 2, 4, 5 | 2, 4, 1 | 7-0-1-2 = 180 ± 30<br>6-0-1-2 = 0 ± 30<br>0-1-2-4 = 90 ± 25<br>1-2-4-5 = −60 ± 30<br>1-2-4-11 = 180 ± 30 |
| `N_14` | 2–4 | 0, 1, 2, 4, 5 | 2, 4, 1 | 7-0-1-2 = 180 ± 30<br>6-0-1-2 = 0 ± 30<br>0-1-2-4 = 90 ± 25<br>1-2-4-5 = 180 ± 30<br>1-2-4-11 = −60 ± 30 |
| `N_Anti_12` | 8–10 | 3, 4, 6, 7, 8, 10, 11 | 8, 10, 7 | 0-6-7-8 = 180 ± 30<br>23-6-7-8 = 0 ± 30<br>6-7-8-10 = −90 ± 25<br>7-8-10-11 = 0 ± 30<br>7-8-10-12 = 180 ± 30 |
| `O_Anti_10` | 1–19 | 1, 2, 3, 17, 18, 19, 20 | 1, 19, 2 | 4-3-2-1 = 180 ± 30<br>7-3-2-1 = 0 ± 30<br>3-2-1-19 = −90 ± 25<br>2-1-19-20 = 0 ± 30<br>1-19-20-24 = 180 ± 40 |
| `O_Syn_11` | 1–18 | 1, 2, 3, 17, 18, 19, 20 | 1, 18, 2 | 7-3-2-1 = 0 ± 30<br>4-3-2-1 = 180 ± 30<br>3-2-1-18 = 90 ± 25<br>2-1-18-19 = 0 ± 30<br>1-18-19-21 = 180 ± 60 |

| Acid proton | Bonded to | Hydrogen bond, 1.6 Å in both starts |
|---|---|---|
| `N_Anti_12`: H4 | acid O3 | H4···O11 (nitroso O) |
| `O_Anti_10`: H18 | nitroso N20 | H18···O17 (acid O) |
| `O_Syn_11`: H20 | nitroso N19 | H20···O17 (acid O) |

The torsions in words, in the order of the table:
1. **Anti or syn enamine:** the ring carbon that carries the acid is turned away from the C=C (180) or towards it (0). The second torsion holds the other ring carbon opposite, so the enamine N stays flat.
2. **Face:** the new bond comes from the side that carries the acid. For (S)-proline that is −90 for anti and +90 for syn. Attack there gives an R centre for anti and S for syn, and R is the known product.
   In the dimethylamine TSs the two faces are mirror images, and +90 is only a choice.
3. **Proline:** the nitroso N=O lies over the enamine C–C bond, so that the hydrogen bond can reach, and the phenyl points away.
4. **`O_13`:** N14 is gauche to the enamine, on the side of the CH's H. The phenyl points away from the enamine N.
5. **`N_14_prime` and `N_14`:** in N_14_prime the nitroso O is gauche and the phenyl is anti. In N_14 they trade places. **This is our own definition.** See section 8.

### What a search result must meet (R15, condition 2)

Committed before the search. It's wider than the start's rules, because a saddle may relax by more than 30 degrees.

| TS | The result counts if |
|---|---|
| `TS1a_n` | atom 7 is closer to the centroid of 0, 4 than to atom 6. eta's face descriptor then reads (1, 1) |
| `TS1a_x` | atom 7 is closer to atom 6. Face (−1, −1) |
| `TS1b_n` | the centroid of 7, 8 is closer to that of 0, 4 than to atom 6. Face (1, 1) |
| `TS1b_x` | the centroid of 7, 8 is closer to atom 6. Face (−1, −1) |
| `TS3a`, `TS4a` | atom 8 is closer to the centroid of 4, 5 than to that of 1, 2. Face (−1, −1) |
| `O_13` | torsion 0-9-11-13 is positive. Any rotamer about the new bond counts. The record gives torsion 9-11-13-14, and TJ sees the structure on the page |
| `N_14_prime` | torsion 0-1-2-4 is positive, and 1-2-4-5 is smaller in size than 1-2-4-11 |
| `N_14` | torsion 0-1-2-4 is positive, and 1-2-4-5 is larger in size than 1-2-4-11 |
| `N_Anti_12` | 0-6-7-8 is above 90 in size, and 6-7-8-10 is negative |
| `O_Anti_10` | 4-3-2-1 is above 90 in size, and 3-2-1-19 is negative |
| `O_Syn_11` | 7-3-2-1 is below 90 in size, and 3-2-1-18 is positive |

- The double bond stays E and the proline stays S. The bonds are those of the SMILES, judged by eta's existing check with the forming bonds left out.
- **The acid proton of the three proline TSs may end on either of its two atoms.** The result counts only if eta perceives it bonded to one of them **and it is at most 2.2 Å from the other**. The limit is fixed here, before any search.
  Report which atom holds it, and the distance to the other.

| TS | Proton | Starts on | May move to | Declare `allowed_h_moves` |
|---|---|---|---|---|
| `N_Anti_12` | H4 | O3 | O11 | `[4, 3, 11]` |
| `O_Anti_10` | H18 | N20 | O17 | `[18, 20, 17]` |
| `O_Syn_11` | H20 | N19 | O17 | `[20, 19, 17]` |

  - **Why declare it:** without it, eta's identity rule refuses a moved proton (`h_count_differs`), and a correct TS would count as a miss.
  - **`seed_checks` stays off for these three searches.** That option compares the bonds with the start's and doesn't read `allowed_h_moves`. The identity rule still checks every other bond.
- **Mirror images:** `O_13`, `N_14_prime` and `N_14` have no fixed stereocentre. A result on the other face is the same TS. Reflect it through the xy plane, then apply the rule. It isn't a miss. The energy and frequencies don't change; the
  mode's vectors are reflected with the atoms, and the record says that it was done. The three proline TSs are never reflected.
- The `sign` and `nearer` rules are checked again on the result. If only one of those fails, the numbering is wrong, not the chemistry. Correct the names; don't count a try.

## 4. Our own graft for TS1b_n (F1)

This replaces `tests/fixtures/v0.4.0/m1_relaxed.{xtb,uma}.json` as the start of TS1b_n in `t3.gfn2`, `t3.uma` and both `t4_mapped_selectivity_pruned` plans.

| | |
|---|---|
| Template | Our `TS1a_n`, the UMA saddle from slice 04 |
| Fragment | Our `cyclobutene`, the UMA minimum from slice 04 |
| Lists | Those of `m1_ts1a_n_to_ts1b_n.yaml`, unchanged: keep 0–6 and 8–15; delete 7, 16, 17; pairs 2–0, 3–3, 10–4, 11–9; fragment delete none |
| File names | `template`, `fragment` and `reference` in that file change to our three structures. Its lists don't |
| Relaxation | eta's `relax_constrained_core` with geomeTRIC, at most 200 steps, atoms 1, 2, 3, 5 held. Once on GFN2, once on UMA. If it isn't converged after 200 steps, continue once from the last geometry for 200 more. Then stop and tell the lead |
| Result | Two new files with their own names. The record holds the sha256 of template, fragment, list file and settings |

- **Nothing comes from `m1_relaxed`:** not as a start, a comparison or an expected value.
- **A free check:** on each engine, the search from this graft and the search from our own TS1b_n start should reach the same saddle. If they don't, show both on TJ's page.
- The exo start grafts the same cyclobutene onto our `TS1a_x`, and TS4a's by-hand start grafts our tetrazine onto our `TS3a`. Their lists stay as well.
- So TS1a_n, TS1a_x and TS3a have to be finished first. If TJ rejects TS1a_n, this graft and its four plans run again.

## 5. The 11 molecules

```
cyclopentadiene
  [C:1]1([H:6])=[C:5]([H:11])[C:4]([H:10])=[C:3]([H:9])[C:2]1([H:7])[H:8]
dimethoxybutadiene
  [C:1]([H:2])([H:3])=[C:4](/[C:5]([H:6])=[C:7](\[H:8])[O:9][C:10]([H:11])([H:12])[H:13])[O:14][C:15]([H:16])([H:17])[H:18]
dimethyltetrazine
  [c:1]1([C:11]([H:12])([H:13])[H:14])[n:4][n:3][c:2]([C:7]([H:8])([H:9])[H:10])[n:5][n:6]1
bis_cf3_tetrazine
  [c:1]1([C:11]([F:12])([F:13])[F:14])[n:2][n:3][c:4]([C:7]([F:8])([F:9])[F:10])[n:5][n:6]1
cyclopropene
  [C:1]1([H:4])([H:5])[C:2]([H:6])=[C:3]1[H:7]
cyclobutene
  [C:1]1([H:5])=[C:4]([H:10])[C:3]([H:8])([H:9])[C:2]1([H:6])[H:7]
proline_enamine
  [C@@:1]1([C:13](=[O:15])[O:16][H:17])([H:14])[C:2]([H:3])([H:5])[C:4]([H:7])([H:8])[C:6]([H:9])([H:11])[N:12]1/[C:10](=[C:18](\[H:20])[C:21]([H:22])([H:23])[H:24])[H:19]
dimethylamine_enamine
  [N:1]([C:2]([H:3])([H:4])[H:5])([C:6]([H:7])([H:8])[H:9])/[C:10](=[C:11](\[H:13])[C:14]([H:15])([H:16])[H:17])[H:12]
nitrosobenzene
  [N:1](=[O:2])[c:3]1[c:4]([H:9])[c:5]([H:10])[c:6]([H:11])[c:7]([H:12])[c:8]1[H:13]
P1a_n
  [C:1]1([H:15])=[C:4]([H:14])[C@@:3]2([H:13])[C:5]([H:6])([H:7])[C@:2]1([H:12])[C@:8]1([H:9])[C@@:10]2([H:11])[C:16]1([H:17])[H:18]
P1b_x
  [C:1]1([H:20])=[C:4]([H:21])[C@@:3]2([H:13])[C:5]([H:6])([H:7])[C@:2]1([H:12])[C@@:8]1([H:9])[C@:10]2([H:11])[C:17]([H:18])([H:19])[C:14]1([H:15])[H:16]
```

| Molecule | Frame | Rules of the start |
|---|---|---|
| `cyclopentadiene` | 0, 1, 4 | sign(1, 0, 6, 7) = + |
| `dimethoxybutadiene` | 3, 4, 6 | 0-3-4-6 = 180 ± 10<br>4-6-8-9 = 0 ± 10<br>0-3-13-14 = 0 ± 10<br>1-0-3-4 = 0 ± 10 |
| `dimethyltetrazine` | 0, 1, 3 | none |
| `bis_cf3_tetrazine` | 0, 3, 1 | none |
| `cyclopropene` | 1, 2, 0 | sign(0, 1, 2, 3) = + |
| `cyclobutene` | 0, 3, 1 | sign(1, 0, 2, 5) = −<br>sameside(0, 3, 1 ; 5, 7) |
| `proline_enamine` | 11, 9, 17 | 0-11-9-17 = 180 ± 30<br>5-11-9-17 = 0 ± 30<br>16-15-12-14 = 0 ± 15<br>11-0-12-14 = 0 ± 40 |
| `dimethylamine_enamine` | 0, 9, 10 | 1-0-9-10 = 180 ± 30<br>5-0-9-10 = 0 ± 30 |
| `nitrosobenzene` | 2, 0, 3 | 1-0-2-3 = 0 ± 10 |
| `P1a_n` | 7, 1, 9 | closer(15 ; 0, 3 ; 4)<br>sign(1, 0, 4, 7) = +<br>nearer(5 ; 6 ; 0, 3)<br>nearer(16 ; 17 ; 0, 3) |
| `P1b_x` | 7, 1, 9 | closer(13, 16 ; 4 ; 0, 3)<br>sign(1, 0, 4, 7) = +<br>nearer(5 ; 6 ; 0, 3)<br>nearer(14 ; 15 ; 4)<br>nearer(17 ; 18 ; 4) |

The conformers in words: the diene of dimethoxybutadiene is s-trans, with both methoxy groups turned towards their C=C. The proline enamine is anti and E, and its acid has the usual O–H syn to C=O. P1a_n is endo and P1b_x is exo.

**A molecule counts when all four hold on UMA (F10):**
1. No imaginary mode.
2. The bonds and the stereochemistry equal the SMILES.
3. P1a_n and P1b_x still meet their `closer` rule.
4. The torsions named above haven't moved to another conformer: s-trans, anti and E stay above 90 degrees in size, and the others stay below 90.

- **The conformer that counts is the named one,** relaxed. We don't claim that it's the most stable. The plans run their own conformer search from it.
- With an imaginary mode, turn the methyl, CF3 or methoxy group that moves in that mode by 60 degrees and relax once more. If that fails, stop and tell the lead.
- The energy difference to the old result is reported and decides nothing.

## 6. The method of `seeds.py`

RDKit alone, one thread. For each start and each of its distances:

1. Read the numbered SMILES with its H, put the atoms in index order, and drop the labels.
2. For seed = 1, 2, 3 and so on up to 60: embed with ETKDGv3 and random coordinates. For Liu's TSs, set the bounds of each forming pair to the start distance ± 0.05 Å. **Round the coordinates to 6 decimals.**
3. For Cheong's TSs, move the nitroso part as a rigid body: X on the enamine carbon Cβ at the start distance, angle Cα–Cβ–X 105 degrees, angle Cβ–X–Y 112 degrees, and these torsions:

| TS | N, Cα, Cβ | X, Y, Z | N-Cα-Cβ-X | Cα-Cβ-X-Y | Cβ-X-Y-Z |
|---|---|---|---|---|---|
| `O_13` | 0, 9, 11 | 13, 14, 18 | 90 | −60 | −90 |
| `N_14_prime` | 0, 1, 2 | 4, 5, 11 | 90 | −60 | −120 |
| `N_14` | 0, 1, 2 | 4, 5, 11 | 90 | 180 | 120 |
| `N_Anti_12` | 6, 7, 8 | 10, 11, 12 | −90 | 0 | 180 |
| `O_Anti_10` | 3, 2, 1 | 19, 20, 24 | −90 | 0 | 180 |
| `O_Syn_11` | 3, 2, 1 | 18, 19, 21 | 90 | 0 | 150 |

   In the N TSs, Z is the phenyl carbon on X, and the last torsion only places it. **Round the coordinates to 6 decimals again.** Without the two roundings, another type of processor gives another end point (F21).
4. Minimise with UFF, contacts between the fragments included, in four passes. Each pass builds a new force field and holds the start distances with force constant 50, then 1e3, 1e5 and 1e6, and the torsions of the table within 1 degree with 100.
   **Each pass is up to 10 calls of 2,000 steps** and ends at the first call that reports convergence. A pass that doesn't converge isn't an error; step 6 decides.
5. Check that the start distances are within 0.02 Å. Then try names against the **rules** only, in this order: first as built, then mirrored, and within each every combination of swapped H for the CH2 groups named in a rule, starting with none. Keep the
   first that meets every rule. Mirroring is allowed for Liu's six TSs and the molecules except the proline enamine, not for Cheong's six TSs. Both change names, not shape.
6. Only now compare the stereochemistry, read back from the 3D structure, with the SMILES, and check that there is no other contact below 1.9 Å (1.5 Å with an H). If either fails, go to the next seed; don't try more names. The first seed that passes
   everything is the start.
7. Move to the frame: the first atom at the origin, the second on +x, the third in the xy plane with positive y. Write ten decimals.

**Write the seed that passed into the script,** so that a later run doesn't search again.

**What is checked where (F21):**
- **On GitHub:** a test rebuilds the starts and checks distances, rules, bonds and stereochemistry. The committed files are checked by sha256. **No regenerated coordinate is compared with a committed one,** because I couldn't test every processor type.
- **Here:** the builder and the auditor each run `--check`, which compares coordinates within 0.001 Å, and record the result.

**For R12 (F12):** build from an exported tree without `.git` and without the 237 files, and record the list of files the script opens.
