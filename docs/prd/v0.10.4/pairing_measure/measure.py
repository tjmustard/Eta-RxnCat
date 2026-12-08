"""Slice 08's measurements on the four stored blocks (OPR.0.10.4.8). Run through the host line.

    measure.py ends                 the two ends of the displacement gap and D (slice 10; no engine)
    measure.py spread               B and B_H (ADR-0098 item 5; slice item 4), and the guard sets
    measure.py after  <block> <g|u> every pair through pair_rmsd; g = guarded graph, u = unguarded
    measure.py before <block>       today's code (permutations_atoms_basis + min_rmsds), greedy
    measure.py proto  <block>       the unconstrained per-class Hungarian prototype (bias table)
    measure.py cpa-prededup         the 95-start greedy pre-dedup of CPA (cost against M-6c)
    measure.py rotor  <block>       every pair with the free-rotor H left out (ADR-0098 decision 8,
                                    slice 11), guarded graph; writes after_<block>_r.json
    measure.py ends                 (slice 11) the ends under the rotor rule; stops outside 0.507 +- 0.002
    measure.py rules                (slice 11) the stop rules: counts 51/17/24/13, no contact refusal

Results go to ``<scratch>/v0104-s08/<what>.json``; the body script reads them. Nothing here is
third-party code: the pairing is eta's own ``conformers/pairing.py``.
"""

import hashlib
import json
import resource
import sys
import time
from pathlib import Path

import numpy as np
from common import BLOCKS, SCRATCH, load
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tests" / "unit" / "conformers"))
from pairing_cases import frame_cases, oh_rotamer_pair  # noqa: E402

from eta_rxncat.conformers import pairing as P  # noqa: E402
from eta_rxncat.conformers._rmsd import min_rmsds, permutations_atoms_basis
from eta_rxncat.core import MolecularState
from eta_rxncat.mapping import perceive_bonds

OUT = SCRATCH / "v0104-s08"
THRESHOLD = 0.125


def rss_mib() -> int:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024


def slug(name: str) -> str:
    return name.replace(" ", "_")


def save(name: str, payload: object) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(payload, indent=1), encoding="utf-8")


def state(symbols: list[str], xyz: np.ndarray) -> MolecularState:
    return MolecularState(
        symbols=symbols, coordinates=xyz.tolist(), charge=0, spin_multiplicity=1
    )


def spread(name: str) -> dict[str, object]:
    """B and B_H of one block: the largest contact-distance spread about the reference's own."""
    block = load(name)
    ref = block.saddle
    sym = block.symbols
    ref_bonds = {tuple(sorted(b)) for b in perceive_bonds(state(sym, ref))}
    member_bonds = [{tuple(sorted(b)) for b in perceive_bonds(state(sym, c))} for c in block.coords]
    forming = {tuple(sorted(p)) for p in block.forming}
    union = set(ref_bonds).union(*member_bonds)
    out: dict[str, object] = {"block": name, "sha256": block.sha256, "members": len(block.coords)}
    for label, pairs in (
        ("B", {p for p in union if "H" not in (sym[p[0]], sym[p[1]])}),
        ("B_H", {p for p in union if "H" in (sym[p[0]], sym[p[1]])}),
    ):
        worst = (0.0, None, None, None, None)
        for pair in sorted(pairs):
            d_ref = float(np.linalg.norm(ref[pair[0]] - ref[pair[1]]))
            for k, c in enumerate(block.coords):
                d = float(np.linalg.norm(c[pair[0]] - c[pair[1]]))
                if abs(d - d_ref) > worst[0]:
                    worst = (abs(d - d_ref), pair, k, d_ref, d)
        no_forming = max(
            (
                abs(float(np.linalg.norm(c[p[0]] - c[p[1]])) - float(np.linalg.norm(ref[p[0]] - ref[p[1]])))
                for p in pairs - forming
                for c in block.coords
            ),
            default=0.0,
        )
        out[label] = {
            "value": worst[0],
            "pair": worst[1],
            "member": worst[2],
            "d_reference": worst[3],
            "d_member": worst[4],
            "pairs_considered": len(pairs),
            "value_without_forming_pairs": no_forming,
        }
    return out


