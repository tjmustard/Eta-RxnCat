"""Make eta's own start structures from a SMILES and a table of round numbers (v0.10.7, slice 03).

Usage, from the repository root::

    python3 tests/e2e/data/structures/seeds.py            # build with the recorded seeds
    python3 tests/e2e/data/structures/seeds.py --search   # search the seeds, record them
    python3 tests/e2e/data/structures/seeds.py --check    # compare with the committed starts

``RECIPE.md`` is the recipe and ``recipe.json`` is its table as data. This script reads that table
and RDKit; it opens no other file and no structure of any paper. For each start it:

1. reads the numbered SMILES with its H and puts the atoms in index order;
2. embeds with ETKDGv3 and random coordinates, for seed 1 to 60 (Liu's transition states with the
   bounds of each forming pair set to the start distance +- 0.05 A), rounding to 6 decimals;
3. for Cheong's transition states, moves the nitroso part as a rigid body onto the enamine, rounding
   again;
4. minimises with UFF in four passes (forming distances held at force constants 50, 1e3, 1e5 and
   1e6, the torsions of the table within 1 degree at 100);
5. checks the start distances (0.02 A) and tries the names (as built, then mirrored, each with
   every swap of the H of the CH2 groups a rule names) against the rules only, keeping the first
   that fits;
6. reads the stereochemistry back from the 3D structure and checks the other contacts; if either
   fails, the next seed;
7. moves the start to its frame and writes ten decimals.

The first seed that passes is the start, and ``--search`` records it under ``seeds`` in
``recipe.json``. Geometry here is plain Python floats: no numpy, so no BLAS path decides a digit.
"""

import argparse
import itertools
import json
import math
import sys
from pathlib import Path
from typing import Any

from rdkit import Chem, RDLogger
from rdkit.Chem import rdDistGeom, rdForceFieldHelpers

HERE = Path(__file__).resolve().parent
RECIPE = HERE / "recipe.json"
STARTS = HERE / "starts"
MAX_SEED = 60
PASSES = (50.0, 1e3, 1e5, 1e6)
"""The distance force constants of the four UFF passes."""
CALLS = 10
STEPS = 2000
TORSION_FORCE = 100.0
BOUND_WIDTH = 0.05
DISTANCE_TOLERANCE = 0.02
MARGIN = 0.2
"""The size of ``closer`` and ``nearer`` (A)."""
VOLUME = 0.3
"""The size of ``sign`` and ``sameside``, as a determinant (A^3)."""
CHECK_TOLERANCE = 0.001
"""``--check``: regenerated and committed coordinates agree within this (A)."""
HEAVY_CONTACT = 1.9
H_CONTACT = 1.5
BOND_MARGIN = 0.45
"""A bond is perceived when the distance is under the covalent radii sum plus this (A)."""
SPLIT_ANGLE = 105.0
"""Angle C(alpha)-C(beta)-X of Cheong's placement (degrees)."""
JOINT_ANGLE = 112.0
"""Angle C(beta)-X-Y of Cheong's placement (degrees)."""

Vec = tuple[float, float, float]
Coords = list[Vec]


# --- vectors, plain floats ---------------------------------------------------------------------


def sub(a: Vec, b: Vec) -> Vec:
    """Return ``a - b``."""
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def add(a: Vec, b: Vec) -> Vec:
    """Return ``a + b``."""
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def scale(a: Vec, k: float) -> Vec:
    """Return ``k * a``."""
    return (a[0] * k, a[1] * k, a[2] * k)


def dot(a: Vec, b: Vec) -> float:
    """Return the dot product."""
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a: Vec, b: Vec) -> Vec:
    """Return the cross product."""
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def norm(a: Vec) -> float:
    """Return the length."""
    return math.sqrt(dot(a, a))


def unit(a: Vec) -> Vec:
    """Return ``a`` with length 1."""
    return scale(a, 1.0 / norm(a))


def dist(a: Vec, b: Vec) -> float:
    """Return the distance between two points."""
    return norm(sub(a, b))


def det(a: Vec, b: Vec, c: Vec) -> float:
    """Return the determinant of the three rows."""
    return dot(a, cross(b, c))


def centroid(coords: Coords, atoms: list[int]) -> Vec:
    """Return the centroid of ``atoms``."""
    n = len(atoms)
    return (
        sum(coords[i][0] for i in atoms) / n,
        sum(coords[i][1] for i in atoms) / n,
        sum(coords[i][2] for i in atoms) / n,
    )


