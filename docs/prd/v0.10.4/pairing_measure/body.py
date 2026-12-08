"""Write docs/prd/v0.10.4/DEDUP_BODY_08.md from the measurement JSONs (OPR.0.10.4.8).

Reads ``<scratch>/v0104-s08/*.json`` (written by ``measure.py``) and runs the cheap live parts
(the hard cases, the oracle table). Every number in the page comes from one of those, and the
page names its source. Run: ``body.py`` from this directory, with the main ``.venv`` python.
"""

import hashlib
import json
import math
import sys
import tempfile
from pathlib import Path

import numpy as np
from common import BLOCKS, SCRATCH, load
from measure import D_CHOSEN, LOWER_EXPECTED, LOWER_TOLERANCE, ends, greedy, guard_for, rules

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tests" / "unit" / "conformers"))
sys.path.insert(0, str(HERE.parents[3] / "tests" / "oracle"))
from oracle_tools import (  # noqa: E402
    SPYRMSD_CAP,
    binary_path,
    irmsd_value,
    spyrmsd_available,
    spyrmsd_value,
)
from pairing_cases import (  # noqa: E402
    INT4ATRANS,
    agostic_methyl,
    cp_methyl_metal,
    embedded,
    eta2_alkene_metal,
    frame_cases,
    hydride_in_frame,
    agostic_in_frame,
    methyl_turned_in_frame,
    metal_hydride,
    oh_rotamer_pair,
    read_xyz,
)

from eta_rxncat.conformers import pairing as P  # noqa: E402
from eta_rxncat.conformers._rmsd import _table  # noqa: E402
from eta_rxncat.conformers.errors import DedupCappedError  # noqa: E402

OUT = SCRATCH / "v0104-s08"
IRMSD = binary_path("ETA_RXNCAT_IRMSD")
THRESHOLD = 0.125
RT = 0.0019872 * 298.15  # kcal/mol at 298.15 K
ADR_0096_NHC = 45
PROVENANCE = (
    "**Provenance (slice 11):** every oracle run in this section is slice 08's, unchanged since, and "
    "was not re-run in slices 10 or 11; the rest of this section is carried over unchanged."
)


def jload(name: str) -> dict:
    return json.loads((OUT / f"{name}.json").read_text(encoding="utf-8"))


def slug(name: str) -> str:
    return name.replace(" ", "_")


def rotor_cases() -> list[dict]:
    """The hard cases with and without the free-rotor rule (ADR-0098 decision 8; slice 11)."""
    out = []

    def add(name: str, symbols, bonds, ref, other, frame=frozenset()) -> None:
        rotors = P.free_rotor_hydrogens(symbols, bonds, [ref, other])
        plain = P.pair_rmsd(P.PairingGraph.build(symbols, bonds, singletons=frame), ref, other)
        ruled = P.RotorFreeGraph(symbols, bonds, rotors, singletons=frame).pair(ref, other)
        out.append(
            {
                "case": name, "atoms": len(symbols), "plain": plain, "ruled": ruled,
                "centres": list(rotors.centres), "refused": list(rotors.refused),
            }
        )

    case = methyl_turned_in_frame(60.0)
    add("Ir-CH3 methyl turned 60 deg, in the frame", case.symbols, case.bonds, case.reference, case.other, case.frame)
    for degrees in (30, 45):
        case = hydride_in_frame(degrees)
        add(f"hydride {degrees} deg, in the frame", case.symbols, case.bonds, case.reference, case.other, case.frame)
    case = agostic_in_frame()
    add("agostic H opened, in the frame", case.symbols, case.bonds, case.reference, case.other, case.frame)
    mol, xyz, rotamer, _ = oh_rotamer_pair()
    add("OH rotamer, 70 C", mol.symbols, mol.bonds, xyz, rotamer)
    return out


