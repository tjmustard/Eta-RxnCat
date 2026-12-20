"""Tests for tools/publish_scrub.py: the real tree, synthetic git repos and the hook installer.

Every planted value is assembled from pieces, so this file holds no literal match of its own
and needs no exclusion from the gate.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).parents[2]
GATE = REPO / "tools" / "publish_scrub.py"
INSTALLER = REPO / "tools" / "install_publish_hook.sh"
HACF_HOOK = REPO / ".agents" / "scripts" / "pre-push"
ZERO = "0" * 40

HOME = "/ho" + "me/zzplantuser/work/x.txt"
TILDE = "~" + "/.cache/zzplantdir"
RIG = "zzplantseat" + "@zzplant-" + "hacf"
KERNEL = "zzplant-lead" + "@ker" + "nel"
QUEUE = "qit" + "em-20990101000000-zzplantfeed"
PLANNING = "~" + "/Documents/Proj" + "ect-Planning/zzplantplan"
EMAIL = "zzplantperson" + "@zzplantmail.io"
ANTHROPIC = "sk-" + "ant-" + "zzplant" * 6
GITHUB = "gh" + "p_" + "Zz9" * 12
GITHUB_PAT = "github_" + "pat_" + "Zz9_" * 10
HF = "h" + "f_" + "Zz9" * 11
AWS = "AK" + "IA" + "ZZPLANT123456789"
BEARER = "Bear" + "er " + "zzplant9" * 6
KEY_HEADER = "-----BEGIN " + "OPENSSH PRIVATE" + " KEY-----"
PROJECT_KEY = "sk-" + "proj-" + "zzplant_" * 8
SLACK = "xo" + "xb-" + "123456789012-" + "zzplant9" * 4
GOOGLE = "AI" + "za" + "zzplant" * 5

RATCHETED = {
    "home_path": HOME,
    "rig_address": RIG,
    "queue_id": QUEUE,
    "private_planning": PLANNING,
    "email": EMAIL,
}
SECRETS = [
    ANTHROPIC,
    GITHUB,
    GITHUB_PAT,
    HF,
    AWS,
    BEARER,
    KEY_HEADER,
    PROJECT_KEY,
    SLACK,
    GOOGLE,
]
PLANTED = [HOME, TILDE, RIG, KERNEL, QUEUE, PLANNING, EMAIL, *SECRETS]
FRAGMENTS = ["zzplant", "ZZPLANT", "Zz9Zz9"]


def clean_env() -> dict[str, str]:
    """The environment without inherited git settings, so tests never touch the real repo."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_SYSTEM=os.devnull,
        GIT_AUTHOR_NAME="Author",
        GIT_AUTHOR_EMAIL=EMAIL,
        GIT_COMMITTER_NAME="Author",
        GIT_COMMITTER_EMAIL=EMAIL,
    )
    return env


def git(repo: Path, *args: str) -> str:
    """Run git in ``repo`` and return stripped stdout."""
    done = subprocess.run(
        ["git", *args], cwd=repo, env=clean_env(), check=True, capture_output=True, text=True
    )
    return done.stdout.strip()


def write(repo: Path, name: str, content: str | bytes) -> Path:
    """Write ``name`` under ``repo``."""
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content.encode() if isinstance(content, str) else content)
    return path


def commit(repo: Path, files: dict[str, str | bytes], message: str = "change") -> str:
    """Write, stage and commit ``files``; return the new sha."""
    for name, content in files.items():
        write(repo, name, content)
        git(repo, "add", "-f", "--", name)
    git(repo, "commit", "--allow-empty", "-m", message)
    return git(repo, "rev-parse", "HEAD")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A fresh repository holding a copy of the gate and one clean commit."""
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    commit(root, {"tools/publish_scrub.py": GATE.read_bytes(), "a.txt": "clean\n"}, "start")
    return root


def run(repo: Path, *args: str, stdin: str = "") -> subprocess.CompletedProcess[str]:
    """Run the repo's copy of the gate; assert no planted value appears in its output."""
    done = subprocess.run(
        [sys.executable, str(repo / "tools" / "publish_scrub.py"), *args],
        cwd=repo,
        env=clean_env(),
        input=stdin,
        capture_output=True,
        text=True,
    )
    assert_silent(done)
    return done


def assert_silent(done: subprocess.CompletedProcess[str]) -> None:
    """No planted value, whole or in part, is in stdout or stderr."""
    output = done.stdout + done.stderr
    for value in [*PLANTED, *FRAGMENTS]:
        assert value not in output


def fails(repo: Path, *args: str, stdin: str = "") -> str:
    """Run the gate, require exit 1 and return stdout."""
    done = run(repo, *args, stdin=stdin)
    assert done.returncode == 1, done.stdout + done.stderr
    return done.stdout


def passes(repo: Path, *args: str, stdin: str = "") -> str:
    """Run the gate, require exit 0 and return stdout."""
    done = run(repo, *args, stdin=stdin)
    assert done.returncode == 0, done.stdout + done.stderr
    return done.stdout


def baseline(repo: Path) -> dict:
    """The parsed baseline file of ``repo``."""
    return json.loads((repo / "tools" / "publish_scrub_baseline.json").read_text(encoding="utf-8"))


def unexplained(output: str, has_email: bool) -> list[str]:
    """The ``FAIL`` lines of the real-tree check that this machine cannot excuse.

    With no ``git config user.email`` the gate cannot tell the lore graph's author email from
    any other, so only that file's email lines are excused.
    """
    lines = [line for line in output.splitlines() if line.startswith("FAIL ")]
    if has_email:
        return lines
    return [line for line in lines if not line.startswith("FAIL lore_hypergraph.yml email ")]


def test_real_tree_passes_check() -> None:
    """The repository is clean against its committed baseline ("clean at every commit").

    CI limitation: CI configures no ``git config user.email``, so there this test does not
    check the emails of ``lore_hypergraph.yml``; the local gate and the pre-push check do.
    Every other finding fails it everywhere.
    """
    done = subprocess.run(
        [sys.executable, str(GATE)], cwd=REPO, capture_output=True, text=True, check=False
    )
    email = subprocess.run(
        ["git", "config", "--get", "user.email"], cwd=REPO, capture_output=True, text=True
    ).stdout.strip()
    assert done.returncode in (0, 1), done.stderr
    assert unexplained(done.stdout, bool(email)) == []


