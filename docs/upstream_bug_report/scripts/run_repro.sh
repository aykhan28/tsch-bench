#!/usr/bin/env bash
# run_repro.sh <outdir> [overlay_dir] [REPRO_FAST] [seed]
# Copies the reproducer into a private dir (+ optional overlay .c files that shadow Contiki-NG module
# files via the project-dir-first VPATH), runs headless Cooja, prints the REPRO summary.
set -uo pipefail
WS=$(cd "$(dirname "$0")/../../.." && pwd); CONTIKI=${CONTIKI:-$WS/repos/contiki-ng}; COOJA=$CONTIKI/tools/cooja
JAVA=$(ls -d $HOME/.gradle/jdks/eclipse_adoptium-25-*/ | head -1)bin/java
OUT=$1; OVL=${2:-}; FAST=${3:-1}; SEED=${4:-123456}
rm -rf "$OUT"; mkdir -p "$OUT/fw"; cp $WS/docs/upstream_bug_report/reproducer/{Makefile,project-conf.h,udp-client.c,udp-server.c,orchestra-rpl-ns-repro.csc} "$OUT/fw/"
[ -n "$OVL" ] && cp "$OVL"/*.c "$OUT/fw/"
sed -i "s#^CONTIKI ?= .*#CONTIKI = $CONTIKI#; s#^REPRO_FAST ?= .*#REPRO_FAST ?= $FAST#" "$OUT/fw/Makefile"
cd "$OUT"
S=$(date +%s)
"$JAVA" -Xms256M -Xmx1024M --enable-native-access=ALL-UNNAMED -jar "$COOJA/build/libs/cooja.jar" --no-gui \
  --cooja="$COOJA" --contiki="$CONTIKI" --logdir="$OUT" --random-seed="$SEED" "$OUT/fw/orchestra-rpl-ns-repro.csc" > run.stdout 2> run.stderr
RC=$?
echo "exit_code=$RC wallclock_s=$(( $(date +%s) - S ))"
grep -h "REPRO" "$OUT"/*.testlog 2>/dev/null | tail -2