def guard_for(block, b: float, b_h: float) -> P.UncertainAtoms:
    members = [block.saddle, *block.coords]
    return P.ensemble_guard(block.symbols, members, block.bonds, b, b_h)


def after(name: str, mode: str) -> None:
    block = load(name)
    b = b_h = 0.0
    atoms: frozenset[int] = frozenset()
    if mode == "g":
        spreads = json.loads((OUT / "spread.json").read_text())
        b = max(s["B"]["value"] for s in spreads)
        b_h = max(s["B_H"]["value"] for s in spreads)
        atoms = guard_for(block, b, b_h).atoms
    graph = P.PairingGraph.build(block.symbols, block.bonds, singletons=atoms)
    n = len(block.coords)
    rows = []
    t0 = time.time()
    for i in range(n):
        for j in range(i + 1, n):
            r = P.pair_rmsd(graph, block.coords[i], block.coords[j])
            rows.append([i, j, r.rmsd, r.max_displacement, r.moved_atom, r.start, r.iterations, r.capped])
    wall = time.time() - t0
    save(
        f"after_{slug(name)}_{mode}",
        {
            "block": name, "mode": mode, "B": b, "B_H": b_h, "singletons": sorted(atoms),
            "classes": graph.class_count, "largest_class": graph.largest_class,
            "atoms": len(block.symbols), "members": n, "pairs": len(rows), "wall_s": wall,
            "ms_per_pair": 1000 * wall / max(len(rows), 1), "tree_nodes": graph.tree_size,
            "peak_rss_mib": rss_mib(), "rows": rows,
        },
    )
    print(f"after {name} {mode}: {len(rows)} pairs, {wall:.1f}s, rss {rss_mib()} MiB")


def greedy(rows: list, n: int, merged) -> tuple[list[int], dict[int, int]]:  # type: ignore[no-untyped-def,type-arg]
    """Greedy first-kept dedup over members 0..n-1 from the pair table."""
    table = {(r[0], r[1]): r for r in rows}
    kept: list[int] = []
    into: dict[int, int] = {}
    for m in range(n):
        for k in kept:
            if merged(table[(k, m)]):
                into[m] = k
                break
        else:
            kept.append(m)
    return kept, into


def rotor(name: str) -> None:
    """Every pair through the guarded graph with the free-rotor H left out (ADR-0098, decision 8).

    The rotor set is built once from the reference graph, the saddle and every member, with the
    guard's atoms as the fail-safe set; the rotor H leave the partition, the assignment, the fit,
    the RMSD and the displacement. Rows are in the original atom numbering.
    """
    block = load(name)
    spreads = json.loads((OUT / "spread.json").read_text())
    b = max(s["B"]["value"] for s in spreads)
    b_h = max(s["B_H"]["value"] for s in spreads)
    guard = guard_for(block, b, b_h)
    rotors = P.free_rotor_hydrogens(
        block.symbols, block.bonds, [block.saddle, *block.coords], guard.atoms
    )
    graph = P.RotorFreeGraph(block.symbols, block.bonds, rotors, singletons=guard.atoms)
    n = len(block.coords)
    rows = []
    t0 = time.time()
    for i in range(n):
        for j in range(i + 1, n):
            r = graph.pair(block.coords[i], block.coords[j])
            rows.append([i, j, r.rmsd, r.max_displacement, r.moved_atom, r.start, r.iterations, r.capped])
    wall = time.time() - t0
    save(
        f"after_{slug(name)}_r",
        {
            "block": name, "mode": "r", "B": b, "B_H": b_h, "singletons": sorted(guard.atoms),
            "rotor_centres": list(rotors.centres), "rotor_hydrogens": sorted(rotors.hydrogens),
            "refused": [
                {"centre": x.centre, "reason": x.reason, "atoms": list(x.atoms), "value": x.value, "cutoff": x.cutoff}
                for x in rotors.refused
            ],
            "classes": graph.graph.class_count, "largest_class": graph.graph.largest_class,
            "atoms": len(block.symbols), "kept_atoms": len(graph.keep), "members": n,
            "pairs": len(rows), "wall_s": wall, "ms_per_pair": 1000 * wall / max(len(rows), 1),
            "tree_nodes": graph.graph.tree_size, "peak_rss_mib": rss_mib(), "rows": rows,
        },
    )
    print(
        f"rotor {name}: {len(rotors.centres)} rotors, {len(rotors.refused)} refused, "
        f"{len(rows)} pairs, {wall:.1f}s, rss {rss_mib()} MiB"
    )