@pytest.mark.parametrize(
    ("line", "has_email", "excused"),
    [
        ("FAIL lore_hypergraph.yml email 3 (baseline 0)", False, True),
        ("FAIL lore_hypergraph.yml email 3 (baseline 0)", True, False),
        ("FAIL lore_hypergraph.yml home_path 1 (baseline 0)", False, False),
        ("FAIL docs/lore_hypergraph.yml email 1 (baseline 0)", False, False),
        ("FAIL README.md email 1 (baseline 0)", False, False),
    ],
)
def test_real_tree_excuse_is_narrow(line: str, has_email: bool, excused: bool) -> None:
    """Only the lore graph's email line, and only with no configured email, is excused."""
    assert unexplained(line, has_email) == ([] if excused else [line])


AUTHOR = "zzplantauthor" + "@zzplantmail.io"


def lore(*lines: str) -> str:
    """A small lore graph holding ``lines``."""
    return "nodes:\n  n1:\n" + "".join(f"    {line}\n" for line in lines)


@pytest.fixture
def authored(repo: Path) -> Path:
    """A repository whose configured email is ``AUTHOR``."""
    git(repo, "config", "user.email", AUTHOR)
    return repo


def test_author_email_in_lore_keys_passes(authored: Path) -> None:
    """The configured email as a ``by`` or ``approved_by`` value is not counted."""
    old = git(authored, "rev-parse", "HEAD")
    text = lore(
        f"by: A. Person Ph.D. <{AUTHOR}>",
        f"approved_by: A. Person Ph.D. <{AUTHOR}>",
        f"by: {AUTHOR}",
        f"approved_by: '{AUTHOR}'",
        "history:",
        f'- by: "A. Person <{AUTHOR}>"',
    )
    new = commit(authored, {"lore_hypergraph.yml": text})
    assert "unset" not in passes(authored)
    passes(authored, "--range", f"{old}..{new}")
    passes(authored, "--pre-push", stdin=push_line(new, old))
    passes(authored, "baseline", "--write")
    assert baseline(authored)["totals"]["email"] == 0


@pytest.mark.parametrize(
    "line",
    [
        f"by: {EMAIL}",
        f"approved_by: {EMAIL}",
        f"owner: {AUTHOR}",
        f"reviewed_by: {AUTHOR}",
        f"note: approved by: {AUTHOR}",
        f"by: A. Person <{EMAIL}>",
        f"by: A. Person <{AUTHOR}> and others",
        f"note: A. Person <{AUTHOR}>",
        f"by: {EMAIL} <{EMAIL}>",
        f"by: {AUTHOR} # {AUTHOR}",
        f"# {AUTHOR}",
    ],
)
def test_other_lore_emails_still_count(authored: Path, line: str) -> None:
    """Another address, another key, or any further text around the value is counted."""
    commit(authored, {"lore_hypergraph.yml": lore(f"by: {AUTHOR}", line)})
    expected = line.count("@")
    assert f"FAIL lore_hypergraph.yml email {expected} (baseline 0)" in fails(authored)


@pytest.mark.parametrize(
    "name", ["lore/other.yml", "docs/lore_hypergraph.yml", "lore_hypergraph.yml.bak"]
)
def test_author_email_in_another_file_counts(authored: Path, name: str) -> None:
    """The allowance is for the root lore graph only."""
    commit(authored, {name: lore(f"by: {AUTHOR}")})
    assert f"FAIL {name} email 1" in fails(authored)


def test_unset_email_allows_nothing(repo: Path) -> None:
    """With no configured email every lore email counts, and the output says why."""
    new = commit(repo, {"lore_hypergraph.yml": lore(f"by: {AUTHOR}", f"approved_by: {AUTHOR}")})
    for args in (("check",), ("--range", f"{new}~1..{new}")):
        out = fails(repo, *args)
        assert "git config user.email is unset" in out
        assert "FAIL lore_hypergraph.yml email 2" in out
    passes(repo, "baseline", "--write")
    assert baseline(repo)["totals"]["email"] == 2


def test_gate_files_hold_no_match(tmp_path: Path) -> None:
    """The gate, its test, its installer and its baseline need no baseline entry."""
    root = tmp_path / "own"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    commit(
        root,
        {
            "tools/publish_scrub.py": GATE.read_bytes(),
            "tools/install_publish_hook.sh": INSTALLER.read_bytes(),
            "tools/publish_scrub_baseline.copy.json": (
                REPO / "tools" / "publish_scrub_baseline.json"
            ).read_bytes(),
            "tests/unit/test_publish_scrub.py": Path(__file__).read_bytes(),
        },
    )
    passes(root)


def test_clean_repo_passes(repo: Path) -> None:
    """No baseline file and no hit: exit 0."""
    passes(repo)
    passes(repo, "check")


@pytest.mark.parametrize("category", sorted(RATCHETED))
def test_ratcheted_category_fails_then_baselines(repo: Path, category: str) -> None:
    """A new hit fails; once baselined with a reason it passes; one more fails."""
    value = RATCHETED[category]
    commit(repo, {"b.md": f"see {value} here\n"})
    out = fails(repo)
    assert f"FAIL b.md {category} 1 (baseline 0)" in out
    passes(repo, "baseline", "--write")
    passes(repo)
    assert baseline(repo)["files"]["b.md"][category] == 1
    write(repo, "b.md", f"{value}\n{value}\n")
    assert f"FAIL b.md {category} 2 (baseline 1)" in fails(repo)


@pytest.mark.parametrize(
    ("category", "value"),
    [
        ("home_path", TILDE),
        ("home_path", "/ho" + "me/zzplantuser"),
        ("home_path", "~" + "/.openrig"),
        ("private_planning", "~" + "/.hacf/zzplant/run.md"),
        ("rig_address", KERNEL),
        ("rig_address", "zzplant" + "@exter" + "nal."),
        ("rig_address", "(@zzplant-" + "hacf)"),
        ("home_path", "~" + "/PROJ" + "ECTS/zzplant"),
        ("home_path", "$" + "HOME/zzplant"),
        ("home_path", "${" + "HOME}/zzplant"),
        ("home_path", "/Us" + "ers/zzplantuser/work"),
        ("home_path", "projects/" + "-ho" + "me-zzplantuser-work/memory"),
        ("home_path", "-ho" + "me-zzplantuser-"),
    ],
)
def test_other_forms_are_hits(repo: Path, category: str, value: str) -> None:
    """The further forms of each path and address category are found."""
    commit(repo, {"b.md": f"see {value} here\n"})
    assert f"FAIL b.md {category} " in fails(repo)


