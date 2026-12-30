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
    "2026-12-30: DOI 10.1021/ja408437u": {
        "0028815f265e2fca680cc46c4c4b41a50d82e268737612b9e23265abee11fc8c",
        "00c5cfe60c0d85c540558962eb0f532087f87478eea8951c307214fac854155e",
        "00ed79b684cf016b949c426b632f72fea467090c0875527a0c12983cd339237e",
        "0c91c310e01ee9ce88513a80b4e25097658d1c0d2c76921b80783c0e173b1065",
        "12afa0690b7b3eac442032b35ac98b92534be93afd14bd6b09353f25fb3c8111",
        "174c23d2c794196f7d1fa5367529fe623e1529007bab76cb32b9139816e92f74",
        "188bd72c6596559255a8b30109b5cead38c5e2846107a2624e98e6c7ace51164",
        "1a30e1d7df87bf8715ddc314ba752dd928ba9a12c20f211ce39fd311a0631007",
        "1a9a46091eb269ec6b82bb9775fe94e1901a25b539cec2ab10d46aaef9bc649b",
        "1b805b0ea5e58eed1d4d4075b1306e24455ecbf5072072dcb3e4f05731c07485",
        "1c16333907053f5641413cd6f81633b116a5751b6e9fd0c14e74a60123a47fe0",
        "2687fb17dfd0927192a8c86320c7438d780129784baf0cfb5f7522c80afe4b6a",
        "287fe19517d7e72c696aabc1a67e5183a2bfa4618e59f5db0b26676e631cad03",
        "2a0b8362cdd36464c5f3f7a196927005c1cc933f3fdc6a693ae0d56ff365fd82",
        "2e01ebf600eadabad47c9b66ffe368c756506fdcad3da3cd65df5bb5af117031",
        "31d5ccdcf066024baff5d7633ee2ff62be60e0a1950bb2f61c2502aeb531a049",
        "323767e5d0edfba89588be8702e20c90c6ee187b84da398b6357fc42e2c2c492",
        "38cd1b5b2cfe8aef794a1bde98429471a88b589f6678e51dac0e19321382fd1d",
        "3ab318dcf43663af0bdb459654451ceca1cc8b91ff7d59e41728ff9752e1cbe0",
        "3bfe17f843a0d553393b8403a57f04ba20b7d64107b63fe98e0d58ff732eab64",
        "418a504e47eda5a8bc81a1fd6f4005024fd42a49ae888692e63e3b1f8b8e77d1",
        "4598ff660c7b75a682f952d004b1e3a90ae5b3d7930debc36127feaac16b4fa1",
        "45cbd77ddb14967aab9629043c90d169fba4f1b14df90ac951c17c2143dcbe8f",
        "485cb6124e10c77b66945b529ed8e373fa46544cf4132f60b85216eb8412231d",
        "50bd7126d6d57cba501a8611a545efba1ef90193fc37338f5466d4c40b30ab94",
        "530db41de7863479313ec8a27e4ac5e1678d99106627da0a72818f24d1358c1d",
        "53c0449d99a0be5b4aac20227e8ef3975119abe88ed347e4832cffbafd84963b",
        "5402730decc15bfcb5bcb327c3c9da208706f58d9fcb229b10167d5c83cad066",
        "5549ffbdc3c2fd9fc35a81340193dee54275ffe19f3363885e6d1829ea1352d8",
        "5697b52a2394e9097241fd50642685e5a6d39240e371cf042ebc7504e6aaab6f",
        "5c78a04fdc56a4137fcfcaa3775a550e94b6bc6e9bf39f7016a1b1b0bd1db4f4",
        "5d50c8d64c55f92bfa77f3f35cd490c4f56a343530718a4f8371e4e3db96a879",
        "601c82a0bd0911bce87320eb647b769e0e6482f2ad954bc97030d188f9081be8",
        "63632b544650068a9d01a0a70eec65cfaa07f65648ad4382a651cf53553efb02",
        "6379f393fcd6c8cb5f31c16f8a4675be24b420ca365ff01c6b7769a18c2e6928",
        "654c1b244c1edb03e0c4883537c56770795ef6b7b3669ee87e412aa5ceb8b49a",
        "65f778f2a81f59dc458518a77a111d46116cc8f11cbbab7cbb6b38f86584e76a",
        "66ce057e26a6e0299c2717ba363395a4c58cdb866648f242bbbc9beaf6415691",
        "677d570d68f4d51cdf2efb29474cb26751e617b811350f77bf532d4d6785a457",
        "6ab60da7434cf52bdc08431109ee2fafbd83d159a8e31d5afdbcad97ef0c548a",
        "6bf308b6846732718499d2370f355116a849a232f476c27a026dafb5ab1ea1b4",
        "6ca34567b427450be8b1c3a502e04fa5e918da7f24dcd2207ea9dbfffbfee42c",
        "6fa1178fb8eb3ef6dd2ba4376eee67261ea458b71db8e0b03e6aee867ce292dc",
        "6fe221444682cda3eddcaea9173fff5b93639d2ec763453d924fa46af7776ed1",
        "701a5131f908eff6381c00c2900ca10bedde07a53c45e160d4a90ef238598d3b",
        "720a8896728f943417dab438bb16fcccb2a399ed4bba9abf31fb0ef0fdf0bce3",
        "74d689f65f628fc421a7a847b8a6886409e1ac4320e554f69a99d0db58375126",
        "7788453dd854aa95c83e72584448d19761cca3324c5ca2d98014d7d6a28adc16",
        "78af1daad63ebc1afd7fa5db1639413c5c57df5d13d2f2ce373dbaa9bca89404",
        "79e574beaad64603f3f9462eb4ff3e312bbd4f15c5a36041bd9a02b25ecd80bb",
        "7ba677eac460c21e57a64ca714c2ec63460185d7a2c0336af8923170f5020fea",
        "7da4acb1781bd65fb563078059151d1564e906265c86d45baa6116d4b9a524e9",
        "80845cf09a1b122b22502a0072c525efcceda0bd37b18d70546e4adbf03d0add",
        "80a3888328629d3713f91fde5499961feb8523d9070147461082dc35c6b249d9",
        "8302a9020d7c8becbe16907408ce6fa4d8446f0774a3b1f1e6079f009794ebeb",
        "83954089aa505c041d1e816ec225aa39899c9a96cb1593a2e57f528243509a11",
        "85f5079f167f75b0d9d8bf8bd632ce4dbaa83d729760ba3152f4768d1438488e",
        "863dd68c77bdb16de5022e64d6d08dcee016f7130feb0acb6bd979c55049e4f7",
        "88f6d74c15810bb832faf5e8e08a15fc396d959a83e8c7b633b7997c6f1757cf",
        "8b25312f3c3b4948c4d3d4de6cdd2396516147dc5fc52ed2d94f7a259ab4e990",
        "8c43918f4aa922be5c362d45d601cbd14093917c8ae03e3801937b9c08686120",
        "92724347f15ae61feaae5b707012bf49cc6dd641e9ea294b691023a40e50218f",
        "93c6ea8e607d719a6a8824cea09f433261fc605df7380835af3dd95d87c37a66",
        "972d7b6ee3ff4462ec4a0cda1b25cf85a1fe6cce75f049b92a2bc42fae2bb7b9",
        "999007b6b6d37ac2d0f661295af5034cfe8521f57a5ee2c350352d19d6fa2511",
        "9a31abad6d955109ed93ae24f14cf5e967ec3c478df6b55a9ea3c6096db86f89",
        "9c40ee07131da952ef49526342d6f2d4afd4c37707a2e7e6c3a25b247c5c7fda",
        "9dac0186f6edd88537281fd7b046a7d348b998ce8d7c15ce2c48c08a17be5f79",
        "9fe183bd5d0593f5480145fa3c95c16fe176cd7825690c2f1ede859389097fa6",
        "b00f6a874efd2b30112e34d2cb16892923f73b756e7bdbca4a2f6583b4bf008c",
        "b02832adc5128b4c728082040b17d478fca116f75132fd8e6dbb10f24bf4d4e2",
        "b3ed5680612ac0d8fb4157312ec257bfb1ac1d854d8b6889306958d9756adf73",
        "b5aefb47e6f49cc87a7ae88583a3acd676193ccd7062308809ce914eaeff65b9",
        "b79189420619a1b8f31bf59fbe555965edfe81f1b373eb390d2fab4274a55be4",
        "b8a9ee171301efe56021013b87fa637804dc09e54062c736cfaeddae552ee55b",
        "b8ddd45121a92203db9c692789f5c7712c4e3aa6ff5ad99758ed93e6f6ee87cd",
        "bff9b685b08106f5832e8a4b2d9b225531feee1b595007dde1534bda3b9dd59d",
        "c17a91333b1daca851283c20fdbbe56939ff24516a56f1242dae78a040992183",
        "c1a8ceed856a59affa1dba9d10dcacaf8ae96c225e7a4b8b1d89b6aadebc7731",
        "c1f5b6509d8c593e864af445325b9d4e03efc30ec22581b7a71c5d2f4af2157c",
        "c2676ba088b6be9717c9e32871f0004d6d1fa0a42ed0cbee161ddc7bf37a6816",
        "c43753744532f36b0a3ac77b6797e7442a9dd0ee246c84edf76a34ea5810f267",
        "c7b9792c062bdff47125a237620b1fc4e4b81d3b0c241daf7008de00ab0e5d7a",
        "ca8706431f6e8b57662a3f65196a9ca3cba3288a4eda68308f7bc3c9699b5eec",
        "cbc74dad737882f163bc33801260f4deb7a611bc6ebc60451de2aca8995cb50c",
        "cd9d28de07012fc09bcdaeb2c25cadf8ad2e027fe045ac134c7f08e80c933976",
        "cefd994967e88fe985a445a629fb518cd2778d03adbeabd249ba6eb14b514ba4",
        "cfc1b9a617b0c1cd96db8f0beade6d964ee0e6bb20786a24771498ef3991fcf6",
        "d1034595880d1b212bd89cc4761f20a8e8cf5ba4867e40855eef90ff4e15422a",
        "d94ede660cef3456d3b9452afeba574bf88fdffdee1cc2358a4d5f9db1816f22",
        "db8390fcc9fc9212d3fd7702f40d40a86eb673bc05fe8b4589b10785a83bf812",
        "dc0715dafe2020230ba9f0490d559c9e1565eb607996fd331ad0a12272073f4a",
        "ddc8b03c3380d4e6db4ddcb5a9f96797abeea62e7a9906aec3b9f2a852e5d1b5",
        "df0bd6661fc11afda36b9c74a0a9da653922ab376d3dc185841aa185ff098f66",
        "dfd0657cc94c12d63c6dc2140a183d4767f42c56ed9fdc8e82cc2d2c9e2d8f24",
        "e197e50bc57d3d1778aab04f19b42a2263cdef86e00600ab36406a38cd52490c",
        "e25ec443a0db90e5c5401e1bf1b7112648c2483effe2ed138f0d00f0a53d1757",
        "e2ed59ef8862ac06318ba148d64cf45a9f1784d43912ad253da3318449e44c32",
        "e42ed53adaa7bc3a9fe542d88cafb632d4351c3e419e9b2b3b3b961744a7662d",
        "e52e48345d42e6523def8417eaaa3332c9916f994896a432647449a1ca5d792c",
        "e61f12a6a2a1ea3f095f2bcd55153a0469afc01518a727371eb0a5ef7958a8b2",
        "e7e6abbe2cbc5062ef7b3cb6cd2358d9ebddadfccf8784167a6a0f45ba2d9750",
        "e9a9da9ce6d41575c0f39b2d58450b8d04c6eb1ace39b3a6783155671d6d5596",
        "ea95cda74299ddf0b855babac80d29569211871e632e5621eacf7dcbc51d2b30",
        "eb5cb2b1e486525f9d7e534b7a51a4f9b40d1ed6de38dd4fb0bdabf20bbb1fbe",
        "ec319a528d3efd0d7c14fb1d018d31d57eae85e794df59761665ed4d0f684d60",
        "ec7fdade2a58b3b2312946000090fe3d7f5c92801dbfebd33d75676af19c7f35",
        "f0ad3c257ae773db9a250d4fd617a9d0d0188ca3ccfb0a72cbc095d8256c4f7b",
        "f2408075bd2204498ff946bd2be4275512fe8a39f433671ea6a37707e05bc391",
        "f28ba0b62d463d6f91f7e2dd1fb61cc62fdb2c651f0dce86cb1957eaa7cce408",
        "f4a446926deca5e2207b6bef14ddafbf2695a20266e5686321f87be3a054fa7b",
        "f85b0cd95453961f6187b8e85f0851c293808a8c90cdaac3a62cc8ea55aec655",
        "fbf6aab37a077bf5d7947ec3d753899a2b734188acd15aa60f3595a8e4f9c97c",
        "ff3eb5b5ba61ef538c5d9681af619b7ee6f746d47f71bea0de42b140f417ccab",
    },
    "2026-12-30: DOI 10.1021/ja0464746": {
        "003e4705d41424c48f9d3a2cbb8769520c2a8e6f44bc2164ea8f6b3375f8b1c9",
        "03d92e7812a5cf79aa34cd51fc2c6bfd8a7e53c9e51e5f59fba15cf6a6efb386",
        "0988c3cd15dc9c913823544e752881ebb837d08c947de30866111bcd311174cf",
        "0c481fdd3ab0c47db5dffd94dd9fbae2474ee621d84789a697caa908081bdd86",
        "0c6e30fae99e92eea5decc368056e7cdf17e4432f809d0e4813da7b3c18adc57",
        "167e01e6d885311a3119addf296f3b535a5057c9fb54df2c354ffc73b1f84f5c",
        "1dacd77864e6f2d12ee497e0ed0798a174ada28bdbaf0ad201e12d05f208646f",
        "253a3d1233fd9d0d1173565d8919a00c765f72f7cef763a22068ccf507b6795c",
        "269ffafb7204f284f7ab8b7107d19494a74da3cbca5f0fe6ee8b1e5803a35a09",
        "27070c88d4f2954690ad897907ba19a5fd2817646c4e72374d6e7504c30ef63b",
        "29faf06afd475edd52d007661ab0de79cbbd1d53c3c23fd08609b72e24d18cf4",
        "2ba3365e297e39d8b7aeb1676c8ab04d52d068b8e0998f5d92b2a27534fc8140",
        "2cd7d2049e5f22a449131957639376e5c79ec29ab8020002b5ee27bcc23c363d",
        "313436e47f90a0fdfa69b4d991b88401d9cf2f1f45bd9887216b68071c6e8b32",
        "37b8745e9a9478cefff0799588adef9aebdc791fc3e923d0a17815b6033b9d4a",
        "5ef96f6aa98e66525e85c7f1cd1f515fccb0b5458385317059b7941145eab717",
        "639e2605b0a259c9b31e6bdb79e6533f0ac0aef7a7e0af428d364fe6c349caac",
        "6c59e6b4cf7af0144ffe367a07dbf0e0101f4edb8229fa9129f0a13ad65ef3d4",
        "6eae271cbc657e64f738ff7639d827e9359fa1476a478602eec0fc6dcf72ccd7",
        "701c2d28f91f09b175e1b9694aa06e197c500ce4bb092d7a0e0439a79c83d28c",
        "723fda7f7a53e882657f074b5514c5b9e0d95b77db842325652b1564f6b2e704",
        "72777bdecf62e8c375a55134964a700cb5a5913b2da5b0ef5d809224ca5df589",
        "736fbb149a30c0f3f171802797ce8fcc9357ba3f1836f338c69014248364bcec",
        "762d8c51794bb555b8a104e4d01e085118854db95e7a06dff37ac7b26eba3876",
        "7d6cf6678e937802740b612da328c61c2b8970daddb189921255d4f5b15c81fd",
        "8409539283a881a74e85c7045e707a79d4286a53aa29f5089cc6419b2041508e",
        "87e60186daa7e522ac9879512435eac7a395e0334d374a7ce2f6ba4af94d4135",
        "8ff8a3e0ca7d61a61961b6285306f7113b0cc99b549758fee7c2cf27a2960774",
        "948f3c58bbb08f426bf56e48514d7c0dccdb0b6921a830daa74030eb4305803c",
        "a28cd4cbf7c1299bc150cff78762e34427a0f620fe6593a9303f9aabd06e10a1",
        "a45ebad71a84a45ca37b29a9ae7bf1f3e2b21567cedab61edc0d4437063b2b6f",
        "a6554a4826a317da2de74523fb26f5e373c2fe034d0a8dbe1f04f8db235c5ef7",
        "a67a13c8ce5b6d23c82b360a3b131219ffd482a5a20444a7a2860669456bce7d",
        "a872f159c8acab96df0ae2182e5e613dde96399b3bf62397c546c56159fbd084",
        "ab3fa2185de5562691cacc5b88084dc49c0385eb404feaaf50bbb9e7c018e40c",
        "ad989ac3576ea25cf345f7ddb2ab3902592bf0285694fd421c9840afe244f401",
        "b8cdca21e0a50516d3d34b2c53a231f4c001cf5c0f6bb79efa62da43dc301fdd",
        "b928a32749af7c1856c355a384d3c078679c1314b355fca68a105a8883f48a38",
        "bfd56db37105f31fd6670bcb3a275ee623c8fb5b09b3476beabcf86d172cb2f2",
        "c5a0d7307043e7b567e9a24d0965fff8d4ba233379478feb3052634a4fede2ab",
        "ce1742a95c096ba31dd174432eb3ad5d1ed84d3f1160a5060c8eacb6cfd9e0e8",
        "d8654c8696079b53314bf3f5dc1288cd891869b12c75c0f61781f54992a9a21d",
        "d96714c372f55ee49de77f1c043d0b9de4ca05ffafa0128f27887b403164f05e",
        "dd17e45b6d257216e092349ed338ee590f04a545c5f3025ac33639535ec267db",
        "e1c85604ba71b1a89752a0b24a0a6fd9599f0e1489e1f1ec42282cc958830319",
        "e51520a9996d0228ad675e07c7d30aeedc88c6bc55f6c2c0ece9310b656b28d2",
        "ec9a2fb60120daa6cc41c2755ff64379bac63fae5431fd530ecff6074d37b3cc",
        "eec6715810ceffda7f17b30fbadf150bc893ef1ecb2fa49330159961195fc563",
        "f20abd9bb83f3cdda8c1c84b021da9f8efb52f703c4c00ed4bb1ce263cd3a87b",
        "ff7daae585f790df98795bb43f72b5383eee7551f041577d43f8cbb439424156",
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
