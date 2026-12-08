"""The CREST binary, writer, parser and runner on a stand-in binary (v0.10.0, slice 10, R25)."""

import hashlib
import json
import os
import resource
import subprocess
import sys
import time
from collections.abc import Iterator
from pathlib import Path

import pytest

from eta_rxncat.conformers import crest_sampler
from eta_rxncat.conformers.crest_sampler import (
    CrestRunError,
    CrestRuntime,
    build_argv,
    check_crest,
    check_temp_root,
    filesystem_type,
    parse_conformers,
    parse_crest_version,
    resolve_binary,
    run_crest,
    write_cinp,
)
from eta_rxncat.core import MolecularState
from eta_rxncat.engines.errors import (
    CrestUnavailableError,
    EngineInputError,
    EngineUnavailableError,
)

FAKE = Path(__file__).parent / "fake_crest.py"
DATA = Path(__file__).parents[2] / "data" / "crest"

SEED = MolecularState(
    symbols=["C", "O", "H", "H"],
    coordinates=[[0.0, 0.0, 0.0], [1.2, 0.0, 0.0], [-0.5, 0.9, 0.0], [-0.5, -0.9, 0.0]],
    charge=0,
    spin_multiplicity=1,
)
FAST = CrestRuntime(threads=2, timeout_s=30.0)


def make_fake(directory: Path, name: str = "crest", extra: str = "") -> Path:
    """An executable copy of the stand-in; ``extra`` changes its sha256."""
    path = directory / name
    path.write_text(f"#!{sys.executable}\n{FAKE.read_text()}{extra}")
    path.chmod(0o755)
    return path