def before(name: str) -> None:
    block = load(name)
    perms, atoms, basis = permutations_atoms_basis(block.symbols, block.bonds, 100_000)
    kept: list[int] = []
    detail = {}
    t0 = time.time()
    for m, coords in enumerate(block.coords):
        if kept:
            vec = min_rmsds(coords, [block.coords[k] for k in kept], perms, atoms)
            detail[m] = [[k, float(v)] for k, v in zip(kept, vec, strict=True)]
            if any(v < THRESHOLD for v in vec):
                continue
        kept.append(m)
    wall = time.time() - t0
    save(
        f"before_{slug(name)}",
        {
            "block": name, "basis": basis, "automorphisms": int(len(perms)), "atoms_used": int(len(atoms)),
            "kept": kept, "wall_s": wall, "peak_rss_mib": rss_mib(), "pairs": detail,
        },
    )
    print(f"before {name}: basis {basis}, {len(perms)} automorphisms, kept {len(kept)}, {wall:.1f}s")


def proto(name: str) -> None:
    """The unconstrained prototype: Hungarian per class, no graph constraint, one start."""
    block = load(name)
    graph = P.PairingGraph.build(block.symbols, block.bonds)
    classes = [np.asarray(c) for c in graph.classes if len(c) > 1]
    n_atoms = len(block.symbols)
    rows = []
    non_auto = 0
    for i in range(len(block.coords)):
        for j in range(i + 1, len(block.coords)):
            a = block.coords[i] - block.coords[i].mean(axis=0)
            b = block.coords[j] - block.coords[j].mean(axis=0)
            perm = np.arange(n_atoms)
            for _ in range(50):
                rot = P._kabsch(a, b[perm])
                moved = np.empty_like(b)
                moved[perm] = b[perm] @ rot.T
                new = perm.copy()
                for cls in classes:
                    cost = ((a[cls][:, None, :] - moved[cls][None, :, :]) ** 2).sum(-1)
                    r, c = linear_sum_assignment(cost)
                    new[cls[r]] = cls[c]
                if np.array_equal(new, perm):
                    break
                perm = new
            rmsd, resid = P._fit(a, b, perm)
            ok = graph.is_automorphism(perm)
            non_auto += int(not ok)
            rows.append([i, j, rmsd, float(np.linalg.norm(resid, axis=1).max()), int(ok)])
    save(f"proto_{slug(name)}", {"block": name, "pairs": len(rows), "non_automorphic": non_auto, "rows": rows})
    print(f"proto {name}: {len(rows)} pairs, {non_auto} non-automorphic")


def cpa_prededup() -> None:
    """CPA's pre-dedup as the sampler runs it: greedy over the 95 starts (cost vs M-6c)."""
    block = load("CPA TS-1-major")
    spreads = json.loads((OUT / "spread.json").read_text())
    b = max(s["B"]["value"] for s in spreads)
    b_h = max(s["B_H"]["value"] for s in spreads)
    atoms = guard_for(block, b, b_h).atoms
    t0 = time.time()
    graph = P.PairingGraph.build(block.symbols, block.bonds, singletons=atoms)
    kept: list[int] = []
    pairs = 0
    for m, coords in enumerate(block.coords):
        merged = False
        for k in kept:
            r = P.pair_rmsd(graph, block.coords[k], coords)
            pairs += 1
            if r.rmsd < THRESHOLD:
                merged = True
                break
        if not merged:
            kept.append(m)
    wall = time.time() - t0
    save("cpa_prededup", {"kept": len(kept), "pairs": pairs, "wall_s": wall, "peak_rss_mib": rss_mib(),
                          "singletons": sorted(atoms), "kept_ids": kept})
    print(f"cpa prededup: kept {len(kept)}, {pairs} pairs, {wall:.1f}s, rss {rss_mib()} MiB")


