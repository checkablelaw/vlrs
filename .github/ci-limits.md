# What this check doesn't show

A green check says that the vectors, the schemas, the checked folders, the tests and the Lean package gave the outcome `ci.sh` names, with no network. It doesn't say that a run's results are right.

## Folders the checker can't read

`checker/run` refuses `runs/ch`, `runs/eu`, `runs/it` and `runs/uk` with exit 2, because they hold no `formalisation.json`. The check confirms the refusal and counts none of their rows as checked. `runs/nl` and `runs/ca` name 0.1.0-beta.1, so the checker reads them by schema only. It tests `runs/ca-on`, which names 0.1.0-beta.2, against the rules of 10.5 too.

## What a run's manifest shows

Each run's `run.json` lists every file of its folder by its sha256, and the check fails when a file changes, appears or goes missing. It shows that the bytes are the ones published, not that they're right. An input the repository doesn't hold is listed under `replay.full.missing` with its sha256 null, because nothing here can compute it. Only `runs/it` has a summary replay, and it repeats the step from its rows to its summaries, not the reading of Normattiva.

## Programs that can't run here

Each needs answers or sources that this repository doesn't hold. Fetching the answers again would test today's register instead of the published run.

| Program | What it lacks |
|---|---|
| `runs/nl/src/run.py` | 884 MB of Bron answers, 275 MB of pages from wetten.overheid.nl, and lean-dutch-law |
| `runs/eu/src/register_run.py`, `register_pilot.py` | 742 MB of answers from Cellar |
| `runs/eu/src/pilot.py` | the answers of the Bron API |
| `runs/eu/src/extract.py`, `date_rows.py`, `to_vlrs.py` | eu-law-lean, or lean-eu-law with answers from Cellar |
| `runs/ch/src/run.py`, `runs/ch/correction-2026-12-23/src/correct.py` | 232 MB of answers from Fedlex. The 21 PDFs a model read aren't here either |
| `runs/it/src/resolve.py` | 2 427 pages of Normattiva |
| `runs/uk/src/run.py` | 74 answers from legislation.gov.uk, and welsh-law-lean |
| `runs/ca-on/src/run.py` | 209 answers, 195 MB, from e-Laws and lean-ontario-law |
| `runs/ca/src/site.py` | 21 pages of the Justice Laws Website |

## Programs left out by choice

These need only other people's public repositories, at a pinned commit. We leave them out so this check doesn't fail when one of those repositories disappears.

| Program | What it needs |
|---|---|
| `runs/ca/src/reproduce.py`, `run.py` | lean-canadian-law and laws-lois-xml with its full history, over 2 GB together |
| `runs/it/src/build_input.py` | dvns-law |
| `runs/ca-on/src/adapt.py` | lean-ontario-law. This repository holds no output to compare with |

## Readings

No program can repeat what a model read: the word checks and reviews in `runs/nl`, `readings.json` in `runs/eu` and `correction-2026-12-23/evidence.json` in `runs/ch`. The EU tests check how the program applies `readings.json`. No test covers the readings in the other two runs.

Nothing checks that the published results of `runs/eu` and `runs/ch` still match those readings: a changed outcome in `results/results.csv` or a changed date in `readings.json` can stay green.

## Weakened tests

The check counts the tests and the Lean theorems and examples, so one that disappears fails. It can't see one that still runs and asserts less.