@pytest.mark.parametrize(
    "text",
    [
        "@pytest.mark.parametrize\n" + "@kernel\ndef f(): ...\n",
        'source = "import pytest\\n' + "@pytest.mark.skip\\n" + '@kernel\\ndef f(): ..."\n',
        "user" + "@example.com a" + "@sub.example.org b" + "@example.net\n",
        "123+someone" + "@users.noreply.github.com noreply" + "@github.com\n",
        "git" + "@github.com:owner/repo.git you" + "@yourdomain.com x" + "@host.invalid\n",
        "banner" + "@2x.png uses: actions/checkout" + "@v4.1.1\n",
        "someone" + "@external.example.com\n",
        "hf_token_present = True  # ghp_fake github_pat_short sk-ant-xxxx hf_short\n",
        "Bearer token; Bearer <token>; -----BEGIN PUBLIC KEY-----\n",
        "/usr/local/home/x and https://host.example.com/home/page\n",
        "~/.config and the qitem table, nMap and Eta_Scripts are referenced here\n",
        "<seat>" + "@<rig> <home>/work <planning> <email> <queue-item>\n",
        "$HOME $HOMEDIR/x ${HOME} take-home-message- --home-dir-x -home- /users/42\n",
        "sk-proj-short xoxb-1234-example AIza-short ~" + "/PROJECTS-old\n",
    ],
)
def test_ordinary_text_passes(repo: Path, text: str) -> None:
    """Decorators, placeholder emails, short fakes and plain references are not hits."""
    commit(repo, {"b.py": text})
    passes(repo)


@pytest.mark.parametrize("secret", SECRETS)
def test_secret_always_fails_and_is_never_baselined(repo: Path, secret: str) -> None:
    """A real-length token fails check, and baseline --write refuses even with a reason."""
    commit(repo, {"b.env": f"token {secret}\n"})
    assert "FAIL b.env secret 1" in fails(repo)
    fails(repo, "baseline", "--write", "--allow-raise", "because")
    assert not (repo / "tools" / "publish_scrub_baseline.json").exists()


def test_known_fake_is_allowed_only_at_its_own_path(repo: Path) -> None:
    """The listed redaction-test fake passes in its file; elsewhere, or a sibling, it fails."""
    fake_file = "tests/unit/engines/test_base.py"
    original = (REPO / fake_file).read_bytes()
    commit(repo, {fake_file: original})
    assert "secret" not in run(repo).stdout
    commit(repo, {"copy.py": original})
    assert "FAIL copy.py secret 1" in fails(repo)
    git(repo, "rm", "-q", "copy.py")
    commit(repo, {fake_file: original + f"\nOTHER = '{HF}'\n".encode()})
    assert f"FAIL {fake_file} secret 1" in fails(repo)


def test_baseline_entry_cannot_excuse_a_secret(repo: Path) -> None:
    """A hand-written baseline entry for a never-baselined category is ignored."""
    entry = {"files": {"b.env": {"secret": 5}, "c.pdf": {"pdf": 5}}}
    commit(repo, {"b.env": ANTHROPIC, "c.pdf": "x"})
    write(repo, "tools/publish_scrub_baseline.json", json.dumps(entry))
    out = fails(repo)
    assert "FAIL b.env secret 1" in out and "FAIL c.pdf pdf 1" in out


@pytest.mark.parametrize(
    ("name", "category"),
    [
        ("docs/paper.pdf", "pdf"),
        ("docs/PAPER.PDF", "pdf"),
        ("nMap/core.py", "nmap_file"),
        ("src/run_nmap.sh", "nmap_file"),
        ("x/nMapper.py", "nmap_file"),
        ("Eta_Scripts/a.py", "nmap_file"),
        ("x/eta-scripts.zip", "nmap_file"),
        ("tests/unit/mapping/data/cleanroom_nmap/new_file.xyz", "nmap_file"),
    ],
)
def test_blocked_paths(repo: Path, name: str, category: str) -> None:
    """PDFs and nMap or Eta_Scripts file names fail, binary content or not."""
    commit(repo, {name: b"\x00\x01binary"})
    assert f"FAIL {name} {category} 1" in fails(repo)


def test_cleanroom_allowlist_is_the_tracked_vectors(repo: Path) -> None:
    """The exact-path allow list is the 34 published vector files; a new sibling still fails."""
    folder = "tests/unit/mapping/data/cleanroom_nmap"
    listed = subprocess.run(
        ["git", "ls-files", "--", folder], cwd=REPO, capture_output=True, text=True, check=True
    ).stdout.splitlines()
    assert len(listed) == 34
    commit(repo, {name: "vector\n" for name in listed})
    passes(repo)
    new = f"{folder}/01_rigid_recovery/extra.xyz"
    commit(repo, {new: "x\n"})
    assert f"FAIL {new} nmap_file 1" in fails(repo)


def test_allowed_paths(repo: Path) -> None:
    """The listed clean-room vectors pass, and so do names that only contain 'unmapped'."""
    commit(
        repo,
        {
            "tests/unit/mapping/data/cleanroom_nmap/PROVENANCE.md": "ours\n",
            "tests/e2e/test_t4_unmapped.py": "x = 1\n",
            "docs/beta_scripts.md": "x\n",
        },
    )
    passes(repo)


EXTERNAL_BYTES = b"external supporting information, not published\n"
EXTERNAL_SHA = hashlib.sha256(EXTERNAL_BYTES).hexdigest()
MANIFEST = f"{EXTERNAL_SHA}  xyz/A.xyz\n"


MANIFEST_NAMES = pytest.mark.parametrize("manifest", ["si.sha256", "withdrawn.sha256"])