def torsion(coords: Coords, a: int, b: int, c: int, d: int) -> float:
    """Return the dihedral a-b-c-d in degrees, IUPAC sign."""
    b0 = sub(coords[a], coords[b])
    b1 = unit(sub(coords[c], coords[b]))
    b2 = sub(coords[d], coords[c])
    v = sub(b0, scale(b1, dot(b0, b1)))
    w = sub(b2, scale(b1, dot(b2, b1)))
    x = dot(v, w)
    y = dot(cross(b1, v), w)
    return math.degrees(math.atan2(y, x))


def wrap(angle: float) -> float:
    """Return ``angle`` in degrees, folded into -180 to 180."""
    return (angle + 180.0) % 360.0 - 180.0


def rotate(p: Vec, origin: Vec, axis: Vec, angle: float) -> Vec:
    """Rotate ``p`` about the line through ``origin`` along unit ``axis`` (Rodrigues, radians)."""
    v = sub(p, origin)
    cos, sin = math.cos(angle), math.sin(angle)
    out = add(
        add(scale(v, cos), scale(cross(axis, v), sin)), scale(axis, dot(axis, v) * (1.0 - cos))
    )
    return add(out, origin)


def place(a: Vec, b: Vec, c: Vec, length: float, angle: float, phi: float) -> Vec:
    """Return the point d with |c-d| = length, angle b-c-d and dihedral a-b-c-d (degrees)."""
    bc = unit(sub(c, b))
    n = unit(cross(sub(b, a), bc))
    m = cross(n, bc)
    theta, p = math.radians(angle), math.radians(phi)
    local = (
        -length * math.cos(theta),
        length * math.sin(theta) * math.cos(p),
        length * math.sin(theta) * math.sin(p),
    )
    return add(
        c,
        (
            local[0] * bc[0] + local[1] * m[0] + local[2] * n[0],
            local[0] * bc[1] + local[1] * m[1] + local[2] * n[1],
            local[0] * bc[2] + local[1] * m[2] + local[2] * n[2],
        ),
    )


def round6(coords: Coords) -> Coords:
    """Round every coordinate to 6 decimals."""
    return [(round(x, 6), round(y, 6), round(z, 6)) for x, y, z in coords]


# --- the recipe --------------------------------------------------------------------------------


def load_recipe(path: Path = RECIPE) -> dict[str, Any]:
    """Return the parsed ``recipe.json``."""
    data: dict[str, Any] = json.loads(path.read_text())
    return data


def variants(entry: dict[str, Any]) -> list[tuple[str, int | None]]:
    """The starts of one table row: ``(file label, index into a distance row's two values)``."""
    if entry["kind"] == "molecule":
        return [("start", None)]
    return [("start1", 0), ("start2", 1)]


def distances_of(entry: dict[str, Any], which: int | None) -> list[tuple[int, int, float]]:
    """The held distances of one start: ``(atom, atom, angstrom)``."""
    if which is None:
        return []
    return [(row[0], row[1], row[2 + which]) for row in entry.get("distances", [])]


def parse(smiles: str) -> Chem.Mol:
    """Return the molecule with its explicit H, atoms in the order of the map numbers, no labels."""
    params = Chem.SmilesParserParams()
    params.removeHs = False
    mol = Chem.MolFromSmiles(smiles, params)
    labels = [atom.GetAtomMapNum() for atom in mol.GetAtoms()]
    if sorted(labels) != list(range(1, mol.GetNumAtoms() + 1)):
        raise ValueError("the SMILES labels are not 1 to N")
    order = [labels.index(k) for k in range(1, mol.GetNumAtoms() + 1)]
    mol = Chem.RenumberAtoms(mol, order)
    for atom in mol.GetAtoms():
        atom.SetAtomMapNum(0)
    Chem.AssignStereochemistry(mol, cleanIt=True, force=True)
    return mol


def positions(mol: Chem.Mol) -> Coords:
    """Return the coordinates of the first conformer."""
    conf = mol.GetConformer()
    return [tuple(conf.GetAtomPosition(i)) for i in range(mol.GetNumAtoms())]


def set_positions(mol: Chem.Mol, coords: Coords) -> None:
    """Write ``coords`` into the first conformer."""
    conf = mol.GetConformer()
    for i, xyz in enumerate(coords):
        conf.SetAtomPosition(i, xyz)


