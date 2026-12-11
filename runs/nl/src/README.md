# The program that made the run

This program made every result in this folder. It's here so anyone can check the run against the register itself. It's under the Apache License 2.0, in `LICENSE`.

## What it needs

- Python 3, standard library only. The run used 3.15.2.
- [lean-dutch-law](https://github.com/degrootruben/lean-dutch-law) at commit `dd815581`, cloned as `lean-dutch-law/` in a work folder (142 MB). The program reads its list `results/dangling-refs.csv.gz` and the declarations in `NlLaw/C/*.lean`.
- `results/readings.csv` beside `src/`, which holds the readers' word checks. A row is not cited only where every reading says no.

## Check the run

```
git clone https://github.com/degrootruben/lean-dutch-law work/lean-dutch-law
git -C work/lean-dutch-law checkout dd815581
RECHECK_WORK=$PWD/work python3 -I -B runs/nl/src/run.py
```

`RECHECK_WORK` names the work folder; without it, the program uses `work/` three folders above `src/`. It keeps every answer under `cache/` there and fetches only what the cache lacks. It writes `results/`, `controls/` and `formalisation.json` beside `src/`, over the published ones, so `git diff` shows what changed. `BRON_OFFLINE=1` forbids every request; an answer missing from the cache then reads as an error, and the row's result can change. Use it only with a full cache.

## What a check from an empty cache costs

5 494 requests to the Bron API (884 MB of answers), 1 to the publisher's repository and 67 to wetten.overheid.nl (275 MB of pages). The program waits at least 0.55 seconds between two requests to Bron or the repository and 1 second between two pages of the site, and its User-Agent starts with `steddle-lean-law-poc`.

A check from an empty cache can differ from the published run. Bron states each rendition's dates as the register states them now (`windows_as_stated_now`), and the register changes.
