"""Publish scrub gate: stop new private material reaching the public repository.

Run from inside the repository::

    python3 tools/publish_scrub.py                    # check the tracked files (work tree)
    python3 tools/publish_scrub.py --range A..B       # check every commit in a range
    python3 tools/publish_scrub.py --pre-push         # read git's pre-push lines from stdin
    python3 tools/publish_scrub.py baseline --write [--allow-raise "<reason>"]
    python3 tools/publish_scrub.py export SRC DEST    # write a scrubbed copy of one file

Categories (one definition each, in ``CONTENT`` and ``PATHS``):

- ``home_path``: a user's home directory (Linux, macOS, a ``HOME`` variable followed by a
  slash, or the dash-encoded form in a tool's folder names), or the tool, download and
  projects folders under a ``~``.
- ``rig_address``: an agent seat or rig address.
- ``queue_id``: an agent queue item id.
- ``private_planning``: a path into the private planning folders.
- ``email``: an email address in file contents, except reserved, placeholder and GitHub
  noreply ones. Commit author metadata is never read. In ``lore_hypergraph.yml`` only, the
  configured ``git config user.email`` is also allowed as the value of a ``by`` or
  ``approved_by`` key; with no email configured, nothing is.
- ``secret``: a token, key id, bearer value or private key header of real length.
- ``pdf``: a PDF file name.
- ``nmap_file``: a path component naming nMap or Eta_Scripts (mentions in text are allowed).

The first five are a ratchet: a file may hold at most as many matches as the committed
baseline records for it (a file not listed: none), so old public material stays and new
material is refused. ``secret``, ``pdf`` and ``nmap_file`` always fail and are never
baselined. ``baseline --write`` refuses a higher total in any category unless
``--allow-raise`` gives a reason, which the baseline file records.

Editing the baseline by hand does not get around that. Wherever it raises a file's count, it
must also gain a ``raises`` entry with a reason whose ``increase`` covers the rise: ``check``
compares the work tree's baseline with ``HEAD``'s, and ``--range`` and ``--pre-push`` compare
each commit's with its parents'. Deleting the baseline does not reset the comparison.

``--range`` and ``--pre-push`` read each commit's changed files from git (not the work tree),
because every commit of a push is published. A file of a commit is allowed the higher of that
commit's baseline count and the range tip's (a tip without a baseline: the work tree's), so a
later recorded raise or cleanup does not block the earlier commit. Binary content (a NUL byte
in the first 8 KB) is not scanned; the two path rules still apply.

The output names a file, a category and a count, never a matched value.

Exit status: 0 clean, 1 a violation or a refusal, 2 a usage, git or file error.
"""

import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

BASELINE = "tools/publish_scrub_baseline.json"
BINARY_PROBE = 8192

_NEVER_WORD = r"(?:(?<![\w.-])|(?<=\\[ntr]))"  # not inside a word; an escaped newline is fine
_NOT_ESCAPE = r"(?!(?<=\\)[ntr]@)"  # the "n" of an escaped newline before a decorator

