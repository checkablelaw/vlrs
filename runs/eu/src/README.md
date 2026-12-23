# The program that made the run

This program made every result in this folder. It's here so anyone can check the run against the EU's register itself. It's under the Apache License 2.0, in `LICENSE`.

## What it needs

- Python 3, standard library only. The run used 3.15.2.
- [eu-law-lean](https://github.com/ValentinStrach/eu-law-lean) at commit `f99c48de`, unpacked as `sources/eu-law-lean/` in a work folder, only to rebuild `input.csv` with `extract.py`. The run itself reads `input.csv`.

## Check the run

```
RECHECK_WORK=$PWD/work python3 -I -B runs/eu/src/register_run.py
```

`RECHECK_WORK` names the work folder; without it, the program uses `work/` three folders above `src/`. It keeps every answer of the register under `cache/eu/register/` there and fetches only what the cache lacks. It writes `results/` beside `src/`, over the published files, so `git diff` shows what changed. `REGISTER_OFFLINE=1` forbids every request; an answer missing from the cache then stops the program with an error.

The other programs:

- `extract.py` rebuilds `input.csv` from eu-law-lean's generated lists and the class A cases of its report.
- `pilot.py` and `register_pilot.py` replay the 60-row pilot in `pilot/`, through Bron (`BRON_OFFLINE=1`) and through the register.
- `register.py` and `bron.py` are the two paced, cached clients; `register_pilot.py` holds the date rule the full run uses.
- `test_register.py` tests how S and the end are read: `python3 -I -B runs/eu/src/test_register.py`.
- `date_rows.py` dates the reference rows of [lean-eu-law](https://github.com/GustavFredrikson/lean-eu-law) at commit `b6e8ae52`, checked out as `sources/lean-eu-law/` in the work folder, by Cellar's metadata and this run's date rule, and applies the readings and clauses in `readings.json` as this run does. It writes `lean-eu-law/rows-all.jsonl` in the work folder: `python3 -I -B runs/eu/src/date_rows.py all`.
- `to_vlrs.py` turns those rows into the `vlrs/` folder proposed to lean-eu-law: `python3 -I -B runs/eu/src/to_vlrs.py all <folder>`. It writes the faults a program found to `results/faults.jsonl`, and those a model read to `results/faults_ai_read_unproved.jsonl`, each with `read_by`. Neither program writes in this run's folder. Run offline from the cache, the two give the six data files of lean-eu-law's `vlrs/` at commit `02fe558`, byte for byte, with `readings.json` as it stood before the tenth change in `../REPORT.md`; its README.md is written by hand. That change takes back the reading of Regulation 1271/2013 that 42 rows of `faults_ai_read_unproved.jsonl` rest on, and they haven't been rebuilt, because that needs the cache.

## How S is read

S is the earliest date Cellar lists as an entry into force (`resource_legal_date_entry-into-force`) that falls on or after the act's own date: its `work_date_document`, the date its title prints, and 18 April 1951 at the earliest. Cellar lists application dates under the same property, some before the act, and placeholders such as 1001-01-01 and 1002-02-02; where no listed date is on or after the act's own date, the row is undetermined (`source_date_unknown`) and lists the dates it set aside.

## How the end is read

The end is the day after the last day Cellar gives as the target's end of validity (`resource_legal_date_end-of-validity`). Where an AI model read the repealing act, `readings.json` holds the act, the articles and their words, and the day they give as the first day the target is out, and the run takes that day. A reading applies only where every quoted part is in the act's English text. This run, the rows proposed to eu-law-lean and the `vlrs/` folder proposed to lean-eu-law all take their readings from this one file; a new reading goes here.

Three more rules apply. The first and the third are mechanical; a row the second makes undetermined has basis reading.

- Where the register states one end and no model read the repealing act, the run looks in the repeal clause it quotes in `repeal_words` for the day of repeal ('repealed with effect from', 'as from', 'as of', 'from' or 'on' a date), in a sentence that names the target. A day in a sentence that repeals other acts gives nothing. Where the clause names the register's end or a later day, that day is the end. A clause that names an earlier day may have been moved by a later act, and one that names several days needs a reading, so in both the register's end stands and the row says which days the clause names. The run writes every such clause under `clauses` in `readings.json`, so the forks give the same end and the same sentence. A program found these clauses and no model read them.
- A note in `readings.json` is a reading that gives no end. Most say that no one day ends the whole act. Where the register states one end, such a note takes it away and the row is undetermined (`end_disowned_by_reading`). A note with `register_end_stands` says only that the text gives no day, and the register's end stands.
- An end before the cited act's own date is no end: the row is undetermined (`end_before_target`).

Of the 60 acts read for which Cellar states one end, the day after it was right for 28, one day late for 26 and wrong by more than a day for 6. The 26 were late because the repeal took effect on the day Cellar gives as the end. So where no repealing act was read and its clause names no day, the end may be one day late, or further off.

## What a check from an empty cache costs

The full run's rows name 3 026 distinct GET requests to Cellar, the register's SPARQL endpoint and its content negotiation for English texts (742 MB of answers with the pilot's). The program waits at least 0.55 seconds between two requests, and its User-Agent starts with `steddle-lean-law-poc`.

A check from an empty cache can differ from the published run. The register states each act's dates and flags as it stands now (`windows_as_stated_now`), and the register changes.
