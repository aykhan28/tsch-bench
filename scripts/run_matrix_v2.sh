#!/usr/bin/env bash
# PoC v2 matrix: {6tisch,tschsim,cooja} x {low,med,high}_load x seeds.json, 30 min each.
# Layout: experiments/pilot_v2_3sim/runs/<sim>/<regime>/seed_<n>/   + runs/manifest.tsv
set -uo pipefail
WS=$(cd "$(dirname "$0")/.." && pwd); export EXP=pilot_v2_3sim
RUNS=$WS/experiments/$EXP/runs; MIN=${MIN:-30}; P=${P:-6}
mkdir -p "$RUNS"
SEEDS=$(python3 -c "import json;print(' '.join(map(str,json.load(open('$WS/experiments/$EXP/seeds.json'))['seeds'])))")
run_one() { # sim regime seed
  local d=$RUNS/$1/$2/seed_$3
  if [ -f "$d/wallclock.txt" ] && grep -q "exit_code=0\|^wallclock_s" "$d/wallclock.txt"; then echo "skip $1 $2 $3"; return; fi
  rm -rf "$d"; "$WS/scripts/run_$1.sh" "$2" "$3" "$MIN" "$d" > /dev/null 2>&1; local rc=$?
  printf "%s\t%s\t%s\t%s\t%s\n" "$1" "$2" "$3" "$rc" "$(cat "$d/wallclock.txt" 2>/dev/null | tr '\n' ' ')" >> "$RUNS/manifest.tsv"
}
export -f run_one; export RUNS WS MIN
for sim in cooja 6tisch tschsim; do for r in low_load med_load high_load; do for s in $SEEDS; do
  echo "$sim $r $s"; done; done; done | xargs -P "$P" -L 1 bash -c 'run_one $0 $1 $2'
echo "done: $(wc -l < "$RUNS/manifest.tsv") runs; nonzero rc: $(awk -F'\t' '$4!=0' "$RUNS/manifest.tsv" | wc -l)"