CONTENT: Mapping[str, re.Pattern[str]] = {
    "private_planning": re.compile(
        r"(?<![\w.~/-])[\w.~/-]*Proj"
        r"ect-Planning(?:[\w./-]*[\w/-])?"
        rf"|(?:~|{_NEVER_WORD}/home/[\w.-]+)/\.hacf(?![\w-])(?:[\w./-]*[\w/-])?"
    ),
    "queue_id": re.compile(r"qitem-\d[\w-]*"),
    "rig_address": re.compile(
        rf"(?<![\w-]){_NOT_ESCAPE}(?:[\w-]+@(?:hacf|kernel|external)"
        r"|[\w-]*@(?:[a-z0-9]+-)+hacf)(?![\w-]|\.[A-Za-z0-9])"
    ),
    "email": re.compile(
        rf"(?<![A-Za-z0-9._%+-]){_NOT_ESCAPE}[A-Za-z0-9._%+-]+@"
        r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?\.)+[A-Za-z]{2,}(?![A-Za-z0-9-])"
    ),
    "home_path": re.compile(
        rf"{_NEVER_WORD}/(?:home|Users)/[\w-]+(?:\.[\w-]+)*"
        r"|~/(?:\.(?:hacf|cache|openrig|claude)|Documents|Downloads|PROJECTS)(?![\w-])"
        r"|\$(?:HOME(?![\w])|\{HOME\})(?=/)"
        r"|(?<![A-Za-z0-9-])-home-[A-Za-z0-9_]+-"
    ),
    "secret": re.compile(
        r"sk-ant-[A-Za-z0-9_-]{20,}"
        r"|(?<![A-Za-z0-9])sk-proj-[A-Za-z0-9_-]{40,}"
        r"|(?<![A-Za-z0-9])xox[abprs]-[A-Za-z0-9-]{30,}"
        r"|(?<![A-Za-z0-9_-])AIza[A-Za-z0-9_-]{35}(?![A-Za-z0-9_-])"
        r"|gh[pousr]_[A-Za-z0-9]{30,}"
        r"|github_pat_[A-Za-z0-9_]{30,}"
        r"|(?<![A-Za-z0-9])hf_[A-Za-z0-9]{30,}"
        r"|(?<![A-Z0-9])(?:AKIA|ASIA)[A-Z0-9]{16}(?![A-Z0-9])"
        r"|Bearer[ \t]+[A-Za-z0-9._~+/-]{32,}"
        r"|-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----"
    ),
}

_NMAP = re.compile(r"(?<![a-z])(?:nmap|eta[_-]?scripts)", re.IGNORECASE)

# eta's own clean-room test vectors, public since transfer 1 of the clean-room rig (checker
# approved; see PROVENANCE.md in that folder). Exact paths only: any other file whose path
# names nMap, including a new one in the same folder, is refused.
_VECTORS = "tests/unit/mapping/data/cleanroom_nmap"
_FULL = ("README.md", "expected_product.xyz", "incoming.xyz", "request.json", "template.xyz")
CLEANROOM_VECTORS = frozenset(
    [f"{_VECTORS}/PROVENANCE.md"]
    + [
        f"{_VECTORS}/{case}/{name}"
        for case in (
            "01_rigid_recovery",
            "02_quarter_turn",
            "03_mirror_image",
            "04_aryl_graft_para",
            "05_planar_reversed_order",
            "07_delete_lists_and_order",
        )
        for name in _FULL
    ]
    + [
        f"{_VECTORS}/06_degenerate_pairs/{name}"
        for name in ("README.md", "incoming.xyz", "template.xyz")
    ]
)


# Public strings with the shape of a secret that are fakes, as (path, SHA-256 of the string),
# so no value is repeated here. This one is the redaction test's alphabet-sequence token. Any
# other string, in that file or elsewhere, is refused.
KNOWN_FAKES = frozenset(
    {
        (
            "tests/unit/engines/test_base.py",
            "cad681017adeb8354e6fe238850d8bd7cb222f6c7c74444c71b1330383288ed9",
        ),
    }
)


# The lore graph records who made and approved each decision, as ``Name <address>``. There,
# and only there, the address in the value of a ``by`` or ``approved_by`` key (in that form or
# alone) may be the configured ``git config user.email``, read at run time. With none
# configured, nothing is allowed.
LORE_GRAPH = "lore_hypergraph.yml"
_LORE_AUTHOR = re.compile(
    r"""^[ \t]*(?:- )?(?:by|approved_by):[ \t]*(["']?)"""
    r"""(?:[^<>@\n]*<(?P<angled>[^\s<>]+)>|(?P<bare>[^\s"'<>]+))\1[ \t]*\r?$""",
    re.M,
)


def _is_pdf(path: str) -> bool:
    return path.lower().endswith(".pdf")


def _is_nmap(path: str) -> bool:
    return path not in CLEANROOM_VECTORS and any(_NMAP.search(part) for part in path.split("/"))


PATHS: Mapping[str, Callable[[str], bool]] = {"pdf": _is_pdf, "nmap_file": _is_nmap}
RATCHETED = ("email", "home_path", "private_planning", "queue_id", "rig_address")