@pytest.fixture(autouse=True)
def _on_disk(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[None]:
    """A temporary root of our own, treated as on disk, and no inherited CREST variable."""
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    monkeypatch.setenv("TMPDIR", str(scratch))
    monkeypatch.setattr(crest_sampler, "read_mounts", lambda: "dev / ext4 rw 0 0\n")
    for name in (
        "ETA_RXNCAT_CREST",
        "ETA_RXNCAT_CREST_THREADS",
        "ETA_RXNCAT_CREST_TIMEOUT_S",
        "ETA_RXNCAT_CREST_MEMORY_MAX_MB",
        "FAKE_CREST_MODE",
        "FAKE_CREST_OUTPUT",
        "FAKE_CREST_VERSION",
    ):
        monkeypatch.delenv(name, raising=False)
    yield
    assert list(scratch.iterdir()) == [], "a run left its temporary directory"


# -- resolution, version, hash --------------------------------------------------------------


def test_resolution_order(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """``binary=``, then ``$ETA_RXNCAT_CREST``, then ``crest`` on PATH."""
    explicit, env = make_fake(tmp_path, "a"), make_fake(tmp_path, "b")
    on_path = tmp_path / "bin"
    on_path.mkdir()
    found = make_fake(on_path)
    monkeypatch.setenv("PATH", str(on_path))
    assert resolve_binary(None) == found.resolve()
    monkeypatch.setenv("ETA_RXNCAT_CREST", str(env))
    assert resolve_binary(None) == env.resolve()
    assert resolve_binary(explicit) == explicit.resolve()


def test_no_binary_names_the_provisioning(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """``crest_binary_unavailable`` carries the asset, its sha256 and the install path."""
    monkeypatch.setenv("PATH", str(tmp_path))
    with pytest.raises(CrestUnavailableError) as caught:
        check_crest()
    assert isinstance(caught.value, EngineUnavailableError)
    assert caught.value.code == "crest_binary_unavailable"
    message = str(caught.value)
    assert "crest-gnu-12-ubuntu-latest.tar.xz" in message
    assert "8e5bd18b06f99741ebd7bb71b3a996295f391b2f076aaeab739740f709e9554d" in message
    assert "~/.local/share/eta-rxncat/crest/3.0.2/" in message


def test_an_explicit_non_executable_is_refused(tmp_path: Path) -> None:
    """A named binary is never silently replaced by the next candidate."""
    with pytest.raises(CrestUnavailableError, match="not an executable"):
        resolve_binary(tmp_path / "nothing")


@pytest.mark.parametrize("text", ["Version 3.0.1, x", "Version 3.1.0", "xtb 6.8.0", ""])
def test_another_version_is_refused(text: str) -> None:
    """Anything but 3.0.2 is ``crest_version_mismatch``."""
    with pytest.raises(CrestUnavailableError) as caught:
        parse_crest_version(text)
    assert caught.value.code == "crest_version_mismatch"


def test_check_reads_version_and_hash_once(tmp_path: Path) -> None:
    """The sha256 is computed once per process: a later change of the file is not seen."""
    binary = make_fake(tmp_path)
    first = check_crest(binary)
    assert first.version == "3.0.2"
    assert first.sha256 == hashlib.sha256(binary.read_bytes()).hexdigest()
    binary.write_text(binary.read_text() + "# changed\n")
    assert check_crest(binary) == first


def test_a_mismatching_binary_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The check runs the binary."""
    monkeypatch.setenv("FAKE_CREST_VERSION", "2.12")
    with pytest.raises(CrestUnavailableError) as caught:
        check_crest(make_fake(tmp_path))
    assert caught.value.code == "crest_version_mismatch"


# -- the temporary root ---------------------------------------------------------------------

MOUNTS = (
    "/dev/a / ext4 rw 0 0\n"
    "tmpfs /tmp tmpfs rw 0 0\n"
    "/dev/b /tmp/disk ext4 rw 0 0\n"
    "tmpfs /mnt/a\\040b tmpfs rw 0 0\n"
)


@pytest.mark.parametrize(
    "path, kind",
    [
        ("/var/x", "ext4"),
        ("/tmp", "tmpfs"),
        ("/tmp/y/z", "tmpfs"),
        ("/tmp/disk/z", "ext4"),
        ("/tmpx", "ext4"),
        ("/mnt/a b/c", "tmpfs"),
    ],
)
def test_the_longest_mount_prefix_decides(path: str, kind: str) -> None:
    """By path components, with mounts' octal escapes."""
    assert filesystem_type(Path(path), MOUNTS) == kind


def test_a_tmpfs_root_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """``crest_tmpdir_on_tmpfs``, from the check and from the runner."""
    binary = check_crest(make_fake(tmp_path))
    monkeypatch.setattr(crest_sampler, "read_mounts", lambda: "t / tmpfs rw 0 0\n")
    for call in (
        check_temp_root,
        lambda: check_crest(binary.path),
        lambda: run_crest(binary, SEED, write_cinp([0, 1], 4), "gfnff", FAST),
    ):
        with pytest.raises(CrestUnavailableError) as caught:
            call()
        assert caught.value.code == "crest_tmpdir_on_tmpfs"


# -- the input writer -----------------------------------------------------------------------


def atom_lines(text: str) -> list[str]:
    """The lists of the ``atoms:`` lines."""
    return [line.split(":", 1)[1].strip() for line in text.splitlines() if "atoms:" in line]


def expand(line: str) -> list[int]:
    """The 0-based atoms of a 1-based CREST list."""
    atoms: set[int] = set()
    for item in line.split(","):
        first, _, last = item.partition("-")
        atoms.update(range(int(first) - 1, int(last or first)))
    return sorted(atoms)


@pytest.mark.parametrize(
    "indices, line",
    [
        (range(7, 13), "8-12,13"),
        ([4], "5,5"),
        ([4, 5], "5,6"),
        ([0, 1, 2], "1-2,3"),
        ([3, 4, 6, 7, 8, 9, 10, 11, 12], "4-5,7-13"),
        ([0, 2], "1,3"),
    ],
)
def test_atoms_lines_never_have_one_item(indices: list[int], line: str) -> None:
    """PM13's crash: a single range is split; a single atom is written twice."""
    assert crest_sampler._atoms_line(list(indices)) == line
    assert len(line.split(",")) >= 2
    assert expand(line) == sorted(indices)


def test_the_probes_proline_input_round_trips() -> None:
    """The writer reproduces the probe's tested proline_N file byte for byte."""
    frozen = [3, 4, 6, 7, 8, 9, 10, 11, 12]
    text = write_cinp(frozen, 37)
    assert text == "$fix\n  atoms: 4-5,7-13\n$metadyn\n  atoms: 1-3,6,14-37\n$end\n"
    fix, metadyn = atom_lines(text)
    assert expand(fix) == frozen
    assert sorted(expand(fix) + expand(metadyn)) == list(range(37))


def test_a_contiguous_mobile_list_is_split() -> None:
    """All mobile atoms in one run still make two items."""
    assert atom_lines(write_cinp([0, 1], 8)) == ["1,2", "3-7,8"]


def test_no_mobile_atom_means_no_metadyn_block() -> None:
    """Everything frozen: only ``$fix``."""
    assert write_cinp([0, 1], 2) == "$fix\n  atoms: 1,2\n$end\n"


@pytest.mark.parametrize("frozen", [[], [-1, 0], [0, 4]])
def test_a_frozen_set_outside_the_molecule_is_refused(frozen: list[int]) -> None:
    """No frozen atom, or a bad index."""
    with pytest.raises(EngineInputError):
        write_cinp(frozen, 4)


# -- the parser -----------------------------------------------------------------------------

FRAME = "4\n  -11.25\nC 0 0 0\nO 1 0 0\nH 0 1 0\nH 0 0 1\n"


def test_the_parser_keeps_crests_order_and_energies() -> None:
    """Two frames, in the file's order."""
    xyz, energies = parse_conformers(FRAME + FRAME.replace("-11.25", "-11.00"), SEED.symbols)
    assert energies == [-11.25, -11.0]
    assert xyz[0][1] == [1.0, 0.0, 0.0] and len(xyz) == 2


@pytest.mark.parametrize(
    "text, code",
    [
        ("", "no_output"),
        (FRAME.replace("O 1", "N 1"), "atom_order_changed"),
        ("3\n -1\nC 0 0 0\nO 1 0 0\nH 0 1 0\n", "atom_order_changed"),
        (FRAME[:-8], "parse"),
        (FRAME.replace("-11.25", "nan"), "parse"),
        ("not an xyz file\n", "parse"),
    ],
)
def test_the_parsers_codes(text: str, code: str) -> None:
    """Each bad file has its closed code."""
    with pytest.raises(CrestRunError) as caught:
        parse_conformers(text, SEED.symbols)
    assert caught.value.code == code


@pytest.mark.parametrize(
    "block, seed",
    [
        ("proline_N.gfnff.crest_conformers.xyz", "TS_proline_N.N_Anti_12.uma.m1.xyz"),
        ("proline_N_loose.gfnff.crest_conformers.xyz", "TS_proline_N.N_Anti_12.uma.m1.xyz"),
        ("cu_ts.gfnff.crest_conformers.xyz", "cu_ts.cu_ts.gfn2.m0.xyz"),
    ],
)
def test_the_recorded_blocks_parse_in_the_seeds_order(block: str, seed: str) -> None:
    """Real CREST 3.0.2 output reads with its seed's element sequence."""
    symbols = [line.split()[0] for line in (DATA / seed).read_text().splitlines()[2:] if line]
    text = (DATA / block).read_text()
    xyz, energies = parse_conformers(text, symbols)
    frames = text.splitlines().count(text.splitlines()[0])
    assert len(xyz) == len(energies) == frames >= 1
    assert all(len(frame) == len(symbols) for frame in xyz)


def test_the_recorded_files_match_sources_md() -> None:
    """Every data file's sha256 is the one ``SOURCES.md`` names."""
    sources = (DATA / "SOURCES.md").read_text()
    files = sorted(DATA.glob("*.xyz"))
    assert len(files) == 5
    for path in files:
        assert hashlib.sha256(path.read_bytes()).hexdigest() in sources, path.name


# -- the runner -----------------------------------------------------------------------------


def seen(binary: Path) -> dict[str, object]:
    """What the stand-in recorded of its last search."""
    return json.loads(Path(f"{binary}.seen.json").read_text())  # type: ignore[no-any-return]


def run(binary: Path, runtime: CrestRuntime = FAST) -> crest_sampler.CrestOutput:
    """One search on the small seed."""
    return run_crest(check_crest(binary), SEED, write_cinp([0, 1], 4), "gfnff", runtime)


def test_a_run_passes_argv_environment_and_inputs(tmp_path: Path) -> None:
    """The command, ``OMP_*``, files and a fresh directory."""
    binary = make_fake(tmp_path)
    found = run(binary)
    record = seen(binary)
    argv = ["seed.xyz", "--gfnff", "--cinp", "constr.inp", "--subrmsd"]
    argv += ["--chrg", "0", "--uhf", "0", "-T", "2"]
    assert record["argv"] == argv and found.argv == ["crest", *argv]
    assert record["OMP_NUM_THREADS"] == "2" and record["OMP_STACKSIZE"] == "500M"
    assert record["cinp"] == write_cinp([0, 1], 4)
    assert str(record["seed"]).splitlines()[0] == "4"
    assert found.energies_hartree == [-10.5, -11.5] and len(found.coordinates) == 2
    assert Path(str(record["cwd"])).parent == (tmp_path / "scratch").resolve()
    assert not Path(str(record["cwd"])).exists()
    assert found.wall_time_s > 0


def test_charge_and_multiplicity_reach_the_command() -> None:
    """``--uhf`` is the multiplicity less one."""
    argv = build_argv("crest", "gfn2", -1, 2, FAST)
    assert argv[2] == "--gfn2"
    assert argv[argv.index("--chrg") + 1] == "-1" and argv[argv.index("--uhf") + 1] == "1"


def test_the_window_adds_ewin_only_when_given() -> None:
    """R15: ``-ewin <kcal/mol>`` follows ``-T``; without a window the argv is unchanged."""
    plain = build_argv("crest", "gfnff", 0, 1, FAST)
    windowed = build_argv("crest", "gfnff", 0, 1, FAST, ewin_kcal_mol=8.7)
    assert "-ewin" not in plain
    assert windowed[: len(plain)] == plain
    assert windowed[len(plain) :] == ["-ewin", "8.7"]
    capped = build_argv(
        "crest", "gfnff", 0, 1, CrestRuntime(threads=2, memory_max_mb=1536), ewin_kcal_mol=8.7
    )
    assert capped[-2:] == ["-ewin", "8.7"] and capped[0] == "systemd-run"


def test_a_cap_prefixes_a_memory_scope() -> None:
    """T31: the child runs inside its own capped user scope."""
    plain = build_argv("/x/crest", "gfnff", 0, 1, FAST)
    capped = build_argv("/x/crest", "gfnff", 0, 1, CrestRuntime(threads=2, memory_max_mb=1536))
    assert plain[0] == "/x/crest"
    assert capped == [
        "systemd-run",
        "--user",
        "--scope",
        "--quiet",
        "-p",
        "MemoryMax=1536M",
        "-p",
        "MemorySwapMax=0",
        *plain,
    ]


def test_the_childs_stack_limit_is_raised(tmp_path: Path) -> None:
    """With a low soft limit in eta, CREST still gets a large stack (as the probe ran)."""
    soft, hard = resource.getrlimit(resource.RLIMIT_STACK)
    low = 4 * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_STACK, (low, hard))
    try:
        binary = make_fake(tmp_path)
        run(binary)
    finally:
        resource.setrlimit(resource.RLIMIT_STACK, (soft, hard))
    child_soft = seen(binary)["stack"][0]  # type: ignore[index]
    assert child_soft == resource.RLIM_INFINITY or child_soft > low


# -- the launch holds no second copy of the parent (v0.10.4, slice 13) -------------------------

_INF = resource.RLIM_INFINITY
_MIB = 1024 * 1024
_LIMITS_SCRIPT = """
import json, resource, subprocess, sys
soft, hard = (resource.RLIM_INFINITY if int(v) < 0 else int(v) for v in sys.argv[1:3])
resource.setrlimit(resource.RLIMIT_STACK, (soft, hard))
from eta_rxncat.conformers.crest_sampler import stack_limited_argv
shown = ["/bin/sh", "-c", "ulimit -S -s; ulimit -H -s"]
done = subprocess.run(stack_limited_argv(shown), capture_output=True, text=True, check=True)
print(json.dumps(done.stdout.split()))
"""


def _removed_preexec_rule(soft: int, hard: int) -> tuple[int, int]:
    """The stack limit the removed ``preexec_fn`` gave the child, for an unprivileged parent.

    It tried ``(unlimited, unlimited)``, which only a hard limit of unlimited allows; else it took
    the hard limit (or 64 MiB under an unlimited one) as the soft limit, at least the current one.
    """
    if hard == _INF:
        return _INF, _INF
    return max(soft, hard), hard


@pytest.mark.parametrize(
    "soft, hard",
    [(4 * _MIB, _INF), (_INF, _INF), (4 * _MIB, 16 * _MIB), (16 * _MIB, 16 * _MIB)],
    ids=["low-soft-open-hard", "unlimited", "low-soft-capped-hard", "equal-capped"],
)
def test_the_wrapper_gives_the_child_the_stack_limit_the_preexec_fn_gave(
    soft: int, hard: int
) -> None:
    """The child's soft and hard stack limits equal the removed rule's, in each parent state."""
    arguments = [str(-1 if soft == _INF else soft), str(-1 if hard == _INF else hard)]
    done = subprocess.run(
        [sys.executable, "-I", "-c", _LIMITS_SCRIPT, *arguments],
        capture_output=True,
        text=True,
        check=True,
    )
    want_soft, want_hard = _removed_preexec_rule(soft, hard)

    def shown(value: int) -> str:
        return "unlimited" if value == _INF else str(value // 1024)

    assert json.loads(done.stdout) == [shown(want_soft), shown(want_hard)]


def test_the_launch_passes_no_preexec_fn_and_records_the_unwrapped_argv(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``preexec_fn`` forces a full ``fork()`` of the parent; the record keeps the plain argv."""
    launched: list[dict[str, object]] = []
    real = subprocess.Popen

    def spy(*args: object, **kwargs: object) -> "subprocess.Popen[bytes]":
        launched.append({"args": args, **kwargs})
        return real(*args, **kwargs)  # type: ignore[call-overload,no-any-return]

    monkeypatch.setattr(subprocess, "Popen", spy)
    binary = make_fake(tmp_path)
    found = run(binary)
    assert launched and all(call.get("preexec_fn") is None for call in launched)
    (call,) = [c for c in launched if c.get("start_new_session")]  # the search, not the probe
    assert call["args"][0][:2] == ["/bin/sh", "-c"]  # type: ignore[index]
    assert found.argv[0] == "crest" and "sh" not in found.argv[:2]


def test_the_child_does_not_carry_the_parents_resident_pages(tmp_path: Path) -> None:
    """With the parent holding 256 MiB, the stand-in CREST starts at a small resident set.

    This is the probe of resolve (slice 06, "Memory"), read inside the child after its launch: a
    ``fork()`` child counts the parent's pages again until its ``exec``. The stand-in is a Python
    interpreter (about 20 MiB); the bound is a quarter of what the parent holds.
    """
    held = bytearray(256 * _MIB)
    for offset in range(0, len(held), 4096):  # touch every page so it is resident
        held[offset] = 1
    binary = make_fake(tmp_path)
    run(binary)
    child_kib = int(seen(binary)["rss_kib"])  # type: ignore[call-overload]
    assert child_kib < 64 * 1024 < len(held) // 1024, child_kib


@pytest.mark.parametrize("mode", ["missing", "not_executable"])
def test_an_unstartable_binary_is_still_crest_binary_unavailable(tmp_path: Path, mode: str) -> None:
    """A direct launch's ``OSError`` stays the error, not the shell's exit 126 or 127."""
    path = tmp_path / "crest"
    if mode == "not_executable":
        path.write_text("#!/bin/sh\n")
        path.chmod(0o644)
    binary = crest_sampler.CrestBinary(path=path, version="3.0.2", sha256="0" * 64)
    with pytest.raises(CrestUnavailableError) as caught:
        run_crest(binary, SEED, write_cinp([0, 1], 4), "gfnff", FAST)
    assert caught.value.code == "crest_binary_unavailable"
    reason = "No such file or directory" if mode == "missing" else "Permission denied"
    assert reason in str(caught.value)


@pytest.mark.parametrize(
    "mode, code",
    [
        ("exit", "exit_3"),
        ("silent", "no_output"),
        ("order", "atom_order_changed"),
        ("garbage", "parse"),
    ],
)
def test_the_runners_codes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, mode: str, code: str
) -> None:
    """Each failure has its code; no message names the temporary directory."""
    monkeypatch.setenv("FAKE_CREST_MODE", mode)
    with pytest.raises(CrestRunError) as caught:
        run(make_fake(tmp_path))
    assert caught.value.code == code
    assert str(tmp_path / "scratch") not in str(caught.value)
    if mode == "exit":
        assert "boom in <tmp>" in str(caught.value)


def _alive(pid: int) -> bool:
    try:
        state = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0]
    except FileNotFoundError:
        return False
    return state not in ("Z", "X")


def test_a_timeout_kills_the_whole_group(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The forked child dies with the parent."""
    monkeypatch.setenv("FAKE_CREST_MODE", "fork")
    binary = make_fake(tmp_path)
    check_crest(binary)
    with pytest.raises(CrestRunError) as caught:
        run(binary, CrestRuntime(threads=1, timeout_s=2.0))
    assert caught.value.code == "timeout"
    pid = int(Path(f"{binary}.child").read_text())
    for _ in range(50):
        if not _alive(pid):
            break
        time.sleep(0.1)
    assert not _alive(pid)


def test_the_runtime_comes_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """8 threads, 1800 s and no cap by default."""
    assert CrestRuntime.from_env() == CrestRuntime(8, 1800.0, None)
    monkeypatch.setenv("ETA_RXNCAT_CREST_THREADS", "4")
    monkeypatch.setenv("ETA_RXNCAT_CREST_TIMEOUT_S", "90")
    monkeypatch.setenv("ETA_RXNCAT_CREST_MEMORY_MAX_MB", "2048")
    assert CrestRuntime.from_env() == CrestRuntime(4, 90.0, 2048)


@pytest.mark.parametrize(
    "name, value",
    [
        ("ETA_RXNCAT_CREST_THREADS", "0"),
        ("ETA_RXNCAT_CREST_THREADS", "two"),
        ("ETA_RXNCAT_CREST_TIMEOUT_S", "-1"),
        ("ETA_RXNCAT_CREST_TIMEOUT_S", "inf"),
        ("ETA_RXNCAT_CREST_MEMORY_MAX_MB", "0"),
    ],
)
def test_a_bad_runtime_value_is_refused(
    monkeypatch: pytest.MonkeyPatch, name: str, value: str
) -> None:
    """Not positive, or not a number."""
    monkeypatch.setenv(name, value)
    with pytest.raises(EngineInputError):
        CrestRuntime.from_env()


def test_the_tests_own_scratch_is_the_temp_root() -> None:
    """Guard of the fixture: nothing above wrote outside it."""
    assert check_temp_root() == Path(os.environ["TMPDIR"])
