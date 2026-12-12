# Canada federal: a trial run under no annex, not reviewed

lean-canadian-law counts 149 references in federal law that resolve only to a repealed section, and lists none of them. This run recovers the 149 with the project's own generator and dates each against Justice Canada's git history. 83 targets ended before the history starts, 12 ended after the source took its words, and for 54 the run can't tell, because the source is older than the history. The same run reads the project's 132 dangling references: 101 stay dangling and 31 get no result. Every result is mechanical: a program computed it from the XML, its git history and its dates. Nothing here is proved, and no reader has checked a row.

VLRS 0.1.0-beta.1 has an annex for the Netherlands only. This run uses the core rules without one, so it claims no conformance level and no precision. The open questions an Annex CA would have to settle are in ANNEX-QUESTIONS.md.

## What was checked

[lean-canadian-law](https://github.com/richardsondx/lean-canadian-law) by Richardson Dackam (MIT) models federal Acts and regulations of Canada in Lean. At commit `73f90b1a79fbbf2ed7bcc0d33416d0a013a9c0e3` it reports 101 internal and 31 external references as dangling, and counts 149 more that resolve only to a repealed placeholder (SOURCE.md). His generator, rerun here, gives his fault files byte for byte and the same 149.

The publisher is Justice Canada's [laws-lois-xml](https://github.com/justicecanada/laws-lois-xml) at commit `855cdfc65207a6906c414e09a77d7f93267c5356`, with the full git history of the 112 files the rows need.

All 281 rows were read, so no sample was drawn: `ca-lcl-0001` to `0132` from his two fault files, `ca-lcl-t001` to `t149` from the placeholder count. D = K = 2026-12-11. Each row names the XML commit, the file, the `sha256:` fingerprint of its bytes at that commit, the byte spans of the unit and the tag, and every caveat.

The run asks one question of each row: on the day the source took its words, did the publisher print the target? If not, when did it print it, and when did that end?

## Dates in the XML

- **Per file**: `lims:pit-date`, the day this consolidation took effect, and `lims:current-date`, the day it's current to.
- **Per fragment**: `lims:inforce-start-date` on almost every element. S is the innermost one on the tag's ancestors.
- **Repealed sections** stay in the text as placeholders, such as '[Repealed, 2001, c. 5, s. 5]', each with its own `inforce-start-date`.
- **Coverage** is per file. The repository's first commit is 2021-02-25, but its first load already held consolidations back to 2006-03-22. So C is the pit-date of a file's earliest held version: from 2006-03-22 to 2026-06-19 for the files read here. **Nothing before a file's C can be decided from the repository.**
- A rendition is one pit-date, read from the latest commit that carries it. Several commits often carry one pit-date: the Food and Drug Regulations have 46 commits and 33 pit-dates.

## The 149 references to repealed sections

| Result | Case or reason | Rows | Lexifina kind |
|---|---|---:|---|
| resolved at another date | ended before coverage | 83 | `refToInactive` |
| | ended after the source | 12 | `refToInactive` |
| undetermined | source before coverage | 54 | |

None is resolved, because on D each target holds only a placeholder. The 149 sit in 36 instruments; 42 placeholders say 'repealed before coming into force'. Every `broken_by` here is `stated`: the placeholder names the repealing provision.

**Ended before coverage, 83 rows.** The earliest held rendition already shows the target as a placeholder. 34 of them say the section was repealed before it came into force, so it never applied. The ended day is the placeholder's `inforce-start-date`. In 31 rows that day falls before C and can be a repeal day. In 52 it equals C, so it's probably the day the publisher loaded the text, and the repeal day stays unknown.

**Ended after the source, 12 rows.** These references held a window: the target was printed on S and later became a placeholder. They are 6 references, each in English and French.

| Source | Target | Printed | Ended | Repealed by |
|---|---|---|---|---|
| B-9.8595 s. 435 | s. 434 | 2022-06-23 to 2024-01-21 | 2024-01-22 | 2023, c. 29, s. 19 |
| B-9.8596 s. 227 | s. 213, 221, 224 | 2024-06-20 to 2026-03-25 | 2026-03-26 | 2026, c. 3, s. 244 or 245 |
| Y-0.2 s. 18 | s. 4 | 2013-06-19 to 2025-12-31 | 2026-01-01 | 2008, c. 20, s. 3 |
| SOR/2024-132 s. 76 | s. 83 | 2024-06-17 to 2025-06-16 | 2025-06-17 | SOR/2024-132, s. 83.1 |

By reading, two of these don't add up. Y-0.2 s. 4 was printed for twelve years before a placeholder dated 2026-01-01 said it was 'repealed before coming into force' by an Act of 2008. For B-9.8596 s. 224, the English placeholder names s. 245 and the French one art. 244.

**Undetermined, 54 rows.** The target was printed inside coverage, but S is older than C, so whether it was printed on S is unknown. S falls in 2018 for 36 rows, 2014 for 10, 2010 for 4, 2015 for 2 and 2012 for 2. 32 come from one Act, the Greenhouse Gas Pollution Pricing Act (G-11.55).

**Words check (core 6.2, mechanical).** All 149 pass. Here a tag's words are the number itself, so the check catches only malformed tags.

## The 101 and the 31

| List | Result | Case or reason | Rows | Lexifina kind |
|---|---|---|---:|---|
| internal | dangling | | 101 | `danglingRef` |
| external | outside core 6.5 | `act_level_reference` | 31 | |

**101 dangling.** No held rendition of the citing instrument, from its C on, prints or marks a section with that number. Issue [#59](https://github.com/richardsondx/lean-canadian-law/issues/59) in his repository (alan-yahya, 2026-12-10) reads the same 101 and finds one fault in the law. This run adds S and C to each row. For the 25 rows with S before C, it also reads the Justice Laws Website's point-in-time version in force on S. None of the 25 prints a section with that number (`results/site-check.csv`). A site page isn't a held rendition, so it changes no result.

The XML around the tag sorts 92 of the 101 into patterns, by a program's regular expressions that nobody has checked:

| Pattern | Rows | Example |
|---|---:|---|
| `reserved_number`: the tag sits in a reserved note, '[900.10 to 900.12 reserved]' | 28 | Canadian Aviation Regulations, 0040 |
| `schedule_originating_ref`: a schedule heading's '(Subsection 19(3))' | 21 | SOR/86-959 sch. 8, 0033 |
| `names_another_instrument`: the words after the tag name another Act or regulation | 16 | 'section 180 of the Jobs and Growth Act, 2012', 0001 |
| `prefix_outside_tag`: 'B.' outside, '25.013' inside | 15 | Food and Drug Regulations, 0009 |
| `tag_splits_number`: '2' outside, '9.04' inside | 4 | P-7.01, 0007 |
| `punctuation_in_tag`: '3,' for section 3 | 4 | SOR/2022-209, 0031 |
| `not_a_section_number`: '(1)', '(f)', 'q)' | 4 | SOR/2011-17, 0026 |
| none of these | 9 | |

49 rows have no S, because the tag sits outside every section. Core 6.5 calls them dangling all the same. Whether such a tag is a reference at all is ANNEX-QUESTIONS.md question 9.

**31 with no result.** Each link names a whole regulation, not a unit, so core 6.5 gives it no result. #59 says the same of these 31: each link is the publisher's file key for a regulation made by a section of an Act. This run adds when the publisher held each one. The Fuel Charge Regulations, for example, are held in 7 renditions from 2020-12-04. The Digital Services Tax Regulations (SOR/2024-1597) are marked '[Repealed]' in `lookupfull.xml` while their file is still in the repository.

## Five examples

**Ended after the source: `ca-lcl-t003`.** Budget Implementation Act, 2022, No. 1 (B-9.8595) s. 435: 'This Division, except sections 430 and 434, comes into force...'. S and C are both 2022-06-23. Section 434 is printed until 2024-01-21, last in the rendition of 2023-11-02, and is a placeholder from 2024-01-22: '[Repealed, 2023, c. 29, s. 19]'. `sha256:6e0feb6253ba07fa8663cab9405099f66c2beff948551116b1beea532ab9f124`.

**Ended before coverage: `ca-lcl-t001`.** Budget Implementation Act, 2017, No. 1 (B-9.859) s. 402(5) cites 'Sections 357 and 359'. S is 2018-12-13 and C is 2021-01-01. No held rendition prints s. 359. The first holds '[Repealed before coming into force, 2018, c. 27, s. 508]', dated 2018-12-13. `sha256:3ce76b6aa94d0a936f935c05f384077a84a196ad22271568a9050e43801aba7a`.

**Undetermined: `ca-lcl-t022`.** E-1.6 s. 64(1)(l) cites 'paragraph 51(1)(b)'. S is 2014-07-01 and C is 2015-01-15. Section 51 is printed from 2015-01-15 to 2025-12-31 and is a placeholder after that. Whether it was printed on S is unknown.

**Dangling, prefix outside the tag: `ca-lcl-0009`.** Food and Drug Regulations (C.R.C., c. 870) B.25.010: 'Subject to section B.<tag>25.013</tag>'. None of 33 held renditions prints a section '25.013'; each prints B.25.013. `sha256:eea56f5d57b1307ed80d800a10ffc8e76b5df10bee33f737bb4f5cdc3138081f`.

**Dangling, another Act: `ca-lcl-0001`.** Bridge To Strengthen Trade Act (B-8.05) s. 18(1): '...the coming into force of section <tag>180</tag> of the Jobs and Growth Act, 2012...'. S is 2012-12-14 and C is 2019-08-28, so the row carries `source_before_coverage`. The site's version from 2012-12-14 prints 28 sections and no 180. `sha256:6dbd3501c08309a05dcd950d3c585b5b140454efc51d9b2cf3dd58700703f4f0`.

## Controls

The program was run on 50 references whose answer is known (`controls/`). 25 sound ones, drawn with seed 20261211 from 23,011 tagged references that his generator resolves to a live section, all came out resolved. 25 seeded ones, the same references with 'zq' added to the target's number, all came out dangling. That shows the program resolves and rejects plain cases. It says nothing about the hard ones above.

## Checks

- **Schema checks.** `checker/run runs/ca` and `check law runs/ca` print the same: 275 rows, 497 checks, 0 failures.
- **Replay.** `src/run.py` makes no request and writes the same bytes on each run. `src/site.py` with `CA_OFFLINE=1` reads only its cache and writes the same `site-check.csv`.
- **Caveats.** Every row carries `not_authentic`, with `authentic_in` left open. 250 rows carry `no_shown_window`: the repository shows no day its renditions were published. 79 carry `source_before_coverage`.

## Limits

- A target is matched by section label in any context of its file, while his identity is context plus number. That can only resolve more often than his rule, and it resolved none of the 101.
- A pit-date is the day a consolidation took effect. A commit date is when the repository showed it, and the run uses it only to choose among commits. Neither is a publication date on the site: for the Food and Drug Regulations the site lists 29 versions from 2020-09-28 on, and git holds 33 pit-dates.
- English and French are read as separate files, as he reads them, so most findings appear twice.
- `lake build` wasn't run. Nothing here depends on his Lean.

## What this does not show

- That a reference is wrong. A result says what the publisher printed and when, not what the drafter meant.
- That any pattern class is right. A program assigned them and nobody read the rows.
- Anything about provincial law, plain-text references, definition faults or the 28,149 other external rows.

## Run it

`src/README.md` says what the program needs and what a check from an empty cache costs.

```
python3 -I -B runs/ca/src/reproduce.py              # his generator, output under work/cache/ca/
python3 -I -B runs/ca/src/run.py                    # all 281 rows and the controls, no network
CA_OFFLINE=1 python3 -I -B runs/ca/src/site.py      # site check from the cache only
```
