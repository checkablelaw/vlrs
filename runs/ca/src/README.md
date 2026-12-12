# The program that made the run

This program made every result in this folder. It's here so anyone can check the run against the publisher's XML itself. It's under the Apache License 2.0, in `LICENSE`.

## What it needs

- Python 3, standard library only, and git. The run used Python 3.15.2.
- [lean-canadian-law](https://github.com/richardsondx/lean-canadian-law) at commit `73f90b1a`, cloned as `sources/lean-canadian-law/` in a work folder. The program reads its `results/faults-internal.csv` and `results/faults-external.csv` and the declarations in `Gen/*.lean` at that commit.
- [laws-lois-xml](https://github.com/justicecanada/laws-lois-xml) with its full history, cloned as `sources/laws-lois-xml/` (about 340 MB). The run reads commit `855cdfc6` and every earlier commit of each file a row needs.

## Check the run

```
git clone https://github.com/richardsondx/lean-canadian-law work/sources/lean-canadian-law
git clone https://github.com/justicecanada/laws-lois-xml work/sources/laws-lois-xml
mkdir -p work/cache/ca/his && git -C work/sources/lean-canadian-law archive 73f90b1a tools | tar -x -C work/cache/ca/his
CA_HIS=$PWD/work/cache/ca/his CA_OUT=$PWD/work/cache/ca/head python3 -I -B runs/ca/src/reproduce.py
CA_WORK=$PWD/work python3 -I -B runs/ca/src/run.py
CA_WORK=$PWD/work CA_OFFLINE=1 python3 -I -B runs/ca/src/site.py
```

`reproduce.py` runs his own generator, `tools/generate.py`, against the XML and writes into `cache/ca/head/` only. It recovers the 149 references his `faults()` counts as resolving only to a repealed placeholder, which his repository counts and lists nowhere. `run.py` reads that, his two fault files and the XML's git history, and writes `results/`, `controls/` and `formalisation.json` beside `src/`, over the published ones, so `git diff` shows what changed. It makes no network request. `CA_WORK` names the work folder; without it, the program uses `work/` at the root of the repository that holds `runs/`.

`site.py` checks the 25 dangling rows whose source text is older than the XML's history against the Justice Laws Website's point-in-time versions. It keeps every page under `cache/ca/site/` and fetches only what the cache lacks, one request every 2 seconds, with the User-Agent `steddle-lean-law-poc`. `CA_OFFLINE=1` forbids every request; a page missing from the cache then reads as `fetch_failed`.

## What a check from an empty cache costs

The two clones, and 21 GET requests to laws-lois.justice.gc.ca for `site.py`: 11 point-in-time indexes and 10 versions. `run.py` reads 112 files' histories from git once and keeps them under `cache/ca/hist/`.

A check from a fresh clone gives the same rows as long as the two commits above are checked out. The XML's history is git's, so it does not change under a pinned commit.