# --- the rules ---------------------------------------------------------------------------------


def rule_holds(rule: list[Any], coords: Coords) -> bool:
    """Whether one rule of the table holds for ``coords``."""
    kind = rule[0]
    if kind == "closer":
        _, near, far, other = rule
        here = centroid(coords, near)
        return dist(here, centroid(coords, other)) - dist(here, centroid(coords, far)) >= MARGIN
    if kind == "nearer":
        _, a, b, group = rule
        mid = centroid(coords, group)
        return dist(coords[b], mid) - dist(coords[a], mid) >= MARGIN
    if kind == "sign":
        _, (c, a, b, d), want = rule
        value = det(sub(coords[a], coords[c]), sub(coords[b], coords[c]), sub(coords[d], coords[c]))
        return value * want > VOLUME
    if kind == "sameside":
        _, (c, a, b), u, w = rule
        edge = sub(coords[a], coords[c]), sub(coords[b], coords[c])
        first = det(*edge, sub(coords[u], coords[c]))
        second = det(*edge, sub(coords[w], coords[c]))
        return abs(first) > VOLUME and abs(second) > VOLUME and (first > 0) == (second > 0)
    if kind == "torsion":
        _, atoms, target, tolerance = rule
        return abs(wrap(torsion(coords, *atoms) - target)) <= tolerance
    raise ValueError(f"unknown rule {kind}")


def failed_rules(entry: dict[str, Any], coords: Coords) -> list[list[Any]]:
    """The rules of one table row that do not hold."""
    return [rule for rule in entry["rules"] if not rule_holds(rule, coords)]


# --- steps 2 to 4 ------------------------------------------------------------------------------


def embed(mol: Chem.Mol, pairs: list[tuple[int, int, float]], seed: int) -> Coords | None:
    """Step 2: one ETKDGv3 embedding, rounded; None when it fails."""
    work = Chem.Mol(mol)
    params = rdDistGeom.ETKDGv3()
    params.randomSeed = seed
    params.useRandomCoords = True
    params.numThreads = 1
    if pairs:
        # RDKit ignores a user bounds matrix for a molecule of several fragments and says so; the
        # call is kept because the recipe names it, and the UFF passes of step 4 set the distances.
        RDLogger.DisableLog("rdApp.warning")
        bounds = rdDistGeom.GetMoleculeBoundsMatrix(work)
        for i, j, d in pairs:
            low, high = min(i, j), max(i, j)
            bounds[low][high] = d + BOUND_WIDTH
            bounds[high][low] = d - BOUND_WIDTH
        params.SetBoundsMat(bounds)
    if rdDistGeom.EmbedMolecule(work, params) < 0:
        return None
    return round6(positions(work))


def fragment_of(mol: Chem.Mol, atom: int) -> list[int]:
    """The atoms bonded, directly or not, to ``atom`` in the SMILES."""
    for frag in Chem.GetMolFrags(mol):
        if atom in frag:
            return list(frag)
    raise ValueError(atom)


def graft_nitroso(mol: Chem.Mol, coords: Coords, entry: dict[str, Any], d: float) -> Coords:
    """Step 3: move the nitroso part as a rigid body onto the enamine."""
    n, ca, cb = entry["enamine"]
    x, y, z = entry["electrophile"]
    place_ = entry["place"]
    moving = fragment_of(mol, x)
    out = list(coords)
    # X on C(beta): distance d, angle C(alpha)-C(beta)-X, dihedral N-C(alpha)-C(beta)-X
    target_x = place(out[n], out[ca], out[cb], d, SPLIT_ANGLE, place_["n_ca_cb_x"])
    move = sub(target_x, out[x])
    for i in moving:
        out[i] = add(out[i], move)
    # Y: swing the part about X so that X-Y points where angle and dihedral say
    length = dist(out[x], out[y])
    target_y = place(out[ca], out[cb], out[x], length, JOINT_ANGLE, place_["ca_cb_x_y"])
    have, want = unit(sub(out[y], out[x])), unit(sub(target_y, out[x]))
    axis = cross(have, want)
    if norm(axis) > 1e-12:
        angle = math.atan2(norm(axis), dot(have, want))
        axis = unit(axis)
        for i in moving:
            out[i] = rotate(out[i], out[x], axis, angle)
    # Z: turn the part about X-Y until the dihedral C(beta)-X-Y-Z is the table's
    spin = unit(sub(out[y], out[x]))
    delta = wrap(place_["cb_x_y_z"] - torsion(out, cb, x, y, z))
    for i in moving:
        out[i] = rotate(out[i], out[x], spin, math.radians(delta))
    if abs(wrap(torsion(out, cb, x, y, z) - place_["cb_x_y_z"])) > 1e-6:
        # the other sense of rotation
        for i in moving:
            out[i] = rotate(out[i], out[x], spin, math.radians(-2.0 * delta))
    return round6(out)