def hard_cases(g_unused=None) -> list[dict]:
    """Verdicts of the hard cases, with the displacement each distinct pair has."""
    rng = np.random.default_rng(3)
    out = []

    def add(name: str, mol, ref, other, expect: str, note: str) -> None:
        graph = P.PairingGraph.build(mol.symbols, mol.bonds)
        r = P.pair_rmsd(graph, ref, other)
        out.append(
            {
                "case": name, "atoms": len(mol.symbols), "rmsd": r.rmsd, "disp": r.max_displacement,
                "moved": r.moved_atom, "expected": expect, "note": note, "classes": graph.class_count,
            }
        )

    mol, xyz, rot, h = oh_rotamer_pair()
    add("OH rotamer (213 atoms)", mol, xyz, rot, "different", "O-H turned 120 degrees")
    cp_a, cp_b = cp_methyl_metal(rng, 0.0, 0.0), cp_methyl_metal(rng, 72.0, 120.0)
    add("eta5-Cp, ring 72 deg + methyl 120 deg", cp_a, cp_a.xyz[0], cp_b.xyz[0], "same", "symmetric turns")
    hyd = metal_hydride()
    moved = hyd.xyz[0].copy()
    moved[1] = [0.0, 1.6, 0.0]
    add("metal hydride moved 90 deg", hyd, hyd.xyz[0], moved, "different", "M-H is its own part")
    alk = eta2_alkene_metal()
    swapped = alk.xyz[0].copy()
    swapped[[1, 2]] = swapped[[2, 1]]
    swapped[[3, 4, 5, 6]] = swapped[[5, 6, 3, 4]]
    add("eta2-alkene, carbons swapped", alk, alk.xyz[0], swapped, "same", "C=C ends equivalent")
    ago = agostic_methyl()
    open_ = ago.xyz[0].copy()
    open_[2] = [2.55, 0.85, 0.0]
    add("agostic H opened to a terminal site", ago, ago.xyz[0], open_, "different", "agostic -> free H")
    for case in frame_cases():  # the same local moves in the rigid frame (slice 10, Q-D6 A)
        graph = P.PairingGraph.build(case.symbols, case.bonds, singletons=case.frame)
        r = P.pair_rmsd(graph, case.reference, case.other)
        out.append(
            {
                "case": f"{case.name} in a frame ({len(case.symbols)} atoms)", "atoms": len(case.symbols),
                "rmsd": r.rmsd, "disp": r.max_displacement, "moved": r.moved_atom, "expected": case.expected,
                "note": "94 pinned Ar frame atoms", "classes": graph.class_count,
            }
        )
    return out


def oracle_rows() -> list[dict]:
    """spyrmsd against pair_rmsd on every set it can enumerate; the rest with the reason."""
    rows = []
    rng = np.random.default_rng(5)

    def compare(name, mol, ref, other) -> None:
        graph = P.PairingGraph.build(mol.symbols, mol.bonds)
        ours = P.pair_rmsd(graph, ref, other)
        spy = spyrmsd_value(mol.symbols, mol.bonds, ref, other)
        irm, code = (None, -1)
        if IRMSD is not None:
            with tempfile.TemporaryDirectory(dir=SCRATCH) as tmp:
                irm, code = irmsd_value(IRMSD, Path(tmp), mol.symbols, ref, other)
        rows.append(
            {
                "irmsd": irm, "irmsd_exit": code,
                "set": name, "atoms": len(mol.symbols), "eta": ours.rmsd, "spyrmsd": spy,
                "delta": ours.rmsd - spy, "eta_same": ours.rmsd < THRESHOLD,
                "spy_same": spy < THRESHOLD, "d_alone_decides": ours.rmsd < THRESHOLD and ours.max_displacement >= D_CHOSEN,
            }
        )

    for smiles in ("CC", "CC(C)(C)O", "Cc1ccccc1", "Cc1cc(C)cc(C)c1"):
        mol = embedded(smiles, n=4)
        for k in (1, 2, 3):
            compare(f"{smiles} conformer {k}", mol, mol.xyz[0], mol.xyz[k])
    a, b = cp_methyl_metal(rng, 0.0, 0.0), cp_methyl_metal(rng, 47.0, 31.0)
    compare("eta5-Cp model", a, a.xyz[0], b.xyz[0])
    for label, mol in (("eta2-alkene model", eta2_alkene_metal()), ("metal hydride model", metal_hydride()), ("agostic model", agostic_methyl())):
        compare(label, mol, mol.xyz[0], mol.xyz[0] + 0.0)
    return rows


def cannot_run() -> list[dict]:
    """The sets spyrmsd cannot enumerate: the stored blocks, the OH pair, int4atrans."""
    sets = []
    for name in BLOCKS:
        block = load(name)
        try:
            _table(block.symbols, block.bonds, SPYRMSD_CAP, False)
            sets.append({"set": name, "atoms": len(block.symbols), "why": "runnable (unexpected)"})
        except DedupCappedError:
            sets.append({"set": name, "atoms": len(block.symbols), "why": f"more than {SPYRMSD_CAP:,} automorphisms with H (enumeration is exponential)"})
    mol, *_ = oh_rotamer_pair()
    try:
        _table(mol.symbols, mol.bonds, SPYRMSD_CAP, False)
    except DedupCappedError:
        sets.append({"set": "OH rotamer pair", "atoms": len(mol.symbols), "why": f"more than {SPYRMSD_CAP:,} automorphisms (69 CH2 groups)"})
    symbols, _ = read_xyz(INT4ATRANS)
    sets.append({"set": "int4atrans", "atoms": len(symbols), "why": "one structure (nothing to compare); H-included graph far past the cap"})
    return sets