_PLACEHOLDERS = {
    "private_planning": "<planning>",
    "queue_id": "<queue-item>",
    "rig_address": "<seat>",
    "email": "<email>",
    "home_path": "<home>",
    "secret": "<secret>",
}
_ALLOWED_ADDRESSES = frozenset({"noreply@github.com", "git@github.com"})
_ALLOWED_DOMAINS = (
    "example.com",
    "example.org",
    "example.net",
    "users.noreply.github.com",
    "domain.com",
    "yourdomain.com",
)
_RESERVED_ENDINGS = ("example", "invalid", "test", "localhost")
_IMAGE_ENDINGS = ("png", "jpg", "jpeg", "webp", "gif", "svg")  # ``name@2x.png``


class GateError(Exception):
    """A usage, git or file error. Its message never holds file content."""


def _allowed_email(address: str) -> bool:
    address = address.lower()
    domain = address.rsplit("@", 1)[1]
    ending = domain.rsplit(".", 1)[1]
    return (
        address in _ALLOWED_ADDRESSES
        or any(domain == d or domain.endswith(f".{d}") for d in _ALLOWED_DOMAINS)
        or ending in _RESERVED_ENDINGS
        or ending in _IMAGE_ENDINGS
    )


def _is_hit(category: str, value: str, path: str) -> bool:
    if category == "email":
        return not _allowed_email(value)
    if category == "secret":
        return (path, hashlib.sha256(value.encode()).hexdigest()) not in KNOWN_FAKES
    return True


def count_content(text: str, path: str = "", author: str = "") -> dict[str, int]:
    """Return the number of matches of each content category in ``text``, the file at ``path``.

    ``author`` is the configured author email, empty when there is none; it is not counted
    where it is the value of a ``by`` or ``approved_by`` key of the lore graph.
    """
    recorded = set()
    if author and path == LORE_GRAPH:
        recorded = {
            m.start(form)
            for m in _LORE_AUTHOR.finditer(text)
            for form in ("angled", "bare")
            if m.group(form) == author
        }
    counts = {
        category: sum(
            _is_hit(category, m.group(0), path)
            and not (category == "email" and m.start() in recorded)
            for m in pattern.finditer(text)
        )
        for category, pattern in CONTENT.items()
    }
    return {category: n for category, n in counts.items() if n}


def scrub(text: str) -> str:
    """Return ``text`` with every content match replaced by its category's placeholder."""
    for category, pattern in CONTENT.items():

        def replace(match: re.Match[str], category: str = category) -> str:
            value = match.group(0)
            if not _is_hit(category, value, ""):
                return value
            if category == "home_path" and value.startswith("-"):
                return f"-{_PLACEHOLDERS[category]}-"
            tail = value[1:] if category == "home_path" and value.startswith("~") else ""
            return _PLACEHOLDERS[category] + tail

        text = pattern.sub(replace, text)
    return text


_BARE_PLACEHOLDER = re.compile("|".join(re.escape(p) for p in _PLACEHOLDERS.values()))
_CODE_SPAN = re.compile(r"(`+)(?:(?!\1).)+?\1")
_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")


def _wrap(segment: str) -> str:
    """``segment`` with each bare placeholder in a code span."""
    return _BARE_PLACEHOLDER.sub(lambda m: f"`{m.group(0)}`", segment)


def github_safe(text: str) -> str:
    """Return ``text`` with each bare placeholder (``<seat>``, ``<home>``...) in a code span.

    GitHub's sanitiser drops a bare ``<seat>`` as an unknown HTML tag. A placeholder already
    inside an inline code span or a fenced block is left as it is, so no span is nested.
    """
    out: list[str] = []
    fence = ""
    for line in text.split("\n"):
        marker = _FENCE.match(line)
        if fence:
            if marker and marker.group(1)[0] == fence[0] and len(marker.group(1)) >= len(fence):
                fence = ""
            out.append(line)
            continue
        if marker:
            fence = marker.group(1)
            out.append(line)
            continue
        parts: list[str] = []
        last = 0
        for span in _CODE_SPAN.finditer(line):
            parts.append(_wrap(line[last : span.start()]))
            parts.append(span.group(0))
            last = span.end()
        parts.append(_wrap(line[last:]))
        out.append("".join(parts))
    return "\n".join(out)


