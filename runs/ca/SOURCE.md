# lean-canadian-law: what it reports

Richardson Dackam's `lean-canadian-law` (MIT), read at commit `73f90b1a79fbbf2ed7bcc0d33416d0a013a9c0e3` (2026-12-11T07:48:58Z), clone in `work/sources/lean-canadian-law/`. The first read was at `c56ea37` (2026-12-11T00:50:10Z). The 96 commits between change no file this run reads: `tools/generate.py`, his fault files, `counts.json`, the README, REPRODUCE.md, CORRECTIONS.md, the licence and the build log are the same at both. The line numbers below hold for both. It reads Justice Canada's `laws-lois-xml`, read here at commit `855cdfc65207a6906c414e09a77d7f93267c5356` (2026-11-16, 'Laws Site Update 2026-11-16'), clone in `work/sources/laws-lois-xml/`. That commit is the newest on `main`, so it is the one his clone of 8 December held (REPRODUCE.md lines 9 to 12; he clones with `--depth 1`, line 27).

## Terms of both sources

- His repository: MIT, Copyright (c) 2026 Richardson Dackam (`LICENSE`). The licence adds a note that federal enactments may be reproduced under the Reproduction of Federal Law Order if not represented as an official version, and that his repository is not one.
- The publisher's repository: `LICENSE.md` names the Open Government Licence of Canada, Copyright (c) 2020 Government of Canada, in English and French. Its README describes the XML structure and points to the Justice Laws Website; it says nothing about authenticity or official status. Neither repository says which text is authentic. That stays open (ANNEX-QUESTIONS.md).

## Which numbers are current

| | Before `9f59543` | From `9f59543` (2026-12-09) to `73f90b1` |
|---|---:|---:|
| Internal references pointing nowhere | 2,652 | 101 |
| External, chapter named and not in his index (`notInIndex`) | 202 | 31 |
| 'Proved dangling', the sum | 2,854 | 132 |
| External faults in all | 30,537 | 28,180 |
| Definition faults | 10,441 | 5,631 |
| References resolving only to a repealed placeholder | not counted | 149 |

Source: `results/counts.json` at each commit (`git log -- results/counts.json`), CORRECTIONS.md lines 92 to 94, README lines 138 to 172. The 2,652 and 30,537 in the brief come from a README before commit `9f59543` 'fix(model): correct the reference model', which followed four modelling errors a reader (Advocatus, Narrative Control) reported. His site's 132, 101, 31 and 149 are current. Nothing since has changed `counts.json` in those keys.

**Reproduced.** `runs/ca/src/reproduce.py` imports his `tools/generate.py` at `73f90b1`, parses the XML at `855cdfc` and emits into `work/cache/ca/head/emit/`, nowhere in his repository. Its `faults-internal.csv`, `faults-external.csv`, `faults-defRefs.csv`, `cross-refs.csv`, `duplicates.csv` and `divergences.csv` are byte-identical to his. Every key of its `counts.json` equals his; his file has five more keys from later units (F1, F2, F3, F5, F6). Mechanical.

## Files and shape

- `results/faults-internal.csv`: 101 rows, columns `group, chapter, site, target, context`. `group` is `en-acts`, `en-regs`, `fr-acts` or `fr-regs`; `site` is the section context and number (`body:18`, `sch1:`, `frontmatter`); `target` is the text of the `XRefInternal` tag; `context` is `text`, `heading`, `marginalNote` or `footnote`. Each English and French file counts on its own, so most findings appear twice.
- `results/faults-external.csv`: 28,180 rows, same columns, `target` the tag's `link`. 23,964 have no link, 3,653 `gazette`, 532 `const`, 31 a named chapter.
- The 149 references to repealed placeholders are counted in `counts.json` (`refsToTombstones`) but listed in no file. `reproduce.py` recovers them from his own `faults()` into `work/cache/ca/head/tombstone-refs.csv`.
- No row carries an id, the words around the tag, a byte offset, a line in the XML, a fingerprint or the XML commit. The words, spans and fingerprints in `results/` come from this run.

## His words on their limits

- The 31 'link strings carry extra digits appended in the source itself ... the claim is that the link as written names no chapter in the index, not that the instrument does not exist' (README lines 168 to 172).
- The 101 'is an upper bound': 189 internal references were reattributed to another instrument named in the provision, by a heuristic (README lines 140 to 150).
- The 149 'are not faults (the target exists), and they are not live law either' (README lines 151 to 154).
- Chapter spellings are canonicalised in code, 'not proof' (README lines 100 to 105).
- A section's identity is its context plus its number (README lines 79 to 80). Confirmed in `parse_file` (`eff_ctx`, `site_of`).

## What Lean checked, and what it did not

For each instrument, theorems state that the fault list equals a given list, proved by `decide` over the generated Lean model (README lines 81 to 99, 728). Lean checks that list against the model. It does not check that the model matches the XML: parsing, label clean-up, block and table exclusion, reattribution and chapter canonicalisation are Python. After the corrected model, `results/build-log.txt` holds 44 PASS lines of 125 shards; README line 674 says 43 of 125. His site's 'proved' means that. This run calls his rows mechanical findings by a program, nothing more.

## Dates in his data

He records no hash and no version per section, reads one snapshot, and uses none of the XML's dates. Confirmed: `parse_file` reads no `lims:` attribute. Point-in-time is not done in his project.

## Provinces

His README (lines 685 to 707) lists separate repositories: Ontario, Alberta, British Columbia and Manitoba 'Done', Saskatchewan 'In progress', Quebec 'Skipped', the rest not started. This run leaves them out and didn't read them.

## Issue #59

[Issue #59](https://github.com/richardsondx/lean-canadian-law/issues/59), opened by alan-yahya on 2026-12-10 and open when read on 2026-12-11, checked the same lists against the XML at `855cdfc` and the Justice Laws Website. It reads all 101 internal rows and finds one fault in the law: SI/2016-34 rule 16.01 says 'Rules 16.02 to 16.05' where rule 16 ends at 16.04. It finds the 31 external rows false, since each link is the publisher's file key for a regulation made by a section of an Act. It also covers references into 1,066 repealed instruments kept as stubs. Those are whole instruments; it doesn't date the 149 section placeholders. Read through the GitHub API, cached in `work/cache/ca/github/issue-59.json`.
