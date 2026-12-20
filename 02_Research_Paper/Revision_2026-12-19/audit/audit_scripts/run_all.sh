#!/usr/bin/env bash
# Re-run the revision audit from stored outputs (no model refits). Run from anywhere:
#   bash run_all.sh <work_dir>
# work_dir receives intermediate parquet files (git-ignored size; use a temp folder).
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
EXP="$HERE/../../../../04_Experiments_and_Data"
OUT="$HERE/../audit_outputs"
W="${1:-$HERE/_work}"; mkdir -p "$W" "$OUT"
cd "$EXP"
PY=.venv/Scripts/python
$PY "$HERE/build_scored.py" "$W" > "$OUT/00_build_scored.log" 2>&1
for n in 1 2 3 4 5 6 7 8 9 10 11 12; do
  $PY "$HERE/check$n.py" "$W" > "$OUT/check$n.log" 2>&1 || echo "check$n failed" >> "$OUT/errors.log"
done
