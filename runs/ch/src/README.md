# The program that made the run

This program computed every result in this folder. `../correction-2026-12-23/src/correct.py` runs it again and writes `results/`, with the original fingerprints and a model's readings in columns of their own. It's here so anyone can check the run against Fedlex itself. It's under the Apache License 2.0, in `LICENSE`.

## What it needs

- Python 3, standard library only. The run used 3.15.2.
- [lean-ch-law](https://github.com/swissspidy/lean-ch-law) at commit `1891a1c3`, unpacked as `sources/lean-ch-law-1891a1c3/` in a work folder. The program reads its `results/faults.csv`.
- lean-ch-law's `results/faults.csv` at commit `dd69f8a0`, as `sources/lean-ch-law-dd69f8a0/results/faults.csv`. The program reads its `id` column to keep `their_id`.
- For the pilot only, lean-ch-law at commit `e852623d`, unpacked as `sources/lean-ch-law/`.

## Check the run

```
python3 -I -B runs/ch/src/test_run.py
RECHECK_WORK=$PWD/work python3 -I -B runs/ch/correction-2026-12-23/src/correct.py
```

The tests make no request. `correct.py` needs none of the sources above. It writes `results/` from the original rows, and `git diff` shows what changed.

To run the program from lean-ch-law's list instead:

```
RECHECK_WORK=$PWD/work python3 -I -B runs/ch/src/run.py
RECHECK_WORK=$PWD/work python3 -I -B runs/ch/src/run.py --pilot
```

`RECHECK_WORK` names the work folder; without it, the program uses `work/` three folders above `src/`. It keeps every answer of Fedlex under `cache/ch/register/` there, with the SHA-256 of its bytes, and fetches only what the cache lacks. The first command writes `input.csv` and `results/` beside `src/`; the second writes `pilot/`. Both write over the published files, so `git diff` shows what changed. On Fedlex's answers of 23 December 2026 every outcome is the same, and these differ: `results/` lacks the columns the correction added, 27 fingerprints there and 6 in `pilot/` are of newer files, and so are some addresses in `calls`. Row 028's `target_act_from` reads `sr_number`, because Fedlex's newer file writes the footnote's link in another form; its act and its end are the same. Run `correct.py` afterwards to write `results/` again, and restore `pilot/` first, because `correct.py` reads it. `FEDLEX_OFFLINE=1` forbids every request; the program stops on an answer the cache lacks.

`fedlex.py` is the paced, cached client for Fedlex's SPARQL endpoint and its file store; `run.py` holds the rule.

## What a check from an empty cache costs

The 304 rows name 1 507 distinct GET requests to Fedlex: SPARQL queries and German XML files, 232 MB of answers. The pilot's 443 are among them. The program waits at least 0.6 seconds between two requests, and its User-Agent starts with `steddle-lean-law-poc`.

A check from an empty cache can differ from the published run. Fedlex adds manifestations of a consolidation and states each version's dates as it knows them now (`windows_as_stated_now`).
