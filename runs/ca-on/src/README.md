# The program that made the run

Python 3, standard library only. It's under the Apache License 2.0, in `LICENSE`. The run used Python 3.15.2. Every command below runs from the root of the VLRS repository, the folder that holds `runs/`.

## Check the folder, offline

```
checker/run runs/ca-on
```

The standard's own checker reads this folder and ends with '25 row(s), 69 check(s), 0 failure(s)'.

## Run the adapter on your own fault file, offline

```
python3 -I -B runs/ca-on/src/adapt.py runs/ca-on/src/maps/richardsondx-faults.json ../lean-ontario-law/results/faults-internal.csv /tmp/ontario-rows --retrieved "$(date -u +%F)"
```

This expects a clone of `lean-ontario-law` beside this repository; another `lean-*-law` repository with the same `results/faults-internal.csv` layout works the same way. On his file at commit `691a99f98085aec315f9a587b594d2715f24e9e5` it prints '8756 rows from faults-internal.csv into /tmp/ontario-rows' and writes `formalisation.json` and `results/faults.jsonl`, `faults.csv` and `summary.json` there. `--retrieved` records the day you fetched his file.

These rows are undated. The adapter maps his columns to the shared shape; it doesn't date a reference against the law as it stood. That's what the next two commands do.

## Rerun the dated check

```
python3 -I -B runs/ca-on/src/fetch.py --fill
python3 -I -B runs/ca-on/src/run.py
```

`src/reads.csv` lists the 209 addresses `run.py` reads: 206 answers from Ontario's e-Laws register and his 3 files at the pinned commits. For each it gives the UTC time we fetched it on 2026-12-19, its byte count and the sha256 of its body. The `compare` column says what the fill compares. For the 200 e-Laws documents and his 3 files it's `sha256`: the body, byte for byte. For the 6 version lists it's `versions`, and the `versions` column holds what `run.py` reads from the list: the failed-shard count, the number of versions, and each version's alias, first day and last day. A version list is a search answer, and its `took`, the time the search took, changes with every request.

The fill costs 209 GET requests, one every 2 seconds per host, and keeps about 195 MB under `work/cache/ca-on/`, beside `runs/`. It fetches only what the cache lacks. For every body, fetched now or already there, it prints one line saying whether it matches the list. When all do, it ends with '209 of 209 addresses in the cache: 209 match reads.csv, 0 differ' and exits 0. A body that differs gets its address and both sha256 on its line, and for a version list also the versions added, removed or changed. It doesn't stop the fill, and the fill exits 1. The first answer that isn't 200 stops the fill, and a later fill makes no request to that host either.

We fetched each address once. That a second request returns the same bytes for the 203 documents is what we expect, and we haven't tested it.

`run.py` makes no request. It writes `formalisation.json`, `results/` (except `vlrs-check.md`) and `controls/` over the published ones, and prints the summary on one line. If an address in the list isn't in the cache, it stops before it reads anything:

```
run.py: 209 of 209 addresses in src/reads.csv are not in work/cache/ca-on/. Fill it first, from the folder that holds runs/: python3 -I -B runs/ca-on/src/fetch.py --fill
```

Two runs on one cache give the same bytes. They match the bytes published here only if the register still serves what it served on 2026-12-19. It can edit a historical version after publication, and the fill's last line counts the bodies that changed. Even with 0 changed, the rows record the day your fill read each page, so a fill on another day changes those dates and nothing else.

## The shared check and Checkable CLI

```
VC_PATH=runs/ca-on VC_FAIL_ON=issues python3 -I -B work/vlrs-check/action/vlrs_check.py > runs/ca-on/results/vlrs-check.md
check law runs/ca-on
```

The first runs the shared check, `vlrs_check.py` from <https://github.com/checkablelaw/vlrs-check>, and saves what it says; it expects a copy at `work/vlrs-check/action/vlrs_check.py`. It counts 0 issues. `check law` comes from Checkable CLI (<https://github.com/checkablelaw/checkable-cli>), and today it fails: the released CLI, 0.1.0, knows 0.1.0-beta.1 only and refuses 0.1.0-beta.2, the version the rows name. That version is published for comment and not released yet.

## The files

- `adapt.py`: the adapter. It turns a project's own fault file into rows in the shared shape. The column mapping is data in `maps/`, so another layout needs a new map and no new code. It reads CSV with a header and a single JSON object. It makes no request.
  - `maps/richardsondx-faults.json`: his flat fault files, `group,chapter,site,target`, with `context` too in the federal files.
  - `maps/richardsondx-source-record.json`: a `lean-toronto-law` source record. It keeps the record's id, address, sha256, edition day and locator, and none of its prose.
  - On his internal file `vlrs_check.py` finds 0 issues in its output. Without `--retrieved` or `--as-of`, `as_of` is empty and the check counts 1 issue.
- `fetch.py`: the only code that makes requests. GET only, one request every 2 seconds per host, User-Agent `steddle-lean-law-poc`, no redirect followed, no retry. Every answer is kept under `work/cache/ca-on/<host>/` with its URL, the UTC time of the fetch and its sha256, and every request in `work/cache/ca-on/requests.jsonl`. A 404 for `/robots.txt` means the host has none.
- `reads.csv`: the list the fill works from and `run.py` checks for.
- `run.py`: the dated check. For each of his internal rows it lists the register's versions of the citing instrument, reads each version, finds the source section and the target section, and applies core 6.5. For the French City of Toronto Act it reads only the current one of its 89 versions, so its 9 rows come out `undetermined` with `renditions_unread`, naming the 88 unread versions. It writes each undetermined row in the reference shape, with the byte span of its source section in the document as served, and the whole row flat in `results/references.csv`. A section starts at a paragraph whose class is `section`, with or without `-e` or `-f`, or the same class with one of four prefixes: `Y` and `Yproc` mark text not yet in force, and `P` and `S` mark something the cache does not explain. A row whose source or target section has `P` or `S` stops the run; no row does. Any other section heading class stops the run too.

## What else we read

On 2026-12-19 the run's cache took 223 GET requests: 209 to www.ontario.ca, 6 to www.toronto.ca, 7 to raw.githubusercontent.com and 1 to api.github.com. The 14 not in `reads.csv` are pages `run.py` doesn't read: `robots.txt` on all four hosts, Ontario's terms of use and copyright pages, three toronto.ca pages and two searches about its terms, and his `LICENSE`, `README.md` and `tools/fetch.py`. Four answers weren't 200: both GitHub hosts answered 404 for `robots.txt`, and the two toronto.ca searches answered 404. The e-Laws addresses are those the site's own code calls, `/laws/api/v2/legislation/<lang>/act-versions/<kind>/<id>` and `/laws/api/v2/legislation/<lang>/doc-search/<kind>/<id>[/v<n>]`. No documentation for them was found.