def is_binary(data: bytes) -> bool:
    """Return whether ``data`` has a NUL byte in its first 8 KB."""
    return b"\0" in data[:BINARY_PROBE]


def scan(path: str, data: bytes, author: str = "") -> dict[str, int]:
    """Return the match counts of one published file: its path rules and its contents."""
    counts = {category: 1 for category, rule in PATHS.items() if rule(path)}
    if not is_binary(data):
        counts.update(count_content(data.decode("utf-8", errors="replace"), path, author))
    return counts


@dataclass(frozen=True)
class Violation:
    """One file holding more matches of a category than allowed."""

    path: str
    category: str
    count: int
    allowed: int
    commit: str = ""

    def line(self) -> str:
        """Return the report line: a scrubbed path, the category and the counts."""
        where = f" in {self.commit[:12]}" if self.commit else ""
        limit = "recorded" if self.category.startswith("unrecorded_raise") else "baseline"
        return (
            f"FAIL {scrub(self.path)} {self.category} {self.count} ({limit} {self.allowed}){where}"
        )


Baseline = dict[str, dict[str, int]]


def judge(
    path: str, data: bytes, baseline: Baseline, author: str, commit: str = ""
) -> list[Violation]:
    """Return the violations of one file against ``baseline``."""
    found = []
    for category, count in sorted(scan(path, data, author).items()):
        allowed = baseline.get(path, {}).get(category, 0) if category in RATCHETED else 0
        if count > allowed:
            found.append(Violation(path, category, count, allowed, commit))
    return found


def parse_baseline(data: bytes) -> tuple[Baseline, list[object]]:
    """Return ``(per-file counts, recorded raises)`` from the baseline file's bytes.

    Raises:
        GateError: If the file is not a well-formed baseline.
    """
    try:
        document = json.loads(data)
        files = document["files"]
        raises = document.get("raises", [])
        if not isinstance(raises, list) or not all(
            isinstance(n, int) for counts in files.values() for n in counts.values()
        ):
            raise GateError(f"malformed {BASELINE}")
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise GateError(f"malformed {BASELINE}") from exc
    return files, raises


def git(root: Path, *args: str, stdin: bytes | None = None) -> bytes:
    """Run git in ``root`` and return stdout.

    Raises:
        GateError: If git fails. Its output is not repeated.
    """
    done = subprocess.run(["git", *args], cwd=root, input=stdin, capture_output=True, check=False)
    if done.returncode != 0:
        raise GateError(f"git {args[0]} failed with exit status {done.returncode}")
    return done.stdout


def resolve(root: Path, name: str) -> str | None:
    """Return the commit sha ``name`` refers to, or ``None``."""
    done = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", "--end-of-options", f"{name}^{{commit}}"],
        cwd=root,
        capture_output=True,
        check=False,
    )
    return done.stdout.decode().strip() if done.returncode == 0 else None


def configured_email(root: Path) -> str:
    """Return ``git config user.email`` ("" when unset). It is never stored or printed."""
    done = subprocess.run(
        ["git", "config", "--get", "user.email"], cwd=root, capture_output=True, check=False
    )
    if done.returncode not in (0, 1):
        raise GateError(f"git config failed with exit status {done.returncode}")
    email = done.stdout.decode("utf-8", errors="replace").strip()
    if not email:
        print(f"note: git config user.email is unset; no author email is allowed in {LORE_GRAPH}")
    return email


def find_root() -> Path:
    """Return the top of the work tree holding the current directory."""
    return Path(os.fsdecode(git(Path.cwd(), "rev-parse", "--show-toplevel").rstrip(b"\n")))


