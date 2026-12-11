# The program that made the run

This program made every result in this folder. It's here so anyone can check the run against Normattiva itself. It's under the Apache License 2.0, in `LICENSE`.

## What it needs

- Python 3, standard library only. The run used 3.15.2.
- [dvns-law](https://github.com/dg996/dvns-law) at commit `9b8405d`, cloned as `work/sources/dvns-law/`. The program reads `risultati/errori.csv` there, and at `5fec1e8` for the pilot it drew first.

## Check the run

```
git clone https://github.com/dg996/dvns-law work/sources/dvns-law
python3 -I -B runs/it/src/build_input.py
python3 -I -B runs/it/src/resolve.py
python3 -I -B runs/it/src/summarise.py
```

`build_input.py` writes `input.csv` and `input-changes.csv`. `resolve.py` reads each row's citing article and target on Normattiva at the days that matter, and writes `results/rows.jsonl`. `summarise.py` writes `results/rows.csv`, `results/reads.csv`, `results/pilot-compare.csv` and `results/summary.json`.

`resolve.py` keeps every page under `work/cache/it/`, keyed by address, and fetches only what the cache lacks. It waits `IT_GAP` seconds between two requests (2 by default) with the User-Agent `steddle-lean-law-poc`. It caches no 409, 429 or 5xx answer, and stops at the first one. `IT_OFFLINE=1` forbids every request: that replay makes none, and it's how the published `rows.jsonl` was written. A row whose page is missing from the cache then reads as `read_failed`. `--shard=k/n` runs every n-th row from k, so several processes can share the pace (the run used three, each at `IT_GAP=6`), and `--pilot` runs only the pilot rows.

## What a check from an empty cache costs

It fetches about as many pages as `results/reads.csv` has distinct addresses: 2,433 for this run (`distinct_pages` in `summary.json`). Each is a Normattiva article page of 80 to 250 kB, fetched at one request every 2 seconds. A check from an empty cache can differ from the published run: Normattiva states each version's dates as it states them now (`windows_as_stated_now`), and its pages carry session markup, so a fingerprint names the bytes received that day.
