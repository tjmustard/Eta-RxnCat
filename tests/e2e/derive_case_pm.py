"""Derive a case's ``PM.json`` from the precompute ``result.json`` files.

From v0.10.1 slice 04 (R10), generalized in v0.10.2 slice 01 (R6).

Usage::

    python3 tests/e2e/derive_case_pm.py CASE_ID RESULT_JSON... --out PM.json [options]

Each ``RESULT_JSON`` is ``<job>/part<N>/result.json``; its ``<job>/MANIFEST.json`` gives the case
id, the eta commit that ran and the input files. Every source's sha256 is recorded, and home paths
are written as ``<home>``. Standard library only; no engine is run.

Options. An option not given keeps the CPA case of v0.10.1.

``--drop-non-numeric-distances``
    Leave out the entries of a record's distance maps that are not numbers. Without it such an
    entry is an error. The CPA records hold some, and their committed ``PM.json`` needs this.
``--structures A,B``
    The structures PM1 must hold.
``--basis ID=TO:FROM``
    A compared value: free energy of the ``TO`` structures minus that of the ``FROM`` structures
    (each side a comma list, summed). Its basis is [PM1 at the SI geometries, PM2 optimised].
``--gate ID=sign|window``
    The gate of a basis entry (default ``window``). Only a window gate gets a window.
``--projection STEM=TO:FROM``
    PM1 energies; ``{X}`` in ``STEM`` is replaced by ``E`` and ``G`` (``d{X}_dagger``).
``--solvation STEM=TO:FROM``
    PM3 gas and ALPB energy differences under the key ``STEM_kcal_mol``.
``--distances O69-H86,...``
    Atom pairs, **SI 0-based**, measured in the geometry files (PM1: the precompute inputs; PM2:
    ``<structure>.final.xyz`` beside the result) of every structure that has those atoms. The
    records' own distance maps are then not read.
``--relaxation A,B``
    The UMA energy change from the SI geometry to the PM2 minimum or saddle point.
``--pm2-label TEXT``
    Names what ran PM2; the optimised values are then ``pm2_kcal_mol`` (default: the CPA key
    ``full_pipeline_kcal_mol``, where the records came from eta's full pipeline).
``--basis-e ID=TO:FROM``
    A compared electronic energy: the PM1 energies of the ``TO`` structures minus those of the
    ``FROM`` structures. Its basis is [PM1] alone and it never has a window (v0.10.3, R-2).
``--alias RECORD_ID=CASE_ID``
    The records call a structure ``RECORD_ID``; the options and ``PM.json`` call it ``CASE_ID``.
    May be repeated. The map is recorded; the sources are not touched. An alias of an id no record
    holds, or onto an id the records already use, is an error (v0.10.3).

A **sign** basis entry may rest on PM1 alone (v0.10.3, R-2): when a structure of it has no
converged PM2, its basis is [PM1], its optimised value is ``null`` and ``pm2_missing`` gives each
such structure's outcome. A window entry still needs PM2.

Index convention: the runner labels atoms 1-based (``N8-H14``); this record writes the case's
SI 0-based indices (``N7-H13``).

Gated values (mission T11): per comparison, ``basis`` is the PM1 projection at the SI geometries and
the optimised value from PM2/PM2b, and a window gate's window is ``[min - 1.5, max + 1.5]``
kcal/mol rounded outward to 0.1.
"""

import argparse
import hashlib
import json
import math
import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

HARTREE_KCAL_MOL = 627.5094740631
"""One Hartree in kcal/mol, equal to ``eta_rxncat.engines.units.HARTREE_KCAL_MOL``."""

ETA_SHA_PREFIX = "e946532"
"""The eta commit the precompute ran (mission §5 Measurements)."""

MARGIN_KCAL_MOL = 1.5
"""The window margin of mission T11."""

PM1_LEVEL = "uma"
_LABEL = re.compile(r"^([A-Z][a-z]?)(\d+)-([A-Z][a-z]?)(\d+)$")

Sides = tuple[tuple[str, ...], tuple[str, ...]]
"""``(to, from)``: the value is the sum over ``to`` minus the sum over ``from``."""


@dataclass(frozen=True)
class Spec:
    """What one case derives; the defaults are the CPA case."""

    structures: tuple[str, ...]
    basis: dict[str, Sides]
    gates: dict[str, str]
    projections: dict[str, Sides]
    solvation: dict[str, Sides]
    distances: tuple[str, ...] = ()
    relaxation: tuple[str, ...] = ()
    pm2_label: str | None = None
    drop_non_numeric_distances: bool = False
    basis_e: dict[str, Sides] | None = None
    aliases: dict[str, str] | None = None


