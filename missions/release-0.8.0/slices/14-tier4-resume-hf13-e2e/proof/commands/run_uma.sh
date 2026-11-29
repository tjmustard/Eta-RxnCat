#!/usr/bin/env bash
# One UMA engine command of slice 14. $1: run name (names the .time file); $2: pytest node id.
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
  timeout 3600 /usr/bin/time -v -o "$logs/$run.time" \
  .venv-accept-uma/bin/python -B -X faulthandler -m pytest "$node" -m e2e -p no:cacheprovider -s
