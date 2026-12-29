#!/usr/bin/env bash
# Run a tsch-bench testbed campaign inside one running FIT IoT-LAB experiment.  [PROPOSED]
#
# Run it on the site's SSH frontend (e.g. ssh <login>@grenoble.iot-lab.info), from a copy of
# benchmark/testbed/iotlab/ that holds firmware/ (built by build_iotlab.py):
#
#   ./run_campaign.sh <exp_id> <site> <root_node> <sender_nodes> <runs.txt> [run_s]
#   ./run_campaign.sh 123456 grenoble 100 101-115 runs.txt 1800
#
# <root_node> and <sender_nodes> are M3 node numbers on that site (iotlab node-list syntax, e.g. 101-115 or
# 101+103+105). runs.txt has one run per line: "<scenario> <submission> <profile> <rep>". For each run the
# script flashes the root and sender firmware, starts serial_aggregator on the 16 nodes, resets all of them at
# once (t = 0 of the run), records run_s seconds of serial output, and stores
#   logs/<scenario>/<submission>/<profile>/rep_<rep>/{serial.log,meta.json}
# A run whose flash or reset fails is marked failed in meta.json and the campaign goes on.
#
# Start it right after `iotlab-experiment submit`, without `iotlab-experiment wait` in front: the script itself
# waits until the experiment is Running, with no time limit (a submission without a reservation can start hours
# later), and stops waiting only if the experiment ends first (Terminated, Error, Stopped, ...). Before each run it
# checks that the run still fits before the experiment's end (start_date + submitted duration) and, if set, before
# DEADLINE_UTC (e.g. DEADLINE_UTC=2026-12-30T08:00:00Z, to leave the nodes before the morning). Runs that do not fit
# are not started; they are listed in logs/not_run_<exp_id>.txt. A run that already has logs/.../meta.json with
# "ok": 1 (from an earlier experiment) is skipped, so the same list can be given again to the next experiment.
#   OVERHEAD_S  per-run time besides run_s (flash, aggregator start, reset), default 240
#   POLL_S      seconds between state checks while waiting, default 60
set -u
EXP=$1 SITE=$2 ROOT=$3 SENDERS=$4 RUNS=$5 RUN_S=${6:-1800}
OVERHEAD_S=${OVERHEAD_S:-240} POLL_S=${POLL_S:-60} DEADLINE_UTC=${DEADLINE_UTC:-}
HERE=$(cd "$(dirname "$0")" && pwd)
ALL="$SITE,m3,$ROOT+$SENDERS"
log() { echo "$(date -u +%FT%TZ) $*"; }

# exp_info: prints "<state> <end_epoch>" for $EXP; end_epoch = start_date + submitted_duration (0 if not started)
exp_info() {
  { iotlab-experiment get -i "$EXP" -p 2>/dev/null < /dev/null || true
    echo; echo "#LIST"; iotlab-experiment get -l 2>/dev/null < /dev/null || true; } | EXP="$EXP" python3 -c '
import json, os, sys, datetime
own, _, lst = sys.stdin.read().partition("#LIST")
d = {}
try:
    d = json.loads(own)                       # get -p: the experiment itself
except Exception:
    pass
if "state" not in d:                          # fallback: get -l, the entry with our id
    try:
        d = next((x for x in json.loads(lst).get("items", []) if str(x.get("id")) == os.environ["EXP"]), {})
    except Exception:
        d = {}
state = d.get("state", "UNKNOWN")
start = d.get("start_date") or ""
end = 0
if start and not start.startswith("1970"):
    t = datetime.datetime.strptime(start.replace("Z", ""), "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc)
    end = int(t.timestamp()) + 60 * int(d.get("submitted_duration", 0))
print(state, end)'
}

log "campaign: experiment $EXP, runs from $RUNS, run_s $RUN_S, overhead $OVERHEAD_S s${DEADLINE_UTC:+, deadline $DEADLINE_UTC}"
while :; do
  read -r STATE END_EPOCH < <(exp_info)
  case "$STATE" in
    Running) break ;;
    Terminated|Error|Stopped|toError|Finishing|Canceled) log "experiment $EXP is $STATE before it ran: nothing done"; exit 2 ;;
    *) log "waiting: experiment $EXP is $STATE"; sleep "$POLL_S" ;;   # UNKNOWN: state not readable yet, keep trying
  esac
