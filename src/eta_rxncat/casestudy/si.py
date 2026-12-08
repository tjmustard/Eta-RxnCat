"""External supporting-information (SI) files: one resolver for case and plan reads (v0.10.4).

A case whose source does not allow redistribution keeps its geometry outside the repository. Such a
case is *external-SI* if and only if its directory holds ``si.sha256``, a ``sha256sum`` manifest of
the files that live outside. Each listed file is read only from
``$ETA_RXNCAT_SI_DIR/<case directory name>/<path relative to the case directory>``, never from the
case directory, and its sha256 is checked before use.

The external layout mirrors the case directory, so ``case.yaml`` and every plan file keep their
relative paths, and so every dump, digest and record that names a file keeps its case-relative
string. A resolved path is a read location only; callers must never write it into a record.

A case without ``si.sha256`` resolves exactly as it always did.
"""

from __future__ import annotations

import hashlib
import os
import re
from dataclasses import dataclass
from pathlib import Path

SI_ENV = "ETA_RXNCAT_SI_DIR"
MANIFEST = "si.sha256"
_LINE = re.compile(r"^([0-9a-f]{64}) [ *](\S.*)$")
_DOI = re.compile(r"10\.\d{4,9}/[^\s)\]`>]+")

_manifests: dict[tuple[str, int, int], dict[str, str]] = {}
_verified: dict[tuple[str, int, int], str] = {}


class SIDataError(ValueError):
    """An external-SI file that is not supplied, not readable or not the pinned bytes.

    Attributes:
        code: ``si_not_supplied``, ``si_file_missing``, ``si_sha256_mismatch`` or
            ``si_manifest_invalid``.
    """

    def __init__(self, code: str, message: str) -> None:
        """Keep the message and the closed ``code``."""
        super().__init__(message)
        self.code = code


@dataclass(frozen=True)
class SIState:
    """Whether a case's external files are usable here.

    Attributes:
        status: ``in_tree`` (no manifest), ``absent`` (variable unset or case directory missing),
            ``incomplete`` (some listed file missing) or ``ready``.
        missing: The listed paths that are not in the external directory.
        reason: A one-line skip reason, empty when ``in_tree`` or ``ready``.
    """

    status: str
    missing: tuple[str, ...] = ()
    reason: str = ""


def case_dir_of(path: str | Path) -> Path | None:
    """The nearest ancestor of ``path`` that holds ``si.sha256``, or ``None``."""
    path = Path(os.path.abspath(path))
    for parent in path.parents:
        if (parent / MANIFEST).is_file():
            return parent
    return None


def read_manifest(case_dir: Path) -> dict[str, str]:
    """``{relative path: sha256}`` from ``<case_dir>/si.sha256``.

    Raises:
        SIDataError: ``si_manifest_invalid`` for a line that is not ``<sha256>  <path>``, a repeated
            path, or a path that leaves the case directory.
    """
    manifest = case_dir / MANIFEST
    stat = manifest.stat()
    key = (str(manifest), stat.st_mtime_ns, stat.st_size)
    if key in _manifests:
        return _manifests[key]
    out: dict[str, str] = {}
    for number, line in enumerate(manifest.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        match = _LINE.match(line)
        rel = match.group(2) if match else ""
        if match is None or rel.startswith("/") or ".." in Path(rel).parts or rel in out:
            raise SIDataError("si_manifest_invalid", f"{manifest}:{number}: not '<sha256>  <path>'")
        out[rel] = match.group(1)
    _manifests[key] = out
    return out


def _doi(case_dir: Path) -> str:
    sources = case_dir / "SOURCES.md"
    try:
        found = _DOI.search(sources.read_text(encoding="utf-8"))
    except OSError:
        return "not recorded"
    return found.group(0).rstrip(".,;") if found else "not recorded"


def _where(case_dir: Path) -> str:
    return f"see {case_dir / 'SOURCES.md'} (DOI {_doi(case_dir)})"


def si_root() -> Path | None:
    """``$ETA_RXNCAT_SI_DIR`` as a path, or ``None`` when unset or empty."""
    value = os.environ.get(SI_ENV, "").strip()
    return Path(value).expanduser() if value else None


def external_location(case_dir: Path, rel: str) -> Path:
    """Where ``rel`` of ``case_dir`` lives outside the repo.

    Raises:
        SIDataError: ``si_not_supplied`` when the variable is unset.
    """
    root = si_root()
    if root is None:
        raise SIDataError(
            "si_not_supplied",
            f"{case_dir.name}: {rel} is supporting information that is not in the repository; "
            f"set {SI_ENV} to the directory that holds {case_dir.name}/{rel}; "
            f"{_where(case_dir)}",
        )
    return root / case_dir.name / rel


def _sha256(path: Path) -> str:
    stat = path.stat()
    key = (str(path), stat.st_mtime_ns, stat.st_size)
    if key not in _verified:
        _verified[key] = hashlib.sha256(path.read_bytes()).hexdigest()
    return _verified[key]


def resolve_case_file(path: str | Path) -> Path:
    """The path to read for ``path``: itself, or the checked external file.

    Args:
        path: A file named relative to a case (a structure, a graph, a seed). It may reach the case
            directory through ``..`` (a plan's ``../xyz/M4.xyz``).

    Returns:
        ``path`` when its case has no ``si.sha256`` or does not list it; otherwise the external
        file, whose sha256 equals the manifest's.

    Raises:
        SIDataError: ``si_not_supplied``, ``si_file_missing`` (the expected path is named) or
            ``si_sha256_mismatch`` (the file, the expected and the found sha256 are named).
    """
    path = Path(os.path.abspath(path))
    case_dir = case_dir_of(path)
    if case_dir is None:
        return path
    rel = path.relative_to(case_dir).as_posix()
    pins = read_manifest(case_dir)
    if rel not in pins:
        return path
    external = external_location(case_dir, rel)
    if not external.is_file():
        raise SIDataError(
            "si_file_missing",
            f"{case_dir.name}: {external} does not exist ({SI_ENV} is set); {_where(case_dir)}",
        )
    found = _sha256(external)
    if found != pins[rel]:
        raise SIDataError(
            "si_sha256_mismatch",
            f"{case_dir.name}: {rel} at {external} has sha256 {found}, expected {pins[rel]} "
            f"(si.sha256); {_where(case_dir)}",
        )
    return external


def si_state(case_dir: str | Path) -> SIState:
    """Whether ``case_dir``'s external files are all present, without reading or hashing them."""
    case_dir = Path(os.path.abspath(case_dir))
    if not (case_dir / MANIFEST).is_file():
        return SIState("in_tree")
    label = f"{case_dir.name}: SI not supplied (set {SI_ENV}; see SOURCES.md)"
    root = si_root()
    if root is None or not (root / case_dir.name).is_dir():
        return SIState("absent", reason=label)
    missing = tuple(
        rel for rel in read_manifest(case_dir) if not (root / case_dir.name / rel).is_file()
    )
    if missing:
        names = ", ".join(missing)
        built = "graph not built (run tests/e2e/build_case_graph.py)"
        only_graph = all(m.startswith("graph/") for m in missing)
        reason = f"{case_dir.name}: {built}" if only_graph else f"{label}; missing {names}"
        return SIState("incomplete", missing, reason)
    return SIState("ready")


__all__ = [
    "MANIFEST",
    "SIDataError",
    "SIState",
    "SI_ENV",
    "case_dir_of",
    "external_location",
    "read_manifest",
    "resolve_case_file",
    "si_root",
    "si_state",
]