def minimise(
    mol: Chem.Mol, coords: Coords, pairs: list[tuple[int, int, float]], entry: dict[str, Any]
) -> Coords:
    """Step 4: four UFF passes, each a new force field."""
    work = Chem.Mol(mol)
    work.RemoveAllConformers()
    conf = Chem.Conformer(work.GetNumAtoms())
    work.AddConformer(conf)
    set_positions(work, coords)
    held = [r for r in entry["rules"] if r[0] == "torsion"]
    for force in PASSES:
        field = rdForceFieldHelpers.UFFGetMoleculeForceField(
            work, ignoreInterfragInteractions=False
        )
        for i, j, d in pairs:
            field.UFFAddDistanceConstraint(i, j, False, d, d, force)
        for _, atoms, target, _tol in held:
            field.UFFAddTorsionConstraint(
                *atoms, False, float(target) - 1.0, float(target) + 1.0, TORSION_FORCE
            )
        field.Initialize()
        for _ in range(CALLS):
            if field.Minimize(maxIts=STEPS) == 0:
                break
    return positions(work)


# --- steps 5 and 6 -----------------------------------------------------------------------------


def mirror_allowed(name: str, entry: dict[str, Any]) -> bool:
    """Mirroring is allowed for Liu's six TSs and the molecules but the proline enamine."""
    if entry["kind"] == "ts":
        return bool(entry["paper"] == "Liu2013")
    return name != "proline_enamine"


def candidates_of(name: str, entry: dict[str, Any], coords: Coords) -> list[Coords]:
    """The names of step 5, in the recipe's order."""
    shapes = [coords]
    if mirror_allowed(name, entry):
        shapes.append([(x, y, -z) for x, y, z in coords])
    groups = [tuple(p) for p in entry["ch2"]]
    out: list[Coords] = []
    for shape in shapes:
        for swaps in itertools.product((False, True), repeat=len(groups)):
            named = list(shape)
            for (a, b), swapped in zip(groups, swaps, strict=True):
                if swapped:
                    named[a], named[b] = named[b], named[a]
            out.append(named)
    return out


def bonded(mol: Chem.Mol, a: int, b: int) -> bool:
    """Whether the SMILES has a bond between the two atoms."""
    return mol.GetBondBetweenAtoms(a, b) is not None


def contact_problems(
    mol: Chem.Mol, coords: Coords, pairs: list[tuple[int, int, float]]
) -> list[str]:
    """Contacts that break a limit: a non-bonded, non-held pair closer than 1.9 A (1.5 A with H)."""
    held = {frozenset((i, j)) for i, j, _ in pairs}
    found = []
    for i, j in itertools.combinations(range(mol.GetNumAtoms()), 2):
        if bonded(mol, i, j) or frozenset((i, j)) in held:
            continue
        with_h = 1 in (mol.GetAtomWithIdx(i).GetAtomicNum(), mol.GetAtomWithIdx(j).GetAtomicNum())
        limit = H_CONTACT if with_h else HEAVY_CONTACT
        if dist(coords[i], coords[j]) < limit:
            found.append(f"contact {i}-{j}")
    return found


def perceived_bond_problems(
    mol: Chem.Mol, coords: Coords, pairs: list[tuple[int, int, float]]
) -> list[str]:
    """The bonds read from the distances (radii sum + 0.45 A, one bond per H) against the SMILES."""
    table = Chem.GetPeriodicTable()
    held = {frozenset((i, j)) for i, j, _ in pairs}
    found = []
    for i, j in itertools.combinations(range(mol.GetNumAtoms()), 2):
        if frozenset((i, j)) in held:
            continue
        ai, aj = mol.GetAtomWithIdx(i), mol.GetAtomWithIdx(j)
        limit = table.GetRcovalent(ai.GetAtomicNum()) + table.GetRcovalent(aj.GetAtomicNum())
        near = dist(coords[i], coords[j]) < limit + BOND_MARGIN
        if near != bonded(mol, i, j):
            found.append(f"bond {i}-{j} {'perceived, not in the SMILES' if near else 'missing'}")
    return found


