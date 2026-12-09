#!/usr/bin/env bash
# Usage: run_cooja.sh <regime> <seed> <minutes> <outdir>
# Headless Cooja run (--no-gui) with an explicit simulation seed.
# Each run gets a private firmware copy (safe to run several in parallel) and Cooja is
# started from its jar with the Gradle-provisioned JDK 25 (no Gradle lock contention).
set -euo pipefail
WS=$(cd "$(dirname "$0")/.." && pwd); CONTIKI=$WS/repos/contiki-ng; COOJA=$CONTIKI/tools/cooja
JAVA=${COOJA_JAVA:-$(ls -d $HOME/.gradle/jdks/eclipse_adoptium-25-*/ | head -1)bin/java}
REGIME=$1; SEED=$2; MIN=$3; OUT=$(mkdir -p "$4" && cd "$4" && pwd)
FW=$OUT/fw; mkdir -p "$FW"
cp "$WS"/experiments/${EXP:-pilot_12n}/contiki/{node-root.c,node-sender.c,project-conf.h} "$FW"/
sed "s#^CONTIKI = .*#CONTIKI = $CONTIKI#" "$WS/experiments/${EXP:-pilot_12n}/contiki/Makefile" > "$FW/Makefile"
CSC=$OUT/pilot_${REGIME}.csc
sed "s/TIMEOUT([0-9]*,/TIMEOUT($((MIN*60*1000)),/" "$WS/experiments/${EXP:-pilot_12n}/cooja/pilot_${REGIME}.csc" \
  | sed "s#\[CONFIG_DIR\]/../contiki#$FW#g" > "$CSC"
cd "$OUT"
START=$(date +%s.%N)
"$JAVA" -Xms256M -Xmx1536M --enable-native-access=ALL-UNNAMED -jar "$COOJA/build/libs/cooja.jar" \
  --no-gui --cooja="$COOJA" --contiki="$CONTIKI" --logdir="$OUT" --random-seed="$SEED" "$CSC" \
  > run.stdout 2> run.stderr && RC=0 || RC=$?
END=$(date +%s.%N)
rm -rf "$FW/build"
echo "exit_code=$RC wallclock_s=$(echo "$END - $START" | bc)" | tee wallclock.txt
exit $RC
