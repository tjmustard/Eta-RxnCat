"""Write the Ir case's four structures from the paper's SI geometry file (v0.10.6 slice 07).

Usage::

    python3 tests/e2e/ir_si_to_xyz.py <SI file or zip> <out dir>

The case is Faiges et al., DOI 10.1021/acs.organomet.1c00450; its structures are not in the
repository (ADR-0099). The argument is the plain-text geometry file of the paper's SI, or a zip that
holds it; the file is found by its md5, not by its name. The four records are picked by their SI
names (``SOURCES.md`` of the case) and written as ``<out dir>/<id>.xyz``. Nothing is written unless
all four files have the sha256 that the case's ``si.sha256`` pins. It needs only the standard
library, and prints no coordinate and no SI text.

Exit codes: 0 written; 2 a wrong or unreadable file (nothing written).
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
import zipfile
from collections.abc import Mapping
from pathlib import Path

DOI = "10.1021/acs.organomet.1c00450"
MD5 = "c7d4976635fe19b5d610c5233a7ba0e9"
CASE = Path(__file__).resolve().parent / "data" / "cases" / "ir-ps-hydrogenation-faiges2021"
RECORDS = {
    "L2_S": "TSL2/re+/MIA/SulfurR",
    "L2_R": "TSL2/si-/MIA/SulfurR",
    "L1_S": "TSL1/re-/MIB/SulfurS",
    "L1_R": "TSL1/si+/MIB/SulfurS",
}
"""Case structure id to the record's name in the SI."""


class Refused(Exception):
    """The file given is not the paper's geometry file, or does not give the pinned structures."""


def pinned(case_dir: Path = CASE) -> dict[str, str]:
    """``{id: sha256}`` of the four xyz files, from the case's ``si.sha256``."""
    out = {}
    for line in (case_dir / "si.sha256").read_text(encoding="utf-8").splitlines():
        digest, _, rel = line.partition("  ")
        if rel.startswith("xyz/"):
            out[Path(rel).stem] = digest
    return out


def _read(source: Path, md5: str) -> bytes:
    """The bytes of the file (or zip member) whose md5 is ``md5``."""
    if zipfile.is_zipfile(source):
        with zipfile.ZipFile(source) as archive:
            for name in archive.namelist():
                data = b"" if name.endswith("/") else archive.read(name)
                if hashlib.md5(data).hexdigest() == md5:  # noqa: S324 - identity, not security
                    return data
        raise Refused("the zip holds no file with the expected md5")
    data = source.read_bytes()
    if hashlib.md5(data).hexdigest() != md5:  # noqa: S324
        raise Refused("the file does not have the expected md5")
    return data


def _records(text: str) -> list[tuple[str, list[str]]]:
    """``(header line, atom rows)`` of every record of a multi-structure xyz text."""
    lines = text.splitlines()
    out = []
    i = 0
    while i < len(lines):
        if re.fullmatch(r"\s*\d+\s*", lines[i]):
            n = int(lines[i])
            out.append((lines[i + 1].strip(), lines[i + 2 : i + 2 + n]))
            i += 2 + n
        else:
            i += 1
    return out


def _xyz(name: str, record: str, header: str, rows: list[str]) -> str:
    """The case's xyz text of one record: its own header line and fixed-width rows."""
    energy = re.search(r"E\s*=\s*(-\d+\.\d+)", header)
    if energy is None:
        raise Refused(f"{name}: the record's header holds no energy")
    body = []
    for row in rows:
        symbol, *values = row.split()
        body.append(f"{symbol:<2}" + "".join(f"{float(v):16.8f}" for v in values))
    title = f"{name} | {record}, E= {energy.group(1)} hartree"
    return "\n".join([str(len(rows)), title, *body]) + "\n"


def convert(
    source: Path,
    out_dir: Path,
    *,
    md5: str = MD5,
    pins: Mapping[str, str] | None = None,
    records: Mapping[str, str] = RECORDS,
) -> list[Path]:
    """Write ``<out_dir>/<id>.xyz`` for each record, only if every one matches its pin.

    Raises:
        Refused: A file that is not the expected one, a record that is missing or repeated, or a
            structure whose sha256 is not the pinned one.
    """
    pins = pinned() if pins is None else pins
    found = _records(_read(source, md5).decode("utf-8", "replace"))
    texts = {}
    for name, record in records.items():
        matches = [(h, rows) for h, rows in found if record in h.replace(" ", "")]
        if len(matches) != 1:
            raise Refused(f"{name}: {len(matches)} records of that name, expected 1")
        text = _xyz(name, record, *matches[0])
        if hashlib.sha256(text.encode("utf-8")).hexdigest() != pins.get(name):
            raise Refused(f"{name}: the structure does not have the sha256 pinned in si.sha256")
        texts[name] = text
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, text in texts.items():
        paths.append(out_dir / f"{name}.xyz")
        paths[-1].write_bytes(text.encode("utf-8"))
    return paths


def main(argv: list[str] | None = None) -> int:
    """Parse the arguments, convert, and return the exit status."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("source", type=Path, help="the SI's geometry file, or a zip that holds it")
    parser.add_argument("out_dir", type=Path, help="where the four xyz files go")
    args = parser.parse_args(argv)
    try:
        paths = convert(args.source, args.out_dir)
    except (Refused, OSError, ValueError, IndexError, zipfile.BadZipFile) as exc:
        reason = str(exc) if isinstance(exc, Refused) else type(exc).__name__
        print(
            f"error: {reason}; nothing written. Get the supporting information of DOI {DOI} "
            "from the publisher.",
            file=sys.stderr,
        )
        return 2
    print(f"wrote {len(paths)} files, each with its pinned sha256: {', '.join(RECORDS)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
