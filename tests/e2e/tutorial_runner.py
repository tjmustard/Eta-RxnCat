"""Run a tutorial's ```` ```sh eta-run ```` blocks verbatim (v0.10.1, R15).

``extract_blocks`` reads the runnable blocks of a Markdown file in order; ``run_blocks`` runs each
with ``bash -euo pipefail -c`` in a scratch directory and records its exit code. Each block is its
own shell, so a block reads what it needs from the environment (``$ETA_CASES``) and from the files
earlier blocks left in the scratch directory.
"""

import json
import re
import shlex
import subprocess
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

RUN_FENCE = "```sh eta-run"
"""The only opening line of a runnable block."""

_FENCE = re.compile(r"^[ \t]*(?P<fence>`{3,}|~{3,})(?P<info>.*)$")
_CHANGE_DIRECTORY = re.compile(
    r"(?:^|[;&|({]|\b(?:then|do|else)\b)[ \t]*(?:(?:builtin|command)[ \t]+)?"
    r"(?:cd|pushd)(?![\w./-])(?P<arguments>[^;&|)}\n#]*)",
    re.MULTILINE,
)


class TutorialError(ValueError):
    """A tutorial the runner refuses."""


@dataclass(frozen=True)
class BlockResult:
    """One block that ran."""

    block: str
    returncode: int
    stdout: str
    stderr: str
    wall_s: float


def probe_engines(levels: Sequence[Any]) -> None:
    """Refuse a plan whose engines are unavailable, without building or loading any (v0.10.4).

    ``Engine.keying`` runs the same availability checks as the constructor (the binary, the
    extra, the weight files and their hashes) and never loads a model, so the pytest process keeps
    none: a UMA model built here would stay resident beside the run's own and count twice in the
    line's tree peak.

    Raises:
        EngineUnavailableError: The first engine of ``levels`` that cannot be provided.
    """
    from eta_rxncat.engines import EngineUnavailableError
    from eta_rxncat.orchestrator import ENGINE_CLASSES

    for level in levels:
        runtime = dict(level.engine_runtime)
        ENGINE_CLASSES[level.engine_stage.engine].keying(level.engine_stage, **runtime)
        # ``keying`` checks the device's spelling only; the constructor used to refuse a cuda
        # request without CUDA, so ask a short-lived child (it holds no model and exits)
        if runtime.get("device") == "cuda" and not _cuda_available():
            raise EngineUnavailableError(
                f"{level.engine_stage.engine}: device 'cuda' requested but CUDA is not available"
            )


def _cuda_available() -> bool:
    """Whether ``torch`` sees CUDA, asked of a child so this process imports no ``torch``."""
    probe = "import sys, torch; sys.exit(0 if torch.cuda.is_available() else 1)"
    return subprocess.run([sys.executable, "-c", probe], capture_output=True).returncode == 0


def extract_blocks(markdown: str) -> list[str]:
    """Return the text of every ```` ```sh eta-run ```` block, in order.

    Raises:
        TutorialError: A fence that is never closed, or an ``eta-run`` fence written any other
            way.
    """
    blocks: list[str] = []
    fence = ""
    opened_at = 0
    body: list[str] | None = None
    for number, line in enumerate(markdown.splitlines(), start=1):
        if not fence:
            match = _FENCE.match(line)
            if match is None:
                continue
            fence, opened_at, body = match["fence"], number, None
            if "eta-run" in match["info"]:
                if line.rstrip() != RUN_FENCE:
                    raise TutorialError(f"line {number}: not a '{RUN_FENCE}' fence: {line!r}")
                body = []
            continue
        closing = line.strip()
        if closing.startswith(fence) and not closing.strip(fence[0]):
            if body is not None:
                blocks.append("".join(f"{text}\n" for text in body))
            fence = ""
        elif body is not None:
            body.append(line)
    if fence:
        raise TutorialError(f"line {opened_at}: the fence is never closed")
    return blocks


