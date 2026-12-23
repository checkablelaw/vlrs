# Recheck of eu-law-lean's references to ended acts

This is a trial run under no annex, not reviewed. VLRS 0.1.0-beta.1 has an annex for the Netherlands only, so this isn't a VLRS run: it claims no conformance level, writes no `formalisation.json` and no fault rows under an annex. Nobody has reviewed these rows, so it makes no precision claim.

Of the 879 references eu-law-lean lists between EU acts, read from the EU's register on 11 December 2026, **813 point at an act that had ended on that day, and 371 of those have no clause on the repeal chain that carries the reference to an act in force**. 15 of the 371 are amendments eu-law-lean calls spent, so the count is 356 without them; which one holds is a question for an annex. For 276 a clause carries the reference to an act in force, 166 couldn't be read, and 66 rows stay undetermined. These counts are those of the tenth change, of 23 December 2026, below. A program computed every result from the register's dates, flags and English texts, so each is mechanical, except where a row's `basis` or `carried_over_basis` says a model read an article, as 'Who read' below sets out.

## What was checked

[eu-law-lean](https://github.com/ValentinStrach/eu-law-lean) by Valentin Strach (Apache-2.0) models EU law in Lean and checks its cross-references against the EU's register. At commit `f99c48de` it gives 879 rows: 223 from four domain lists (digital, consumer, transport, agriculture), 636 from a bulk run over EU law in force, and 20 from the 9 stale references it verified by hand (class A). A row links a source act to a target act; it names no unit and quotes no words. `SOURCE.md` says where each list comes from, and that his head on 11 December changes none of the 879.

The run asks of each row: on 11 December 2026 (D), had the target act ended? If so, when, against the day the source took effect? And does the act that ended it carry references over to a successor that is in force?

## The method in short

1. Read the target act's dates from the register, Cellar: in-force flag, entry into force, every stated end of validity, and the acts that repealed it. The target act stands in for the unit, so this is core 6.5 by analogy, not a core result.
2. Read the source act as adopted, in the register's English text, and check that it names the target's number. S is the earliest date the register lists as the source's entry into force that falls on or after the act's own date: its document date, the date its title prints, and 18 April 1951 at the earliest. The register lists application dates and placeholders such as 1001-01-01 under the same heading, and these are never S.
3. Compare. The target ended after S, on S or before S. Where the repealing clause names the register's end of validity or a later day as the day of repeal, that day is the end. The row is undetermined, with one reason, in six cases: the register states several ends and no reading of the repealing act settles which holds; it flags the target not in force with no real end; it states an end before the cited act's own date; a model's reading of the repealing act says the register's end doesn't end the whole act; the act as adopted doesn't name the target; or S is before the cited act's own date.
4. Follow the carry-over. For each act the register says repealed the target, find the article that repeals it and a clause whose own words construe references to it as references to a successor. If the successor has ended too, test the act that ended it, up to six links, until the chain reaches an act in force on D.

The register is read straight from its SPARQL endpoint and its content negotiation, not through Bron, so every row says 'read from the register, not through Bron'. The program is in `src/`.

## Counts

| | Class A | Domain lists | Bulk | All |
|---|---:|---:|---:|---:|
| Rows | 20 | 223 | 636 | 879 |
| Ended on D (`resolved_at_other_date`) | 16 | 200 | 597 | **813** |
| of which ended after the source took effect | 16 | 177 | 500 | 693 |
| ended before it | 0 | 22 | 94 | 116 |
| ended on the day it took effect | 0 | 1 | 3 | 4 |
| Ended, no clause on the chain | 16 | 28 | 327 | **371** |
| of which spent amendments by eu-law-lean | 0 | 9 | 6 | 15 |
| Ended, the chain carries it to an act in force | 0 | 156 | 120 | 276 |
| Ended, chain unread | 0 | 16 | 150 | 166 |
| Undetermined | 4 | 23 | 39 | 66 |

With the 166 unread rows, the rows with no clause number between 371 and 537, or between 356 and 522 without spent amendments. On the first link alone, 315 have no clause, 336 have one and 162 are unread. Of the 486 operative candidates in the bulk list, 455 ended: 290 with no clause on the chain, 52 with one and 113 unread.

## What changed since the first full run

The first full run read the same 879 rows from the same cache. Valentin's hand check of EU digital law (`COMPARE-HANDCHECK.md`) found a bug in it and two blind spots. Three changes follow, and none of them took a new request.

- **The chain step read an act as ended when it was not.** The register can state a past end and an open one, 9999-12-31, for the same act, with the in-force flag set: 2015/2302, 2011/83 and 1306/2013 are like that. The chain step took the past end. Now an open end with the flag set counts as in force. 33 rows move from unread to carried, 30 of them ended rows: carried 250 to 280, unread 202 to 172, no clause 399 unchanged. On 8 more rows the chain still carries but stops one link earlier, at 1306/2013. Mechanical.
- **A unit-kind column.** `unit_kind` says where the target's number first stands in the source as adopted: `article`, `annex`, `recital_only`, `title_or_citations`, `after_done_at` (mostly footnotes), or `unread` where the program has no number form or no English text. It changes no case.
- **Spent amendments as their own column.** `spent_amendment` is true where eu-law-lean's status is `spentAmendment`: 49 rows, of which 15 have no clause on the chain. Whether an amending reference that did its work still counts as a reference is a question for an annex, so the count is given both ways and the run picks neither.

A fourth change came later, while the rows were written out for eu-law-lean, and it took no new request either. **S was the register's placeholder.** For 10 source acts the register states 1001-01-01 as an entry into force beside real days, and the program took the earliest day as S. That hit 45 rows; one was undetermined for another reason, so 44 changed. Now the program passes over the placeholder. 41 rows keep their case with a real S. 3 move from ended after the source to ended before it: Regulation 2026/467, in force from 27 February 2026, cites Regulations 2018/1092 and 2023/1525, which ended on 1 January 2021 and 1 July 2025; Regulation 178/2002, in force from 21 February 2002, cites Directive 89/622/EEC, which ended on 18 July 2001. No source has the placeholder alone. Mechanical, with a test in `src/`.

A fifth change corrects published numbers, and it too took no new request. **S and the ends were read wrong in three ways.** A second review found them: we ran it ourselves, in a separate model session that hadn't seen the work. 39 rows change case and 28 change their end:

- **S took application dates.** The register lists, under entry into force, dates from which an act applies, and some lie before the act was adopted. Regulation 2021/947, adopted in June 2021, lists 1 January 2021. The program took the earliest, so S came before the act existed. Now S is the earliest listed date on or after the act's own date. 16 rows move from ended on the day the source took effect to ended before it, and 1 (eu-ell-0731) from after to before.
- **S took other placeholders.** 1002-02-02 is a placeholder like 1001-01-01. In 2 rows no listed date falls on or after the act's own date, so S is unknown and the row is undetermined (`source_date_unknown`): eu-ell-0233 and eu-ell-0579.
- **Several stated ends were settled by the latest.** Where the register states several ends that gave the same case, the row took the latest end. That case rested on an end nobody had shown to hold. Now several ends leave the row undetermined unless a reading of the repealing act settles which holds. 20 rows move to `several_ends_stated`, among them class A case 9. In 6 rows citing Regulation 1271/2013 a reading does settle it: Article 113 of Delegated Regulation 2019/715 repeals it from 1 January 2019, so their end moves from 1 January 2020 to that day, basis reading.

Rows now also give `source_in_force_from`, the S the program used, so a reader needn't recompute it. Mechanical, with 10 tests in `src/`.

A sixth change corrects three more faults, and it took no new request. A further review of the published files found them: we ran it ourselves, in a separate model session that hadn't seen the work. 11 rows whose S is unknown still gave the source act's own day as S; now they state none. 17 rows settled by a reading kept the sentence 'no reading of the repealing act settles which holds' beside the reading that settles it; their explanation now gives the stated ends and the reading. And the register pilot in `pilot/` still showed the rule of 11 December; it's now replayed with the full run's rule. No case and no end changes in the full run.

A seventh change applies readings of repealing acts that were made for lean-eu-law and hadn't reached this run, and it took no new request. A third review found the gap; we ran it ourselves, in a separate model session that hadn't seen the work. Two readings change rows. Articles 279 and 280 of Regulation 2024/2509 repeal Regulation 2018/1046 and apply from 30 September 2024, so its 6 rows move from undetermined (`several_ends_stated`) to ended after the source, on 30 September 2024: eu-ell-0052, 0055, 0208, 0214, 0216 and 0219. Articles 72(2) and 74 of Regulation 1307/2013 repeal Regulation 73/2009 and apply from 1 January 2015, and Article 74 doesn't bring Article 72(2) forward, so 73/2009 ended on 1 January 2015, not on 1 January 2014 as the register states. Its 8 rows keep their case and move their end: eu-ell-0159, 0211, 0417, 0479, 0490, 0507, 0860 and 0861. All 14 now have basis reading. A third reading, Article 96(1) of Regulation 987/2009, gives the register's own end for Regulation 574/72; its 2 rows keep the mechanical basis and note the reading. The readings made for lean-eu-law also cover 2913/92, 1234/2007 and 2000/29, whose repeals settle no single end, so their 5 rows here stay as they were. They cover 1225/2009 and 539/2001 too, and give the register's own end for both. Ended rows go from 829 to 835, carried from 271 to 277, and undetermined from 50 to 44. No clause stays at 390. The program's part is mechanical, with 4 more tests in `src/`; the readings are reading.

An eighth change takes every reading from one file, `src/readings.json`, and it took no new request. This run, the rows proposed to eu-law-lean and the `vlrs/` folder proposed to lean-eu-law all build from that file, so the three give one end for each act read. It holds 64 readings that give one end and 15 that give none. 4 rows move their end one day earlier and keep their case: eu-ell-0001 and eu-ell-0069 cite Directive 98/27/EC, which ended on 29 December 2009, not 30 December; eu-ell-0012 cites Directive 94/47/EC, which ended on 23 February 2009, not 24 February; eu-ell-0765 cites Directive 2004/22/EC, which ended on 20 April 2016, not 21 April. In each, the repeal took effect on the day the register gives as the act's end of validity, and the run had added a day to it. 37 more rows now quote a reading in their explanation and keep their result: a reading that gives the register's own end, or one that gives no end for the whole act. No count changes. The program's part is mechanical, with 3 more tests in `src/`; the readings are reading.

A ninth change adds three rules to the program, and it took no new request. A fourth review of the published rows found the faults they fix; we ran it ourselves, in a separate model session that hadn't seen the work. First, where the register states one end and the repeal clause a row quotes in `repeal_words` names that day or a later one as the day of repeal, that day is the end. A program found these clauses and no model read them, so the rows keep the mechanical basis. 13 rows on 10 acts end one day earlier, because their clause names the register's end of validity as the day of repeal: eu-ell-0014, 0068, 0242, 0243, 0248, 0249, 0275, 0719, 0720, 0770, 0773, 0777 and 0790. eu-ell-0421 and eu-ell-0423 end on 1 January 2011, the day Regulations 1095/2010 and 1094/2010 repeal Decisions 2009/77/EC and 2009/79/EC, not on 16 December 2010. None of the 15 changes its case. The run writes these clauses into `src/readings.json`, with the clauses that leave the register's end standing (see Limits), so the rows proposed to eu-law-lean and lean-eu-law can take them. Second, a model's reading that says the register's end doesn't end the whole act takes that end away, so 3 rows become undetermined. In eu-ell-0853 the register's end for Directive 70/524/EEC is that of its Article 16 only. In eu-ell-0149 and eu-ell-0808, the text of Regulation 952/2013 as served repeals Regulation 2913/92 from 1 June 2016, and the register gives 1 May 2016. Third, an end before the cited act's own date is no end. The register ends Regulation 2175/88 of 18 July 1988 on 31 December 1987, so eu-ell-0297 and eu-ell-0344 become undetermined. Ended rows go from 835 to 830, carried from 277 to 274, unread from 168 to 166 and undetermined from 44 to 49. No clause stays at 390. In 8 more rows only the wording of a quoted note changes. 18 rows whose clause names another day than the end, or two days, now say so in their explanation (see Limits). The program's part is mechanical, with 8 more tests in `src/`; the readings are reading.

A tenth change, on 23 December 2026, corrects published numbers, and it took no new request. A blind sample of the published rows found it; we drew it ourselves and checked the rows against the Official Journal. **Two readings of repealing acts were wrong, and a third was missing.**

- **Regulation 1271/2013 has no one end.** Article 113 of Delegated Regulation 2019/715 reads 'Delegated Regulation (EU) No 1271/2013 is repealed with effect from 1 January 2019. However, Articles 32 and 47 of that Regulation shall continue to apply until 31 December 2019.' The reading quoted only the first sentence. With both, no one day ends the whole act, and the register states two ends, 31 December 2018 and 31 December 2019, so the reading becomes a note and the 15 rows on 1271/2013 are undetermined (`several_ends_stated`). This takes back the part of the fifth change that settled them. In 3 the run was wrong on the text, because the source names Article 32 itself, which still applied when the source took effect: eu-ell-0049 and eu-ell-0601 (Regulation 2019/881, Article 24(2)) and eu-ell-0594 (Regulation 2019/127). They had said the target ended before the source took effect. The other 12 aren't shown wrong, but a result for the whole act can't rest on one end when two of its articles outlive the repeal. 6 of them had ended after the source took effect (eu-ell-0548, 0549, 0583, 0586, 0587 and 0588) and 6 before it (eu-ell-0596, 0602 and 0604, and class A case 2, eu-ell-0862, 0863 and 0864).
- **Directive 85/374/EEC ended on 9 December 2026.** Article 21 of Directive 2024/2853 reads 'Directive 85/374/EEC is repealed with effect from 9 December 2026. However, it shall continue to apply with regard to products placed on the market or put into service before that date.' No reading had been made, and the register states 8 December 2026 and 9999-12-31. So eu-ell-0004 and eu-ell-0060 move from undetermined to ended after the source took effect, on 9 December 2026, with basis reading. The second sentence keeps the directive applying to older products; the rows record that in `continues_to_apply` and don't act on it, as for other acts (see Limits).
- **Regulation 2343/2002 has no one end either.** Article 115 of Regulation 1271/2013 reads 'Regulation (EC, Euratom) No 2343/2002 is repealed with effect from 1 January 2014. However, Article 40 shall continue to apply until 31 December 2014 and paragraphs 4 and 7 of Article 27 shall continue to apply until 31 December 2015.' No model had read it. The register states one end, 31 December 2013, and the reading takes it away as the ninth change's second rule says, so eu-ell-0424, 0438, 0439 and 0441 move from ended after the source took effect to undetermined (`end_disowned_by_reading`), with basis reading. Their sources took effect in 2009 and 2010, before any of the three days, so the case doesn't depend on the day; the rule needs one end for the whole act, and the text gives none.

Ended rows go from 830 to 813: ended after the source from 701 to 693, and before it from 125 to 116. Undetermined goes from 49 to 66, carried from 274 to 276, and no clause from 390 to 371, or from 375 to 356 without spent amendments. Rows with basis reading go from 38 to 29, and in the pilot from 10 to 7; the pilot follows the full run, so it now gives 54 rows ended and 6 undetermined. The three readings are in `src/readings.json`, each with the day it was read in `read_on`. `COMPARE-HANDCHECK.md` compared the run as it stood on 13 December, so its row 18 still says what that run said. The `vlrs/` folder proposed to lean-eu-law at `02fe558` builds from the same `readings.json`: 42 of its rows that a model read rest on the reading taken back here, and they haven't been rebuilt (`src/README.md`).

**This change wasn't replayed from the cache.** The register's answers of 11 December are in no repository or export of ours; only the list of the 3 279 requests the cache holds is. A fetch from an empty cache would read the register as it stands now, not as it stood on 11 December, so the run doesn't use one. The 21 rows were rebuilt with the program's own `decide()` and `reading_for()`, from the register's dates each published row states and from the Official Journal texts of 2019/715, 2024/2853 and 1271/2013, read from Cellar on 23 December 2026. Every other row is the published row, unchanged. With the readings as they were, the same build gives the three published files byte for byte. A replay from the cache, once it's back, should give these files byte for byte, and until it does, that is unchecked. The program's part is mechanical, with 4 more tests in `src/`; the readings are reading.

One blind spot stays a stated limit: the run reads the source as adopted, not as it stands on D, so a reference that a later amendment removed still counts (see Limits).

## Where the reference stands

| `unit_kind` | Ended rows (813) | Ended, no clause (371) |
|---|---:|---:|
| `article` | 591 | 312 |
| `annex` | 49 | 33 |
| `recital_only` | 126 | 20 |
| `after_done_at` | 21 | 2 |
| `title_or_citations` | 4 | 2 |
| `unread` | 22 | 2 |

So at least 126 of the 813, and 20 of the 371, cite the target only in a recital. 'At least', because an article that names the target can still be spent or transitional. The scan reads the act as adopted, so an article amended away later still counts as an article. All 16 ended class A rows stand in an article (13) or an annex (3).

## Against eu-law-lean, row by row

Ended rows only:

| eu-law-lean says | Chain: no clause | Chain: carries | Unread |
|---|---:|---:|---:|
| `replacedWithoutClause` (448) | 339 | 60 | 49 |
| `covered` (195) | 0 | 191 | 4 |
| `noSuccessor` (108) | 0 | 0 | 108 |
| `spentAmendment` (40) | 15 | 24 | 1 |
| `supersededBySource` (4) | 1 | 1 | 2 |
| `invalidated` (2) | 0 | 0 | 2 |
| no status: the class A rows of its report (16) | 16 | 0 | 0 |

No row eu-law-lean calls covered comes out without a clause here. The 60 rows where eu-law-lean finds no clause and this run finds one sit on 37 first links. For 59 of them a model read the clause the program found (basis reading). Most are plain: Article 30 of Regulation 1784/2003 reads 'References to the repealed Regulation shall be construed as references to this Regulation and shall be read in accordance with the correlation table in Annex IV'. Three kinds aren't plain:

- Four rows cite the comitology Decision 1999/468/EC. Article 13 of Regulation 182/2011 maps procedures rather than construing references, and eu-law-lean sets these aside on purpose as a horizontal rule.
- Ten rows rest on Article 4 of Directive 2004/41/EC, which construes references 'as the context demands'.
- In `eu-ell-0247`, Article 36 of Directive 96/23/EC repeals other directives and deletes only Article 4(3) of Directive 71/118/EEC, the target. Its paragraph 3 construes references to the acts it repealed, so on the model's reading it doesn't carry references to 71/118. The row keeps the program's mechanical result, and this line records the model's reading.

Why eu-law-lean missed the rest, this run can't tell. Its report says it fetched the text of 1 115 of 2 251 repealing acts, which may be part of it (a guess).

## Class A

16 ended on D, and all 16 have no clause on the chain. In case 1 the first link carries (Article 72 of Regulation 1307/2013) and the second doesn't: Article 154 of Regulation 2021/2115 repeals 1307/2013, and its paragraph 3 covers only references in 2021/2115 itself. That's what eu-law-lean's report says. Its target, Regulation 73/2009, ended on 1 January 2015, after the source took effect, on a model's reading of Articles 72(2) and 74 of 1307/2013; the register states an end that gives 1 January 2014. Case 9 (2021/2115 citing 702/2014) is undetermined: the register states two ends, 31 December 2022 and 31 December 2025, and names no act that ended it, so no reading settles which holds. Case 2 (2019/1149 citing 1271/2013, 3 rows) is undetermined too, since the tenth change: the register states two ends, 31 December 2018 and 31 December 2019, and Article 113 of Delegated Regulation 2019/715 keeps Articles 32 and 47 of 1271/2013 applying until 31 December 2019, so no one day ends the whole act. eu-law-lean's report says the target ended before the source took effect. This run no longer says so. It doesn't call the report wrong either. 2019/1149 names neither Article 32 nor Article 47, but its Article 24(1) asks for a single programming document 'in accordance with' 1271/2013, which is what Article 32 of 1271/2013 governs, so even a reading by article leaves row eu-ell-0862 open.

## Undetermined and unread

**Undetermined, 66.** 41 because the register states several ends and no reading settles which holds (`several_ends_stated`), 15 of them on Regulation 1271/2013. 13 because S is unknown (`source_date_unknown`): in 11 the act as adopted doesn't name the target, so the reference came by an amendment this run didn't trace, and in 2 the register lists no entry into force on or after the act's own date. These 13 rows state no S; `source_entry_into_force` keeps every date the register lists for the source. 3 because the register flags the target not in force and states no real end (`end_not_stated`): Recommendation 2003/311/EC, and Decisions 2004/9/EC and 2004/10/EC, whose only stated end is 9999-12-31. 7 because a model's reading of the repealing act says the register's end doesn't end the whole act (`end_disowned_by_reading`): eu-ell-0853 on Directive 70/524/EEC, eu-ell-0149 and eu-ell-0808 on Regulation 2913/92, and eu-ell-0424, 0438, 0439 and 0441 on Regulation 2343/2002. 2 because the register's end falls before the cited act's own date (`end_before_target`): eu-ell-0297 and eu-ell-0344 on Regulation 2175/88.

**Unread, 166.** In 111 the register names no act that ended the target; eu-law-lean calls 108 of them `noSuccessor`, so the two agree. In 45 the program found no article in the repealing act that repeals the target. In 6 the target is named only in an annex of the repealing act, which may list it as an act that amended the one repealed. In 4 a later link on the chain wasn't read.

## Through Bron, the pilot stopped

Before this run, a pilot of 60 rows (the 20 class A rows and 40 drawn with seed 20261211 from the domain lists) was read through Bron. All 60 came out undetermined: Bron holds only the EU acts the register flags in force, and eu-law-lean reports a reference only when its target is not in force, so Bron held no rendition of 59 targets. The 60th names an act, not a unit. The same 60 rows read from the register, with the full run's date rule, give 54 resolved at another date and 6 undetermined, all 60 with the same case, S and end as the full run. The pilot's rows are in `pilot/`; `BRON-GAPS.md` lists what Bron lacks for EU acts.

**What a reader of the register lacks that Bron has.** The register gave every date this run needs, but none of what makes a Dutch row checkable:

- a fingerprint of the bytes read. The register's answers carry no hash, so the cache's file names are the only pin;
- spans that place the reference inside the source unit. The run finds the target's number in a unit's text, but can't point to where;
- the day the register showed each answer. Cellar answers as it stands today, so every date here is `windows_as_stated_now`, read on 2026-12-11;
- one in-force window per rendition. The register gives dates per act, so one act can have several ends and a flag that contradicts them.

## Who read

No person read an article or a row for this run. An AI model working as an agent for Steddle did every reading in it: the 59 first-link clauses and row eu-ell-0247 above, and the repeal clauses that settle rows with basis reading, such as Article 47 of Directive 2023/2225 and Article 21 of Directive 2024/2853, and the repeal articles in `src/readings.json`, which a model read for lean-eu-law. The sessions that worked on the run on 13 December, the one that read all but two of the repeal articles, and the one that read Article 113 of Delegated Regulation 2019/715, Article 21 of Directive 2024/2853 and Article 115 of Regulation 1271/2013 on 23 December ran Anthropic's Claude Opus 5.5. Which model ran the earlier sessions, and read the repeal article for Directive 2008/48/EC and the first sentence of Article 113 for Regulation 1271/2013, isn't recorded. The repeal clauses under `clauses` in `src/readings.json` are a program's finding, and no model read them. No record shows that Mischa Sigtermans, who drafts VLRS, read any of these articles or rows.

The 29 rows with basis reading, and the pilot's 7, say who read in `read_by`, taken from `src/readings.json`. The field comes from the 0.1.0-beta.2 draft. This report still refers to 0.1.0-beta.1, and since this isn't a VLRS run, no schema of either version governs these rows. 21 rows and 6 in the pilot name Claude Opus 5.5 and 13 December 2026. 6 rows, on Directive 85/374/EEC and Regulation 2343/2002, name Claude Opus 5.5 and 23 December 2026. 2 rows and 1 in the pilot, on Directive 2008/48/EC, say only that a model read, since which one isn't recorded. `carried_over_basis` is this run's own column, and the draft's rule 11 doesn't cover it: 59 rows where it's `reading` carry no `read_by`.

## Limits

- The clause test is a pattern over English text, with no measured precision or recall. It reads that a clause exists, not the correlation table, so it can't say whether the cited unit has a counterpart in the successor.
- The source is read as adopted, not as it stands on D. A reference a later amendment removed still counts. `eu-ell-0083` and `eu-ell-0095` cite Regulation 524/2013, and by eu-law-lean's reading Directive 2025/2647 has since replaced those references; both are undetermined here, because the register states two ends for 524/2013. Reading the source on D through the register means reading consolidations, which have the gaps `ANNEX-QUESTIONS.md` 6 and 8 describe.
- In 10 ended rows the repeal clause in `repeal_words` names a day more than a day before the register's end: eu-ell-0005, 0087, 0088, 0526, 0527, 0750, 0771, 0807, 0825 and 0847. In eu-ell-0087, for example, the clause repeals Directive 90/385/EEC with effect from 26 May 2020, and the register's end gives 26 May 2021. A later act may have moved the repeal. None was read, so these rows keep the register's end, and each row's explanation says so. In 8 more rows the clause names two days, and the register's end is one of them: eu-ell-0209, 0222, 0667 and 0763 on Regulation 1257/1999, and eu-ell-0524, 0617, 0652 and 0653 on Regulations 480/2009 and 2017/1601, where the later day repeals Decision 466/2014/EU. No model read which day ends the whole act, and each row's explanation says that too.
- Where no model read the repealing article and the clause names no day, the end is the day after the register's end of validity. Of the 60 acts read for which the register states one end, that day was right for 28, one day late for 26 and wrong by more than a day for 6. The 26 were late because the repeal took effect on the day the register gives as the end. So a row whose repealing act wasn't read may end one day late, or further off.
- A successor counts as in force when the register flags it so and states no end before D, or states an open end with the flag set. That inherits the register's own contradictions (`BRON-GAPS.md` 3).
- In 93 ended rows the repeal article keeps the old act applying in some cases. The rows record that in `continues_to_apply` and don't act on it. The flag comes from a pattern over the clause. Where a model read the clause and it gives parts of the act an end day of their own, the reading is a note instead and no one day ends the whole act (method step 3): Articles 32 and 47 of Regulation 1271/2013, Article 40 and Article 27(4) and (7) of Regulation 2343/2002, Articles 1 and 4 of Directive 2001/81/EC. A clause that keeps the act applying to cases from before the repeal, as Article 21 of Directive 2024/2853 does for 85/374/EEC, leaves the one end standing.
- No model read these quoted clauses, which repeal parts of the target on another day than the rest, so their 13 ended rows keep the register's end: Regulation 171/83, whose Articles 2 to 17 and 21 go on 1 January 1987 (eu-ell-0242, 0243); Regulation 1257/1999, whose listed provisions go on 1 January 2010 (eu-ell-0209, 0222, 0667, 0763); Regulation 3975/87, whose Article 6(3) applies to decisions until they expire (eu-ell-0382); and Directives 90/385/EEC, 93/42/EEC and 98/79/EC and Regulation 1605/2002, each repealed 'with the exception of' a list the quote cuts off (eu-ell-0087, 0847, 0088, 0807, 0089, 0771). A reading could make them undetermined, as it did for 2343/2002. Three more keep the act applying for cases or purposes from before the repeal, which leaves the one end standing on the rule above: Regulation 3508/92 and Implementing Regulations 390/2013 and 391/2013 (eu-ell-0315, 0591, 0592). The scan was a pattern over the quoted clauses; a clause the program didn't quote, as on the 166 unread chains, wasn't seen.
- `unit_kind` comes from the same pattern over the act as adopted and doesn't say whether an article is spent or transitional.
- An Annex EU would have to settle act-level references, recitals, spent amendments, correlation tables, authenticity and acts with several stated ends: `ANNEX-QUESTIONS.md` lists 20 questions.

## Files

- `input.csv`: the 879 rows as extracted from eu-law-lean.
- `results/results.csv`: one row per reference, with the register's dates, the case, the carry-over on the first link and on the chain, `unit_kind` and `spent_amendment`. `results/rows.jsonl` holds the same rows with every request each one rests on (`calls`). `results/summary.json` holds the counts.
- `pilot/`: the 60-row pilot, through Bron and through the register.
- `COMPARE-HANDCHECK.md`: this run against Valentin's hand check of EU digital law.
- `ANNEX-QUESTIONS.md`, `BRON-GAPS.md`, `SOURCE.md`.

## Check it

`src/README.md` says how to replay the run. From the cache, the replay makes no request and writes `results/` byte for byte the same. That held up to the ninth change; the tenth wasn't replayed, because the cache isn't at hand (see that change).

Neither VLRS checker reads a trial folder. `check law runs/eu` and `checker/run runs/eu` both exit 2 and answer that it is neither a standard's folder nor a run's folder. A run's folder holds `formalisation.json`, and that needs an annex.
