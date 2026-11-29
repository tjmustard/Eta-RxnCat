"""README ``### References`` covers every paper eta cites (v0.8.0 slice 01, mission R49).

Every DOI in the tracked source, documentation and end-to-end/integration test files must be listed
in the section, and every entry must carry a DOI or the literal ``(to check)``. Offline: it only
reads files.
"""

import re
import subprocess
from collections.abc import Iterable
from pathlib import Path, PurePosixPath

import pytest

ROOT = Path(__file__).resolve().parents[2]
TO_CHECK = "(to check)"
DOI = re.compile(r"""10\.\d{4,9}/[^\s)\]>"'`]+""")
SECTION_START = re.compile(r"^### References[ \t]*$", re.MULTILINE)
# The section runs to the next heading of level 1 to 3; ``####`` group headings stay inside it.
SECTION_END = re.compile(r"^#{1,3} ", re.MULTILINE)


def dois_in(text: str) -> set[str]:
    """Return the DOIs in ``text``, lowercased, without trailing punctuation."""
    return {match.rstrip(".,;:!?*_").lower() for match in DOI.findall(text)}


def references_section(readme: str) -> str:
    """Return the body of the README's ``### References`` section."""
    start = SECTION_START.search(readme)
    assert start is not None, "README has no '### References' section"
    body = readme[start.end() :]
    end = SECTION_END.search(body)
    return body if end is None else body[: end.start()]


def entries(section: str) -> list[str]:
    """Return the section's list entries, each joined to one line."""
    found: list[list[str]] = []
    inside = False
    for line in section.splitlines():
        if line.startswith("- "):
            found.append([line[2:].strip()])
            inside = True
        elif inside and line.startswith("  "):
            found[-1].append(line.strip())
        else:
            inside = False
    return [" ".join(parts) for parts in found]


def is_scanned(name: str) -> bool:
    """Whether a repository-relative path is one the citation test scans."""
    path = PurePosixPath(name)
    parts = path.parts
    if path.name == "SOURCES.md":
        return True
    if parts[0] == "docs" and path.suffix == ".md":
        starter = len(parts) > 4 and parts[1] == "prd" and parts[3].startswith("Eta-RxnCat-")
        return not starter
    if path.suffix != ".py":
        return False
    return parts[0] == "src" or parts[:2] in (("tests", "e2e"), ("tests", "integration"))


def scanned_files() -> list[Path]:
    """Return the tracked files whose DOIs must be listed."""
    listed = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout
    return [ROOT / name for name in listed.split("\0") if name and is_scanned(name)]


def check_cited(files: Iterable[Path], readme: str) -> None:
    """Fail if a DOI in ``files`` is not listed in the README's References section."""
    listed = dois_in(references_section(readme))
    missing = {
        f"{doi} ({path.name})"
        for path in files
        for doi in dois_in(path.read_text(encoding="utf-8"))
        if doi not in listed
    }
    assert not missing, f"DOIs not in README References: {sorted(missing)}"


def readme_text() -> str:
    """Return the README."""
    return (ROOT / "README.md").read_text(encoding="utf-8")


def test_every_cited_doi_is_in_the_readme_references() -> None:
    """Each DOI in the scanned files is listed, and the scan is not empty."""
    files = scanned_files()
    assert any(dois_in(path.read_text(encoding="utf-8")) for path in files)
    check_cited(files, readme_text())


def test_every_reference_entry_has_a_doi_or_is_marked_to_check() -> None:
    """No entry is silently incomplete."""
    found = entries(references_section(readme_text()))
    assert found
    bare = [entry for entry in found if not dois_in(entry) and TO_CHECK not in entry]
    assert not bare, f"entries with neither a DOI nor {TO_CHECK!r}: {bare}"


def test_an_unlisted_doi_fails_the_check(tmp_path: Path) -> None:
    """The checker rejects a file citing a DOI the References section lacks."""
    cited = tmp_path / "SOURCES.md"
    cited.write_text("Synthetic: DOI 10.9999/not-in-the-readme.\n", encoding="utf-8")
    with pytest.raises(AssertionError, match=r"10\.9999/not-in-the-readme"):
        check_cited([cited], readme_text())


def test_a_listed_doi_passes_the_check_in_any_case(tmp_path: Path) -> None:
    """A DOI differing only in case and trailing punctuation counts as listed."""
    cited = tmp_path / "SOURCES.md"
    cited.write_text("See 10.1021/CS501828E; it is listed.\n", encoding="utf-8")
    check_cited([cited], readme_text())


@pytest.mark.parametrize(
    ("name", "scanned"),
    [
        ("tests/e2e/data/e2e5/SOURCES.md", True),
        ("docs/prd/v0.8.0/DISCREPANCIES.md", True),
        ("docs/prd/v0.8.0/Eta-RxnCat-v0.8.0/README.md", False),
        ("src/eta_rxncat/optimize/prfo.py", True),
        ("tests/integration/conftest.py", True),
        ("tests/unit/test_references.py", False),
        ("README.md", False),
    ],
)
def test_scan_scope(name: str, scanned: bool) -> None:
    """The scan covers the files the mission names and skips the verbatim starters."""
    assert is_scanned(name) is scanned