@MANIFEST_NAMES
def test_a_tracked_file_listed_in_a_si_manifest_is_refused_by_path(
    repo: Path, manifest: str
) -> None:
    """v0.10.4 slice 13: a path a ``si.sha256`` lists must stay outside the repository."""
    commit(repo, {f"cases/toy/{manifest}": MANIFEST})
    passes(repo)  # the manifest alone is published
    commit(repo, {"cases/toy/xyz/A.xyz": "different bytes, same path\n"})
    assert "FAIL cases/toy/xyz/A.xyz external_si_path 1 (baseline 0)" in fails(repo)


@MANIFEST_NAMES
def test_a_renamed_copy_of_a_listed_file_is_refused_by_content(repo: Path, manifest: str) -> None:
    """The same bytes under any other name are caught by the pinned sha256."""
    commit(repo, {f"cases/toy/{manifest}": MANIFEST, "docs/notes.txt": EXTERNAL_BYTES})
    assert "FAIL docs/notes.txt external_si_content 1 (baseline 0)" in fails(repo)


@MANIFEST_NAMES
def test_the_si_guard_is_not_baselined_and_clears_when_the_file_goes(
    repo: Path, manifest: str
) -> None:
    """``--allow-raise`` cannot excuse it, and removing the file clears the finding."""
    commit(repo, {f"cases/toy/{manifest}": MANIFEST, "cases/toy/xyz/A.xyz": "x\n"})
    fails(repo)
    git(repo, "rm", "-q", "--", "cases/toy/xyz/A.xyz")
    git(repo, "commit", "-q", "-m", "remove")
    passes(repo)


@MANIFEST_NAMES
def test_the_si_guard_checks_each_commit_of_a_range(repo: Path, manifest: str) -> None:
    """A range or push check judges the commits, not only the final tree."""
    base = git(repo, "rev-parse", "HEAD")
    commit(repo, {f"cases/toy/{manifest}": MANIFEST})
    commit(repo, {"cases/toy/xyz/A.xyz": "x\n"}, "adds the external file")
    git(repo, "rm", "-q", "--", "cases/toy/xyz/A.xyz")
    git(repo, "commit", "-q", "-m", "removes it again")
    passes(repo)  # the tip's tree is clean
    out = fails(repo, "--range", f"{base}..HEAD")
    assert "external_si_path 1 (baseline 0) in " in out


WITHDRAWN = {
    "2026-12-14: DOI 10.1002/anie.201103998": {
        "c489e5124f42895bb0408f127aa10d51db70ccfbd72f4cf5c929c10052f4f30c",
        "cf7e45014bdab5971b2c993da3f2d5125ce744a8def5bda64998e047dc3dc46f",
        "965f2ff96cd6555a332b86232b22ab37c1c3f4106e29861607eab38e63918412",
        "5ccb927814bdb6d5cac6542464452487858d83b711b98cfc5669d599087a1837",
    },
    "2026-12-20: DOI 10.1039/d0ob02458a": {
        "fe8754d3f651cae60b97463406e4799751c5d8db6b67ffca55a931ea66ea6478",
        "2b0dc111b9636fa840cd4e4accabe1b2f7b5e6a0c3513dccec53fa842a298354",
        "8b29f512e02af91147812d3e3a17e0f87a01ad6d3c6fa6540ac06c8e316ba0a9",
        "fa7c6860f9f25088bb57ec0d910ef547ed62f63165bbd6259b0e4e136b5a2d92",
        "bb4761455e9767cb86ca04e05c381479f628547cc5a26f5ea02be71530673743",
        "aa2bf11ad116c75463cfd8147429a19fdbb7d3bd1f523dd3087a2a99a2dd47f9",
        "47ce81d3dadef46650f5dfc2797dc67b6eb2c1f0c5bc7b584f74668190e35731",
        "04037ce22da687f5e76a0b8ef0511c0d57b8583c20b866e756a0ba7b5ca8e167",
        "554e61818f415ce7eb1d7106ad6316e6dfbb1809c80d06e8cc83297248e372d6",
        "4d9c56701c206510faaba26e8bff30efd98a920e79c5eb2a5a062c61442ac89d",
        "bca369114f8c3158a5246b574e92db15bb57b8a84d90195503e2fa3a49db5688",
        "9303b5abeb1d15afe814a2abf5e9b2b746cc0a7c120659593996a1d4eee5cc00",
        "579d3e06900f6717335e1675a938264531f922e06487640f6e344d23c40667fb",
        "f24fc1cc1488c59093bf0dc6f9cdb231817d9f773a0da61452a62be42d36408e",
        "1563905ff222bf9ced951f1d65c92e53dc219284a82115525bc6b3df1d91ba54",
        "3479793a4637ed05472e22edb2dbf032eb95ae8499cec7b241a2ad0e5cbc8ba5",
        "fa45c5043f60c60a28784f0e24121d9e9c6691d51bd1010e2a66886adc11d9ea",
        "21ca14e46521685ebecf94277efb8ca3656e8ff3c4e0da2334fead9b8f363fc8",
        "654cad5608da743e2c14e1fd32509322a107da780d1f811a9e743ec04511a896",
        "9962f890ae132bae714ede487eb821c634c0d39c2fbf422710c5add90b4e2999",
        "40c1d3cc0cca941beb1f1e482e41dff21718e41c9d8dcbd594e7cd3c96fe3ebd",
        "e933450e568764060cf49cc6490c7d9cb58d2c05a24d72bdce28b00b05cc66b9",
        "b28cda070aaf96842fd742739e349ee195bbc1a1310bb39eb7fe859694e79ea0",
        "2a428f45ba2815d22af8d13ef9a3bdcc346aa8a6d7c342e1cdcf00adb1ed0d26",
        "d9cbc4bc07dc6c25dbd7299285f848e44933171a32ab2d1aed9db27ff97d8e5d",
        "a7339af1e0e27da18b538e24ad07ebf2b6222f7a750b7d847ce39db8f26cf056",
        "eaf214031edb34457acac63a637ed6fabc6df8a11a26c2591a370cb0985131ee",
        "997c7b8e03a99a1c81f20339b75b772dc0b5fd705d4f8f56557b7bd56bc9b330",
    },
}


