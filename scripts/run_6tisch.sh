#!/usr/bin/env bash
# Usage: run_6tisch.sh <regime> <seed> <minutes> <outdir>
# One 6TiSCH Simulator run with an explicit integer seed (numRuns=1 -> no fixed-seed replication trap).
set -euo pipefail
WS=$(cd "$(dirname "$0")/.." && pwd); SIM=$WS/repos/6tisch-simulator
REGIME=$1; SEED=$2; MIN=$3; OUT=$(mkdir -p "$4" && cd "$4" && pwd)
python3 - "$WS/experiments/${EXP:-pilot_12n}/6tisch/config_$REGIME.json" "$SEED" "$MIN" "$OUT/config_used.json" "$WS" <<'PY'
import json,sys
c=json.load(open(sys.argv[1])); r=c['settings']['regular']
if isinstance(r.get('conn_trace'), str): r['conn_trace']=r['conn_trace'].replace('{ws}', sys.argv[5])
r['exec_randomSeed']=int(sys.argv[2]); r['exec_minutesPerRun']=float(sys.argv[3])
json.dump(c,open(sys.argv[4],'w'),indent=2)
PY
cd "$OUT"
export PYTHONPATH=$WS/.pydeps${PYTHONPATH:+:$PYTHONPATH}
START=$(date +%s.%N)
python3 "$SIM/bin/runSim.py" --config="$OUT/config_used.json" > run.stdout 2> run.stderr
END=$(date +%s.%N)
python3 "$SIM/bin/compute_kpis.py" > kpis.stdout 2> kpis.stderr || echo "compute_kpis failed (see kpis.stderr)"
echo "wallclock_s=$(echo "$END - $START" | bc)" | tee wallclock.txt