def stereo_problems(mol: Chem.Mol, coords: Coords) -> list[str]:
    """Stereocentres and double bonds read back from the 3D structure against the SMILES."""
    work = Chem.Mol(mol)
    work.RemoveAllConformers()
    work.AddConformer(Chem.Conformer(work.GetNumAtoms()))
    set_positions(work, coords)
    Chem.AssignStereochemistryFrom3D(work)
    found = []
    for atom in mol.GetAtoms():
        if atom.GetChiralTag() == Chem.ChiralType.CHI_UNSPECIFIED:
            continue
        have = work.GetAtomWithIdx(atom.GetIdx())
        if not atom.HasProp("_CIPCode") or not have.HasProp("_CIPCode"):
            found.append(f"stereocentre {atom.GetIdx()} not assigned")
        elif atom.GetProp("_CIPCode") != have.GetProp("_CIPCode"):
            found.append(f"stereocentre {atom.GetIdx()} differs")
    for bond in mol.GetBonds():
        if bond.GetStereo() == Chem.BondStereo.STEREONONE:
            continue
        have_bond = work.GetBondWithIdx(bond.GetIdx())
        if bond.GetStereo() != have_bond.GetStereo():
            found.append(f"double bond {bond.GetBeginAtomIdx()}={bond.GetEndAtomIdx()} differs")
    return found


def start_problems(
    mol: Chem.Mol, entry: dict[str, Any], which: int | None, coords: Coords
) -> list[str]:
    """Everything the recipe asks of a finished start; an empty list means it is a start."""
    pairs = distances_of(entry, which)
    found = [
        f"distance {i}-{j} is {dist(coords[i], coords[j]):.3f}, not {d}"
        for i, j, d in pairs
        if abs(dist(coords[i], coords[j]) - d) > DISTANCE_TOLERANCE
    ]
    found += [f"rule {rule}" for rule in failed_rules(entry, coords)]
    found += perceived_bond_problems(mol, coords, pairs)
    found += contact_problems(mol, coords, pairs)
    found += stereo_problems(mol, coords)
    return found


def to_frame(coords: Coords, frame: list[int]) -> Coords:
    """Step 7: first atom at the origin, second on +x, third in the xy plane with positive y."""
    a, b, c = (coords[i] for i in frame)
    e1 = unit(sub(b, a))
    side = sub(c, a)
    e2 = unit(sub(side, scale(e1, dot(side, e1))))
    e3 = cross(e1, e2)
    out = []
    for p in coords:
        v = sub(p, a)
        out.append((dot(v, e1), dot(v, e2), dot(v, e3)))
    return out


def build(
    name: str, entry: dict[str, Any], which: int | None, seed: int
) -> tuple[Coords | None, str]:
    """Steps 2 to 7 for one start and one seed; the structure in its frame, or None and why."""
    mol = parse(entry["smiles"])
    pairs = distances_of(entry, which)
    cheong = "place" in entry
    coords = embed(mol, [] if cheong else pairs, seed)
    if coords is None:
        return None, "embedding failed"
    if cheong:
        coords = graft_nitroso(mol, coords, entry, pairs[0][2])
    coords = minimise(mol, coords, pairs, entry)
    if any(abs(dist(coords[i], coords[j]) - d) > DISTANCE_TOLERANCE for i, j, d in pairs):
        return None, "start distances off"
    chosen = next(
        (c for c in candidates_of(name, entry, coords) if not failed_rules(entry, c)), None
    )
    if chosen is None:
        return None, "no name meets the rules"
    problems = (
        stereo_problems(mol, chosen)
        + contact_problems(mol, chosen, pairs)
        + perceived_bond_problems(mol, chosen, pairs)
    )
    if problems:
        return None, problems[0]
    return to_frame(chosen, entry["frame"]), "ok"


# --- files -------------------------------------------------------------------------------------


def number(value: float) -> str:
    """Ten decimals, no negative zero."""
    text = f"{value:.10f}"
    return "0." + "0" * 10 if text == "-0." + "0" * 10 else text


