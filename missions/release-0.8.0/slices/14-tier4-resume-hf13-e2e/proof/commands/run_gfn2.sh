#!/usr/bin/env bash
# One GFN2 engine command of slice 14 under the lead ruling (memory cap 3G, no swap).
# $1: run name (names the .time file); $2: pytest node id.
run="$1"
node="$2"
logs=/home/tjmustard/.cache/eta-rxncat-tmp/exec14-logs
exec env -C /home/tjmustard/PROJECTS/eta-rxncat \
  -u OPENBLAS_NUM_THREADS -u OMP_NUM_THREADS -u MKL_NUM_THREADS \
  TMPDIR=/home/tjmustard/.cache/eta-rxncat-tmp \
  ETA_RXNCAT_XTB=/home/tjmustard/.local/share/eta-rxncat/xtb/6.8.0/stage/bin/xtb \
  ETA_RXNCAT_ACCEPTANCE=1 \
  ETA_RXNCAT_V080_STATE=/home/tjmustard/.cache/eta-rxncat-tmp/exec14-state \
  PYTHONFAULTHANDLER=1 \
  systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0 --quiet \
  timeout 3600 /usr/bin/time -v -o "$logs/$run.time" \
  .venv-accept-uma/bin/python -B -m pytest "$node" -m e2e -p no:cacheprovider -s
