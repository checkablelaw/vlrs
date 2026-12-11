# The program that made the run

This program made every result in this folder. It's here so anyone can check the run against legislation.gov.uk itself. It's under the Apache License 2.0, in `LICENSE`.

## What it needs

- Python 3, standard library only. The run used 3.15.2.
- [welsh-law-lean](https://github.com/PrinceOfWales-1/welsh-law-lean) at commit `37dbf1cb`, unpacked as `sources/welsh-law-lean/` in a work folder. The program reads its `data/verdicts.json`.

## Check the run

```
RECHECK_WORK=$PWD/work python3 -I -B runs/uk/src/run.py
```

`RECHECK_WORK` names the work folder; without it, the program uses `work/` three folders above `src/`. It keeps every answer of the register under `cache/uk/register/` there, with the SHA-256 of its bytes, and fetches only what the cache lacks. It writes `input.csv`, `pilot.csv` and `results/` beside `src/`, over the published files, so `git diff` shows what changed. `LEGISLATION_OFFLINE=1` forbids every request; an answer missing from the cache then reads as not printed, and the row's result can change. Use it only with a full cache.

`legislation.py` is the paced, cached client; `run.py` holds the rule.

## What a check from an empty cache costs

The rows name 74 distinct GET requests to legislation.gov.uk (1.7 MB of answers). The program waits at least 0.6 seconds between two requests, and its User-Agent starts with `steddle-lean-law-poc`. The register's fair-use policy allows 1 500 requests in any 5 minutes.

A check from an empty cache can differ from the published run. The register rewrites its versions in place (`windows_as_stated_now`).