CPA = Spec(
    structures=("A-1", "TS-1-major", "TS-1-minor", "B-1"),
    basis={"K1": (("TS-1-major",), ("A-1",)), "K2": (("B-1",), ("A-1",))},
    gates={},
    projections={
        "d{X}_dagger": (("TS-1-major",), ("A-1",)),
        "dd{X}_minor_vs_major": (("TS-1-minor",), ("TS-1-major",)),
        "d{X}_r": (("B-1",), ("A-1",)),
    },
    solvation={"ddE_minor_vs_major": (("TS-1-minor",), ("TS-1-major",))},
)


def si_label(label: str) -> str:
    """A 1-based runner pair label such as ``N8-H14`` as SI 0-based ``N7-H13``."""
    found = _LABEL.match(label)
    if found is None:
        raise ValueError(f"not an atom-pair label: {label!r}")
    first, i, second, j = found.groups()
    return f"{first}{int(i) - 1}-{second}{int(j) - 1}"


def _distances(values: dict[str, Any], drop_non_numeric: bool = False) -> dict[str, float]:
    """A runner distance map, re-labelled SI 0-based.

    Raises:
        ValueError: An entry that is not a number (the runner writes error strings), unless
            ``drop_non_numeric`` leaves such entries out.
    """
    bad = {k: v for k, v in values.items() if not isinstance(v, int | float)}
    if bad and not drop_non_numeric:
        raise ValueError(f"non-numeric distance in a record: {bad}")
    return {si_label(k): v for k, v in values.items() if k not in bad}


def window(values: Sequence[float]) -> list[float]:
    """Mission T11: ``[min - 1.5, max + 1.5]`` rounded outward to 0.1 kcal/mol."""
    low = math.floor((min(values) - MARGIN_KCAL_MOL) * 10.0) / 10.0
    high = math.ceil((max(values) + MARGIN_KCAL_MOL) * 10.0) / 10.0
    return [round(low, 1), round(high, 1)]


def _kcal(hartree: float) -> float:
    return round(hartree * HARTREE_KCAL_MOL, 4)


def _delta(sides: Sides, values: dict[str, float]) -> float:
    """The sum over ``to`` minus the sum over ``from``, in kcal/mol."""
    to, frm = sides
    return _kcal(sum(values[name] for name in to) - sum(values[name] for name in frm))


def _placeholder(path: Path) -> str:
    return str(path).replace(str(Path.home()), "<home>")


def read_sources(case_id: str, paths: Sequence[Path]) -> tuple[list[dict[str, Any]], str]:
    """Load every result file with its manifest.

    Returns:
        The sources, sorted by (job id, part), and the one eta commit they ran.

    Raises:
        ValueError: Another case, another eta commit or a job given twice.
    """
    sources: list[dict[str, Any]] = []
    commits: set[str] = set()
    for path in paths:
        data = path.read_bytes()
        result = json.loads(data)
        manifest = json.loads((path.parent.parent / "MANIFEST.json").read_bytes())
        if manifest["case"] != case_id:
            raise ValueError(f"{result['job_id']}: case {manifest['case']!r}, not {case_id!r}")
        commits.add(manifest["eta_git_sha"])
        sources.append(
            {
                "job_id": result["job_id"],
                "part": result["part"],
                "task": result["task"],
                "path": _placeholder(path),
                "sha256": hashlib.sha256(data).hexdigest(),
                "result": result,
                "file": path,
                "manifest": manifest,
            }
        )
    if len(commits) != 1 or not next(iter(commits), "").startswith(ETA_SHA_PREFIX):
        raise ValueError(f"the results do not come from eta {ETA_SHA_PREFIX}: {sorted(commits)}")
    sources.sort(key=lambda s: (s["job_id"], s["part"]))
    if len({(s["job_id"], s["part"]) for s in sources}) != len(sources):
        raise ValueError("a job part is given twice")
    return sources, commits.pop()


def apply_aliases(sources: list[dict[str, Any]], aliases: dict[str, str]) -> None:
    """Read every record's structure ``RECORD_ID`` as ``CASE_ID``, in memory only.

    Each source keeps the record's own names under ``record_names`` (case id to record id), which
    the PM2 ``<structure>.final.xyz`` files beside a result are still named by.

    Raises:
        ValueError: An alias of an id no record holds, or two ids that would become one.
    """
    held = {name for s in sources for name in s["result"]["structures"]}
    unknown = sorted(set(aliases) - held)
    if unknown:
        raise ValueError(f"an alias names no record structure: {unknown}")
    targets = list(aliases.values())
    taken = sorted({t for t in targets if t in held or targets.count(t) > 1})
    if taken:
        raise ValueError(f"colliding alias: {taken}")
    for source in sources:
        structures = source["result"]["structures"]
        renamed = {aliases[name]: name for name in structures if name in aliases}
        if renamed:
            source["record_names"] = renamed
        source["result"]["structures"] = {
            aliases.get(name, name): block for name, block in structures.items()
        }
        for entry in source["manifest"].get("inputs", []):
            entry["id"] = aliases.get(entry["id"], entry["id"])