def test_the_withdrawn_files_are_listed_and_the_list_is_well_formed() -> None:
    """The guard reads ``tests/withdrawn.sha256``; a line it can't read would guard nothing."""
    lines = (REPO / "tests" / "withdrawn.sha256").read_text(encoding="utf-8").splitlines()
    entries = [line.split("  ", 1) for line in lines if not line.startswith("#")]
    assert {sha for sha, _ in entries} == set().union(*WITHDRAWN.values())
    assert all(
        len(sha) == 64 and (REPO / "tests" / path).parent.is_relative_to(REPO)
        for sha, path in entries
    )


def test_binary_content_is_skipped(repo: Path) -> None:
    """A file with NUL in its first 8 KB is not scanned for content."""
    commit(repo, {"blob.bin": b"\x00" + f"{HOME} {ANTHROPIC}".encode()})
    passes(repo)


def test_untracked_files_are_not_scanned(repo: Path) -> None:
    """Only tracked files count."""
    write(repo, "scratch.txt", HOME)
    passes(repo)


def test_symlink_target_is_scanned(repo: Path) -> None:
    """A tracked symlink publishes its target text, so the target is scanned."""
    (repo / "link").symlink_to("/ho" + "me/zzplantuser/file")
    git(repo, "add", "link")
    assert "FAIL link home_path 1" in fails(repo)


def test_output_never_prints_a_value_even_from_a_path(repo: Path) -> None:
    """A value inside a file name is replaced before the path is printed."""
    commit(repo, {f"notes/{QUEUE}.md": EMAIL, f"{EMAIL}.pdf": "x"})
    out = fails(repo)
    assert "<queue-item>" in out and "<email>" in out


def test_author_metadata_is_ignored(repo: Path) -> None:
    """The commit author email (planted in the environment) is never inspected."""
    sha = commit(repo, {"b.md": "clean\n"}, "second")
    assert git(repo, "log", "-1", "--format=%ae") == EMAIL
    passes(repo)
    passes(repo, "--range", f"{sha}~1..{sha}")
    passes(repo, "--pre-push", stdin=f"refs/heads/main {sha} refs/heads/main {sha}~1\n")


def test_ratchet_down_passes_and_rewrites(repo: Path) -> None:
    """A lower count passes, and baseline --write lowers the totals without a reason."""
    commit(repo, {"b.md": f"{HOME}\n{HOME}\n"})
    passes(repo, "baseline", "--write", "--allow-raise", "grandfather")
    commit(repo, {"b.md": f"{HOME}\n"})
    passes(repo)
    passes(repo, "baseline", "--write")
    data = baseline(repo)
    assert data["totals"]["home_path"] == 1
    assert [r["reason"] for r in data["raises"]] == ["grandfather"]


def test_first_baseline_needs_no_reason(repo: Path) -> None:
    """With no earlier baseline, anywhere, the first write is accepted."""
    commit(repo, {"b.md": HOME})
    passes(repo, "baseline", "--write")
    assert baseline(repo)["raises"] == []


def test_raise_refused_then_recorded(repo: Path) -> None:
    """A total increase is refused; --allow-raise records the reason, date and increase."""
    commit(repo, {"b.md": HOME})
    passes(repo, "baseline", "--write")
    before = (repo / "tools" / "publish_scrub_baseline.json").read_bytes()
    commit(repo, {"c.md": HOME})
    assert "REFUSE home_path total 1 -> 2" in fails(repo, "baseline", "--write")
    assert (repo / "tools" / "publish_scrub_baseline.json").read_bytes() == before
    assert run(repo, "baseline", "--write", "--allow-raise", "  ").returncode == 2
    passes(repo, "baseline", "--write", "--allow-raise", "new proof logs")
    [record] = baseline(repo)["raises"]
    assert record["reason"] == "new proof logs"
    assert record["increase"] == {"home_path": 1}
    assert len(record["date"]) == 10


def test_deleting_the_baseline_does_not_reset_the_ratchet(repo: Path) -> None:
    """A removed baseline file is compared with the committed one."""
    commit(repo, {"b.md": HOME})
    passes(repo, "baseline", "--write")
    git(repo, "add", "tools/publish_scrub_baseline.json")
    git(repo, "commit", "-qm", "baseline")
    (repo / "tools" / "publish_scrub_baseline.json").unlink()
    commit(repo, {"c.md": HOME})
    fails(repo, "baseline", "--write")


def test_baseline_is_stable_and_sorted(repo: Path) -> None:
    """Two writes give identical bytes, with sorted file keys."""
    commit(repo, {"z.md": HOME, "b.md": EMAIL})
    passes(repo, "baseline", "--write")
    path = repo / "tools" / "publish_scrub_baseline.json"
    first = path.read_bytes()
    passes(repo, "baseline", "--write")
    assert path.read_bytes() == first
    assert list(baseline(repo)["files"]) == ["b.md", "z.md"]


BASELINE_NAME = "tools/publish_scrub_baseline.json"


@pytest.fixture
def ratcheted(repo: Path) -> Path:
    """A repository with one grandfathered hit and a committed baseline."""
    commit(repo, {"b.md": HOME})
    passes(repo, "baseline", "--write")
    git(repo, "add", BASELINE_NAME)
    git(repo, "commit", "-qm", "baseline")
    return repo


def hand_raise(repo: Path, *entries: object) -> str:
    """Add ``c.md`` with one hit, raise the baseline by hand and return the new file text."""
    write(repo, "c.md", HOME)
    git(repo, "add", "c.md")
    data = baseline(repo)
    data["files"]["c.md"] = {"home_path": 1}
    data["totals"]["home_path"] += 1
    data["raises"] += entries
    text = json.dumps(data)
    write(repo, BASELINE_NAME, text)
    return text


def entry(reason: str = "proof log", count: int = 1, category: str = "home_path") -> dict:
    """A ``raises`` entry."""
    return {"date": "2099-01-01", "reason": reason, "increase": {category: count}}


@pytest.mark.parametrize(
    "entries",
    [
        (),
        (entry(reason="  "),),
        (entry(count=0),),
        (entry(category="email"),),
        ({"reason": "no increase"},),
        ("text",),
    ],
)
def test_hand_raise_without_a_matching_entry_fails_everywhere(
    ratcheted: Path, entries: tuple[object, ...]
) -> None:
    """A raise by editing the file fails check, --range and --pre-push."""
    old = git(ratcheted, "rev-parse", "HEAD")
    text = hand_raise(ratcheted, *entries)
    wanted = f"FAIL {BASELINE_NAME} unrecorded_raise:home_path 1 (recorded 0)"
    assert wanted in fails(ratcheted)
    new = commit(ratcheted, {BASELINE_NAME: text})
    assert wanted in fails(ratcheted, "--range", f"{old}..{new}")
    assert wanted in fails(ratcheted, "--pre-push", stdin=push_line(new, old))


