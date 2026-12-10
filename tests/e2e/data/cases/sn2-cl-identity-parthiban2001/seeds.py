"""Write the S_N2 case's seeds and graph, deterministically (v0.10.5 slice 03).

Usage, from the repository root::

    uv run --no-sync python tests/e2e/data/cases/sn2-cl-identity-parthiban2001/seeds.py [--check]

The gas-phase identity S_N2 Cl- + CH3Cl, charge -1, multiplicity 1. No coordinate comes from the
benchmark paper (Parthiban, de Oliveira and Martin, J. Phys. Chem. A 2001, 105, 895, DOI
10.1021/jp0031000): both seeds are built here from the construction below, the one resolve's PM-C1
used. Atom order is AddHs order of ``ClC.[Cl-]``: Cl0, C1, Cl2, H3, H4, H5 (0-based).

- ``cpx``, the ion-dipole complex Cl- ... CH3Cl, C3v: C1 at the origin, Cl0 at +z 1.8 A, Cl2 (the
  nucleophile) at -z 3.2 A, C-H 1.09 A, angle H-C-Cl0 108.5 degrees, the H on the Cl2 side.
- ``ts``, the D3h transition state: both C-Cl 2.3 A, planar CH3 with C-H 1.08 A.

It writes ``xyz/cpx.xyz``, ``xyz/ts.xyz`` and ``graph/sn2.graph.yaml`` beside itself. With
``--check`` it writes nothing and exits 1 when a committed file differs from what it would write.
"""

import argparse
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SMILES = "ClC.[Cl-]"
SYMBOLS = ("Cl", "C", "Cl", "H", "H", "H")
CHARGE = -1
MULTIPLICITY = 1
CORE = (0, 1, 2)
"""Cl0, C1 and Cl2: the TS template's active atoms (0-based)."""


def _ring(radius: float, z: float) -> list[tuple[float, float, float]]:
    """Three H on a circle of ``radius`` at height ``z``, the first on +x."""
    return [
        (radius * math.cos(k * 2 * math.pi / 3), radius * math.sin(k * 2 * math.pi / 3), z)
        for k in range(3)
    ]


def seed_cpx() -> list[tuple[float, float, float]]:
    """C3v complex: C-Cl0 1.8 A, C...Cl2 3.2 A collinear, C-H 1.09 A, H-C-Cl0 108.5 degrees."""
    angle = math.radians(108.5)
    heavy = [(0.0, 0.0, 1.8), (0.0, 0.0, 0.0), (0.0, 0.0, -3.2)]
    return heavy + _ring(1.09 * math.sin(angle), 1.09 * math.cos(angle))


def seed_ts() -> list[tuple[float, float, float]]:
    """D3h transition state: both C-Cl 2.3 A, planar CH3, C-H 1.08 A."""
    heavy = [(0.0, 0.0, 2.3), (0.0, 0.0, 0.0), (0.0, 0.0, -2.3)]
    return heavy + _ring(1.08, 0.0)


def _number(value: float, digits: int) -> str:
    text = f"{value:.{digits}f}"
    return "0." + "0" * digits if text == "-0." + "0" * digits else text


def xyz_text(coordinates: list[tuple[float, float, float]], comment: str) -> str:
    """An XYZ file, ten decimals, no negative zero."""
    rows = [
        f"{symbol} {' '.join(_number(v, 10) for v in xyz)}"
        for symbol, xyz in zip(SYMBOLS, coordinates, strict=True)
    ]
    return "\n".join([str(len(SYMBOLS)), comment, *rows]) + "\n"


def _state(coordinates: list[tuple[float, float, float]], active: tuple[int, ...]) -> list[str]:
    lines = [
        "    - state:",
        f"        symbols: [{', '.join(SYMBOLS)}]",
        "        coordinates:",
    ]
    lines += [f"        - [{', '.join(_number(v, 6) for v in xyz)}]" for xyz in coordinates]
    lines += [
        f"        charge: {CHARGE}",
        f"        spin_multiplicity: {MULTIPLICITY}",
        f"        active_atom_indices: [{', '.join(str(i) for i in active)}]",
        "        metadata: {}",
        "      count: 1",
        "      label: null",
    ]
    return lines


def _node(node_id: str, kind: str, state: list[str]) -> list[str]:
    return [
        f"- id: {node_id}",
        f"  label: {node_id}",
        f"  kind: {kind}",
        "  priority: 1",
        "  templates:",
        "  - id: t1",
        "    rank: 1",
        "    components:",
        *state,
        "    mapping: null",
        "  stages: null",
        "  pruning_rules: []",
        "  pathway: null",
    ]


def graph_text() -> str:
    """The case's ReactionGraph, schema 1: ``cpx`` then ``ts``, one edge."""
    lines = [
        "# sn2-cl-identity-parthiban2001: ReactionGraph schema 1 of the case (v0.10.5 slice 03).",
        "# Written by ../seeds.py; no coordinate comes from the paper (SOURCES.md).",
        "# Atom order: AddHs order of ClC.[Cl-], 0-based: Cl0, C1, Cl2, H3, H4, H5.",
        "# Charge -1, multiplicity 1. The ts template's active atoms are Cl0, C1 and Cl2.",
        "schema_version: 1",
        "name: sn2_cl_identity_parthiban2001",
        "nodes:",
        *_node("cpx", "reactant", _state(seed_cpx(), ())),
        *_node("ts", "transition_state", _state(seed_ts(), CORE)),
        "edges:",
        "- source: cpx",
        "  target: ts",
        "  label: null",
        "default_stages: []",
        "thermo:",
        "  entropy_model: grimme_qrrho",
        "  temperature_k: 298.15",
        "  pressure_atm: 1.0",
        "  standard_state_mol_l: 1.0",
        "  qrrho_cutoff_cm1: 100.0",
        "  qrrho_alpha: 4.0",
        "  qrrho_rotor_moment_kg_m2: 1.0e-44",
        "pruning_rules: []",
        "pathway_pruning_rules: []",
    ]
    return "\n".join(lines) + "\n"


def outputs() -> dict[Path, str]:
    """Each file this script writes, and its text."""
    return {
        HERE / "xyz" / "cpx.xyz": xyz_text(seed_cpx(), "cpx seed (script-built, C3v), charge -1"),
        HERE / "xyz" / "ts.xyz": xyz_text(seed_ts(), "ts seed (script-built, D3h), charge -1"),
        HERE / "graph" / "sn2.graph.yaml": graph_text(),
    }


def addhs_symbols() -> tuple[str, ...]:
    """The element order RDKit's AddHs gives ``SMILES``."""
    from rdkit import Chem

    return tuple(atom.GetSymbol() for atom in Chem.AddHs(Chem.MolFromSmiles(SMILES)).GetAtoms())


def main(argv: list[str]) -> int:
    """Write (or ``--check``) the seeds; 0 done, 1 a committed file differs or AddHs disagrees."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare, write nothing")
    args = parser.parse_args(argv)
    if addhs_symbols() != SYMBOLS:
        print(f"AddHs order of {SMILES} is {addhs_symbols()}, not {SYMBOLS}", file=sys.stderr)
        return 1
    stale = []
    for path, text in outputs().items():
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != text:
                stale.append(path.relative_to(HERE).as_posix())
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    if stale:
        print(f"differs from seeds.py: {', '.join(stale)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