def _level(job_id: str) -> str:
    return "gfn2" if "-gfn2-" in job_id else "uma"


def _frequency_record(block: dict[str, Any]) -> dict[str, Any]:
    keys = ("G_qrrho_1M_hartree", "G_rrho_1M_hartree", "E_hartree", "n_below_minus50_cm1")
    record = {k: block[k] for k in keys}
    record["lowest_cm1"] = block["lowest_cm1"][0]
    record["max_force_hartree_per_bohr"] = block["max_force"]
    return record


def _single_point(source: dict[str, Any]) -> dict[str, Any]:
    """PM1: energies and frequencies at the SI geometry."""
    return {
        name: _frequency_record(block["mult1"])
        for name, block in source["result"]["structures"].items()
    }


def _search(
    source: dict[str, Any], record_distances: bool, drop_non_numeric: bool
) -> dict[str, Any]:
    """PM2/PM2b: one optimisation or P-RFO part."""
    ((name, block),) = source["result"]["structures"].items()
    record: dict[str, Any] = {
        "structure": name,
        "outcome": block["outcome"],
        "search_wall_s": block["search_wall_s"],
        "part_wall_s": source["result"]["wall_s"],
        "peak_vram_bytes": source["result"]["peak_vram_bytes"],
    }
    run = block.get("optimization") or block.get("search") or {}
    for key in ("n_steps", "n_gradient_calls", "n_hessian_calls", "n_hessian_refreshes"):
        if key in run:
            record[key] = run[key]
    if "n_steps" in block:
        record["n_steps"] = block["n_steps"]
    if "continuation_seed" in block:
        record["smallest_max_gradient_hartree_per_bohr"] = block["continuation_seed"][
            "max_gradient"
        ]
    for key in ("bonds_formed", "bonds_broken"):
        if key in block:
            record[key] = block[key]
    for key in ("named_distances_input", "named_distances_final") if record_distances else ():
        distances = _distances(block.get(key, {}), drop_non_numeric)
        if distances:
            record[key.replace("named_", "").replace("_", "_si0_", 1)] = distances
    if "forming_distances_final" in block:
        record["forming_distances_final_angstrom"] = block["forming_distances_final"]
    if "final_hessian" in block:
        record["final"] = _frequency_record(block["final_hessian"])
    return record


def _solvation(source: dict[str, Any]) -> dict[str, Any]:
    """PM3: GFN2 gas and ALPB single points at the SI geometries."""
    return {name: dict(block) for name, block in source["result"]["structures"].items()}


def pair_distances(path: Path, labels: Sequence[str]) -> dict[str, float] | None:
    """The distances (angstrom) of the SI 0-based pairs ``labels`` in an XYZ file.

    Returns:
        ``None`` when the structure has too few atoms for one of the pairs.

    Raises:
        ValueError: A label that is not a pair, or whose element is not that atom's.
    """
    lines = path.read_text(encoding="utf-8").splitlines()
    atoms = [line.split() for line in lines[2 : 2 + int(lines[0])]]
    pairs = []
    for label in labels:
        found = _LABEL.match(label)
        if found is None:
            raise ValueError(f"not an atom-pair label: {label!r}")
        first, i, second, j = found.groups()
        pairs.append((label, (first, int(i)), (second, int(j))))
    if any(max(a[1], b[1]) >= len(atoms) for _, a, b in pairs):
        return None
    out: dict[str, float] = {}
    for label, a, b in pairs:
        for symbol, index in (a, b):
            if atoms[index][0] != symbol:
                raise ValueError(f"{path.name}: {label}: atom {index} is {atoms[index][0]}")
        points = [[float(v) for v in atoms[index][1:4]] for index in (a[1], b[1])]
        out[label] = round(math.dist(*points), 4)
    return out


def _input_geometry(source: dict[str, Any], structure: str) -> Path:
    """The precompute input of ``structure``, checked against the manifest's sha256."""
    (entry,) = [e for e in source["manifest"]["inputs"] if e["id"] == structure]
    path = Path(entry["input"])
    if not path.is_absolute():
        path = source["file"].parent.parent / path
    if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
        raise ValueError(f"{structure}: the input geometry is not the one the job ran")
    return path