def test_hand_raise_with_an_entry_passes_everywhere(ratcheted: Path) -> None:
    """The same edit with a reasoned entry covering the rise passes all three."""
    old = git(ratcheted, "rev-parse", "HEAD")
    text = hand_raise(ratcheted, entry())
    passes(ratcheted)
    new = commit(ratcheted, {BASELINE_NAME: text})
    passes(ratcheted, "--range", f"{old}..{new}")
    passes(ratcheted, "--pre-push", stdin=push_line(new, old))


def test_an_old_entry_does_not_cover_a_new_raise(ratcheted: Path) -> None:
    """The entry must be added by the commit that raises."""
    data = baseline(ratcheted)
    data["raises"] = [entry()]
    commit(ratcheted, {BASELINE_NAME: json.dumps(data)})
    hand_raise(ratcheted)
    assert "unrecorded_raise:home_path" in fails(ratcheted)
    hand_raise(ratcheted, entry())
    passes(ratcheted)


def test_a_raise_beyond_the_recorded_amount_fails(ratcheted: Path) -> None:
    """The entry's increase must cover the whole rise."""
    data = baseline(ratcheted)
    data["files"]["b.md"]["home_path"] = 9
    data["raises"] = [entry(count=2)]
    write(ratcheted, BASELINE_NAME, json.dumps(data))
    assert "unrecorded_raise:home_path 8 (recorded 2)" in fails(ratcheted)


def test_a_deleted_then_raised_baseline_still_fails(ratcheted: Path) -> None:
    """Deleting the file in one commit does not make the next one a first baseline."""
    old = git(ratcheted, "rev-parse", "HEAD")
    text = (ratcheted / BASELINE_NAME).read_text(encoding="utf-8")
    git(ratcheted, "rm", "-q", BASELINE_NAME)
    git(ratcheted, "commit", "-qm", "remove")
    data = json.loads(text)
    data["files"]["c.md"] = {"home_path": 1}
    write(ratcheted, "c.md", HOME)
    git(ratcheted, "add", "c.md")
    write(ratcheted, BASELINE_NAME, json.dumps(data))
    assert "unrecorded_raise:home_path" in fails(ratcheted)
    new = commit(ratcheted, {BASELINE_NAME: json.dumps(data)})
    out = fails(ratcheted, "--range", f"{old}..{new}")
    assert f"unrecorded_raise:home_path 1 (recorded 0) in {new[:12]}" in out


def test_a_moved_hit_needs_a_recorded_reason(ratcheted: Path) -> None:
    """--write keeps its totals rule and says so; --allow-raise then records the move."""
    old = git(ratcheted, "rev-parse", "HEAD")
    git(ratcheted, "mv", "b.md", "moved.md")
    assert "note: a file count rose" in passes(ratcheted, "baseline", "--write")
    assert "unrecorded_raise:home_path" in fails(ratcheted)
    out = passes(ratcheted, "baseline", "--write", "--allow-raise", "renamed")
    assert "a file count rose" not in out
    passes(ratcheted)
    [record] = baseline(ratcheted)["raises"]
    assert record["increase"] == {"home_path": 1}
    git(ratcheted, "add", BASELINE_NAME)
    git(ratcheted, "commit", "-qm", "move")
    passes(ratcheted, "--range", f"{old}..HEAD")


def test_merging_a_recorded_raise_passes(ratcheted: Path) -> None:
    """A merge that brings in the other side's counts and entries adds no new raise."""
    old = git(ratcheted, "rev-parse", "HEAD")
    git(ratcheted, "checkout", "-qb", "side")
    commit(ratcheted, {"side.md": "s\n"})
    git(ratcheted, "checkout", "-q", "main")
    text = hand_raise(ratcheted, entry())
    commit(ratcheted, {BASELINE_NAME: text})
    git(ratcheted, "checkout", "-q", "side")
    git(ratcheted, "merge", "-q", "--no-ff", "-m", "merge", "main")
    passes(ratcheted)
    passes(ratcheted, "--range", f"{old}..HEAD")


def test_malformed_baseline_is_an_error(repo: Path) -> None:
    """An unreadable baseline exits 2 instead of passing."""
    write(repo, "tools/publish_scrub_baseline.json", "{not json")
    assert run(repo).returncode == 2


def test_range_checks_only_changed_files(repo: Path) -> None:
    """--range ignores a dirty file outside the range and finds one inside it."""
    old = commit(repo, {"dirty.md": HOME})
    new = commit(repo, {"ok.md": "fine\n"})
    fails(repo)
    passes(repo, "--range", f"{old}..{new}")
    assert "FAIL dirty.md home_path 1" in fails(repo, "--range", f"{old}~1..{new}")


def test_range_reads_commits_not_the_work_tree(repo: Path) -> None:
    """Range content comes from git objects."""
    old = git(repo, "rev-parse", "HEAD")
    new = commit(repo, {"b.md": QUEUE})
    write(repo, "b.md", "cleaned but not committed\n")
    assert "queue_id 1" in fails(repo, "--range", f"{old}..{new}")


def test_range_finds_a_value_removed_by_a_later_commit(repo: Path) -> None:
    """A secret added and then removed still reaches the remote, so it fails."""
    old = git(repo, "rev-parse", "HEAD")
    bad = commit(repo, {"b.md": GITHUB})
    new = commit(repo, {"b.md": "removed\n"})
    passes(repo)
    out = fails(repo, "--range", f"{old}..{new}")
    assert f"FAIL b.md secret 1 (baseline 0) in {bad[:12]}" in out


