"""Run T_dense_24n / R1_light / Orchestra on Cooja with an overlay rpl-ns rule file. Overlays and outputs under $OVERLAY_ROOT."""
import copy, json, os, sys
from concurrent.futures import ThreadPoolExecutor
WS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(WS, "benchmark"))
from adapters import ADAPTERS, RunSpec
from adapters.base import scenario_path
from adapters import cooja  # noqa
from harness.kpi import run_kpis
S = os.environ.get("OVERLAY_ROOT", "/tmp/tsch_overlay")   # holds <fix>/<rule file> overlays and run outputs
F = "orchestra-rule-unicast-per-neighbor-rpl-ns.c"
SCN = os.environ.get("SCN", "t_dense_24n")
sc = json.load(open(scenario_path(SCN)))
base = json.load(open(os.path.join(WS, "benchmark/submissions/orchestra/submission.json")))
jobs = []
for fix in sys.argv[1:]:
    sub = copy.deepcopy(base); sub["id"] = "orchestra_" + fix
    sub["adapters"]["cooja"]["files"] = {F: os.path.join(S, fix, F)}
    for seed in sc["seeds"]["list"][:5]:
        jobs.append(RunSpec(sc, "R1_light", seed, sub, os.path.join(S, "dense", SCN, fix, "seed_%d" % seed)))
def one(spec):
    meta = ADAPTERS["cooja"].run(spec)
    k = run_kpis(spec.scenario, "cooja", spec.outdir) if meta["exit_code"] == 0 else None
    rec = dict(fix=spec.submission["id"], seed=spec.seed, exit_code=meta["exit_code"], wallclock_s=meta["wallclock_s"], kpi=k)
    print(json.dumps(rec), flush=True)
    return rec
with ThreadPoolExecutor(4) as ex:
    recs = list(ex.map(one, jobs))
with open(os.path.join(S, "dense", "runs_%s_%s.jsonl" % (SCN, "_".join(sys.argv[1:]))), "w") as f:
    for r in recs: f.write(json.dumps(r) + "\n")
