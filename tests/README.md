# Tests

```bash
python3 -m pip install numpy scipy jsonschema pytest
python3 -m pytest -q tests
```

- `test_outcome_rule.py`: the v2 collapse rule (thresholds, silent senders, latency edge cases).
- `test_scorer.py`: tri-modal components, Jeffreys interval, CSCS identity and range.
- `test_docs_links.py`: every relative link in the Markdown documents resolves.
- `test_committed_results.py`: needs no simulator. Every committed run record has the state the rule gives for its
  own fields; every `scores.json` follows from its `runs.jsonl`; the leaderboard ranks follow from the scores;
  `docs/index.html` equals `benchmark/leaderboard/index.html`. These catch derived files that were not regenerated.

The workflow `.github/workflows/tests.yml` runs them on pull requests and on demand.
To rerun the simulators and compare with the published records, see `scripts/reproduce.sh` (branch `reproduce-docker`).
