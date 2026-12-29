#!/usr/bin/env python3
"""Build the Zenodo data package of a tsch-bench release (docs/REPRODUCE.md, "Data package").

  python3 scripts/make_zenodo_package.py --raw <raw-root> [<raw-root> ...] --out <dir> [--version v1.5]

<raw-root> folders have the layout of benchmark/results/runs/ (<scenario>/<submission>/<sim>/<profile>/seed_<s>/),
e.g. $OUT/raw of scripts/reproduce.sh. The package contains

  records/       every committed run record (runs.jsonl) and score file of the release, as in the repository
  raw/           one .tar.xz per (scenario, simulator) with the raw outputs of the published runs
  README.md      what is where, how it was made, how to check it
  MANIFEST.tsv   path, bytes, sha256, and for raw archives the number of runs
  SHA256SUMS     sha256sum -c compatible
  .zenodo.json   draft deposit metadata (to be checked by the author before upload)
  LICENSE-code.txt, LICENSE-data.txt

A raw run is packed only if its KPIs, recomputed now with benchmark/harness/kpi.py, are identical to the published
record; runs that do not match are listed in README.md and left out. Cooja firmware build folders are dropped
(the sources stay). Nothing is uploaded.
"""
import argparse
import datetime
import glob
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile

WS = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(WS, "benchmark"))
sys.path.insert(0, os.path.join(WS, "scripts"))
from harness.kpi import run_kpis          # noqa: E402
from adapters.base import scenario_path   # noqa: E402
from compare_runs import same             # noqa: E402


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def published_records():
    out = {}
    for p in glob.glob(os.path.join(WS, "benchmark", "results", "*", "*", "runs.jsonl")) + \
            glob.glob(os.path.join(WS, "benchmark", "case_studies", "results", "*", "runs.jsonl")):
        for line in open(p):
            r = json.loads(line)
            out[(r["scenario"], r["submission"], r["sim"], r["profile"], r["seed"])] = r
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--version", default=None, help="release label (default: git describe)")
    ap.add_argument("--no-verify", action="store_true", help="skip the KPI recomputation (not recommended)")
    a = ap.parse_args()
    ver = a.version or subprocess.run(["git", "-C", WS, "describe", "--always", "--tags"], capture_output=True,
                                      text=True).stdout.strip()
    # the commit that last changed the packaged records (on this branch: the same files as on main)
    commit = subprocess.run(["git", "-C", WS, "log", "-1", "--format=%H", "--", "benchmark/results", "benchmark/case_studies/results",
                             "benchmark/leaderboard"], capture_output=True, text=True).stdout.strip()
    os.makedirs(a.out, exist_ok=True)
    pub = published_records()
    scen = {}

    # ---- records
    rec_dir = os.path.join(a.out, "records")
    shutil.rmtree(rec_dir, ignore_errors=True)
    for p in glob.glob(os.path.join(WS, "benchmark", "results", "**", "*.json*"), recursive=True) + \
            glob.glob(os.path.join(WS, "benchmark", "results", "**", "*.md"), recursive=True) + \
            glob.glob(os.path.join(WS, "benchmark", "case_studies", "results", "**", "*"), recursive=True) + \
            [os.path.join(WS, "benchmark", "leaderboard", f) for f in ("leaderboard.json", "LEADERBOARD.md")]:
        if os.path.isfile(p) and "/runs/" not in p:
            q = os.path.join(rec_dir, os.path.relpath(p, WS))
            os.makedirs(os.path.dirname(q), exist_ok=True)
            shutil.copy2(p, q)

    # ---- raw runs: find, verify, pack
    found = {}
    for root in a.raw:
        for d in glob.glob(os.path.join(root, "*", "*", "*", "*", "seed_*")):
            sc, sub, sim, pr, sd = d[len(root.rstrip("/")) + 1:].split("/")
            k = (sc, sub, sim, pr, int(sd[5:]))
            if k in pub and k not in found:
                found[k] = d
    ok, bad = {}, []
    for k, d in sorted(found.items()):
        if not a.no_verify:
            if k[0] not in scen:
                scen[k[0]] = json.load(open(scenario_path(k[0])))
            try:
                kpi = run_kpis(scen[k[0]], k[2], d, k[3])
            except Exception as e:  # noqa: BLE001
                bad.append((k, "parse error: %s" % e))
                continue
            pk = pub[k]["kpi"]
            if "state" not in pk:   # v1-format record (before v1.5): its "collapse" is the v1 verdict
                diffs = [m for m in pk if m != "collapse" and not same(kpi.get(m), pk[m], 0.0)]
                if not same(kpi.get("collapse_v1"), pk.get("collapse"), 0.0):
                    diffs.append("collapse")
            else:
                diffs = [m for m in pk if not same(kpi.get(m), pk[m], 0.0)]
            if diffs:
                bad.append((k, "KPIs differ: " + ", ".join(diffs)))
                continue
        ok.setdefault((k[0], k[2]), []).append((k, d))
    raw_dir = os.path.join(a.out, "raw")
    os.makedirs(raw_dir, exist_ok=True)
    nruns = {}
    for (sc, sim), L in sorted(ok.items()):
        name = "%s__%s.tar.xz" % (sc, sim)
        path = os.path.join(raw_dir, name)
        with tarfile.open(path, "w:xz", preset=6) as tf:
            for k, d in L:
                arc = "%s/%s/%s/%s/seed_%d" % (sc, k[1], sim, k[3], k[4])

                def filt(ti):
                    return None if "/fw/build" in ti.name or "/fw_ifr/build" in ti.name or ti.name.endswith(".cooja") else ti
                tf.add(d, arcname=arc, filter=filt)
        nruns["raw/" + name] = len(L)
        print("packed", name, len(L), "runs", flush=True)
    missing = sorted(set(pub) - {k for L in ok.values() for k, _ in L})

    # ---- texts
    for src, dst in (("LICENSE", "LICENSE-code.txt"),):
        shutil.copy(os.path.join(WS, src), os.path.join(a.out, dst))
    open(os.path.join(a.out, "LICENSE-data.txt"), "w").write(
        "The run records, raw simulator outputs and derived tables in this package are licensed under the\n"
        "Creative Commons Attribution 4.0 International License (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/\n"
        "The code in the tsch-bench repository is MIT-licensed (LICENSE-code.txt).\n")
    by_sc = {}
    for (sc, sim), n in ((k, len(v)) for k, v in ok.items()):
        by_sc.setdefault(sc, {})[sim] = n
    pub_by = {}
    for k in pub:
        pub_by.setdefault(k[0], {}).setdefault(k[2], 0)
        pub_by[k[0]][k[2]] += 1
    rows = "\n".join("| %s | %s | %d / %d |" % (sc, sim, by_sc.get(sc, {}).get(sim, 0), n)
                     for sc in sorted(pub_by) for sim, n in sorted(pub_by[sc].items()))
    readme = README % {"version": ver, "commit": commit, "date": datetime.date.today().isoformat(), "rows": rows,
                       "n_ok": sum(len(v) for v in ok.values()), "n_pub": len(pub),
                       "missing": "\n".join("- %s / %s / %s / %s / seed %d" % k for k in missing[:400]) or "- none",
                       "bad": "\n".join("- %s / %s / %s / %s / seed %d: %s" % (k + (w,)) for k, w in bad) or "- none"}
    open(os.path.join(a.out, "README.md"), "w").write(readme)
    meta = {
        "upload_type": "dataset",
        "title": "tsch-bench %s: run records and raw simulator outputs" % ver,
        "description": "Run records, scores and raw outputs (Cooja/Contiki-NG, 6TiSCH Simulator, TSCH-Sim) of the "
                       "tsch-bench multi-simulator TSCH scheduler benchmark, release %s (git %s). See README.md." % (ver, commit[:10]),
        "creators": [{"name": "TODO: family name, given name", "affiliation": "Karadeniz Technical University"}],
        "license": "cc-by-4.0",
        "version": ver,
        "keywords": ["TSCH", "IEEE 802.15.4e", "6TiSCH", "Cooja", "Contiki-NG", "benchmark", "wireless sensor networks",
                     "simulation", "reproducibility"],
        "related_identifiers": [{"identifier": "https://github.com/aykhan28/tsch-bench", "relation": "isSupplementTo",
                                 "scheme": "url"}],
        "access_right": "open",
    }
    json.dump(meta, open(os.path.join(a.out, ".zenodo.json"), "w"), indent=2)

    # ---- manifest + checksums (everything but the two index files themselves)
    files = sorted(p for p in glob.glob(os.path.join(a.out, "**", "*"), recursive=True) + [os.path.join(a.out, ".zenodo.json")]
                   if os.path.isfile(p) and os.path.basename(p) not in ("MANIFEST.tsv", "SHA256SUMS"))
    with open(os.path.join(a.out, "MANIFEST.tsv"), "w") as man, open(os.path.join(a.out, "SHA256SUMS"), "w") as sums:
        man.write("path\tbytes\tsha256\truns\n")
        for p in files:
            rel = os.path.relpath(p, a.out)
            h = sha256(p)
            man.write("%s\t%d\t%s\t%s\n" % (rel, os.path.getsize(p), h, nruns.get(rel, "")))
            sums.write("%s  %s\n" % (h, rel))
    print("package:", a.out, "| raw runs packed %d of %d published | not matching %d" % (
        sum(len(v) for v in ok.values()), len(pub), len(bad)))


