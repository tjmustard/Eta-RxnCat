"""A stand-in for the CREST binary (v0.10.0, slice 10); copied behind a shebang by the tests.

``--version`` prints ``FAKE_CREST_VERSION`` (3.0.2). A search appends one line to
``<script>.calls``, writes ``<script>.seen.json`` (argv, two environment variables, the stack
limit, its own resident set in KiB, the working directory and the two input files), then acts by
``FAKE_CREST_MODE``:
``ok`` (default) writes ``crest_conformers.xyz``: the file ``FAKE_CREST_OUTPUT``, else the seed
twice; ``exit`` returns 3; ``sleep`` sleeps; ``fork`` starts a sleeping child (pid in
``<script>.child``) and sleeps; ``silent`` writes nothing; ``order`` writes the seed's atoms
reversed; ``garbage`` writes an unreadable file.
"""

import json
import os
import resource
import subprocess
import sys
import time
from pathlib import Path

script = Path(sys.argv[0])
if sys.argv[1:] == ["--version"]:
    version = os.environ.get("FAKE_CREST_VERSION", "3.0.2")
    print(f"       Version {version}, Sun, 25 August 20:02:44, 08/25/2024")
    print("       commit (af7eb99) compiled by 'fake'")
    sys.exit(0)

with Path(f"{script}.calls").open("a") as calls:
    calls.write("search\n")
Path(f"{script}.seen.json").write_text(
    json.dumps(
        {
            "argv": sys.argv[1:],
            "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS"),
            "OMP_STACKSIZE": os.environ.get("OMP_STACKSIZE"),
            "stack": resource.getrlimit(resource.RLIMIT_STACK),
            "rss_kib": int(
                next(
                    line.split()[1]
                    for line in Path("/proc/self/status").read_text().splitlines()
                    if line.startswith("VmRSS:")
                )
            ),
            "cwd": os.getcwd(),
            "seed": Path("seed.xyz").read_text(),
            "cinp": Path("constr.inp").read_text(),
        }
    )
)

mode = os.environ.get("FAKE_CREST_MODE", "ok")
if mode == "exit":
    print(f"boom in {os.getcwd()}", file=sys.stderr)
    sys.exit(3)
if mode == "fork":
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    Path(f"{script}.child").write_text(str(child.pid))
    mode = "sleep"
if mode == "sleep":
    time.sleep(60)
if mode == "silent":
    sys.exit(0)

seed = Path("seed.xyz").read_text().splitlines()
atoms = seed[2:]
if mode == "order":
    atoms = list(reversed(atoms))
if mode == "garbage":
    text = "not an xyz file\n"
elif os.environ.get("FAKE_CREST_OUTPUT"):
    text = Path(os.environ["FAKE_CREST_OUTPUT"]).read_text()
else:
    frames = [[seed[0], f"  {-10.5 - k}", *atoms] for k in range(2)]
    text = "".join(line + "\n" for frame in frames for line in frame)
Path("crest_conformers.xyz").write_text(text)