def derive(case_id: str, paths: Sequence[Path], spec: Spec = CPA) -> dict[str, Any]:
    """The ``PM.json`` record of ``case_id`` from the given result files."""
    sources, commit = read_sources(case_id, paths)
    if spec.aliases:
        apply_aliases(sources, spec.aliases)
    pm1: dict[str, Any] = {}
    searches: dict[str, list[dict[str, Any]]] = {}
    pm3: dict[str, Any] = {}
    si_files: dict[str, Path] = {}
    final_files: dict[str, Path] = {}
    for source in sources:
        task, job = source["task"], source["job_id"]
        if task == "sp+fd_hessian":
            pm1.update(_single_point(source))
            if spec.distances:
                for name in source["result"]["structures"]:
                    si_files[name] = _input_geometry(source, name)
        elif task in ("opt_min", "prfo_ts"):
            part = _search(source, not spec.distances, spec.drop_non_numeric_distances)
            searches.setdefault(job, []).append(part)
            if spec.distances and _level(job) == PM1_LEVEL and part["outcome"] == "converged":
                name = part["structure"]
                filed = source.get("record_names", {}).get(name, name)
                final_files[name] = source["file"].parent / f"{filed}.final.xyz"
        elif task == "sp_gas+alpb":
            pm3 = _solvation(source)
        else:
            raise ValueError(f"{job}: unknown task {task!r}")
    missing = [name for name in spec.structures if name not in pm1]
    if missing:
        raise ValueError(f"PM1 is missing {missing}")

    def uma_parts(structure: str) -> list[dict[str, Any]]:
        """Every UMA PM2/PM2b part of ``structure``, in job order."""
        return [
            part
            for job in sorted(searches)
            if _level(job) == PM1_LEVEL
            for part in searches[job]
            if part["structure"] == structure
        ]

    def optimised(structure: str, key: str) -> float:
        """The PM2 UMA value of ``structure`` (a converged PM2/PM2b job)."""
        found = [
            part["final"][key] for part in uma_parts(structure) if part["outcome"] == "converged"
        ]
        if len(found) != 1:
            raise ValueError(f"need exactly one converged UMA optimisation of {structure}")
        return float(found[0])

    def pm1_values(key: str) -> dict[str, float]:
        return {name: float(block[key]) for name, block in pm1.items()}

    projection: dict[str, float] = {}
    for stem, sides in spec.projections.items():
        projection[f"{stem.format(X='E')}_kcal_mol"] = _delta(sides, pm1_values("E_hartree"))
        for model in ("qrrho", "rrho"):
            projection[f"{stem.format(X='G')}_{model}_kcal_mol"] = _delta(
                sides, pm1_values(f"G_{model}_1M_hartree")
            )
    unknown = sorted(set(spec.gates) - set(spec.basis))
    if unknown:
        raise ValueError(f"a gate names no basis entry: {unknown}")
    basis_e = spec.basis_e or {}
    both = sorted(set(basis_e) & set(spec.basis))
    if both:
        raise ValueError(f"--basis and --basis-e share an id: {both}")
    full: dict[str, float | None] = {}
    basis: dict[str, list[float]] = {}
    pm2_missing: dict[str, dict[str, str]] = {}
    for key, sides in spec.basis.items():
        names = (*sides[0], *sides[1])
        basis[key] = [_delta(sides, pm1_values("G_qrrho_1M_hartree"))]
        missing_pm2 = {
            name: ", ".join(part["outcome"] for part in uma_parts(name)) or "no PM2 record"
            for name in names
            if not any(part["outcome"] == "converged" for part in uma_parts(name))
        }
        if missing_pm2 and spec.gates.get(key) == "sign":
            full[key] = None
            pm2_missing[key] = missing_pm2
            continue
        free = {name: optimised(name, "G_qrrho_1M_hartree") for name in names}
        value = _delta(sides, free)
        full[key] = value
        basis[key].append(value)
    windowed = [key for key in basis if spec.gates.get(key, "window") == "window"]
    for key, sides in basis_e.items():
        basis[key] = [_delta(sides, pm1_values("E_hartree"))]
    record: dict[str, Any] = {
        "schema_version": 1,
        "case_id": case_id,
        "eta_git_sha": commit,
        "index_convention": "SI 0-based (the runner's labels are 1-based)",
        "sources": [
            {k: v for k, v in s.items() if k not in ("result", "file", "manifest")} for s in sources
        ],
        "pm1_at_si_geometries": {"structures": pm1, "projection": projection},
        "pm2_and_pm2b": {job: searches[job] for job in sorted(searches)},
        "values_kcal_mol": basis,
        "windows_kcal_mol": {key: window(basis[key]) for key in windowed},
    }
    if pm2_missing:
        record["pm2_missing"] = pm2_missing
    if basis_e:
        record["electronic_energy_basis"] = sorted(basis_e)
    if spec.aliases:
        record["structure_aliases"] = dict(spec.aliases)
    if spec.pm2_label is None:
        record["full_pipeline_kcal_mol"] = full
    else:
        record["pm2_kcal_mol"] = full
        record["pm2_label"] = spec.pm2_label
    if spec.relaxation:
        energies = pm1_values("E_hartree")
        record["relaxation_dE_kcal_mol"] = {
            name: _kcal(optimised(name, "E_hartree") - energies[name]) for name in spec.relaxation
        }
    if spec.distances:
        used: list[dict[str, str]] = []
        measured: dict[str, dict[str, dict[str, float]]] = {}
        for stage, files in (("at_si_geometries", si_files), ("at_pm2_final", final_files)):
            measured[stage] = {}
            for name, path in sorted(files.items()):
                found = pair_distances(path, spec.distances)
                if found is not None:
                    measured[stage][name] = found
                    digest = hashlib.sha256(path.read_bytes()).hexdigest()
                    used.append({"path": _placeholder(path), "sha256": digest})
        record["distances_si0_angstrom"] = measured
        record["geometry_sources"] = used
    if pm3:
        energies_pm3 = "E_gas_hartree", "E_alpb_toluene_hartree"
        record["pm3_gfn2_alpb_toluene_at_si_geometries"] = {"structures": pm3} | {
            f"{stem}_kcal_mol": {
                key.removesuffix("_hartree").removeprefix("E_"): _delta(
                    sides, {name: block[key] for name, block in pm3.items()}
                )
                for key in energies_pm3
            }
            for stem, sides in spec.solvation.items()
        }
    return record


