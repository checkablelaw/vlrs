# Recheck of eu-law-lean's references to ended acts

This is a trial run under no annex, not reviewed. VLRS 0.1.0-beta.1 has an annex for the Netherlands only, so this isn't a VLRS run: it claims no conformance level, writes no `formalisation.json` and no fault rows under an annex. Nobody has reviewed these rows, so it makes no precision claim.

Of the 879 references eu-law-lean lists between EU acts, read from the EU's register on 11 December 2026, **851 point at an act that had ended on that day, and 399 of those have no clause on the repeal chain that carries the reference to an act in force**. 15 of the 399 are amendments eu-law-lean calls spent, so the count is 384 without them; which one holds is a question for an annex. For 280 a clause carries the reference to an act in force, 172 couldn't be read, and 28 rows stay undetermined. A program computed every result from the register's dates, flags and English texts, so each is mechanical, except where a row's `basis` or `carried_over_basis` says a person read an article.

## What was checked

[eu-law-lean](https://github.com/ValentinStrach/eu-law-lean) by Valentin Strach (Apache-2.0) models EU law in Lean and checks its cross-references against the EU's register. At commit `f99c48de` it gives 879 rows: 223 from four domain lists (digital, consumer, transport, agriculture), 636 from a bulk run over EU law in force, and 20 from the 9 stale references it verified by hand (class A). A row links a source act to a target act; it names no unit and quotes no words. `SOURCE.md` says where each list comes from, and that his head on 11 December changes none of the 879.

The run asks of each row: on 11 December 2026 (D), had the target act ended? If so, when, against the day the source took effect? And does the act that ended it carry references over to a successor that is in force?

## The method in short

1. Read the target act's dates from the register, Cellar: in-force flag, entry into force, every stated end of validity, and the acts that repealed it. The target act stands in for the unit, so this is core 6.5 by analogy, not a core result.
2. Read the source act as adopted, in the register's English text, and check that it names the target's number. S is the source act's first entry into force, passing over 1001-01-01, a placeholder the register states beside real days.
3. Compare. The target ended after S, on S or before S. Where the register states several ends that give different cases, or flags the target not in force with no real end, or the act as adopted doesn't name the target, the row is undetermined with one reason.
4. Follow the carry-over. For each act the register says repealed the target, find the article that repeals it and a clause whose own words construe references to it as references to a successor. If the successor has ended too, test the act that ended it, up to six links, until the chain reaches an act in force on D.

The register is read straight from its SPARQL endpoint and its content negotiation, not through Bron, so every row says 'read from the register, not through Bron'. The program is in `src/`.

## Counts

| | Class A | Domain lists | Bulk | All |
|---|---:|---:|---:|---:|
| Rows | 20 | 223 | 636 | 879 |
| Ended on D (`resolved_at_other_date`) | 20 | 205 | 626 | **851** |
| of which ended after the source took effect | 17 | 180 | 521 | 718 |
| ended before it | 3 | 24 | 86 | 113 |
| ended on the day it took effect | 0 | 1 | 19 | 20 |
| Ended, no clause on the chain | 19 | 31 | 349 | **399** |
| of which spent amendments by eu-law-lean | 0 | 9 | 6 | 15 |
| Ended, the chain carries it to an act in force | 0 | 157 | 123 | 280 |
| Ended, chain unread | 1 | 17 | 154 | 172 |
| Undetermined | 0 | 18 | 10 | 28 |

With the 172 unread rows, the rows with no clause number between 399 and 571, or between 384 and 555 without spent amendments. On the first link alone, 343 have no clause, 340 have one and 168 are unread. Of the 486 operative candidates in the bulk list, 481 ended: 312 with no clause on the chain, 52 with one and 117 unread.

## What changed since the first full run

The first full run read the same 879 rows from the same cache. Valentin's hand check of EU digital law (`COMPARE-HANDCHECK.md`) found a bug in it and two blind spots. Three changes follow, and none of them took a new request.

- **The chain step read an act as ended when it was not.** The register can state a past end and an open one, 9999-12-31, for the same act, with the in-force flag set: 2015/2302, 2011/83 and 1306/2013 are like that. The chain step took the past end. Now an open end with the flag set counts as in force. 33 rows move from unread to carried, 30 of them ended rows: carried 250 to 280, unread 202 to 172, no clause 399 unchanged. On 8 more rows the chain still carries but stops one link earlier, at 1306/2013. Mechanical.
- **A unit-kind column.** `unit_kind` says where the target's number first stands in the source as adopted: `article`, `annex`, `recital_only`, `title_or_citations`, `after_done_at` (mostly footnotes), or `unread` where the program has no number form or no English text. It changes no case.
- **Spent amendments as their own column.** `spent_amendment` is true where eu-law-lean's status is `spentAmendment`: 49 rows, of which 15 are in the 399. Whether an amending reference that did its work still counts as a reference is a question for an annex, so the count is given both ways and the run picks neither.

A fourth change came later, while the rows were written out for eu-law-lean, and it took no new request either. **S was the register's placeholder.** For 10 source acts the register states 1001-01-01 as an entry into force beside real days, and the program took the earliest day as S. That hit 45 rows; one was undetermined for another reason, so 44 changed. Now the program passes over the placeholder. 41 rows keep their case with a real S. 3 move from ended after the source to ended before it: Regulation 2026/467, in force from 27 February 2026, cites Regulations 2018/1092 and 2023/1525, which ended on 1 January 2021 and 1 July 2025; Regulation 178/2002, in force from 21 February 2002, cites Directive 89/622/EEC, which ended on 18 July 2001. No source has the placeholder alone. Mechanical, with a test in `src/`.

One blind spot stays a stated limit: the run reads the source as adopted, not as it stands on D, so a reference that a later amendment removed still counts (see Limits).

## Where the reference stands

| `unit_kind` | Ended rows (851) | Ended, no clause (399) |
|---|---:|---:|
| `article` | 634 | 339 |
| `annex` | 49 | 33 |
| `recital_only` | 120 | 20 |
| `after_done_at` | 22 | 3 |
| `title_or_citations` | 4 | 2 |
| `unread` | 22 | 2 |

So at least 120 of the 851, and 20 of the 399, cite the target only in a recital. 'At least', because an article that names the target can still be spent or transitional. The scan reads the act as adopted, so an article amended away later still counts as an article. All 20 class A rows stand in an article (17) or an annex (3).

## Against eu-law-lean, row by row

Ended rows only:

| eu-law-lean says | Chain: no clause | Chain: carries | Unread |
|---|---:|---:|---:|
| `replacedWithoutClause` (473) | 364 | 60 | 49 |
| `covered` (198) | 0 | 194 | 4 |
| `noSuccessor` (113) | 0 | 0 | 113 |
| `spentAmendment` (41) | 15 | 25 | 1 |

No row eu-law-lean calls covered comes out without a clause here. The 60 rows where eu-law-lean finds no clause and this run finds one sit on 37 first links. For 59 of them I read the clause the program found (basis reading). Most are plain: Article 30 of Regulation 1784/2003 reads 'References to the repealed Regulation shall be construed as references to this Regulation and shall be read in accordance with the correlation table in Annex IV'. Three kinds aren't plain:

- Four rows cite the comitology Decision 1999/468/EC. Article 13 of Regulation 182/2011 maps procedures rather than construing references, and eu-law-lean sets these aside on purpose as a horizontal rule.
- Ten rows rest on Article 4 of Directive 2004/41/EC, which construes references 'as the context demands'.
- In `eu-ell-0247`, Article 36 of Directive 96/23/EC repeals other directives and deletes only Article 4(3) of Directive 71/118/EEC, the target. Its paragraph 3 construes references to the acts it repealed, so on my reading it doesn't carry references to 71/118. The row keeps the program's mechanical result, and this line records my reading.

Why eu-law-lean missed the rest, this run can't tell. Its report says it fetched the text of 1 115 of 2 251 repealing acts, which may be part of it (a guess).

## Class A

All 20 ended on D, and 19 have no clause on the chain. In case 1 the first link carries (Article 72 of Regulation 1307/2013) and the second doesn't: Article 154 of Regulation 2021/2115 repeals 1307/2013, and its paragraph 3 covers only references in 2021/2115 itself. That's what eu-law-lean's report says. Case 9 (702/2014) is unread, because the block exemption expired and the register names no act that ended it. In case 2 (2019/1149 citing 1271/2013) the target ended on 1 January 2019, before the source took effect, on my reading of Article 113 of Delegated Regulation 2019/715.

## Undetermined and unread

**Undetermined, 28.** 14 because the register states several ends that give different cases (`several_ends_stated`). 11 because the act as adopted doesn't name the target, so the reference came by an amendment this run didn't trace (`source_date_unknown`). 3 because the register flags the target not in force and states no real end (`end_not_stated`): Recommendation 2003/311/EC, and Decisions 2004/9/EC and 2004/10/EC, whose only stated end is 9999-12-31.

**Unread, 172.** In 117 the register names no act that ended the target; eu-law-lean calls 113 of them `noSuccessor`, so the two agree. In 45 the program found no article in the repealing act that repeals the target. In 6 the target is named only in an annex of the repealing act, which may list it as an act that amended the one repealed. In 4 a later link on the chain wasn't read.

## Through Bron, the pilot stopped

Before this run, a pilot of 60 rows (the 20 class A rows and 40 drawn with seed 20261211 from the domain lists) was read through Bron. All 60 came out undetermined: Bron holds only the EU acts the register flags in force, and eu-law-lean reports a reference only when its target is not in force, so Bron held no rendition of 59 targets. The 60th names an act, not a unit. The same 60 rows read from the register gave 55 resolved at another date and 5 undetermined, all 60 with the same case and date as the full run. The pilot's rows are in `pilot/`; `BRON-GAPS.md` lists what Bron lacks for EU acts.

**What a reader of the register lacks that Bron has.** The register gave every date this run needs, but none of what makes a Dutch row checkable:

- a fingerprint of the bytes read. The register's answers carry no hash, so the cache's file names are the only pin;
- spans that place the reference inside the source unit. The run finds the target's number in a unit's text, but can't point to where;
- the day the register showed each answer. Cellar answers as it stands today, so every date here is `windows_as_stated_now`, read on 2026-12-11;
- one in-force window per rendition. The register gives dates per act, so one act can have several ends and a flag that contradicts them.

## Limits

- The clause test is a pattern over English text, with no measured precision or recall. It reads that a clause exists, not the correlation table, so it can't say whether the cited unit has a counterpart in the successor.
- The source is read as adopted, not as it stands on D. A reference a later amendment removed still counts: `eu-ell-0083` and `eu-ell-0095` cite Regulation 524/2013, and by eu-law-lean's reading Directive 2025/2647 has since replaced those references. Reading the source on D through the register means reading consolidations, which have the gaps `ANNEX-QUESTIONS.md` 6 and 8 describe.
- A successor counts as in force when the register flags it so and states no end before D, or states an open end with the flag set. That inherits the register's own contradictions (`BRON-GAPS.md` 3).
- In 117 ended rows the repeal article keeps the old act applying in some cases. The rows record that in `continues_to_apply` and don't act on it.
- `unit_kind` comes from the same pattern over the act as adopted and doesn't say whether an article is spent or transitional.
- An Annex EU would have to settle act-level references, recitals, spent amendments, correlation tables, authenticity and acts with several stated ends: `ANNEX-QUESTIONS.md` lists 20 questions.

## Files

- `input.csv`: the 879 rows as extracted from eu-law-lean.
- `results/results.csv`: one row per reference, with the register's dates, the case, the carry-over on the first link and on the chain, `unit_kind` and `spent_amendment`. `results/rows.jsonl` holds the same rows with every request each one rests on (`calls`). `results/summary.json` holds the counts.
- `pilot/`: the 60-row pilot, through Bron and through the register.
- `COMPARE-HANDCHECK.md`: this run against Valentin's hand check of EU digital law.
- `ANNEX-QUESTIONS.md`, `BRON-GAPS.md`, `SOURCE.md`.

## Check it

`src/README.md` says how to replay the run. From the cache, the replay makes no request and writes `results/` byte for byte the same.

Neither VLRS checker reads a trial folder. `check law runs/eu` and `checker/run runs/eu` both exit 2 and answer that it is neither a standard's folder nor a run's folder. A run's folder holds `formalisation.json`, and that needs an annex.