def read_tracked(path: Path) -> bytes | None:
    """Return what git would publish for a work-tree path, or ``None`` (deleted, submodule)."""
    try:
        if path.is_symlink():
            return os.fsencode(os.readlink(path))
        return path.read_bytes() if path.is_file() else None
    except OSError as exc:
        raise GateError(f"cannot read {scrub(str(path))}") from exc


def tree_files(root: Path) -> list[tuple[str, bytes]]:
    """Return ``(path, content)`` of every tracked file in the work tree."""
    names = sorted(set(git(root, "ls-files", "-z").split(b"\0")) - {b""})
    files = []
    for name in names:
        path = os.fsdecode(name)
        data = read_tracked(root / path)
        if data is not None:
            files.append((path, data))
    return files


def work_baseline(root: Path) -> Baseline:
    """Return the work tree's baseline (empty when there is no file)."""
    path = root / BASELINE
    return parse_baseline(path.read_bytes())[0] if path.is_file() else {}


def commit_baseline(root: Path, commit: str) -> bytes | None:
    """Return the baseline file's bytes in ``commit``, or ``None`` if it has none."""
    if not git(root, "ls-tree", "-z", commit, "--", BASELINE):
        return None
    return git(root, "cat-file", "blob", f"{commit}:{BASELINE}")


def changed_files(root: Path, commit: str, parents: Sequence[str]) -> list[tuple[str, bytes]]:
    """Return ``(path, content)`` of the files ``commit`` adds or changes (vs its first parent)."""
    base = [parents[0], commit] if parents else ["--root", "--no-commit-id", commit]
    fields = git(root, "diff-tree", "-r", "-z", "--no-renames", *base).split(b"\0")
    entries = []
    for meta, name in zip(fields[0::2], fields[1::2], strict=False):
        _, mode, _, blob, status = meta.split()
        if status != b"D" and mode != b"160000":  # a deletion or submodule publishes no content
            entries.append((os.fsdecode(name), blob))
    if not entries:
        return []
    out = git(root, "cat-file", "--batch", stdin=b"".join(blob + b"\n" for _, blob in entries))
    files = []
    position = 0
    for path, _ in entries:
        end = out.index(b"\n", position)
        header = out[position:end].split()
        if len(header) != 3:
            raise GateError(f"cannot read a file of commit {commit[:12]}")
        size = int(header[2])
        files.append((path, out[end + 1 : end + 1 + size]))
        position = end + size + 2
    return files


def rises(new: Baseline, old: Baseline) -> dict[str, int]:
    """Return, per category, how much the file counts of ``new`` rise above those of ``old``."""
    found = {
        c: sum(
            max(0, counts.get(c, 0) - old.get(path, {}).get(c, 0)) for path, counts in new.items()
        )
        for c in RATCHETED
    }
    return {category: n for category, n in found.items() if n}


def earlier_baselines(root: Path, commits: Sequence[str]) -> list[tuple[Baseline, list[object]]]:
    """Return the parsed baselines of ``commits``.

    When none of them has one, the last one their history held is returned instead, so that
    deleting the file does not reset the comparison. Empty when there never was one.
    """
    found = [data for c in commits if (data := commit_baseline(root, c)) is not None]
    if not found and commits:
        last = git(
            root, "log", "-1", "--format=%H", "--diff-filter=AM", *commits, "--", BASELINE
        ).decode()
        found = [data for c in last.split() if (data := commit_baseline(root, c)) is not None]
    return [parse_baseline(data) for data in found]


