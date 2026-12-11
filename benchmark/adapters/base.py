"""Adapter interface.  [PROPOSED]

An adapter turns (scenario, traffic profile, seed, submission) into one simulator run in `outdir`, using
the scenario's materialized base configuration and overlaying only the submission's scheduler settings.
Protected keys (topology, radio, traffic, MAC, timing) cannot be overlaid, so every submission runs the
same scenario. Raw outputs stay in `outdir`; KPIs are computed afterwards by benchmark/harness/kpi.py.
"""
import json
import os
import subprocess
import time
from dataclasses import dataclass

WS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ADAPTERS = {}


def scenario_path(ident):
    """benchmark/scenarios/<id>.json, or one level down (e.g. scenarios/generalization/<id>.json)."""
    import glob
    root = os.path.join(WS, "benchmark", "scenarios")
    p = os.path.join(root, ident + ".json")
    if os.path.exists(p):
        return p
    hits = glob.glob(os.path.join(root, "*", ident + ".json"))
    if len(hits) != 1:
        raise FileNotFoundError("scenario %s: %d matches under benchmark/scenarios/" % (ident, len(hits)))
    return hits[0]


@dataclass
class RunSpec:
    scenario: dict
    profile: str
    seed: int
    submission: dict
    outdir: str

    @property
    def minutes(self):
        return self.scenario["measurement"]["duration_s"] / 60.0

    def adapter_cfg(self, sim):
        return self.submission["adapters"].get(sim, {"fidelity": "unavailable"})

    def base_path(self, sim, key):
        return os.path.join(WS, self.scenario["materialization"][sim][key].format(profile=self.profile))


class ProtectedKeyError(ValueError):
    pass


def fill(value, spec):
    """Expand {scenario} and {ws} in strings (recursively in lists/dicts)."""
    if isinstance(value, str):
        return value.replace("{scenario}", spec.scenario["id"]).replace("{ws}", WS)
    if isinstance(value, list):
        return [fill(v, spec) for v in value]
    if isinstance(value, dict):
        return {k: fill(v, spec) for k, v in value.items()}
    return value


def overlay(base, extra, protected):
    bad = sorted(k for k in extra if k in protected)
    if bad:
        raise ProtectedKeyError("submission may not overlay scenario keys: %s" % bad)
    out = dict(base)
    out.update(extra)
    return out


def register(name):
    def deco(cls):
        ADAPTERS[name] = cls()
        return cls
    return deco


class Adapter:
    sim = None

    def available(self, spec):
        return spec.adapter_cfg(self.sim).get("fidelity", "unavailable") != "unavailable"

    def prepare(self, spec):            # -> (argv, cwd, env)
        raise NotImplementedError

    def run(self, spec):
        os.makedirs(spec.outdir, exist_ok=True)
        argv, cwd, env = self.prepare(spec)
        t0 = time.time()
        with open(os.path.join(spec.outdir, "run.stdout"), "w") as so, \
                open(os.path.join(spec.outdir, "run.stderr"), "w") as se:
            rc = subprocess.call(argv, cwd=cwd, env=env, stdout=so, stderr=se)
        meta = {"sim": self.sim, "submission": spec.submission["id"], "scenario": spec.scenario["id"],
                "profile": spec.profile, "seed": spec.seed, "exit_code": rc, "wallclock_s": round(time.time() - t0, 3),
                "fidelity": spec.adapter_cfg(self.sim)["fidelity"]}
        json.dump(meta, open(os.path.join(spec.outdir, "run_meta.json"), "w"), indent=1)
        return meta
