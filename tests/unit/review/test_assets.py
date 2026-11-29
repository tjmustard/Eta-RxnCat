"""The vendored assets: pinned hashes, licence rows, and presence in a built wheel."""

import hashlib
import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest

from eta_rxncat.review.bundle import ASSETS_PATH, BUNDLE_ASSETS

REPO = Path(__file__).parents[3]
MIN_JS_SHA256 = "f7cc78921ae72e7623e89cdd111434f58c2efddd2ffda1cd212644b406fb8016"
LICENSE_SHA256 = "4c6eaaed856f3f28a3b1a98e74f4a8a71618de7d51ea4155c29f6f793bcef861"
INTEGRITY = (
    "sha512-kqNHouGqq3YfW58174tdERvm0XYTmP0tavQKOqIw1ouc2OJ7epkXEFrtEkVXV0clBZT2Ze2xHRC/"
    "qxX0u0qCdw=="
)


CYTOSCAPE_JS_SHA256 = "71fa9ebec21a7ca2c40cff6aacc30d1f6464e363662ad4b2c197e1adc770cd94"
CYTOSCAPE_LICENSE_SHA256 = "b69b668107f802d2aca9aed41676c73d964d72d1cc4c9ed8bc41f6cfeff237ce"
CYTOSCAPE_UPSTREAM_LICENSE_SHA256 = (
    "eb319c6e6f233607f71e8e2f450391751883cfc0eeb3ca7ef574c13d1d9c2203"
)
CYTOSCAPE_INTEGRITY = (
    "sha512-sMvBIXiGMnhkCaWz2R06FwF/27MNlS+Tqvi17foO9UhnUg3XGZccKjxsvEqQFAQYMSSZmN5SxYzUYlQ0"
    "DOJJ3g=="
)


def sha256(path: Path) -> str:
    """Return the sha256 of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_the_cytoscape_build_is_the_pinned_one() -> None:
    """The vendored build has the pinned sha256 and size."""
    path = ASSETS_PATH / "cytoscape.min.js"
    assert sha256(path) == CYTOSCAPE_JS_SHA256
    assert path.stat().st_size == 442752


def test_the_cytoscape_licence_file_holds_all_four_mit_texts() -> None:
    """The package's licence comes first, byte for byte; the three bundled notices follow."""
    licence = ASSETS_PATH / "LICENSE-cytoscape.txt"
    assert sha256(licence) == CYTOSCAPE_LICENSE_SHA256
    data = licence.read_bytes()
    upstream = data.split(b"\n" + b"-" * 78 + b"\n", 1)[0]
    assert hashlib.sha256(upstream).hexdigest() == CYTOSCAPE_UPSTREAM_LICENSE_SHA256
    text = data.decode("utf-8")
    assert "The Cytoscape Consortium" in text
    for title in ("heap 0.2.7", "lodash 4.18.1", "gl-matrix 3.4.3"):
        assert f"{title} (bundled in cytoscape.min.js), MIT" in text


def test_sources_records_the_cytoscape_pin_licences_and_sinks() -> None:
    """SOURCES.md has the Cytoscape URL, hashes, licence rows and reviewed sink hits."""
    sources = (ASSETS_PATH / "SOURCES.md").read_text(encoding="utf-8")
    section = sources.split("## Cytoscape.js", 1)[1]
    for part in (
        "https://registry.npmjs.org/cytoscape/-/cytoscape-3.35.0.tgz",
        "2026-11-29",
        CYTOSCAPE_INTEGRITY,
        "2049a927b5f2cf9501e23cadeb27e59d831ea750",
        CYTOSCAPE_JS_SHA256,
        CYTOSCAPE_LICENSE_SHA256,
        "no network\nsink",
        'Function("return this")',
        "new Blob",
        'createElement("style")',
        "licence comments",
    ):
        assert part in section, part
    rows = {line.split("|")[1].strip(): line for line in section.splitlines() if "| " in line}
    for name in ("Cytoscape.js", "heap 0.2.7", "lodash 4.18.1", "gl-matrix 3.4.3"):
        assert "MIT" in rows[name]


def test_the_3dmol_build_is_the_pinned_one() -> None:
    """The vendored build has the pinned sha256."""
    assert sha256(ASSETS_PATH / "3Dmol-min.js") == MIN_JS_SHA256


def test_the_licence_file_is_the_packages_own() -> None:
    """The licence file is the package's, with every part."""
    licence = ASSETS_PATH / "LICENSE-3Dmol.txt"
    assert sha256(licence) == LICENSE_SHA256
    text = licence.read_text(encoding="utf-8")
    for part in ("BSD-3-Clause", "GLmol", "dual license of MIT or LGPL3", "Three.js", "jQuery"):
        assert part in text


def test_sources_records_the_pin_and_every_component() -> None:
    """SOURCES.md has the URL, hashes and licence rows."""
    sources = (ASSETS_PATH / "SOURCES.md").read_text(encoding="utf-8")
    for part in (
        "https://registry.npmjs.org/3dmol/-/3dmol-2.5.5.tgz",
        "2.5.5",
        "2026-11-26",
        INTEGRITY,
        MIN_JS_SHA256,
        "**eta elects MIT**",
    ):
        assert part in sources
    rows = {line.split("|")[1].strip(): line for line in sources.splitlines() if "| " in line}
    for name in ("GLmol", "three.js", "jQuery", "iobuffer", "netcdfjs", "upng-js"):
        assert "MIT" in rows[name]
    assert "MIT AND Zlib" in rows["pako"]
    assert "BSD-3-Clause" in rows["3Dmol.js"]


def test_the_wheel_ships_the_assets_and_the_schema(tmp_path: Path) -> None:
    """A built wheel lists each asset and the schema once."""
    uv = shutil.which("uv")
    if uv is None:
        pytest.skip("uv is not installed")
    built = subprocess.run(
        [uv, "build", "--wheel", "--offline", "--out-dir", str(tmp_path)],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    assert built.returncode == 0, built.stderr
    (wheel,) = tmp_path.glob("*.whl")
    names = zipfile.ZipFile(wheel).namelist()
    vendored = ("cytoscape.min.js", "LICENSE-cytoscape.txt")
    expected = [f"eta_rxncat/review/assets/{n}" for n in (*BUNDLE_ASSETS, *vendored, "SOURCES.md")]
    expected.append("eta_rxncat/review/schema/run_data.v1.schema.json")
    for name in expected:
        assert names.count(name) == 1, name


class _Captured(Exception):
    """Carries the command the wheel test was about to run."""


def test_the_wheel_build_is_offline(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The wheel test asks uv to build from its cache, never from the network (R39)."""

    def capture(command: list[str], **_: object) -> None:
        raise _Captured(command)

    monkeypatch.setattr(shutil, "which", lambda _: "uv")
    monkeypatch.setattr(subprocess, "run", capture)
    with pytest.raises(_Captured) as caught:
        test_the_wheel_ships_the_assets_and_the_schema(tmp_path)
    (command,) = caught.value.args
    assert command[:3] == ["uv", "build", "--wheel"]
    assert "--offline" in command
