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
set -u
EXP=$1 SITE=$2 ROOT=$3 SENDERS=$4 RUNS=$5 RUN_S=${6:-1800}
HERE=$(cd "$(dirname "$0")" && pwd)
ALL="$SITE,m3,$ROOT+$SENDERS"
while read -r SC SUB PR REP; do
  [ -z "${SC:-}" ] && continue
  case "$SC" in \#*) continue;; esac
  FW="$HERE/firmware/$SC/$SUB/$PR"
  OUT="$HERE/logs/$SC/$SUB/$PR/rep_$REP"
  mkdir -p "$OUT"
  echo "$(date -u +%FT%TZ) run $SC $SUB $PR rep $REP"
  ok=1
  iotlab-node -i "$EXP" --flash "$FW/node-root.elf" -l "$SITE,m3,$ROOT" > "$OUT/flash_root.json" || ok=0
  iotlab-node -i "$EXP" --flash "$FW/node-sender.elf" -l "$SITE,m3,$SENDERS" > "$OUT/flash_senders.json" || ok=0
  # flashing boots the new firmware at once; the reset below restarts all 16 nodes together once the
  # aggregator is connected, so every boot line ("Node ID: ...") is captured and t = 0 is common
  # serial_aggregator stops as soon as its stdin closes (as under nohup), so feed it an open pipe for the run
  sleep $((RUN_S+120)) | serial_aggregator -i "$EXP" -l "$ALL" > "$OUT/serial.log" 2> "$OUT/aggregator.err" &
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
done < "$RUNS"
