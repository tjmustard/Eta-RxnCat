"""The sidecar run lock: one run per store (v0.8.0, mission R22, R39).

A run holds an exclusive ``flock`` on ``<store>.lock`` for its whole life, taken before the
``ArtifactStore`` opens and released after it closes. The SQLite file itself is never flocked:
closing such a descriptor drops the POSIX locks SQLite holds on the same file (resolve PM7). The
lock file is left in place; only the ``flock`` on it means anything. A killed holder releases the
lock with its descriptor. The descriptor is close-on-exec, so a child process never keeps it.
"""

import fcntl
import os
import re
from pathlib import Path
from types import TracebackType
from typing import Final, Self

MOUNTINFO: Path = Path("/proc/self/mountinfo")
"""The mount table read to find the store's filesystem (Linux)."""

REFUSED_FILESYSTEMS: Final = frozenset({"nfs", "nfs4", "cifs", "smb3", "fuse.sshfs"})
"""Network filesystems, where neither ``flock`` nor SQLite's locks can be trusted."""

_OCTAL: Final = re.compile(r"\\([0-7]{3})")


class StoreInUseError(RuntimeError):
    """Another run holds the store's lock."""


class UnsupportedStoreFilesystemError(RuntimeError):
    """The store is on a network filesystem."""


class RunLock:
    """A held run lock; ``release`` it (or leave the ``with`` block) after the store closes.

    Attributes:
        path: The lock file.
        fd: Its open descriptor, or ``None`` once released.
    """

    def __init__(self, path: Path, fd: int) -> None:
        """Hold ``fd``, which is already locked."""
        self.path = path
        self.fd: int | None = fd

    def release(self) -> None:
        """Release the lock; releasing twice does nothing."""
        if self.fd is not None:
            fd, self.fd = self.fd, None
            os.close(fd)

    def __enter__(self) -> Self:
        """Return the lock for use in a ``with`` block."""
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Release the lock."""
        self.release()


def _filesystem_type(directory: str) -> str | None:
    """Return the filesystem type of ``directory``, or ``None`` without a mount table.

    The longest mount point holding ``directory`` wins; a later line wins a tie, because it is
    mounted over the earlier one.
    """
    try:
        lines = MOUNTINFO.read_text(encoding="utf-8").splitlines()
    except OSError:
        return None
    best: tuple[int, str] | None = None
    for line in lines:
        left, _, right = line.partition(" - ")
        fields, types = left.split(), right.split()
        if len(fields) < 5 or not types:
            continue
        mount = _OCTAL.sub(lambda m: chr(int(m.group(1), 8)), fields[4])
        if os.path.commonpath([mount, directory]) != mount:
            continue
        if best is None or len(mount) >= best[0]:
            best = (len(mount), types[0])
    return None if best is None else best[1]


def acquire(store_path: str | Path) -> RunLock:
    """Take the run lock of the store at ``store_path`` without waiting.

    The lock file sits beside the store's resolved path, so a symlink to a store shares its lock.

    Args:
        store_path: The store file; it need not exist yet, its directory must.

    Returns:
        The held lock.

    Raises:
        StoreInUseError: Another run holds the lock.
        UnsupportedStoreFilesystemError: The store is on a network filesystem; nothing is created.
        OSError: The lock file cannot be opened (a missing directory, for example).
    """
    resolved = os.path.realpath(store_path)
    kind = _filesystem_type(os.path.dirname(resolved))
    if kind in REFUSED_FILESYSTEMS:
        raise UnsupportedStoreFilesystemError(f"{resolved}: the store is on a {kind} filesystem")
    path = Path(f"{resolved}.lock")
    fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_CLOEXEC, 0o644)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError as exc:
        os.close(fd)
        raise StoreInUseError(f"{resolved}: another run is using this store ({path})") from exc
    except BaseException:
        os.close(fd)
        raise
    return RunLock(path, fd)


__all__ = [
    "REFUSED_FILESYSTEMS",
    "RunLock",
    "StoreInUseError",
    "UnsupportedStoreFilesystemError",
    "acquire",
]
