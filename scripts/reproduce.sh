#!/usr/bin/env bash
# One command to regenerate tsch-bench results and check them against the published ones.
#
#   scripts/reproduce.sh smoke            # 15 runs: tree16_v3, 5 schedulers, R1_light, first seed, 3 simulators
#   scripts/reproduce.sh tree16           # tree16_v3 matrix: 5 schedulers x 3 profiles x 10 seeds x 3 simulators (450 runs)
#   scripts/reproduce.sh generalization   # 3 extra topologies x 3 schedulers x 2 profiles x 5 seeds x 3 simulators (270 runs)
#   scripts/reproduce.sh msf              # MSF case studies (6TiSCH Simulator only, 60 runs)
#   scripts/reproduce.sh analysis         # case studies, generalization analysis, leaderboard (needs the raw runs above)
#   scripts/reproduce.sh all              # tree16 + generalization + msf + analysis
#
# Environment: OUT (default ./repro_out; /out in the Docker image), JOBS (parallel 6TiSCH/TSCH-Sim runs, default nproc),
# COOJA_JOBS (parallel Cooja runs, default nproc/2). Needs the simulators from scripts/setup_sims.sh.
# Every tier first snapshots the published results, then reruns, then writes $OUT/comparison.md
# (scripts/compare_runs.py). Raw simulator outputs go to $OUT/raw. Exit code 1 if a regenerated record differs.
set -euo pipefail
cd "$(dirname "$0")/.."
TIER=${1:-smoke}
if [ -d /out ] && [ -z "${OUT:-}" ]; then OUT=/out; fi
OUT=$(mkdir -p "${OUT:-repro_out}" && cd "${OUT:-repro_out}" && pwd)
NP=$(nproc)
JOBS=${JOBS:-$NP}
COOJA_JOBS=${COOJA_JOBS:-$(( NP > 1 ? NP / 2 : 1 ))}
export PYTHONHASHSEED=0
[ -n "${COOJA_JAVA:-}" ] || { [ -x /usr/lib/jvm/java-25-openjdk-amd64/bin/java ] && export COOJA_JAVA=/usr/lib/jvm/java-25-openjdk-amd64/bin/java; } || true

for d in repos/contiki-ng/tools/cooja/build/libs repos/6tisch-simulator repos/tsch-sim .pydeps/k7; do
  [ -e "$d" ] || { echo "missing $d: run scripts/setup_sims.sh first"; exit 2; }
done

# published results, before anything is overwritten
if [ ! -d "$OUT/published" ]; then
  python3 - "$OUT/published" <<'PY'
import shutil, sys
ign = shutil.ignore_patterns("runs", ".tschsim_overlay")
shutil.copytree("benchmark/results", sys.argv[1] + "/results", ignore=ign, symlinks=True)
shutil.copytree("benchmark/case_studies/results", sys.argv[1] + "/case_studies")
shutil.copy("benchmark/leaderboard/leaderboard.json", sys.argv[1])
PY
fi
# raw outputs go to $OUT/raw, unless the checkout already has a raw-run folder (which is then reused, never deleted)
if [ ! -e benchmark/results/runs ]; then
  mkdir -p "$OUT/raw"; ln -s "$OUT/raw" benchmark/results/runs
fi

SUBS5="minimal orchestra orchestra_sender orchestra_link dedicated_static"
GEN="t_small_10n t_dense_24n t_deep_20n"
H=benchmark/harness/run_benchmark.py
log() { echo "[$(date -u +%H:%M:%S)] $*" | tee -a "$OUT/reproduce.log"; }
NOSCORES=""
touch "$OUT/.start"

run_tree16()  { log "tree16_v3 matrix"; python3 $H --scenario tree16_v3 --submissions $SUBS5 --profiles R1_light R2_mod R3_heavy --seeds 10 -P "$JOBS" --max-cooja "$COOJA_JOBS" | tee -a "$OUT/reproduce.log"; }
run_gen()     { for s in $GEN; do log "$s"; python3 $H --scenario $s --submissions minimal orchestra dedicated_static \
                  --profiles R1_light R3_heavy --seeds 5 -P "$JOBS" --max-cooja "$COOJA_JOBS" | tee -a "$OUT/reproduce.log"; done; }
run_msf()     { for s in msf msf_l101; do log "case study $s"; python3 benchmark/case_studies/run_msf.py --submission $s -P "$JOBS" | tee -a "$OUT/reproduce.log"; done; }
run_analysis() {
  log "case studies"; python3 benchmark/case_studies/analyze_case_studies.py > "$OUT/case_studies.out" 2>&1
  log "generalization"; python3 benchmark/scenarios/generalization/analyze_generalization.py > "$OUT/generalization.out" 2>&1
  log "leaderboard"; python3 benchmark/leaderboard/build_leaderboard.py --pages > "$OUT/leaderboard.out" 2>&1
  mkdir -p "$OUT/products"
  cp -r benchmark/case_studies/results "$OUT/products/case_studies"
  cp benchmark/results/generalization/* "$OUT/products/" 2>/dev/null || true
  cp benchmark/leaderboard/leaderboard.json benchmark/leaderboard/LEADERBOARD.md "$OUT/products/"
  cp docs/figures/fig8_multi_topology_generalization.png "$OUT/products/" 2>/dev/null || true
}

case "$TIER" in
  smoke)  log "smoke: tree16_v3 R1_light, first seed, 3 simulators"
          python3 $H --scenario tree16_v3 --submissions $SUBS5 --profiles R1_light --seeds 1 -P "$JOBS" --max-cooja "$COOJA_JOBS" | tee -a "$OUT/reproduce.log"
          NOSCORES="--no-scores" ;;
  tree16) run_tree16 ;;
  generalization) run_gen ;;
  msf)    run_msf ;;
  analysis) run_analysis ;;
  all)    run_tree16; run_gen; run_msf; run_analysis ;;
  *) echo "unknown tier $TIER"; exit 2 ;;
esac

# copy only the records and scores this tier rewrote (newer than the start marker)
python3 - "$OUT" <<'PY'
import os, shutil, sys
out = sys.argv[1]; t0 = os.path.getmtime(os.path.join(out, ".start")); dst = os.path.join(out, "regenerated")
shutil.rmtree(dst, ignore_errors=True)
for src, tag in (("benchmark/results", "results"), ("benchmark/case_studies/results", "case_studies")):
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d != "runs"]
        for f in files:
            p = os.path.join(root, f)
            if f in ("runs.jsonl", "scores.json") and os.path.getmtime(p) >= t0:
                q = os.path.join(dst, tag, os.path.relpath(p, src)); os.makedirs(os.path.dirname(q), exist_ok=True); shutil.copy2(p, q)
PY
log "comparing with the published records"
python3 scripts/compare_runs.py --published "$OUT/published" --regenerated "$OUT/regenerated" --out "$OUT/comparison.md" $NOSCORES