def oracle_section() -> str:
    """Section 7, re-running spyrmsd and the iRMSD CLI (only with ``--rerun-oracles``).

    iRMSD ground rules (ruling 2): CLI only, stderr discarded unread, exit codes only.
    """
    parts: list[str] = []
    w = parts.append
    w("## 7. Oracles (test-only; evidence, not a gate)\n")
    w("### 7.1 spyrmsd 0.9.0 (MIT, networkx backend selected at run time; rustworkx 0.18.1 is its required dependency)\n")
    if spyrmsd_available():
        w("| Set | Atoms | eta RMSD | spyrmsd RMSD | difference | eta same | spyrmsd same | iRMSD (small set, `--inversion off`) |")
        w("|---|---|---|---|---|---|---|---|")
        for r in oracle_rows():
            irm = f"{r['irmsd']:.6f}" if r["irmsd"] is not None else f"oracle failed: exit {r['irmsd_exit']}"
            w(f"| {r['set']} | {r['atoms']} | {r['eta']:.6f} | {r['spyrmsd']:.6f} | {r['delta']:+.1e} | {r['eta_same']} | {r['spy_same']} | {irm} |")
    w("\nSets spyrmsd could not run:\n")
    w("| Set | Atoms | Why |")
    w("|---|---|---|")
    for r in cannot_run():
        w(f"| {r['set']} | {r['atoms']} | {r['why']} |")
    w("\n### 7.2 iRMSD 0.2.0 (LGPL-3.0; isolated venv outside every repo; TJ Q-O1 B)\n")
    w("Run as `irmsd compare --inversion off` (eta's pairing never reflects), CLI only, stderr discarded unread, exit codes only. Wheel `irmsd-0.2.0-py3-none-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl`, sha256 `3f2467ffaadc06f2077f952bbcbb0cc76f0a20aff631df9b886812d01741e4e5` (from PyPI metadata, checked by `pip --require-hashes`). iRMSD's value is a single-structure heuristic match; it is evidence, not the exact minimum.\n")
    path = OUT / "irmsd_blocks.json"
    if path.exists():
        w("| Block | Atoms | Member vs 0 | eta RMSD (A) | eta largest displacement (A) | iRMSD (A) | iRMSD exit | iRMSD s |")
        w("|---|---|---|---|---|---|---|---|")
        for r in json.loads(path.read_text(encoding="utf-8")):
            val = f"{r['irmsd']:.4f}" if r["irmsd"] is not None else f"oracle failed: exit {r['irmsd_exit']}"
            w(f"| {r['block']} | {r['atoms']} | {r['member']} | {r['eta_rmsd']:.4f} | {r['eta_max_displacement']:.3f} | {val} | {r['irmsd_exit']} | {r['irmsd_seconds']:.1f} |")
        rows = json.loads(path.read_text(encoding="utf-8"))
        ok = [r for r in rows if r["irmsd"] is not None]
        equal = [r for r in ok if abs(r["irmsd"] - r["eta_rmsd"]) < 1e-6]
        higher = [r for r in ok if r["irmsd"] - r["eta_rmsd"] >= 1e-6]
        lower = [r for r in ok if r["eta_rmsd"] - r["irmsd"] >= 1e-6]
        w(
            f"\nOf {len(rows)} block pairs, {len(ok)} returned a value (exit 0); iRMSD equals eta's RMSD "
            f"to 1e-6 A on {len(equal)}, is higher on {len(higher)} and lower on {len(lower)}. "
            "Higher means the heuristic stopped above the exact minimum eta found; lower would mean "
            "eta missed a better pairing (or iRMSD paired outside the graph)."
        )
    else:
        w("The block run did not produce a result file (see the proof).")
    w("\n### 7.3 molalign/conformsd: could not run\n")
    w("| Tool | Licence | conda-forge | GitHub releases | PyPI | Outcome |")
    w("|---|---|---|---|---|---|")
    w("| molalign/conformsd (`qcuaeh/molalignlib`) | GPL-3.0 | not found | none | not found | not run (no binary; TJ's Q-O1 B covers iRMSD only) |")
    w("\nThe CREST 3.0.2 binary is not iRMSD and offers no pairwise comparison, so it was not substituted. The molalign test skips cleanly while `ETA_RXNCAT_MOLALIGN` is unset.\n")
    return "\n".join(parts)