def test_range_accepts_a_raise_recorded_later(repo: Path) -> None:
    """A match added before the commit that records the raise passes once the tip lists it."""
    passes(repo, "baseline", "--write")
    git(repo, "add", "tools/publish_scrub_baseline.json")
    git(repo, "commit", "-qm", "baseline")
    old = git(repo, "rev-parse", "HEAD")
    added = commit(repo, {"b.md": HOME})
    assert "b.md home_path 1" in fails(repo, "--range", f"{old}..{added}")
    passes(repo, "baseline", "--write", "--allow-raise", "proof log")
    git(repo, "add", "tools/publish_scrub_baseline.json")
    git(repo, "commit", "-qm", "raise")
    passes(repo, "--range", f"{old}..HEAD")


def test_range_uses_each_commits_own_baseline(repo: Path) -> None:
    """A commit may use the baseline it carries, even if a later one lowers it."""
    commit(repo, {"b.md": HOME})
    passes(repo, "baseline", "--write")
    git(repo, "add", "tools/publish_scrub_baseline.json")
    git(repo, "commit", "-qm", "baseline")
    old = git(repo, "rev-parse", "HEAD")
    commit(repo, {"b.md": f"edited {HOME}\n"})
    commit(repo, {"b.md": "scrubbed\n"})
    passes(repo, "baseline", "--write")
    new = commit(repo, {"tools/publish_scrub_baseline.json": json.dumps(baseline(repo))})
    passes(repo, "--range", f"{old}..{new}")


def test_range_covers_merge_commits(repo: Path) -> None:
    """Content introduced by the merge commit itself is checked."""
    old = git(repo, "rev-parse", "HEAD")
    git(repo, "checkout", "-qb", "side")
    commit(repo, {"side.md": "s\n"})
    git(repo, "checkout", "-q", "main")
    commit(repo, {"main.md": "m\n"})
    git(repo, "merge", "-q", "--no-ff", "--no-commit", "side")
    write(repo, "evil.md", RIG)
    git(repo, "add", "evil.md")
    git(repo, "commit", "-qm", "merge")
    assert "FAIL evil.md rig_address 1" in fails(repo, "--range", f"{old}..HEAD")


@pytest.mark.parametrize("spec", ["HEAD", "..HEAD", "HEAD..", "a...b", "nope..HEAD"])
def test_bad_range_is_an_error(repo: Path, spec: str) -> None:
    """A malformed or unknown range exits 2."""
    assert run(repo, "--range", spec).returncode == 2


def push_line(local: str, remote: str, ref: str = "refs/heads/main") -> str:
    """One line of git's pre-push stdin."""
    return f"{ref} {local} {ref} {remote}\n"


def test_pre_push_existing_branch(repo: Path) -> None:
    """Only the commits the remote does not have are checked."""
    old = commit(repo, {"old.md": HOME})
    new = commit(repo, {"new.md": "fine\n"})
    passes(repo, "--pre-push", stdin=push_line(new, old))
    bad = commit(repo, {"bad.md": EMAIL})
    assert "FAIL bad.md email 1" in fails(repo, "--pre-push", stdin=push_line(bad, new))


def test_pre_push_new_branch_uses_origin_main(repo: Path) -> None:
    """A new branch is checked from its merge base with origin/main."""
    base = commit(repo, {"old.md": HOME})
    git(repo, "update-ref", "refs/remotes/origin/main", base)
    good = commit(repo, {"new.md": "fine\n"})
    passes(repo, "--pre-push", stdin=push_line(good, ZERO, "refs/heads/topic"))
    bad = commit(repo, {"bad.md": QUEUE})
    out = fails(repo, "--pre-push", stdin=push_line(bad, ZERO, "refs/heads/topic"))
    assert "bad.md" in out and "old.md" not in out


def test_pre_push_without_origin_main_checks_all_history(repo: Path) -> None:
    """With no origin/main, a new branch's whole history is checked."""
    commit(repo, {"old.md": HOME})
    tip = commit(repo, {"new.md": "fine\n"})
    assert "old.md" in fails(repo, "--pre-push", stdin=push_line(tip, ZERO))


def test_pre_push_unknown_remote_sha_falls_back(repo: Path) -> None:
    """A remote sha this clone does not have falls back to origin/main."""
    base = git(repo, "rev-parse", "HEAD")
    git(repo, "update-ref", "refs/remotes/origin/main", base)
    bad = commit(repo, {"bad.md": HOME})
    assert "bad.md" in fails(repo, "--pre-push", stdin=push_line(bad, "1" * 40))


def test_pre_push_deletion_annotated_tag_and_many_lines(repo: Path) -> None:
    """Deletions are skipped, tags are peeled and every line is checked."""
    base = git(repo, "rev-parse", "HEAD")
    git(repo, "update-ref", "refs/remotes/origin/main", base)
    deletion = f"(delete) {ZERO} refs/heads/gone {base}\n"
    passes(repo, "--pre-push", stdin=deletion)
    passes(repo, "--pre-push", stdin="")
    bad = commit(repo, {"bad.md": HOME})
    git(repo, "tag", "-a", "v1", "-m", "release", bad)
    tag = git(repo, "rev-parse", "refs/tags/v1")
    lines = deletion + push_line(base, base) + push_line(tag, ZERO, "refs/tags/v1")
    assert "bad.md" in fails(repo, "--pre-push", stdin=lines)


@pytest.mark.parametrize("line", ["only three fields\n", f"a {'2' * 40} b {ZERO}\n"])
def test_pre_push_fails_closed(repo: Path, line: str) -> None:
    """A line that cannot be parsed or resolved blocks the push."""
    assert run(repo, "--pre-push", stdin=line).returncode == 2


def test_export_replaces_every_match(repo: Path, tmp_path: Path) -> None:
    """The copy holds placeholders only, passes the gate and prints counts only."""
    source = write(
        tmp_path,
        "source.md",
        f"{HOME}\n{TILDE}\n{RIG} {KERNEL}\n`{QUEUE}`\n{PLANNING}\n{EMAIL}\nkeep me\n",
    )
    out = passes(repo, "export", str(source), "docs/design/out.md")
    text = (repo / "docs" / "design" / "out.md").read_text(encoding="utf-8")
    assert text == (
        "`<home>`/work/x.txt\n`<home>`/.cache/zzplantdir\n`<seat>` `<seat>`\n`<queue-item>`\n"
        "`<planning>`\n`<email>`\nkeep me\n"
    )
    assert not any(value in text for value in PLANTED)
    assert "rig_address 2" in out and "docs/design" not in out
    git(repo, "add", "docs/design/out.md")
    passes(repo)


