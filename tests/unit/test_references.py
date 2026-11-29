"""README ``### References`` covers every paper eta cites (v0.8.0 slice 01, mission R49).

Every DOI in the tracked source, documentation and end-to-end/integration test files must be listed
in the section. Every entry must be complete under one of four forms: (1) a DOI; (2) an arXiv
preprint, written ``arXiv:<id>`` with its ``https://arxiv.org/abs/<id>`` link; (3) a database or
software entry with no DOI, given by an https URL plus a version or date; or (4) the literal
``(to check)``. Anything else fails.

Basis: TJ's choice "Cite Zenodo/arXiv IDs (Recommended)" (advisor relay on row
qitem-20261129030222-c56e1456ac6450f2), and the lead ruling (a) on queue item
qitem-20261129032749-5e1f2634c0d25c87 follow-up, which extends the DOI-only rule to forms 2 and 3.
Offline: it only reads files.
"""

import re
import subprocess
from collections.abc import Iterable
from pathlib import Path, PurePosixPath

import pytest

ROOT = Path(__file__).resolve().parents[2]
TO_CHECK = "(to check)"
DOI = re.compile(r"""10\.\d{4,9}/[^\s)\]>"'`]+""")
# arXiv id as the README writes it: ``arXiv:2401.00096``, or the link form ``arXiv:[2401.00096]``.
ARXIV_ID = re.compile(r"arXiv:\[?(\d{4}\.\d{4,5})\]?")
ARXIV_WORD = re.compile(r"\barXiv\b", re.IGNORECASE)
ARXIV_LINK = "https://arxiv.org/abs/"
HTTPS_URL = re.compile(r"https://\S+")
VERSION_OR_DATE = re.compile(r"\b(?:[Vv]ersion|[Rr]elease|[Uu]pdated)\b|\b(?:19|20)\d{2}\b")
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


def is_complete(entry: str) -> bool:
    """Whether one entry is complete under the four accepted forms (see the module docstring).

    An entry that names arXiv must carry a linked id: a bare ``arXiv`` word is not enough.
    """
    if dois_in(entry) or TO_CHECK in entry:
        return True
    if ARXIV_WORD.search(entry):
        return any(f"{ARXIV_LINK}{m.group(1)}" in entry for m in ARXIV_ID.finditer(entry))
    return bool(HTTPS_URL.search(entry) and VERSION_OR_DATE.search(entry))


def test_every_reference_entry_is_complete_or_marked_to_check() -> None:
    """No entry is silently incomplete: DOI, linked arXiv id, URL with version or date, or mark."""
    found = entries(references_section(readme_text()))
    assert found
    incomplete = [entry for entry in found if not is_complete(entry)]
    assert not incomplete, (
        "incomplete entries (need a DOI, a linked arXiv id, a URL with version/date, "
        f"or {TO_CHECK!r}): {incomplete}"
    )


def test_an_entry_with_none_of_the_four_forms_fails() -> None:
    """A plain citation with no DOI, arXiv id, URL or mark is rejected."""
    assert not is_complete("Foo, B. A title. *J. Chem. Phys.* **2020**, *1*, 1.")


def test_a_bare_arxiv_word_without_an_id_fails() -> None:
    """Naming arXiv is not an id: the entry needs ``arXiv:<id>`` with its link, even with a URL."""
    assert not is_complete("Foo, B. A preprint. arXiv, 2023, see https://arxiv.org/ for listings.")
    assert not is_complete("Foo, B. A preprint. arXiv:2401.00096 (2023), no link given.")


def test_a_url_without_a_version_or_date_fails() -> None:
    """A database cited by URL alone is rejected; it needs a version or date."""
    assert not is_complete("Foo Database, <https://example.org/db>.")


def test_the_four_accepted_forms_pass() -> None:
    """Each accepted form passes: DOI, linked arXiv id, URL with version or date, and the mark."""
    assert is_complete(
        "Foo, B. A title. DOI: [`10.1021/cs501828e`](https://doi.org/10.1021/cs501828e)"
    )
    assert is_complete("Foo, B. A preprint. arXiv:[2401.00096](https://arxiv.org/abs/2401.00096)")
    assert is_complete("Foo Database, <https://example.org/db>. Version date July 9, 1999.")
    assert is_complete("Foo, B. A title. Journal and DOI (to check).")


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
