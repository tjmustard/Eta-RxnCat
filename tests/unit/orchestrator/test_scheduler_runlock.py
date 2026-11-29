"""The sidecar run lock (mission R22, R39)."""

import os
import signal
import subprocess
import sys
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Final

import pytest

from eta_rxncat.orchestrator import _runlock
from eta_rxncat.orchestrator._runlock import (
    StoreInUseError,
    UnsupportedStoreFilesystemError,
    acquire,
)

_HOLDER: Final = """
import sys, time
from eta_rxncat.orchestrator._runlock import acquire
lock = acquire(sys.argv[1])
print("held", flush=True)
time.sleep(60)
"""


@pytest.fixture
def holder(tmp_path: Path) -> Iterator[subprocess.Popen[str]]:
    """A second process holding the lock of ``tmp_path / "store.sqlite"``."""
    process = subprocess.Popen(
        [sys.executable, "-c", _HOLDER, str(tmp_path / "store.sqlite")],
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert process.stdout is not None
        assert process.stdout.readline().strip() == "held"
        yield process
    finally:
        process.kill()
        process.wait(timeout=10)
        if process.stdout is not None:
            process.stdout.close()


def test_a_second_run_is_refused_at_once(tmp_path: Path) -> None:
    """A held lock refuses another acquire in under a second, and release frees it."""
    store = tmp_path / "store.sqlite"
    with acquire(store) as first:
        assert first.path == tmp_path / "store.sqlite.lock"
        start = time.monotonic()
        with pytest.raises(StoreInUseError):
            acquire(store)
        assert time.monotonic() - start < 1.0
    assert first.fd is None
    first.release()
    acquire(store).release()
    assert first.path.is_file()
    assert not store.exists()


def test_another_process_holding_the_lock_refuses(
    tmp_path: Path, holder: subprocess.Popen[str]
) -> None:
    """The lock is between processes, and SIGKILL of the holder releases it."""
    store = tmp_path / "store.sqlite"
    start = time.monotonic()
    with pytest.raises(StoreInUseError):
        acquire(store)
    assert time.monotonic() - start < 1.0
    os.kill(holder.pid, signal.SIGKILL)
    holder.wait(timeout=10)
    acquire(store).release()


def test_the_descriptor_is_not_inherited(tmp_path: Path) -> None:
    """A child started while the lock is held keeps no part of it."""
    store = tmp_path / "store.sqlite"
    lock = acquire(store)
    assert lock.fd is not None
    assert os.get_inheritable(lock.fd) is False
    child = subprocess.Popen(
        [sys.executable, "-c", "print('up', flush=True); input()"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        close_fds=False,
        text=True,
    )
    try:
        assert child.stdout is not None
        assert child.stdout.readline().strip() == "up"
        lock.release()
        acquire(store).release()
    finally:
        child.communicate("\n", timeout=10)


def test_a_symlinked_store_shares_the_lock(tmp_path: Path) -> None:
    """Two names of one store take one lock."""
    store = tmp_path / "store.sqlite"
    store.touch()
    link = tmp_path / "link.sqlite"
    link.symlink_to(store)
    with acquire(store), pytest.raises(StoreInUseError):
        acquire(link)


def test_a_missing_directory_raises(tmp_path: Path) -> None:
    """Nothing creates the store's directory."""
    with pytest.raises(FileNotFoundError):
        acquire(tmp_path / "absent" / "store.sqlite")


def mounts(tmp_path: Path, *entries: tuple[str, str]) -> Path:
    """Write a mount table of ``(mount point, type)`` entries."""
    lines = [
        f"{n} 1 0:{n} / {point.replace(' ', chr(92) + '040')} rw - {kind} src rw"
        for n, (point, kind) in enumerate(entries, start=2)
    ]
    table = tmp_path / "mountinfo"
    table.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return table


@pytest.mark.parametrize("kind", ["nfs", "nfs4", "cifs", "smb3", "fuse.sshfs"])
def test_a_network_filesystem_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str
) -> None:
    """Each refused type raises before the lock file exists."""
    directory = tmp_path / "a share"
    directory.mkdir()
    table = mounts(tmp_path, ("/", "ext4"), (str(directory), kind))
    monkeypatch.setattr(_runlock, "MOUNTINFO", table)
    with pytest.raises(UnsupportedStoreFilesystemError, match=kind.replace(".", r"\.")):
        acquire(directory / "store.sqlite")
    assert list(directory.iterdir()) == []


@pytest.mark.parametrize(
    "entries",
    [
        [("/", "nfs"), ("{tmp}", "ext4")],
        [("/", "ext4"), ("{tmp}", "nfs"), ("{tmp}", "ext4")],
        [("/", "ext4"), ("{tmp}-other", "nfs")],
    ],
    ids=["deeper_local_mount", "mounted_over", "sibling_prefix"],
)
def test_the_stores_own_mount_decides(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, entries: list[tuple[str, str]]
) -> None:
    """The deepest, latest mount holding the store decides its type."""
    table = mounts(tmp_path, *((p.format(tmp=tmp_path), kind) for p, kind in entries))
    monkeypatch.setattr(_runlock, "MOUNTINFO", table)
    acquire(tmp_path / "store.sqlite").release()


def test_no_mount_table_is_not_a_refusal(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Where there is no mount table the filesystem is not checked."""
    monkeypatch.setattr(_runlock, "MOUNTINFO", tmp_path / "absent")
    acquire(tmp_path / "store.sqlite").release()