def comment_of(recipe: dict[str, Any], name: str, label: str) -> str:
    """The comment line: the name, the DOI and who made it; no energy."""
    doi = recipe["papers"][recipe["starts"][name]["paper"]]
    return f"{name} {label} | doi:{doi} | start made by seeds.py"


def xyz_text(symbols: list[str], coords: Coords, comment: str) -> str:
    """An XYZ file."""
    rows = [
        f"{s} {' '.join(number(v) for v in xyz)}" for s, xyz in zip(symbols, coords, strict=True)
    ]
    return "\n".join([str(len(symbols)), comment, *rows]) + "\n"


def read_xyz(path: Path) -> tuple[list[str], Coords]:
    """Read the symbols and coordinates of an XYZ file."""
    lines = path.read_text().splitlines()
    rows = [line.split() for line in lines[2 : 2 + int(lines[0])]]
    return [r[0] for r in rows], [(float(r[1]), float(r[2]), float(r[3])) for r in rows]


def file_of(name: str, label: str) -> str:
    """The file name of one start."""
    return f"{name}.{label}.xyz"


def search(recipe: dict[str, Any]) -> dict[str, dict[str, int]]:
    """Find the first seed that passes for every start; exit 1 if one fails up to 60."""
    seeds: dict[str, dict[str, int]] = {}
    for name, entry in recipe["starts"].items():
        for label, which in variants(entry):
            for seed in range(1, MAX_SEED + 1):
                coords, why = build(name, entry, which, seed)
                if coords is not None:
                    seeds.setdefault(name, {})[label] = seed
                    break
            else:
                raise SystemExit(f"{name} {label}: no seed up to {MAX_SEED} passes ({why})")
    return seeds


def render(recipe: dict[str, Any], seeds: dict[str, dict[str, int]]) -> dict[str, str]:
    """Each start file and its text, built with the given seeds."""
    out = {}
    for name, entry in recipe["starts"].items():
        symbols = [a.GetSymbol() for a in parse(entry["smiles"]).GetAtoms()]
        for label, which in variants(entry):
            coords, why = build(name, entry, which, seeds[name][label])
            if coords is None:
                raise SystemExit(f"{name} {label}: seed {seeds[name][label]} fails ({why})")
            out[file_of(name, label)] = xyz_text(symbols, coords, comment_of(recipe, name, label))
    return out


def write_seeds(recipe_text: str, seeds: dict[str, dict[str, int]]) -> str:
    """The text of ``recipe.json`` with the seeds added as its last key."""
    body = recipe_text.rstrip()
    if not body.endswith("}"):
        raise SystemExit("recipe.json does not end in }")
    rows = [f"    {json.dumps(n)}: {json.dumps(s)}" for n, s in seeds.items()]
    tail = ',\n  "seeds": {\n' + ",\n".join(rows) + "\n  }\n}\n"
    return body[: body.rindex("}")].rstrip() + tail


def main(argv: list[str] | None = None) -> int:
    """Run the script."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--search", action="store_true", help="search the seeds and record them")
    mode.add_argument("--check", action="store_true", help="compare with the committed starts")
    parser.add_argument("--out", type=Path, default=STARTS, help="where the starts go")
    parser.add_argument("--recipe", type=Path, default=RECIPE, help="the table")
    args = parser.parse_args(argv)
    recipe = load_recipe(args.recipe)
    if args.search:
        seeds = search(recipe)
        args.recipe.write_text(write_seeds(args.recipe.read_text(), seeds))
        recipe = load_recipe(args.recipe)
    seeds = recipe.get("seeds")
    if not seeds:
        print("no seeds in recipe.json: run with --search first", file=sys.stderr)
        return 2
    files = render(recipe, seeds)
    if args.check:
        worst = 0.0
        for fname, text in files.items():
            made = [tuple(map(float, line.split()[1:4])) for line in text.splitlines()[2:]]
            _, kept = read_xyz(STARTS / fname)
            worst = max(worst, *(dist(a, b) for a, b in zip(made, kept, strict=True)))
        print(f"checked {len(files)} starts; largest difference {worst:.6f} A")
        return int(worst > CHECK_TOLERANCE)
    args.out.mkdir(parents=True, exist_ok=True)
    for fname, text in files.items():
        (args.out / fname).write_text(text)
    for name, labels in seeds.items():
        print(f"{name}: {labels}")
    print(f"wrote {len(files)} starts to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