def _names(text: str) -> tuple[str, ...]:
    return tuple(item for item in text.split(",") if item)


def _entry(text: str) -> tuple[str, str]:
    key, sep, value = text.partition("=")
    if not (key and sep and value):
        raise ValueError(f"expected NAME=VALUE, not {text!r}")
    return key, value


def _sides(items: Sequence[str]) -> dict[str, Sides]:
    out: dict[str, Sides] = {}
    for item in items:
        key, value = _entry(item)
        to, sep, frm = value.partition(":")
        if not (sep and _names(to) and _names(frm)):
            raise ValueError(f"expected NAME=TO:FROM, not {item!r}")
        out[key] = (_names(to), _names(frm))
    return out


def spec_of(args: argparse.Namespace) -> Spec:
    """The :class:`Spec` of the command line; an option not given keeps the CPA value."""
    gates = dict(_entry(item) for item in args.gate)
    bad = sorted(set(gates.values()) - {"sign", "window"})
    if bad:
        raise ValueError(f"unknown gate kind: {bad}")
    pairs = [_entry(item) for item in args.alias]
    aliases = dict(pairs)
    if len(aliases) != len(pairs):
        raise ValueError(f"colliding alias: a record id is given twice in {args.alias}")
    return Spec(
        basis_e=_sides(args.basis_e) or None,
        aliases=aliases or None,
        structures=_names(args.structures) if args.structures else CPA.structures,
        basis=_sides(args.basis) or CPA.basis,
        gates=gates,
        projections=_sides(args.projection) or CPA.projections,
        solvation=_sides(args.solvation) or CPA.solvation,
        distances=_names(args.distances),
        relaxation=_names(args.relaxation),
        pm2_label=args.pm2_label,
        drop_non_numeric_distances=args.drop_non_numeric_distances,
    )


def main(argv: Sequence[str] | None = None) -> None:
    """Write ``PM.json`` from the command line."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("case_id")
    parser.add_argument("results", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--structures", default="")
    parser.add_argument("--basis", action="append", default=[])
    parser.add_argument("--gate", action="append", default=[])
    parser.add_argument("--projection", action="append", default=[])
    parser.add_argument("--solvation", action="append", default=[])
    parser.add_argument("--distances", default="")
    parser.add_argument("--relaxation", default="")
    parser.add_argument("--pm2-label")
    parser.add_argument("--drop-non-numeric-distances", action="store_true")
    parser.add_argument("--basis-e", action="append", default=[])
    parser.add_argument("--alias", action="append", default=[])
    args = parser.parse_args(argv)
    record = derive(args.case_id, args.results, spec_of(args))
    args.out.write_text(
        json.dumps(record, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