D_CHOSEN = 0.781  # TJ Q-D6 A, 12-07: "A: 0.781 A (Rec)"; kept by b' (12-08): "b': contact test, D 0.781 (Rec)"
LOWER_EXPECTED = 0.507  # ADR-0098 decision 3 under the rotor rule: CPA TS-1-major, pair 41/53, atom 82
LOWER_TOLERANCE = 0.002
EXPECTED_KEPT = {"NHC TS5RR": 51, "CPA TS-1-major": 17, "Ru TS_cis": 24, "Ru TS_trans": 13}


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ends() -> dict[str, object]:
    """The two ends of the displacement gap under the rotor rule, computed from committed inputs.

    Lower end: the largest displacement of any pair under 0.125 A RMSD in the rotor-rule rows of
    the four blocks (``after_<block>_r.json``, by sha256; guarded graph, free-rotor H left out).
    Upper end: the smallest displacement among the distinct (different) cases under 0.125 A RMSD,
    each paired with its own free-rotor set: the frame cases of ``pairing_cases.frame_cases`` and
    the OH rotamer pair. Pairs at or over 0.125 A are out of both ends: RMSD alone already splits
    them. D = 0.781 A is TJ's word (Q-D6 A, kept by b'); the formula's midpoint is reported beside
    it. Stops (exit) when the lower end is not 0.507 +- 0.002 A, or when D leaves the gap.
    """
    lower: dict[str, object] = {"value": 0.0}
    rows_sha: dict[str, str] = {}
    for name in BLOCKS:
        path = OUT / f"after_{slug(name)}_r.json"
        rows_sha[path.name] = sha256_of(path)
        data = json.loads(path.read_text(encoding="utf-8"))
        for i, j, rmsd, disp, moved, *_ in data["rows"]:
            if rmsd < THRESHOLD and disp > lower["value"]:  # type: ignore[operator]
                lower = {"value": disp, "block": name, "pair": [i, j], "rmsd": rmsd, "moved": moved}
    candidates: list[dict[str, object]] = []
    for case in frame_cases():
        rotors = P.free_rotor_hydrogens(case.symbols, case.bonds, [case.reference, case.other])
        r = P.RotorFreeGraph(case.symbols, case.bonds, rotors, singletons=case.frame).pair(
            case.reference, case.other
        )
        candidates.append(
            {
                "case": case.name, "atoms": len(case.symbols), "rmsd": r.rmsd, "disp": r.max_displacement,
                "expected": case.expected, "rotor_centres": list(rotors.centres),
                "refused": [x.reason for x in rotors.refused],
            }
        )
    mol, xyz, rotamer, _ = oh_rotamer_pair()
    rotors = P.free_rotor_hydrogens(mol.symbols, mol.bonds, [xyz, rotamer])
    r = P.RotorFreeGraph(mol.symbols, mol.bonds, rotors).pair(xyz, rotamer)
    candidates.append(
        {
            "case": "OH rotamer", "atoms": len(mol.symbols), "rmsd": r.rmsd, "disp": r.max_displacement,
            "expected": "different", "rotor_centres": list(rotors.centres),
            "refused": [x.reason for x in rotors.refused],
        }
    )
    upper_pool = [c for c in candidates if c["expected"] == "different" and c["rmsd"] < THRESHOLD]  # type: ignore[operator]
    upper = min(upper_pool, key=lambda c: c["disp"])  # type: ignore[arg-type,return-value]
    midpoint = 0.5 * (float(lower["value"]) + float(upper["disp"]))  # type: ignore[arg-type]
    out: dict[str, object] = {
        "lower": lower,
        "upper": upper,
        "d": D_CHOSEN,
        "formula_midpoint": midpoint,
        "candidates": candidates,
        "input_rows_sha256": rows_sha,
        "script_sha256": sha256_of(Path(__file__)),
    }
    if abs(float(lower["value"]) - LOWER_EXPECTED) > LOWER_TOLERANCE:  # type: ignore[arg-type]
        raise SystemExit(
            f"STOP: the lower end is {float(lower['value']):.4f} A, not {LOWER_EXPECTED} +- {LOWER_TOLERANCE} A "  # type: ignore[arg-type]
            f"({lower}); report to the lead with these numbers, never tune"
        )
    if not float(lower["value"]) < D_CHOSEN < float(upper["disp"]):  # type: ignore[arg-type]
        raise SystemExit(
            f"STOP: D = {D_CHOSEN} A is outside the gap ({lower['value']}, {upper['disp']}); report to the lead"
        )
    return out