done
DEADLINE_EPOCH=0
if [ -n "$DEADLINE_UTC" ]; then
  DEADLINE_EPOCH=$(python3 -c 'import sys,datetime; print(int(datetime.datetime.strptime(sys.argv[1].replace("Z",""), "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc).timestamp()))' "$DEADLINE_UTC")
fi
STOP_EPOCH=$END_EPOCH
if [ "$DEADLINE_EPOCH" -gt 0 ] && { [ "$STOP_EPOCH" -eq 0 ] || [ "$DEADLINE_EPOCH" -lt "$STOP_EPOCH" ]; }; then STOP_EPOCH=$DEADLINE_EPOCH; fi
log "experiment $EXP is Running; runs must end by $(date -u -d @"$STOP_EPOCH" +%FT%TZ 2>/dev/null || echo "$STOP_EPOCH")"
mkdir -p "$HERE/logs"
NOT_RUN="$HERE/logs/not_run_$EXP.txt"
: > "$NOT_RUN"
n_done=0 n_skip=0
while read -r SC SUB PR REP <&3; do
  [ -z "${SC:-}" ] && continue
  case "$SC" in \#*) continue;; esac
  if grep -q '"ok": 1' "$HERE/logs/$SC/$SUB/$PR/rep_$REP/meta.json" 2>/dev/null; then
    log "already done, skipped: $SC $SUB $PR rep $REP"
    continue
  fi
  NOW=$(date +%s)
  if [ "$STOP_EPOCH" -gt 0 ] && [ $((NOW + RUN_S + OVERHEAD_S)) -gt "$STOP_EPOCH" ]; then
    echo "$SC $SUB $PR $REP" >> "$NOT_RUN"; n_skip=$((n_skip+1))
    log "not run (does not fit before $(date -u -d @"$STOP_EPOCH" +%TZ 2>/dev/null)): $SC $SUB $PR rep $REP"
    continue
  fi
  read -r STATE _ < <(exp_info)
  if [ "$STATE" != "Running" ] && [ "$STATE" != "UNKNOWN" ]; then
    echo "$SC $SUB $PR $REP" >> "$NOT_RUN"; n_skip=$((n_skip+1))
    log "not run (experiment is $STATE): $SC $SUB $PR rep $REP"
    continue
  fi
  FW="$HERE/firmware/$SC/$SUB/$PR"
  OUT="$HERE/logs/$SC/$SUB/$PR/rep_$REP"
  mkdir -p "$OUT"
  log "run $SC $SUB $PR rep $REP"
  ok=1
  iotlab-node -i "$EXP" --flash "$FW/node-root.elf" -l "$SITE,m3,$ROOT" > "$OUT/flash_root.json" || ok=0
  iotlab-node -i "$EXP" --flash "$FW/node-sender.elf" -l "$SITE,m3,$SENDERS" > "$OUT/flash_senders.json" || ok=0
  # flashing boots the new firmware at once; the reset below restarts all 16 nodes together once the
  # aggregator is connected, so every boot line ("Node ID: ...") is captured and t = 0 is common
  # serial_aggregator stops as soon as its stdin closes (as under nohup), so feed it an open pipe for the run.
  # (Process substitution, so that `wait` below waits for the aggregator only, not for the sleep.)
  serial_aggregator -i "$EXP" -l "$ALL" < <(sleep $((RUN_S+120))) > "$OUT/serial.log" 2> "$OUT/aggregator.err" &
  AGG=$!
  sleep 5
  T0=$(date +%s.%N)
  iotlab-node -i "$EXP" --reset -l "$ALL" > "$OUT/reset.json" || ok=0
  sleep "$RUN_S"
  kill "$AGG"; wait "$AGG" 2>/dev/null
  cat > "$OUT/meta.json" <<JSON
{"exp_id": $EXP, "site": "$SITE", "root": "m3-$ROOT", "senders": "$SENDERS", "scenario": "$SC",
 "submission": "$SUB", "profile": "$PR", "rep": $REP, "t0_epoch": $T0, "run_s": $RUN_S, "ok": $ok,
 "firmware": $(cat "$FW/build_info.json")}
JSON
  n_done=$((n_done+1))
done 3< "$RUNS"
log "campaign done: $n_done runs started, $n_skip not run (listed in $NOT_RUN)"