README = """# tsch-bench %(version)s — data package

Run records and raw simulator outputs of **tsch-bench**, an open multi-simulator benchmark for IEEE 802.15.4e TSCH
schedulers (Cooja/Contiki-NG as the reference, 6TiSCH Simulator and TSCH-Sim as fast simulators).
Code, scenarios and documentation: https://github.com/aykhan28/tsch-bench (records as of git `%(commit)s`).
Package built %(date)s with `scripts/make_zenodo_package.py`.

## Contents

| Path | What |
|---|---|
| `records/benchmark/results/<scenario>/<scheduler>/runs.jsonl` | one line per run: simulator, profile, seed, exit code, KPIs, v2 state |
| `records/benchmark/results/<scenario>/<scheduler>/scores.json` | tri-modal scores per cell |
| `records/benchmark/case_studies/results/` | MSF case-study runs, case-study tables, translator model |
| `records/benchmark/leaderboard/` | leaderboard data and table |
| `raw/<scenario>__<simulator>.tar.xz` | raw outputs, `<scenario>/<scheduler>/<simulator>/<profile>/seed_<s>/` |
| `MANIFEST.tsv`, `SHA256SUMS` | sizes and SHA-256 of every file (`sha256sum -c SHA256SUMS`) |

Raw outputs per run: Cooja `COOJA.testlog` (mote log), the `.csc` used and the firmware sources; 6TiSCH Simulator
`simData/` and the config used; TSCH-Sim `log.txt`, `stats*.json` and the config used; `run_meta.json` everywhere.

## Raw runs in this package

Every packed raw run was **regenerated** with the pinned simulators and its KPIs, recomputed with the repository's
parser, are identical to the committed record. %(n_ok)d of %(n_pub)d published runs are packed:

| Scenario | Simulator | raw runs / published runs |
|---|---|---|
%(rows)s

Published runs without a raw archive here:

%(missing)s

Regenerated runs whose KPIs did not match (left out):

%(bad)s

## Regenerating

```bash
git clone https://github.com/aykhan28/tsch-bench.git && cd tsch-bench && git checkout %(commit)s
docker build -t tsch-bench -f docker/Dockerfile . && docker run --rm -v "$PWD/out:/out" tsch-bench all
```

## Licenses

Data: CC BY 4.0 (`LICENSE-data.txt`). Code: MIT (`LICENSE-code.txt`).
"""


if __name__ == "__main__":
    main()