def _refuse_leaving(block: str, scratch: Path) -> None:
    """Refuse a block that changes directory to anywhere but under ``scratch``.

    The check reads the block's text, so a target the shell would compute (a variable, ``~``,
    ``-`` or none at all) is refused too.
    """
    here = scratch
    for match in _CHANGE_DIRECTORY.finditer(block):
        try:
            words = shlex.split(match["arguments"])
        except ValueError as exc:
            raise TutorialError(f"a cd whose target cannot be read: {match[0]!r}") from exc
        words = [word for word in words if word not in ("-L", "-P", "--")]
        if len(words) != 1 or words[0] == "-" or words[0].startswith("~") or "$" in words[0]:
            raise TutorialError(f"a cd the runner cannot place: {match[0].strip()!r}")
        here = (here / words[0]).resolve()
        if "`" in words[0] or not here.is_relative_to(scratch):
            raise TutorialError(f"a cd out of the scratch directory: {match[0].strip()!r}")


def run_blocks(blocks: Sequence[str], cwd: Path, env: Mapping[str, str]) -> list[BlockResult]:
    """Run the blocks in order in ``cwd``, stopping after the first that fails.

    Args:
        blocks: As ``extract_blocks`` returns them.
        cwd: The scratch directory.
        env: The whole environment of every block.

    Returns:
        One result per block that ran; the last one holds the failure, if any.

    Raises:
        TutorialError: A block that would leave ``cwd``; no block runs then.
    """
    scratch = Path(cwd).resolve()
    for block in blocks:
        _refuse_leaving(block, scratch)
    results: list[BlockResult] = []
    for block in blocks:
        started = time.monotonic()
        done = subprocess.run(
            ["bash", "-euo", "pipefail", "-c", block],
            cwd=scratch,
            env=dict(env),
            capture_output=True,
            text=True,
            check=False,
        )
        wall_s = time.monotonic() - started
        results.append(BlockResult(block, done.returncode, done.stdout, done.stderr, wall_s))
        if done.returncode != 0:
            break
    return results


def failure_text(results: Sequence[BlockResult]) -> str:
    """Return what the failed block printed, or an empty string when every block exited 0."""
    return "".join(
        f"exit {r.returncode} from block:\n{r.block}stdout:\n{r.stdout}stderr:\n{r.stderr}"
        for r in results
        if r.returncode != 0
    )


def ensemble_problems(results: Sequence[BlockResult]) -> str:
    """Return what went wrong in the ensemble E2E's three blocks (run, summary, case compare).

    ``run`` and ``summary`` must exit 0. ``case compare`` exits 0 or 1: 1 is a recorded verdict
    (Q-I6 A), and 2 is an error. ``run_blocks`` stops at the first failure, so a failed ``run``
    leaves no ``summary`` and no comparison.

    Args:
        results: What ``run_blocks`` returned for the three blocks.

    Returns:
        An empty string when all three ran as allowed, else the failed block's own text (or a line
        naming the blocks that never ran).
    """
    allowed = ({0}, {0}, {0, 1})
    failed = [r for r, ok in zip(results, allowed, strict=False) if r.returncode not in ok]
    if failed:
        return failure_text(failed)
    if len(results) < len(allowed):
        return f"only {len(results)} of {len(allowed)} blocks ran"
    return ""


def comparison_problems(report: Mapping[str, Any], comparisons: Mapping[str, bool]) -> list[str]:
    """Return what is wrong with a ``case_comparison.json`` document.

    Args:
        report: The parsed document.
        comparisons: Every comparison of the case, ``id -> whether the manifest gates it``.

    Returns:
        One line per comparison with no row, and per gated row that is not ``pass``. A gated
        comparison that ``case compare`` downgraded (``unconfirmed_not_gated``: the person has
        not confirmed its value) is a reported row, so only its presence is required.
    """
    rows = {row["id"]: row for row in report["rows"]}
    problems = []
    for comparison_id, gated_bool in sorted(comparisons.items()):
        row = rows.get(comparison_id)
        if row is None:
            problems.append(f"{comparison_id}: no row")
        elif gated_bool and row["code"] != "unconfirmed_not_gated" and row["verdict"] != "pass":
            problems.append(f"{comparison_id}: gated and {row['verdict']} [{row['code']}]")
    return problems


def walls_text(results: Sequence[BlockResult]) -> str:
    """Return the exit code and wall time of every block as JSON."""
    rows = [
        {"block": r.block, "returncode": r.returncode, "wall_s": round(r.wall_s, 3)}
        for r in results
    ]
    return json.dumps(rows, indent=2) + "\n"