def test_export_puts_every_bare_placeholder_in_a_code_span(repo: Path, tmp_path: Path) -> None:
    """GitHub drops a bare ``<seat>`` as a tag: bare ones are wrapped, code ones left alone.

    A placeholder already in an inline span or a fenced block is not wrapped a second time, and
    a source's own bare placeholder is wrapped like one the scrub made.
    """
    source = write(
        tmp_path,
        "source.md",
        f"bare <seat> and <queue-item> and {HOME}\n"
        f"span `at <home>` and `` <planning> `` then <seat>\n"
        f"```\nfenced <seat> {RIG}\n```\n"
        f"after fence <home>\n",
    )
    passes(repo, "export", str(source), "docs/design/out.md")
    text = (repo / "docs" / "design" / "out.md").read_text(encoding="utf-8")
    assert text == (
        "bare `<seat>` and `<queue-item>` and `<home>`/work/x.txt\n"
        "span `at <home>` and `` <planning> `` then `<seat>`\n"
        "```\nfenced <seat> <seat>\n```\n"
        "after fence `<home>`\n"
    )


@pytest.mark.parametrize("secret", SECRETS)
def test_export_refuses_a_secret(repo: Path, tmp_path: Path, secret: str) -> None:
    """A secret stops the export and nothing is written."""
    source = write(tmp_path, "source.md", f"{HOME} {secret}\n")
    assert "secret 1" in fails(repo, "export", str(source), "out.md")
    assert not (repo / "out.md").exists()


@pytest.mark.parametrize(
    ("source", "dest", "category"),
    [
        ("paper.pdf", "out.md", "pdf"),
        ("source.md", "out.pdf", "pdf"),
        ("nMap/source.md", "out.md", "nmap_file"),
        ("source.md", "Eta_Scripts/out.md", "nmap_file"),
    ],
)
def test_export_refuses_blocked_paths(
    repo: Path, tmp_path: Path, source: str, dest: str, category: str
) -> None:
    """A blocked source or destination name stops the export."""
    path = write(tmp_path / "in", source, "text\n")
    assert f"{category} 1" in fails(repo, "export", str(path), dest)
    assert not (repo / dest).exists()


def test_export_refuses_binary_missing_and_same_file(repo: Path, tmp_path: Path) -> None:
    """Binary, absent and in-place sources exit 2."""
    binary = write(tmp_path, "blob.bin", b"\x00\x01")
    assert run(repo, "export", str(binary), "out.bin").returncode == 2
    assert run(repo, "export", str(tmp_path / "none"), "out.md").returncode == 2
    assert run(repo, "export", "a.txt", "a.txt").returncode == 2
    assert (repo / "a.txt").read_text(encoding="utf-8") == "clean\n"


def install(repo: Path) -> subprocess.CompletedProcess[str]:
    """Run the installer inside a synthetic repo."""
    return subprocess.run(
        ["bash", str(repo / "tools" / "install_publish_hook.sh")],
        cwd=repo,
        env=clean_env(),
        capture_output=True,
        text=True,
    )


@pytest.fixture
def hooked(repo: Path) -> Path:
    """The synthetic repo with the installer, the HACF hook source and that hook installed."""
    commit(
        repo,
        {
            "tools/install_publish_hook.sh": INSTALLER.read_bytes(),
            ".agents/scripts/pre-push": HACF_HOOK.read_bytes(),
        },
    )
    target = repo / ".git" / "hooks" / "pre-push"
    shutil.copy(HACF_HOOK, target)
    target.chmod(0o755)
    return repo


def push(repo: Path, line: str) -> subprocess.CompletedProcess[str]:
    """Run the installed pre-push hook as git would."""
    return subprocess.run(
        [str(repo / ".git" / "hooks" / "pre-push"), "origin", "url"],
        cwd=repo,
        env=clean_env(),
        input=line,
        capture_output=True,
        text=True,
    )


def test_installer_chains_and_is_idempotent(hooked: Path) -> None:
    """The HACF hook is kept and runs first, then the gate; a second run changes nothing."""
    hooks = hooked / ".git" / "hooks"
    first = install(hooked)
    assert first.returncode == 0, first.stdout + first.stderr
    assert (hooks / "pre-push.hacf").read_bytes() == HACF_HOOK.read_bytes()
    wrapper = (hooks / "pre-push").read_bytes()
    second = install(hooked)
    assert second.returncode == 0 and "already installed" in second.stdout
    assert (hooks / "pre-push").read_bytes() == wrapper
    assert (hooks / "pre-push.hacf").read_bytes() == HACF_HOOK.read_bytes()

    base = git(hooked, "rev-parse", "HEAD")
    good = commit(hooked, {"good.md": "fine\n"})
    assert push(hooked, push_line(good, base)).returncode == 0
    bad = commit(hooked, {"bad.md": HOME})
    blocked = push(hooked, push_line(bad, good))
    assert blocked.returncode == 1 and "bad.md" in blocked.stdout
    assert_silent(blocked)
    research = push(hooked, push_line(good, ZERO, "refs/heads/research/x"))
    assert research.returncode == 1 and "PUSH BLOCKED" in research.stdout


def test_installed_hook_fails_closed_without_the_tool(hooked: Path) -> None:
    """A checkout without the gate cannot push."""
    assert install(hooked).returncode == 0
    (hooked / "tools" / "publish_scrub.py").unlink()
    head = git(hooked, "rev-parse", "HEAD")
    done = push(hooked, push_line(head, head))
    assert done.returncode != 0 and "missing" in done.stderr


@pytest.mark.parametrize("content", [None, "#!/bin/sh\necho custom\n"])
def test_installer_refuses_other_hooks(hooked: Path, content: str | None) -> None:
    """A missing or unknown hook is left alone and the manual line is printed."""
    target = hooked / ".git" / "hooks" / "pre-push"
    if content is None:
        target.unlink()
    else:
        target.write_text(content, encoding="utf-8")
    done = install(hooked)
    assert done.returncode == 1
    assert "publish_scrub.py --pre-push" in done.stdout
    assert (target.read_text(encoding="utf-8") if target.exists() else None) == content
    assert not (target.parent / "pre-push.hacf").exists()
