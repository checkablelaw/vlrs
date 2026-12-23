# Fixture: a run's folder under 0.1.0-beta.1

`checker/test_run.py` checks a copy of this folder, and the vlrs-check Action can run on it. It holds six files, copied byte for byte from `runs/nl` at commit `b85684067c87938af439d017baf997c3617fc45a`: the four the checker reads, `formalisation.json`, `controls/seeded.jsonl`, `results/faults.jsonl` and `results/references.jsonl`, and the two the Action also compares, `results/faults.csv` and `results/summary.json`. Git stores each as the same blob as its original.

The run itself, with its report, its program and its other files, is `runs/nl` (run `nl-2026-12-09`). These six files are under CC0 1.0 (<https://creativecommons.org/publicdomain/zero/1.0/>), as `runs/nl/LICENSE.md` says.

Change nothing here by hand. A test that needs other rows edits its own copy.
