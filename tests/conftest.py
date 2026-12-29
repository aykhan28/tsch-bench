import glob
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "benchmark"))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "harness"))


def run_files():
    return sorted(glob.glob(os.path.join(ROOT, "benchmark", "results", "*", "*", "runs.jsonl")))


def records(path):
    return [json.loads(line) for line in open(path) if line.strip()]