def rules() -> dict[str, object]:
    """The slice 11 stop rules, checked on the rotor-rule rows; exits with the numbers on a miss.

    * kept counts 51 / 17 / 24 / 13 (greedy first-kept, RMSD < 0.125 A and displacement < D);
    * no contact refusal on any of the four blocks (a fail-safe refusal is allowed and reported);
    * the agostic frame case stays different under the rule.
    """
    kept: dict[str, int] = {}
    refused: dict[str, list[dict[str, object]]] = {}
    for name in BLOCKS:
        data = json.loads((OUT / f"after_{slug(name)}_r.json").read_text(encoding="utf-8"))
        kept[name] = len(
            greedy(data["rows"], data["members"], lambda r: r[2] < THRESHOLD and r[3] < D_CHOSEN)[0]
        )
        refused[name] = data["refused"]
    problems = [f"{k}: kept {v}, expected {EXPECTED_KEPT[k]}" for k, v in kept.items() if v != EXPECTED_KEPT[k]]
    problems += [
        f"{k}: contact refusal {x}" for k, rows in refused.items() for x in rows if x["reason"] == "contact"
    ]
    case = next(c for c in frame_cases() if c.name == "agostic H opened")
    rotors = P.free_rotor_hydrogens(case.symbols, case.bonds, [case.reference, case.other])
    r = P.RotorFreeGraph(case.symbols, case.bonds, rotors, singletons=case.frame).pair(case.reference, case.other)
    agostic_same = r.rmsd < THRESHOLD and r.max_displacement < D_CHOSEN
    if agostic_same:
        problems.append(f"the agostic case merged (RMSD {r.rmsd:.4f}, displacement {r.max_displacement:.3f})")
    if problems:
        raise SystemExit("STOP: " + "; ".join(problems) + "; report to the lead with these numbers, never tune")
    return {"kept": kept, "refused": refused, "agostic": {"rmsd": r.rmsd, "disp": r.max_displacement, "refused": [x.reason for x in rotors.refused]}}


def main() -> None:
    what = sys.argv[1]
    if what == "ends":
        out = ends()
        save("ends_rotor", out)  # slice 10's ends.json (no rule) stays as it was
        print(json.dumps(out, indent=1))
    elif what == "spread":
        out = [spread(n) for n in BLOCKS]
        save("spread", out)
        for s in out:
            print(s["block"], "B", round(s["B"]["value"], 4), "B_H", round(s["B_H"]["value"], 4))  # type: ignore[index]
    elif what == "after":
        after(sys.argv[2], sys.argv[3])
    elif what == "rotor":
        rotor(sys.argv[2])
    elif what == "rules":
        out = rules()
        save("rules", out)
        print(json.dumps(out, indent=1))
    elif what == "before":
        before(sys.argv[2])
    elif what == "proto":
        proto(sys.argv[2])
    elif what == "cpa-prededup":
        cpa_prededup()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
    _ = Path
