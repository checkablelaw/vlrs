# Source: welsh-law-lean

Owain John Dutfield's `welsh-law-lean`, <https://github.com/PrinceOfWales-1/welsh-law-lean>, MIT (its `LICENSE`). I read it and didn't change or run it.

- Commit `37dbf1cb9eef07849a4e692e1f21f7f45490f320`, head of `main` on 11 December 2026.
- Fetched with GET only: the head by `git ls-remote`, its tarball from codeload.github.com on 11 December 2026, 14:56 UTC (sha256 `2b83128dbf844503dea213c7267c78767c6dd57bba90fb76a8fc7f82c742774e`), unpacked read-only.

## What it reports

It models the structure of all 100 Acts and Measures of the Senedd, 'as at 9 December 2026' (README line 3), from legislation.gov.uk XML. It reports 9 410 cross-reference targets that resolve and 11 reference faults (README line 6). Each fault was 'checked by hand against the official print and its amendment history' (README line 61).

The 11 faults are in `data/verdicts.json`, under `reference_faults`, one object per fault: `from_inst` (the instrument, such as `anaw/2016/6`), `src` (the citing unit, a legislation.gov.uk path such as `section/187A/1/e`), `target` (the cited unit, in the same instrument), `kind` (`missing` or `repealed`) and `why`, the project's own reason in words. All 11 cite a unit of their own instrument.

`data/bad_refs.txt` lists 41 unresolved references before that review; the 11 are the ones it kept.

## Extraction into `input.csv`

`src/run.py` reads `data/verdicts.json` and writes one row per fault, in the file's order, as `uk-wll-01` to `uk-wll-11`. It keeps the project's reason as `their_reason`. Mechanical.

## A larger UK list, read and not used

`modikalch42-oss/uk-lean-formalation` (<https://github.com/modikalch42-oss/uk-lean-formalation>) publishes `out/findings.csv`, with the columns `act, title, year, kind, confidence, provision, link, phrase, detail, context, snippet`. Its kinds include `cites-repealed` and `dangling-level`, and each row links to a legislation.gov.uk unit. GitHub reports no licence for it (API, read 11 December 2026, 15:03 UTC; last push 10 December 2026). Without a licence nobody may reuse its rows, so this run draws no sample from it and publishes nothing derived from it. I read only the start of that file, about 3 KB, to learn its shape.
