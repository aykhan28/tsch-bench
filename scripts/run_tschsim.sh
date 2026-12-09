#!/usr/bin/env bash
# Usage: run_tschsim.sh <regime> <seed> <minutes> <outdir>      (EXP=pilot_v2_3sim by default)
# One TSCH-Sim run (Node.js, SIMULATION_NUM_RUNS=1) with an explicit integer seed; results in <outdir>.
set -euo pipefail
WS=$(cd "$(dirname "$0")/.." && pwd); SIM=$WS/repos/tsch-sim
REGIME=$1; SEED=$2; MIN=$3; OUT=$(mkdir -p "$4" && cd "$4" && pwd)
python3 - "$WS/experiments/${EXP:-pilot_v2_3sim}/tschsim/config_$REGIME.json" "$SEED" "$MIN" "$OUT" <<'PY'
import json,sys
c=json.load(open(sys.argv[1]))
c['SIMULATION_SEED']=int(sys.argv[2]); c['SIMULATION_DURATION_SEC']=int(float(sys.argv[3])*60)
c['RESULTS_DIR']=sys.argv[4]
json.dump(c,open(sys.argv[4]+'/config_used.json','w'),indent=1)
PY
START=$(date +%s.%N)
"$SIM/tsch-sim.sh" "$OUT/config_used.json" > "$OUT/run.stdout" 2> "$OUT/run.stderr" && RC=0 || RC=$?
END=$(date +%s.%N)
echo "exit_code=$RC wallclock_s=$(echo "$END - $START" | bc)" | tee "$OUT/wallclock.txt"
exit $RC
