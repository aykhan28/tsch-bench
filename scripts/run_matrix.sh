#!/usr/bin/env bash
# Run the paired pilot matrix: {6tisch,cooja} x {low_load,high_load} x seeds.json, 60 min each.
# Layout: experiments/pilot_12n/runs/<sim>/<regime>/seed_<seed>/   + runs/manifest.tsv
set -uo pipefail
WS=$(cd "$(dirname "$0")/.." && pwd); RUNS=$WS/experiments/pilot_12n/runs; MIN=${MIN:-60}
P6=${P6:-3}; PC=${PC:-3}
mkdir -p "$RUNS"
SEEDS=$(python3 -c "import json;print(' '.join(map(str,json.load(open('$WS/experiments/pilot_12n/seeds.json'))['seeds'])))")
jobs6=; jobsc=
for r in low_load high_load; do for s in $SEEDS; do
  jobs6+="$r $s"$'\n'; jobsc+="$r $s"$'\n'
done; done
run_one() { # sim regime seed
  local d=$RUNS/$1/$2/seed_$3
  if [ -f "$d/wallclock.txt" ] && grep -q "exit_code=0\|^wallclock_s" "$d/wallclock.txt"; then echo "skip $1 $2 $3"; return; fi
  rm -rf "$d"; "$WS/scripts/run_$1.sh" "$2" "$3" "$MIN" "$d" > /dev/null 2>&1; local rc=$?
  printf "%s\t%s\t%s\t%s\t%s\n" "$1" "$2" "$3" "$rc" "$(cat "$d/wallclock.txt" 2>/dev/null | tr '\n' ' ')" >> "$RUNS/manifest.tsv"
}
export -f run_one; export RUNS WS MIN
printf "%s" "$jobs6" | grep . | xargs -P "$P6" -L 1 bash -c 'run_one 6tisch $0 $1' &
printf "%s" "$jobsc" | grep . | xargs -P "$PC" -L 1 bash -c 'run_one cooja $0 $1' &
wait
echo "done: $(wc -l < "$RUNS/manifest.tsv") runs"