def main() -> None:
    spreads = json.loads((OUT / "spread.json").read_text())
    b = max(s["B"]["value"] for s in spreads)
    b_h = max(s["B_H"]["value"] for s in spreads)
    rows_out: list[str] = []
    appendix: list[str] = []
    w = rows_out.append
    hard = hard_cases()
    per_block = {}
    for name in BLOCKS:
        s = slug(name)
        after_u, after_g = jload(f"after_{s}_u"), jload(f"after_{s}_g")
        before = jload(f"before_{s}")
        proto = jload(f"proto_{s}")
        n = after_u["members"]
        close = [r for r in after_u["rows"] if r[2] < THRESHOLD]
        d_block = max((r[3] for r in close), default=0.0)
        per_block[name] = (after_u, after_g, before, proto, close, d_block, n)
    # D is TJ's value (Q-D6 A, kept by b'); the ends are recomputed here by measure.ends(), which
    # stops the page when the lower end leaves 0.507 +- 0.002 A or D leaves the gap, and
    # measure.rules() stops it on a count, a contact refusal or the agostic case (never tuned)
    e = ends()
    stop = rules()
    d = D_CHOSEN
    lo, hi = float(e["lower"]["value"]), float(e["upper"]["disp"])  # type: ignore[index]
    rot_rows = {name: jload(f"after_{slug(name)}_r") for name in BLOCKS}
    methyl_worst = 2 * 1.03 * math.sin(math.radians(30))
    hydride_small = next(h for h in hard if h["case"].startswith("metal hydride moved 90"))
    frame_rows = {h["case"]: h for h in hard if "in a frame" in h["case"]}
    g_rows = {name: [r for r in vals[1]["rows"] if r[2] < THRESHOLD] for name, vals in per_block.items()}
    g_lower = {name: max((r[3] for r in rows), default=0.0) for name, rows in g_rows.items()}
    r_lower = {
        name: max((r[3] for r in data["rows"] if r[2] < THRESHOLD), default=0.0) for name, data in rot_rows.items()
    }
    no_rule = max(
        (
            (r[3], name, r[0], r[1], r[4])
            for name, vals in per_block.items()
            for r in vals[1]["rows"]
            if r[2] < THRESHOLD
        )
    )
    w("# DEDUP_BODY_08: the exact graph-consistent pairing, measured offline (OPR.0.10.4.8, frame evidence OPR.0.10.4.10, rotor rule OPR.0.10.4.11)\n")
    w("For TJ's approval of ADR-0098. Facts and sources only; every number below is from a file named beside it.\n")
    w("## 1. The one plain sentence\n")
    w("No released number moves: all nine released case plans are seeds-only, so the pairing is never built for them (count first).\n")
    w("## 2. D, B and B_H, measured (never picked)\n")
    w(
        "- **The rotor rule (ADR-0098 decision 8; TJ b', 12-08: \"b': contact test, D 0.781 (Rec)\").** The H of a "
        "contact-free CH3, NH3 or SiH3 leave the comparison (the partition, the assignment, the fit, the RMSD and the "
        "displacement); every other H stays in (OH, CH2, a hydride, an agostic or bridging H). A candidate is a C, N "
        "or Si atom with exactly four neighbours: three H bonded only to it and one non-H atom. It is refused, and its "
        "H stay in, if any of its H has a second atom (any element, other than its centre) within the perceiver cutoff "
        "(covalent-radius sum + 0.45 A) in the reference or any member, or if its centre or any of its H is an "
        "uncertain atom (decision 5). A methyl at a different angle is the same conformer. "
        "Source: `free_rotor_hydrogens` and `RotorFreeGraph` in `conformers/pairing.py`; rows by "
        "`measure.py rotor <block>`."
    )
    w(
        f"- **D = {d:.3f} A** (TJ, Q-D6 A, 12-07: \"A: 0.781 A (Rec)\"; kept by b'). "
        f"It lies inside the real gap ({lo:.3f}, {hi:.3f}) A under the rule; the formula's midpoint is "
        f"{e['formula_midpoint']:.3f} A, and D is not re-derived. "  # type: ignore[index]
        f"`measure.py ends` recomputes the ends and stops the run when the lower end leaves {LOWER_EXPECTED} +- "
        f"{LOWER_TOLERANCE} A or D leaves the gap. "
        f"D sits {d - lo:.3f} A above the lower end and {hi - d:.3f} A below the upper."
    )
    w(
        "  - **The gap exists.** With the frame, every distinct pair under 0.125 A RMSD moves an atom by at least "
        f"{hi:.3f} A while every same-structure pair on the four blocks moves its largest atom by at most {lo:.3f} A "
        f"(with the rotor rule). Without the rule the lower end was {no_rule[0]:.3f} A ({no_rule[1]}, pair "
        f"({no_rule[2]}, {no_rule[3]}), moved atom {no_rule[4]}, an H of a methyl); the rule removes those H."
    )
    w(
        f"  - **Lower end under the rule, {lo:.3f} A.** The largest displacement of any pair with RMSD < 0.125 A on "
        f"the four blocks, guarded pairing with the rotor H left out, from the stored rows ({', '.join(f'`{k}` `{v[:12]}…`' for k, v in e['input_rows_sha256'].items())}): "  # type: ignore[attr-defined]
        + ", ".join(f"{k} {v:.3f}" for k, v in r_lower.items())
        + f". The maximum is {e['lower']['block']} (pair {tuple(e['lower']['pair'])}, RMSD {e['lower']['rmsd']:.4f} A, moved atom {e['lower']['moved']}); "  # type: ignore[index]
        "CPA has no rotor, so its end is unchanged. NHC's own end is "
        f"{r_lower['NHC TS5RR']:.3f} A. The `in_gap` threshold is the four-block end."
    )
    w(
        f"  - **Upper end, {hi:.3f} A.** The smallest displacement of a distinct pair under 0.125 A RMSD: "
        f"{e['upper']['case']} ({e['upper']['atoms']} atoms, RMSD {e['upper']['rmsd']:.4f} A) "  # type: ignore[index]
        "against "
        + ", ".join(f"{c['case']} {c['disp']:.3f}" for c in e["candidates"] if c["expected"] == "different" and c["rmsd"] < THRESHOLD and c is not e["upper"])  # type: ignore[attr-defined,index]
        + "."
    )
    w(
        "  - **The frame.** Each hard case is set in a rigid frame of about 100 atoms, so that the same local "
        "change shows its real displacement: 94 Ar atoms at `numpy.random.default_rng(3).uniform(-6.0, 6.0, "
        "size=(94, 3)) + [12.0, 0.0, 0.0]`, identical in both structures, bonded to nothing, each a singleton "
        "class (`PairingGraph.build(..., singletons=frame)`), the model's own atoms first. The moves: the "
        "hydride (`metal_hydride()`, H index 1) turned in the yz plane to `[0, 1.6 sin t, 1.6 cos t]`; the "
        "agostic H (`agostic_methyl()`, H index 2) moved to `[2.55, 0.85, 0.0]`. Construction: "
        "`tests/unit/conformers/pairing_cases.py` (`frame_cases`); verdicts and table values asserted to "
        "0.002 A by `test_frame_cases_reproduce_the_recorded_table`."
    )
    w(
        f"  - **Why the ends are taken over pairs under 0.125 A RMSD only.** A pair at or over 0.125 A is split by "
        f"RMSD alone whatever D is, so its displacement says nothing about D. The 90 degree hydride shows it: "
        f"in the 6-atom model the Kabsch fit rotates the whole model to absorb the moved atom, giving RMSD "
        f"{hydride_small['rmsd']:.3f} A (RMSD alone splits it) and displacement {hydride_small['disp']:.3f} A; "
        f"in the frame the RMSD is {frame_rows['hydride 90 deg in a frame (100 atoms)']['rmsd']:.3f} A and the displacement "
        f"{frame_rows['hydride 90 deg in a frame (100 atoms)']['disp']:.3f} A. The 6-atom model's "
        f"{hydride_small['disp']:.3f} A is not used as an end: RMSD alone already separates that pair."
    )
    cand = {c["case"]: c for c in e["candidates"]}  # type: ignore[attr-defined]
    w(
        f"  - **A 30 degree hydride shift merges, as TJ chose.** In the frame, with the rule, it moves the hydride "
        f"{cand['hydride 30 deg']['disp']:.3f} A (< D) at RMSD {cand['hydride 30 deg']['rmsd']:.3f} A. The OH rotamer "
        f"({cand['OH rotamer']['disp']:.3f} A), the agostic H opened ({cand['agostic H opened']['disp']:.3f} A) and a "
        f"45 degree hydride shift ({cand['hydride 45 deg']['disp']:.3f} A) stay separate."
    )
    w(f"  - A methyl at the worst cyclic mismatch moves 2 r sin 30 = {methyl_worst:.2f} A (r = 1.03 A), for context: D sits {'below' if d < methyl_worst else 'above'} it; the rotor rule is what merges a turned methyl.")
    w(f"  - `in_gap` is displacement above {lo:.3f} A (the lower end under the rule): a merge whose displacement exceeds every displacement the measured same-structure pairs reach.")
    counts = {}
    for name, rows in per_block.items():
        n = rows[6]
        gr = rot_rows[name]["rows"]
        counts[name] = (
            len(greedy(gr, n, lambda r: r[2] < THRESHOLD)[0]),
            len(greedy(gr, n, lambda r: r[2] < THRESHOLD and r[3] < lo + 0.001)[0]),
            len(greedy(gr, n, lambda r: r[2] < THRESHOLD and r[3] < d)[0]),
            len(greedy(gr, n, lambda r: r[2] < THRESHOLD and r[3] < hi - 0.001)[0]),
        )
    w(
        f"  - Kept structures (guarded rows, greedy first-kept) by RMSD alone / D = {lo + 0.001:.3f} / D = {d:.3f} / D = {hi - 0.001:.3f} A: "
        + "; ".join(f"{k} {v[0]} / {v[1]} / {v[2]} / {v[3]}" for k, v in counts.items())
        + ". Any D in the gap keeps the RMSD-only counts."
    )
    w(f"- **B = {b:.4f} A**, the largest heavy-contact spread: " + "; ".join(f"{s['block']} {s['B']['value']:.4f} (pair {s['B']['pair']}, member {s['B']['member']}, d {s['B']['d_reference']:.3f} -> {s['B']['d_member']:.3f})" for s in spreads) + ".")
    w(f"- **B_H = {b_h:.4f} A**, the same over H-heavy contacts: " + "; ".join(f"{s['block']} {s['B_H']['value']:.4f}" for s in spreads) + ".")
    w("  - Without the forming pairs: " + "; ".join(f"{s['block']} B {s['B']['value_without_forming_pairs']:.4f}, B_H {s['B_H']['value_without_forming_pairs']:.4f}" for s in spreads) + ".")
    w("  - Rule: the largest |d_member - d_reference| over every pair bonded (perceiver cutoff, H one bond) in the reference or any member; source `measure.py spread`, blocks by sha256 in section 3.\n")
    w("## 3. Before and after, per block\n")
    w("Before = today's code replayed (`permutations_atoms_basis` + `min_rmsds`, greedy first-kept at 0.125 A). After = `pair_rmsd`, greedy first-kept at 0.125 A and displacement < D (ADR-0098), on the unguarded graph, the guarded graph (B, B_H above) with every H counted (no rule), and the guarded graph with the free-rotor H left out (the rotor rule, decision 8).\n")
    w("| Block | sha256 | Atoms | Members | Before basis | Before kept (today's code) | After kept (unguarded) | After kept (guarded, no rule) | After kept (rotor rule) |")
    w("|---|---|---|---|---|---|---|---|---|")
    kept_rule: dict[str, list[int]] = {}
    for name, (au, ag, bf, pr, close, db, n) in per_block.items():
        ku, _ = greedy(au["rows"], n, lambda r: r[2] < THRESHOLD and r[3] < d)
        kg, _ = greedy(ag["rows"], n, lambda r: r[2] < THRESHOLD and r[3] < d)
        kept_rule[name], _ = greedy(rot_rows[name]["rows"], n, lambda r: r[2] < THRESHOLD and r[3] < d)
        sha = next(v[2] for k, v in BLOCKS.items() if k == name)
        w(f"| {name} | `{sha}…` | {au['atoms']} | {n} | {bf['basis']} ({bf['automorphisms']:,} automorphisms) | {len(bf['kept'])} | {len(ku)} | {len(kg)} | **{len(kept_rule[name])}** |")
        per_block[name] = (au, ag, bf, pr, close, db, n, ku, kg)
    nhc = per_block["NHC TS5RR"]
    w(f"\n**NHC TS5RR: {len(kept_rule['NHC TS5RR'])} kept under the rotor rule, {len(nhc[8])} without it (guarded; {len(nhc[7])} unguarded), against {ADR_0096_NHC} under ADR-0096's heavy-only fallback and {len(nhc[2]['kept'])} measured for today's code in this replay.** CPA {len(kept_rule['CPA TS-1-major'])}, Ru TS_cis {len(kept_rule['Ru TS_cis'])} and Ru TS_trans {len(kept_rule['Ru TS_trans'])} are the same with and without the rule (`measure.py rules` stops the page otherwise).\n")
    appendix_total = appendix_rule = 0
    split_rmsd: list[float] = []
    split_move: list[float] = []
    for name, (au, ag, bf, pr, close, db, n, ku, kg) in per_block.items():
        w(f"### {name}\n")
        rot = rot_rows[name]
        rtab = {(r[0], r[1]): r for r in rot["rows"]}
        refusals = "; ".join(
            f"centre {x['centre']}: {x['reason']} {x['atoms']}"
            + (
                f" {x['value']:.3f} A < cutoff {x['cutoff']:.3f} A"
                if x["reason"] == "contact"
                else " (fail-safe, decision 5: the atom is in this block's guard set, section 5 lists its events, e.g. a heavy pair within B of the perceiver cutoff; the rotor stays in the comparison; not a contact refusal)"
            )
            for x in rot["refused"]
        ) or "none"
        w(f"- First ten kept: before {bf['kept'][:10]}; after (unguarded) {ku[:10]}; after (guarded, no rule) {kg[:10]}; after (rotor rule) {kept_rule[name][:10]}.")
        w(
            f"- Free rotors: {len(rot['rotor_centres'])} accepted (centres {rot['rotor_centres']}; {len(rot['rotor_hydrogens'])} H left out of {rot['atoms']} atoms, "
            f"{rot['kept_atoms']} compared); refused: {refusals}. Lower end under the rule {r_lower[name]:.3f} A."
        )
        before_into = {}
        for m, vec in bf["pairs"].items():
            first = next((k for k, v in vec if v < THRESHOLD), None)
            if first is not None:
                before_into[int(m)] = first
        table = {(r[0], r[1]): r for r in au["rows"]}
        symbols = load(name).symbols
        diff = []
        for m, k in before_into.items():
            r = table[(k, m)]
            if not (r[2] < THRESHOLD and r[3] < d):
                diff.append((m, k, r))
        only_h = sum(1 for _, _, r in diff if symbols[r[4]] == "H")
        w(
            f"- Before-merges that the pairing does not merge: **{len(diff)}** of "
            f"{len(before_into)}; of these {only_h} differ in a hydrogen (the largest move is an H)."
        )
        for m, k, r in diff[:15]:
            w(f"  - member {m} into {k}: after RMSD {r[2]:.4f} A, largest displacement {r[3]:.3f} A, moved atom {r[4]}.")
        if len(diff) > 15:
            w(f"  - … {len(diff) - 15} more: all {len(diff)} are in Appendix A ({slug(name)}).")
        appendix.append(f"### {name}: all {len(diff)} before-merges the pairing does not merge\n")
        appendix.append("| Member | Into | Before RMSD (A) | After RMSD (A) | Largest displacement (A) | Moved atom | Moved element | Merges under the rotor rule |")
        appendix.append("|---|---|---|---|---|---|---|---|")
        for m, k, r in diff:
            before_rmsd = next((v for kk, v in bf["pairs"][str(m)] if kk == k), float("nan"))
            rr = rtab[(k, m)]
            merges = rr[2] < THRESHOLD and rr[3] < d
            appendix_total += 1
            appendix_rule += int(merges)
            if not merges:
                split_rmsd.append(rr[2])
                split_move.append(rr[3])
            appendix.append(f"| {m} | {k} | {before_rmsd:.4f} | {r[2]:.4f} | {r[3]:.3f} | {r[4]} | {symbols[r[4]]} | {'yes' if merges else 'no'} |")
        appendix.append("")
        singles = au["classes"], au["largest_class"]
        w(f"- Classes {singles[0]}, largest class {singles[1]}; guarded run: {len(ag['singletons'])} singleton atoms, {ag['classes']} classes.")
        w(f"- Cost: after {au['ms_per_pair']:.1f} ms/pair ({au['pairs']} pairs, {au['wall_s']:.0f} s, peak RSS {au['peak_rss_mib']} MiB, {au['tree_nodes']} tree nodes); before replay {bf['wall_s']:.0f} s, peak RSS {bf['peak_rss_mib']} MiB.")
        flips = 0
        ptab = {(r[0], r[1]): r for r in pr["rows"]}
        for key, r in table.items():
            p = ptab[key]
            flips += int((r[2] < THRESHOLD) != (p[2] < THRESHOLD))
        w(f"- Bias, implemented against the unconstrained prototype (Hungarian per class, one start): non-automorphic prototype mappings {pr['non_automorphic']} of {pr['pairs']}; same/different flips at 0.125 A: {flips}; implemented non-automorphic: 0 (asserted on every mapping).")
    cpa = jload("cpa_prededup")
    w("\n## 4. Cost against M-6c\n")
    w(f"- CPA's 95-start greedy pre-dedup with the pairing (guarded graph): **{cpa['wall_s']:.0f} s, peak RSS {cpa['peak_rss_mib']} MiB**, {cpa['pairs']} pairs, {cpa['kept']} kept.")
    w("- M-6c (today's code, unchunked): 1,987 s, 10,351 MB. Slice 04's chunked re-measure: 1,141.6 s, 470 MiB.\n")
    w("## 5. Guard (fail-safe singleton) events\n")
    w("Each uncertain atom is a singleton class, so it can only split. The bound per atom is RT ln k with k its class size in the unguarded graph (298.15 K, RT = %.3f kcal/mol).\n" % RT)
    w("Recomputed here with `ensemble_guard` over the saddle and every member, at B = %.4f A and B_H = %.4f A (the maxima in section 2); the stored singleton set is checked equal.\n" % (b, b_h))
    for name, vals in per_block.items():
        ag = vals[1]
        block = load(name)
        found = guard_for(block, b, b_h)
        same_set = sorted(found.atoms) == sorted(ag["singletons"])
        graph_u = P.PairingGraph.build(block.symbols, block.bonds)
        w(f"### {name}: {len(found.atoms)} singleton atoms (stored set equal: {same_set})\n")
        w("| Atom | Element | Class size k (unguarded) | RT ln k (kcal/mol) | Events |")
        w("|---|---|---|---|---|")
        for atom in sorted(found.atoms):
            k = graph_u.class_size(atom)
            events = [e for e in found.events if atom in e.atoms]
            text = "; ".join(f"{e.kind} {e.atoms} value {e.value:.3f} vs {e.threshold:.3f}{' (bonded)' if e.bonded else ''}" for e in events[:3])
            more = f" (+{len(events) - 3} more)" if len(events) > 3 else ""
            w(f"| {atom} | {block.symbols[atom]} | {k} | {RT * math.log(k):.3f} | {text}{more} |")
        w("")
    w("\n## 6. Hard cases\n")
    w("| Case | Atoms | Classes | RMSD (A) | Largest displacement (A) | Moved atom | Verdict at 0.125 A and D | Expected |")
    w("|---|---|---|---|---|---|---|---|")
    for h in hard:
        verdict = "same" if h["rmsd"] < THRESHOLD and h["disp"] < d else "different"
        w(f"| {h['case']} | {h['atoms']} | {h['classes']} | {h['rmsd']:.4f} | {h['disp']:.3f} | {h['moved']} | {verdict} | {h['expected']} |")
    oh = next(h for h in hard if h["case"].startswith("OH"))
    w(f"\nThe OH pair has all-atom RMSD {oh['rmsd']:.4f} A (< 0.125 A: RMSD alone merges it) and displacement {oh['disp']:.3f} A (>= D: the displacement check keeps it apart). Routes and licence evidence: `tests/unit/conformers/data/pairing/SOURCES.md`.\n")
    w("### 6.1 The rotor hard cases (slice 11): without the rule and with it\n")
    w("Each case is paired twice on the same graph and frame: with every H counted (no rule) and with the free-rotor H left out (rotor rule, `free_rotor_hydrogens` over the pair). Verdict at RMSD < 0.125 A and D = 0.781 A.\n")
    w("| Case | Atoms | Rotors (centre) | Refused | Without the rule: RMSD / displacement / verdict | With the rule: RMSD / displacement / verdict | Moved atom (with) |")
    w("|---|---|---|---|---|---|---|")
    for c in rotor_cases():
        pv, rv = c["plain"], c["ruled"]
        refused = "; ".join(f"centre {x.centre}: {x.reason} {x.atoms} {x.value:.2f} A < {x.cutoff:.2f} A" for x in c["refused"]) or "none"

        def cell(res) -> str:
            same = res.rmsd < THRESHOLD and res.max_displacement < d
            return f"{res.rmsd:.4f} / {res.max_displacement:.3f} / {'same' if same else 'different'}"

        w(f"| {c['case']} | {c['atoms']} | {c['centres'] or 'none'} | {refused} | {cell(pv)} | {cell(rv)} | {rv.moved_atom} |")
    w("\nThe agostic H has one bond (to C) in the perceiver's graph, so its CH3 is a candidate; its Ti-H contact (1.85 A, inside the 2.36 A cutoff) refuses the rotor, so every H stays in and the case is unchanged. The hydride is not a rotor H; the OH is not a candidate (two neighbours); the far CH3 of the OH pair is a rotor and does not move.\n")
    target = HERE.parent / "DEDUP_BODY_08.md"
    if "--rerun-oracles" in sys.argv:
        w(oracle_section())
    else:
        # slice 10 does not re-run the oracles: section 7 is carried over byte for byte from the
        # page as committed by slice 08 (the proof shows the section's sha256 before and after)
        old = target.read_text(encoding="utf-8")
        section = old[old.index("## 7. Oracles") : old.index("## 8. Reproducing")].rstrip("\n")
        if PROVENANCE not in section:  # slice 11: the oracle runs are slice 08's (the advisor's ask)
            head, _, rest = section.partition("\n")
            section = f"{head}\n\n{PROVENANCE}\n{rest}"
        w(section + "\n")
    w("## 8. Reproducing\n")
    w("`docs/prd/v0.10.4/pairing_measure/` holds the scripts (sha256 in the proof); `measure.py` writes the JSONs this page reads (`measure.py rotor <block>`, then `ends` and `rules`, for the rotor rule) and `body.py` writes this page.\n")
    w("\n## Appendix A. Every before-merge the pairing does not merge (all blocks)\n")
    w(
        "Before = today's code (`permutations_atoms_basis` + `min_rmsds`) merged the member into the "
        "kept one at < 0.125 A. After = `pair_rmsd` (unguarded graph) with the same threshold and "
        "displacement < D. The before RMSD is on the same atoms with the best automorphism of "
        "today's basis; the after columns are the pairing's own. The last column gives the verdict of "
        "the same pair under the rotor rule (guarded graph, free-rotor H left out). "
        "Nothing here points at scratch.\n"
    )
    split_by_rmsd = sum(1 for x in split_rmsd if x >= THRESHOLD)
    w(
        f"Of these {appendix_total} pairs, {appendix_rule} merge under the rotor rule. The other "
        f"{appendix_total - appendix_rule} stay split ({split_by_rmsd} of them by RMSD alone, "
        f"{min(split_rmsd, default=0.0):.3f}-{max(split_rmsd, default=0.0):.3f} A; the largest displacement "
        f"of any of them is {max(split_move, default=0.0):.3f} A).\n"
    )
    rows_out.extend(appendix)
    target.write_text("\n".join(rows_out) + "\n", encoding="utf-8")
    print(target, hashlib.sha256(target.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