def unrecorded_raises(
    root: Path, data: bytes, parents: Sequence[str], commit: str = ""
) -> list[Violation]:
    """Return the rises of the baseline ``data`` over ``parents`` that no new entry records.

    An entry counts when no parent has it, it has a non-blank ``reason`` and its ``increase``
    gives a number for the category; the new entries together must cover the rise. A first
    baseline, with none before it, needs no entry.
    """
    earlier = earlier_baselines(root, parents)
    if not earlier:
        return []
    files, raises = parse_baseline(data)
    old: Baseline = {}
    seen: Counter[str] = Counter()
    for old_files, old_raises in earlier:
        old = higher(old, old_files)
        seen |= Counter(json.dumps(entry, sort_keys=True) for entry in old_raises)
    covered: Counter[str] = Counter()
    for entry in raises:
        key = json.dumps(entry, sort_keys=True)
        if seen[key]:
            seen[key] -= 1
            continue
        if not isinstance(entry, dict):
            continue
        reason, increase = entry.get("reason"), entry.get("increase")
        if isinstance(reason, str) and reason.strip() and isinstance(increase, dict):
            covered.update({c: n for c, n in increase.items() if isinstance(n, int) and n > 0})
    return [
        Violation(BASELINE, f"unrecorded_raise:{c}", n, covered[c], commit)
        for c, n in rises(files, old).items()
        if covered[c] < n
    ]


_MANIFESTS = frozenset({"si.sha256", "withdrawn.sha256"})
"""Lists of files that must stay out: a case's external SI, and files that were withdrawn."""
_SI_LINE = re.compile(r"^([0-9a-f]{64}) [ *](\S.*)$")


def external_pins(manifests: Sequence[tuple[str, bytes]]) -> tuple[frozenset[str], frozenset[str]]:
    """Return ``(listed paths, listed sha256s)`` of the ``_MANIFESTS`` files given.

    A manifest names files of a case that keep their bytes outside the repository
    (``ETA_RXNCAT_SI_DIR``, v0.10.4), relative to the manifest's own directory. A malformed line
    is skipped here: ``eta_rxncat.casestudy.si`` refuses it where the manifest is read.
    ``withdrawn.sha256`` (v0.10.6) has the same form and may hold ``#`` comments.
    """
    paths: set[str] = set()
    shas: set[str] = set()
    for manifest, data in manifests:
        base = os.path.dirname(manifest)
        for line in data.decode("utf-8", errors="replace").splitlines():
            match = _SI_LINE.match(line)
            if match is not None:
                paths.add(os.path.normpath(os.path.join(base, match.group(2))))
                shas.add(match.group(1))
    return frozenset(paths), frozenset(shas)


def external_violations(
    files: Sequence[tuple[str, bytes]],
    pins: tuple[frozenset[str], frozenset[str]],
    commit: str = "",
) -> list[Violation]:
    """Return the files that are listed in a manifest, or are a renamed copy of one.

    ``external_si_path``: the path is listed. ``external_si_content``: the file's sha256 equals a
    listed pin (a copy under another name). Neither category is ever baselined.
    """
    paths, shas = pins
    found = []
    for path, data in files:
        if os.path.normpath(path) in paths:
            found.append(Violation(path, "external_si_path", 1, 0, commit))
        elif hashlib.sha256(data).hexdigest() in shas:
            found.append(Violation(path, "external_si_content", 1, 0, commit))
    return found


def commit_manifests(root: Path, commit: str) -> list[tuple[str, bytes]]:
    """Return ``(path, content)`` of every manifest in the tree of ``commit``."""
    names = git(root, "ls-tree", "-r", "-z", "--name-only", commit).split(b"\0")
    paths = [os.fsdecode(n) for n in names if os.path.basename(os.fsdecode(n)) in _MANIFESTS]
    return [(p, git(root, "cat-file", "blob", f"{commit}:{p}")) for p in paths]


def check_commits(root: Path, tip: str, excluded: Sequence[str]) -> list[Violation]:
    """Judge every commit reachable from ``tip`` and from none of ``excluded``."""
    listing = git(root, "rev-list", "--reverse", "--parents", tip, "--not", *excluded, "--")
    tip_bytes = commit_baseline(root, tip)
    fallback = parse_baseline(tip_bytes)[0] if tip_bytes is not None else work_baseline(root)
    found: list[Violation] = []
    author = configured_email(root)
    for row in listing.decode().splitlines():
        commit, *parents = row.split()
        own = commit_baseline(root, commit)
        baseline = fallback if own is None else higher(parse_baseline(own)[0], fallback)
        changed = changed_files(root, commit, parents)
        for path, data in changed:
            found += judge(path, data, baseline, author, commit)
            if path == BASELINE:
                found += unrecorded_raises(root, data, parents, commit)
        found += external_violations(changed, external_pins(commit_manifests(root, commit)), commit)
    return found


