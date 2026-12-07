"""Slice 08's measurements on the four stored blocks (OPR.0.10.4.8). Run through the host line.

    measure.py ends                 the two ends of the displacement gap and D (slice 10; no engine)
    measure.py spread               B and B_H (ADR-0098 item 5; slice item 4), and the guard sets
    measure.py after  <block> <g|u> every pair through pair_rmsd; g = guarded graph, u = unguarded
    measure.py before <block>       today's code (permutations_atoms_basis + min_rmsds), greedy
    measure.py proto  <block>       the unconstrained per-class Hungarian prototype (bias table)
    measure.py cpa-prededup         the 95-start greedy pre-dedup of CPA (cost against M-6c)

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


D_CHOSEN = 0.781  # TJ Q-D6 A, 12-07: "A: 0.781 A (Rec)"; the stop rule below guards the re-measure
D_TOLERANCE = 0.005


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ends() -> dict[str, object]:
    """The two ends of the displacement gap and D, computed (never typed) from committed inputs.

    Lower end: the largest displacement of any pair under 0.125 A RMSD in the stored guarded rows
    of the four blocks (``after_<block>_g.json``, by sha256). Upper end: the smallest displacement
    among the distinct (different) cases under 0.125 A RMSD: the frame cases of
    ``pairing_cases.frame_cases`` and the OH rotamer pair. D is their midpoint. Pairs at or over
    0.125 A are out of both ends: RMSD alone already splits them, so they say nothing about D.
    Stops (exit) when D is not within 0.005 A of 0.781: TJ chose that value, the frame is not tuned.
    """
    lower: dict[str, object] = {"value": 0.0}
    rows_sha: dict[str, str] = {}
    for name in BLOCKS:
        path = OUT / f"after_{slug(name)}_g.json"
        rows_sha[path.name] = sha256_of(path)
        data = json.loads(path.read_text(encoding="utf-8"))
        for i, j, rmsd, disp, moved, *_ in data["rows"]:
            if rmsd < THRESHOLD and disp > lower["value"]:  # type: ignore[operator]
                lower = {"value": disp, "block": name, "pair": [i, j], "rmsd": rmsd, "moved": moved}
    candidates: list[dict[str, object]] = []
    for case in frame_cases():
        graph = P.PairingGraph.build(case.symbols, case.bonds, singletons=case.frame)
        r = P.pair_rmsd(graph, case.reference, case.other)
        candidates.append(
            {"case": case.name, "atoms": len(case.symbols), "rmsd": r.rmsd, "disp": r.max_displacement, "expected": case.expected}
        )
    mol, xyz, rotamer, _ = oh_rotamer_pair()
    r = P.pair_rmsd(P.PairingGraph.build(mol.symbols, mol.bonds), xyz, rotamer)
    candidates.append(
        {"case": "OH rotamer", "atoms": len(mol.symbols), "rmsd": r.rmsd, "disp": r.max_displacement, "expected": "different"}
    )
    upper_pool = [c for c in candidates if c["expected"] == "different" and c["rmsd"] < THRESHOLD]  # type: ignore[operator]
    upper = min(upper_pool, key=lambda c: c["disp"])  # type: ignore[arg-type,return-value]
    d = 0.5 * (float(lower["value"]) + float(upper["disp"]))  # type: ignore[arg-type]
    out: dict[str, object] = {
        "lower": lower,
        "upper": upper,
        "d": d,
        "candidates": candidates,
        "input_rows_sha256": rows_sha,
        "script_sha256": sha256_of(Path(__file__)),
    }
    if abs(d - D_CHOSEN) > D_TOLERANCE:
        raise SystemExit(
            f"STOP: re-measured D = {d:.4f} A is outside {D_CHOSEN} +- {D_TOLERANCE} A "
            f"(lower {lower['value']}, upper {upper['disp']}); report to the lead, never tune the frame"
        )
    return out


def main() -> None:
    what = sys.argv[1]
    if what == "ends":
        out = ends()
        save("ends", out)
        print(json.dumps(out, indent=1))
    elif what == "spread":
        out = [spread(n) for n in BLOCKS]
        save("spread", out)
        for s in out:
            print(s["block"], "B", round(s["B"]["value"], 4), "B_H", round(s["B_H"]["value"], 4))  # type: ignore[index]
    elif what == "after":
        after(sys.argv[2], sys.argv[3])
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