def higher(first: Baseline, second: Baseline) -> Baseline:
    """Return the larger count of two baselines for every file and category."""
    return {
        path: {
            category: max(
                first.get(path, {}).get(category, 0), second.get(path, {}).get(category, 0)
            )
            for category in RATCHETED
        }
        for path in first.keys() | second.keys()
    }


def report(found: Sequence[Violation], checked: str) -> int:
    """Print the violations and a summary; return the exit status."""
    for violation in found:
        print(violation.line())
    print(f"publish scrub: {checked}: {len(found)} violations")
    return 1 if found else 0


def run_check(root: Path) -> int:
    """Check every tracked file of the work tree."""
    baseline = work_baseline(root)
    files = tree_files(root)
    author = configured_email(root)
    found = [v for path, data in files for v in judge(path, data, baseline, author)]
    manifests = [(p, d) for p, d in files if os.path.basename(p) in _MANIFESTS]
    found += external_violations(files, external_pins(manifests))
    target = root / BASELINE
    if target.is_file() and (head := resolve(root, "HEAD")) is not None:
        found += unrecorded_raises(root, target.read_bytes(), [head])
    return report(found, f"{len(files)} tracked files")


def run_range(root: Path, spec: str) -> int:
    """Check the commits of ``A..B``."""
    ends = spec.split("..")
    if len(ends) != 2 or not all(ends) or ends[1].startswith("."):
        raise GateError("--range needs the form A..B")
    base, tip = (resolve(root, end) for end in ends)
    if base is None or tip is None:
        raise GateError("--range names an unknown commit")
    return report(check_commits(root, tip, [base]), "range")


def run_pre_push(root: Path, lines: Sequence[str]) -> int:
    """Check what each pre-push line would publish.

    The commits are those the pushed ref has and neither the remote's old value nor
    ``origin/main`` has. A new ref (or an old value this clone lacks) is thereby checked from
    its merge base with ``origin/main``; with no ``origin/main`` its whole history is checked.
    """
    found: list[Violation] = []
    published = resolve(root, "refs/remotes/origin/main")
    for line in lines:
        fields = line.split()
        if len(fields) != 4:
            raise GateError("a pre-push line does not have four fields")
        _, local, _, remote = fields
        if set(local) == {"0"}:  # a deletion publishes nothing
            continue
        tip = resolve(root, local)
        if tip is None:
            raise GateError("a pushed object is not a commit this clone has")
        excluded = [sha for sha in (resolve(root, remote), published) if sha is not None]
        found += check_commits(root, tip, excluded)
    return report(list(dict.fromkeys(found)), "pre-push")


def totals(files: Baseline) -> dict[str, int]:
    """Return the per-category totals of a baseline."""
    return {c: sum(counts.get(c, 0) for counts in files.values()) for c in RATCHETED}


def write_baseline(root: Path, reason: str | None) -> int:
    """Regenerate the baseline from the work tree, refusing an unexplained raise."""
    if reason is not None and not reason.strip():
        raise GateError("--allow-raise needs a reason")
    target = root / BASELINE
    previous = target.read_bytes() if target.is_file() else None
    if previous is None and resolve(root, "HEAD") is not None:
        previous = commit_baseline(root, "HEAD")  # deleting the file does not reset it
    old_files, raises = parse_baseline(previous) if previous is not None else ({}, [])
    files: Baseline = {}
    blocked: list[Violation] = []
    author = configured_email(root)
    for path, data in tree_files(root):
        if path == BASELINE:
            continue
        counts = scan(path, data, author)
        blocked += [Violation(path, c, n, 0) for c, n in counts.items() if c not in RATCHETED]
        if kept := {c: n for c, n in counts.items() if c in RATCHETED}:
            files[path] = kept
    if blocked:
        return report(blocked, "baseline not written")
    old, new = totals(old_files), totals(files)
    increase = {c: new[c] - old[c] for c in RATCHETED if new[c] > old[c]}
    if increase and previous is not None and reason is None:
        for category in increase:
            print(f"REFUSE {category} total {old[category]} -> {new[category]}")
        print('baseline not written; a raise needs --allow-raise "<reason>"')
        return 1
    head = resolve(root, "HEAD")
    heads = [head] if head is not None else []
    if reason is not None:
        # Record the rise over the file being replaced or over the committed one, if larger.
        rose = Counter(rises(files, old_files))
        for committed, _ in earlier_baselines(root, heads):
            rose |= Counter(rises(files, committed))
        if rose:
            today = datetime.datetime.now(datetime.UTC).date().isoformat()
            entry = {"date": today, "reason": reason.strip(), "increase": dict(rose)}
            raises = [*raises, entry]
    document = {"files": files, "raises": raises, "totals": new, "version": 1}
    content = json.dumps(document, indent=2, sort_keys=True) + "\n"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    for category in RATCHETED:
        print(f"{category} {new[category]}")
    print(f"baseline written: {len(files)} files")
    if unrecorded_raises(root, content.encode("utf-8"), heads):
        print('note: a file count rose; check fails until --allow-raise "<reason>" records why')
    return 0


def export(source: Path, destination: Path) -> int:
    """Write a scrubbed copy of ``source``; print only counts per category.

    Each placeholder in the copy sits in a code span (``github_safe``), so GitHub renders it.

    A secret, or a source or destination name that the path rules block, stops the export:
    nothing is written. The copy is checked (no match of any category) before it is written.
    """
    blocked = {c: 1 for c, rule in PATHS.items() for p in (source, destination) if rule(str(p))}
    if blocked:
        return _refuse(blocked)
    if source.resolve() == destination.resolve():
        raise GateError("the source and destination are the same file")
    try:
        data = source.read_bytes()
        if is_binary(data):
            raise GateError("the source is binary")
        text = data.decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise GateError("cannot read the source as UTF-8 text") from exc
    counts = count_content(text)
    if "secret" in counts:
        return _refuse({"secret": counts["secret"]})
    cleaned = github_safe(scrub(text)).encode("utf-8")
    if left := scan(destination.as_posix(), cleaned):
        return _refuse(left)
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(cleaned)
    except OSError as exc:
        raise GateError("cannot write the destination") from exc
    for category, count in sorted(counts.items()):
        print(f"{category} {count}")
    print("publish scrub: exported and checked")
    return 0


def _refuse(counts: Mapping[str, int]) -> int:
    for category, count in sorted(counts.items()):
        print(f"REFUSE {category} {count}")
    print("publish scrub: nothing exported")
    return 1


def build_parser() -> argparse.ArgumentParser:
    """Return the command-line parser."""
    parser = argparse.ArgumentParser(prog="publish_scrub.py", description=__doc__.splitlines()[0])
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--range", metavar="A..B", help="check every commit of a range")
    modes.add_argument("--pre-push", action="store_true", help="read pre-push lines from stdin")
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("check", help="check the tracked files (default)")
    baseline = commands.add_parser("baseline", help="regenerate the baseline")
    baseline.add_argument("--write", action="store_true", required=True)
    baseline.add_argument("--allow-raise", metavar="REASON", help="record why a total rises")
    copy = commands.add_parser("export", help="write a scrubbed copy of a file")
    copy.add_argument("source", type=Path)
    copy.add_argument("destination", type=Path)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the gate and return its exit status (0 clean, 1 violation, 2 error)."""
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
        if args.command in ("baseline", "export") and (args.range or args.pre_push):
            parser.error("--range and --pre-push only go with check")
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else 2
    try:
        if args.command == "export":
            return export(args.source, args.destination)
        root = find_root()
        if args.command == "baseline":
            return write_baseline(root, args.allow_raise)
        if args.pre_push:
            return run_pre_push(root, sys.stdin.read().splitlines())
        if args.range:
            return run_range(root, args.range)
        return run_check(root)
    except GateError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
