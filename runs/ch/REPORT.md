# Recheck of lean-ch-law's reference faults

This is a trial run under no annex, not reviewed. VLRS 0.1.0-beta.1 has an annex for the Netherlands only, so this isn't a VLRS run: it claims no conformance level and writes no `formalisation.json`, and it makes no precision claim.

> Dies ist keine amtliche Veröffentlichung. Massgebend ist allein die Veröffentlichung durch die Bundeskanzlei.

This is the notice that Art. 49 para. 1 let. c of the Swiss Publications Ordinance (PublV) asks of anyone who reuses Fedlex's data: this is not an official publication, and only the Federal Chancellery's publication is authoritative.

lean-ch-law reports 304 reference faults in Swiss federal law, on a Fedlex snapshot of 11 December 2026. This run reads every one of them against Fedlex's dated consolidations, in German, and asks when the reference broke. **178 cite a unit that was in force when the citing text took its words and ended later. 48 cite a unit that had already ended before that day (37) or ended on it (11). 30 cite a unit or act that no version read prints. 1 names a unit that Fedlex still prints. 47 can't be dated**, 44 of them because Fedlex holds no German XML of the cited act from the day the citing text took its words. lean-ch-law's data states none of these. The results are mechanical: a program computed them from Fedlex's versions, notes and act dates. Every comparison with lean-ch-law's own verdicts and notes below is reading.

For 21 of the 47 a model read a PDF that Fedlex serves for that day. Those readings are counted apart, under 'With PDFs' below, and change no result.

The counts were corrected on 23 December 2026. [`correction-2026-12-23/`](https://github.com/checkablelaw/vlrs/tree/b85684067c87938af439d017baf997c3617fc45a/runs/ch/correction-2026-12-23) holds the original results, unchanged, in `published/`, and what the correction rests on.

On 23 December 2026 seven sentences of this report changed. They now say what Fedlex's versions show, not whether lean-ch-law is right. No count, result or row changed.

## What was checked

`SOURCE.md` says what lean-ch-law publishes and which commit this run read. Each row names a citing unit, such as `SR 732.11 Art. 32a Abs. 2`, and a target: a unit, such as `SR 128.31 Art. 15 Abs. 4 Bst. a`, or a whole act, cited in a footnote. 253 rows cite a unit and 51 an act.

The run asks of each row: on the day the citing unit took the words it has now (S), did Fedlex print the cited unit? If not, when did it print it, and when did that end?

## The method in short

1. D is lean-ch-law's snapshot date, 2026-12-11. K, the day Fedlex was read, is also 2026-12-11, except for the two corrected rows, 133 and 148, whose K is 2026-12-23.
2. Fedlex's SPARQL endpoint lists each act's consolidations with the dates they apply from and to, and serves each as Akoma Ntoso XML. The run reads the German XML with the highest manifestation number for each date. A unit is printed in a version when its element holds words other than its number, heading and notes. A repealed unit is printed as '...' or 'Aufgehoben', with a note.
3. S is the first version date from which the citing unit has, without a break, the words it has on D. Where the citing unit already has those words in the first version Fedlex holds, S comes from the notes instead: the latest 'in Kraft seit' date of a note that changed the unit, or the act's entry into force when no note did (`s_from_notes`, 163 rows). 22 rows take S from a note on the title or chapter that holds the article (`s_from_container_note`).
4. The cited unit is read on S and on D, and its end is found by binary search between them. Printed on S and not on D: ended after the source. Printed only before S: ended before the source, or on its date. The end is the first version that doesn't print the unit, or the date of a repeal note in that version where the note falls between the two versions (`end_from_note`). Where the last version of an act that has ended still prints the unit, the end is the day after that version stops applying. `target_last_printed` gives the last version that prints it, so each such end is a window. Where the unit isn't printed in any version read but carries an 'Aufgehoben ... mit Wirkung seit' note, the note gives the end (`target_dates_from_notes`). Printed in no version read and with no such note: dangling.
5. A cited act ends on its `dateNoLongerInForce`. Where Fedlex states none, it ends the day after its `dateEndApplicability` (`act_end_from_applicability`). Where the citing unit's footnote links an act under the cited SR number that was in force on S, the run reads that act (`target_act_from`: `footnote_link`); otherwise the act in force on S (`sr_number`).

Every row's requests are in `results/rows.jsonl`. The program is in `src/`.

## Counts

| Result | Case | Rows | With PDFs |
|---|---|---:|---:|
| resolved at another date | ended after the source | 178 | 190 |
| | ended before the source | 37 | 38 |
| | ended on the source's date | 11 | 12 |
| resolved | printed on D | 1 | 1 |
| dangling | not printed in any version read | 24 | 31 |
| | no act under the SR number | 6 | 6 |
| undetermined | the cited act's versions start after S | 42 | 21 |
| | Fedlex holds no German version of the act in force on S | 2 | 2 |
| | the notes on or around the citing unit don't date its words | 3 | 3 |
| all | | 304 | 304 |

'Rows' is this run's count. The rest of this report uses it, except where it names the PDFs. 'With PDFs' adds a model's reading of 21 rows whose cited act has a PDF, but no XML, that applies on S. It isn't mechanical and no person checked it. The readings are in the columns `read_from_pdf`, `read_from_pdf_sha256`, `pdf_result`, `pdf_case` and `pdf_ended_on`, which belong to this run and not to core 7.2.

By lean-ch-law's verdict, counted without PDFs:

| Their verdict | Ended after | Ended before or on | Resolved | Dangling | Undetermined | Rows |
|---|---:|---:|---:|---:|---:|---:|
| confirmed | 135 | 32 | 0 | 17 | 27 | 211 |
| known | 25 | 6 | 0 | 4 | 13 | 48 |
| not an error | 18 | 6 | 0 | 6 | 3 | 33 |
| false positive | 0 | 4 | 1 | 3 | 4 | 12 |
| all | 178 | 48 | 1 | 30 | 47 | 304 |

These counts are corrected for seven faults in the program: 11 rows change their result, 2 their end and 3 their reason. Mechanical. The first two below were corrected on 23 December 2026, the other five before.

- Fedlex leaves the number field of Art. 6 para. 2 let. a of SR 512.271 empty and prints 'a.' as a paragraph of its own, and the program read only the number field. Row 148 moves from dangling to ended after the source, on 1 July 2022.
- Fedlex prints the heading of Art. 2 of SR 412.101.221.17 as bold text inside the element of Art. 1, and the program looked for an element of its own. Row 133 moves from undetermined to resolved: Art. 2 is printed on D.
- Some Fedlex files split an article's number over two elements, as in 'Art' and '. 31a', and the program didn't find those articles. Rows 194 and 203 move from dangling to ended on the source's date, 1 January 2025: Art. 31a para. 3 of the PBG was last printed in the version of 1 September 2023. Row 037's end moves from 1 July 2021 to 1 January 2023, the day Fedlex notes Art. 663b<sup>bis</sup> OR as repealed.
- The program passed over an undated note, on a heading above the citing unit, that inserts or amends the unit, and took the act's entry into force as S. Row 243, IVG Art. 3b citing KVG Art. 11 to 15, got S 15 October 1959, before the KVG existed. It's now undetermined.
- Where Fedlex files several acts under the cited SR number, the program read the one in force on D, even when it came into force after S. Now it reads the act in force on S. 6 rows (042, 043, 218, 219, 279, 280) cite Art. 3 of the old DSG, which Fedlex prints until that act ended on 1 September 2023, so they move from undetermined to ended after the source. In rows 107 and 214, Fedlex holds no German version of the act in force on S (`target_act_unread`).
- Where the cited unit was still printed in the last version of an act that has since ended, the program gave that version's first day as the end. The end is now the day after that version stops applying. Row 274's end moves from 1 July 2025 to 1 December 2025, the day Fedlex states SR 916.161's act of 2010 no longer in force.
- The program read amendment notes only from a unit's number and heading. Fedlex puts the note of an inserted paragraph at its end. Row 272's citing paragraph, Art. 2 para. 1<sup>bis</sup> of SR 916.407, was inserted from 1 January 2020, but the program took S from an older note on the article, 1 January 2014. Where a unit around the citing unit ends with such a note dated after S, the row is now undetermined, because the note's place doesn't show which text it dates.

## Against lean-ch-law's notes and verdicts (reading)

**Where his notes give an end date, most agree with ours.** Of the 226 rows with an end, lean-ch-law's note gives a date or year for the end in 166. In 133 the date matches ours, such as Art. 61a RVOG, Art. 12 VGG and Art. 50 StBOG, all repealed on 5 December 2011 (rows 074, 076 and 090). Of the other 33, 8 match a date of another event, such as the year the cited act was adopted, and 1 (row 093) falls inside our window: the German XML versions of the ZGB jump from 2011 to 2021, so our end is 'between 2011 and 2021', and his 2013 fits.

**Three clusters differ.**

- SR 172.31 and SR 172.311, the Kommissionenverordnung and the per-diem ordinance, in 20 rows. Fedlex states both no longer in force from 1 January 2010. lean-ch-law's notes say 'repealed since 2009', and for row 182 'with effect 1 Jan 2009'. With his date, 9 of the 20 rows change case: 7 from 'ended after' to 'on' or 'before', 2 from 'on' to 'before'.
- ZentG Art. 2, in rows 033, 092 and 111. His notes say its letters moved to Art. 2a on 1 October 2021. Fedlex's versions of 1 October 2021 and 1 January 2022 still print Art. 2 with its letters; from 1 June 2022, Art. 2 is the old Art. 1 ('Ursprünglich: Art. 1'). No row changes case.
- JSV Art. 4bis, in row 275. His note says it was repealed with effect from 1 February 2025, by the same revision that gave the citing Art. 10a its words. Fedlex prints it as repealed from 1 December 2023: a note says the ordinance of 1 November 2023 repealed it from 1 December 2023 to 31 January 2025, and a later note dates the lasting repeal 1 February 2025. Fedlex's notes give both days. By his date the reference broke on its first day; by Fedlex's versions it was broken before.

**Row 148 differs too.** His note dates the loss of Art. 6 para. 2 let. a of SR 512.271 to 1 June 2026 (AS 2026 174). The ordinance of 2003 that the words name ended on 1 July 2022, and the one that replaced it has had no letters in para. 2 since that day. AS 2026 174 changed only para. 4 of its Art. 6. So from 1 July 2022, earlier than the day his note gives, no version Fedlex prints has the unit the words name.

**lean-ch-law has since taken Fedlex's dates for all three clusters.** Its pull request 53 changed the notes of the 24 rows they concern. Its pull request 68 gives each finding a stable id, which `their_id` holds here. A program matched 302 of the 304 rows to exactly one id at its commit dd69f8a. Pull request 67 removed the finding of row 045 and reported that of row 057 as a different finding, on a repealed range of articles, so those two have none.

**'Confirmed' and 'not an error' look the same by date.** 135 of his 211 confirmed rows ended after the citing text took its words, and so did 18 of his 33 'not an error' rows. His verdict turns on intent, such as a spent transitional rule that keeps old law on purpose; the run dates a reference and makes no judgement on whether it was meant. 5 of the 6 dangling 'not an error' rows cite provisions of the Anti-Money Laundering Act adopted in AS 2026 322 and not yet in force, which no version read prints.

**The program can't test his false positives.** It reads the target lean-ch-law's row names, so it can't show that a citation was parsed wrongly. Of his 12 false positives, 3 dangle, 4 ended before or on S, 1 is printed on D, and 4 can't be dated. A model read the words of six of them, rows 133, 168, 169, 172, 209 and 269. In each, the words don't cite the target the row names, which matches his `false_positive`: see 'Limits'.

**His 25 substantive reference rows.** 18 ended after the citing text took its words. 4 dangle: all cite Art. 91a StGB, which, by his note, a bill rejected on 14 June 2024 would have created (rows 080 to 083). Rows 018 and 084 ended on the citing text's own date. Row 191 can't be dated from the XML; by the PDFs it ended after the citing text took its words, on 1 July 2020.

**One row agrees with him only after a fix to our reader.** Row 028 cites SR 974.1. The footnote links the act of 30 September 2016, which states no `dateNoLongerInForce` but an end of applicability of 31 December 2024, as his note says. An earlier version of this run read only `dateNoLongerInForce` and called the act in force.

## The pilot

Before this run, a pilot read 60 of the same rows, drawn with `random.Random(20261211)`, at lean-ch-law's earlier commit and with D on 8 December 2026. Its files are in `pilot/`. All 60 have the same case, S and end in this run. On 23 December 2026 the corrected program gave all 60 the same outcome again. Fedlex has since replaced the file behind 6 of their fingerprints; the pilot keeps the original ones, and `correction-2026-12-23/pilot-refetched.csv` gives the new. In 6 pilot rows `target_act_from` says `sr_number` where the program now follows the footnote's link to the same act.

## Does the method hold

It holds, with two changes from the Dutch method, both because Fedlex's German XML starts late. For 185 of the 304 rows, the citing unit already has its present words in the first version Fedlex holds, so S comes from its notes. And where the XML skips years, an end found between two versions is a window: 92 ends are, 28 of them wider than a year and 7 wider than three years. The notes are regular enough for a program to read, but a date read from a note is weaker than a version boundary, so each such row says so in its caveats.

## Limits

- The rows are the faults lean-ch-law reported, so they say nothing about how often Swiss references break.
- **Five rows name a target their words don't cite: 168, 169, 172, 209 and 269.** The run keeps the target lean-ch-law's row names, so no count corrects for them. The target their words cite is printed on D in all five (reading).

  | Row | The row names | The words cite | Counted as | With PDFs |
  |---|---|---|---|---|
  | 168 | SR 642.142.2 Art. 24 | SR 642.14 Art. 24c | dangling | dangling |
  | 169 | SR 661 Art. 274 | SR 281.1 Art. 274 | undetermined | undetermined |
  | 172 | SR 702.1 Art. 8 para. 4 | SR 702 Art. 8 para. 4 | undetermined | dangling |
  | 209 | SR 747.224.022 Art. 24 | SR 0.747.224.022 Art. 24 para. 2 | undetermined | undetermined |
  | 269 | SR 916.020.1 Art. 8 | SR 916.307 Art. 8 | dangling | dangling |

- **Row 172 is dangling only in the count with PDFs, and on a target its words don't cite.** The PDF shows that Art. 8 of the ordinance has no para. 4. The words mean the act, whose Art. 8 para. 4 stands. So 1 of the 7 rows the PDFs add to dangling is this one.
- Row 269 stays dangling in both counts, on the target the row names. That matches lean-ch-law's `false_positive`, but its note gives SR 817.022.16, another ordinance. The citing act's preamble gives SR 916.307.
- The words row 133 quotes are a heading, 'Art. 2 Dauer und Beginn', and cite nothing. Rows 133 and 269 say so in `words_check`, a column of this run. The core doesn't define it for a fault row; it defines the check for a reference (6.2).
- **The words' day, W (core 6.3), is unknown for rows 031, 054, 070, 114, 115, 128 and 194.** Their S is late only because a space or a full stop changed. Six count as ended before the source and row 194 as ended on its date; on W any of them may have ended after it.
- Rows 008 and 163 have a late S for the same kind of reason, and their W is known: 2014-01-20 and 1997-01-01. They count as ended before the source, and on W they ended after it (`words_in_source_from`, `case_at_words`).
- W is also unknown, and earlier than S, for rows 019, 067, 068, 092, 125, 130 and 201. The version before S already held the citation, and other words of the unit changed on S (mechanical). They count as ended before the source, and row 068 as ended on its date. No other row's W was traced.
- A model read the 21 PDFs. The one in row 109 has an unusable text layer, so the model read its page as an image. The end of row 029 lies between 1 December 2007 and 1 January 2008. For the other 21 rows whose cited act's versions start after S, row 258 among them, Fedlex serves no file that applies on S.
- Every date is as Fedlex states it on the row's K (`windows_as_stated_now`).
- The consolidated text isn't binding; only the Official Compilation (AS, RO, RU) is, by Art. 15 PublG (`not_authentic`). Fedlex states no hash, so `source_fingerprint` is the SHA-256 of the bytes read (`publisher_hash_absent`).
- The run read German only. French and Italian are equally authoritative.
- A dangling row rests on the versions read: S, D and the steps of the search (`checked_dates_only`).
- S from a note assumes Fedlex notes every change to the unit. A unit unchanged since the act entered into force gets that date.
- A footnote link is the publisher's pointer today. The run follows it only when the linked act was in force on S.
- The comparison with lean-ch-law's verdicts and notes is a model's reading of its `review`, `significance` and `review_note` fields.

## Who read

No person read a unit, a note or a row for this run. An AI model working as an agent for Steddle did every reading in it: the comparison with lean-ch-law's notes and verdicts above, and the checks of single rows against Fedlex's texts and notes, such as rows 243, 272 and 274. The sessions that worked on the run on 13 December ran Anthropic's Claude Opus 5.5. Which model ran the earlier sessions isn't recorded. On 23 December, Claude Opus 5.6 read the PDFs and the citing words for the correction. `correction-2026-12-23/evidence.json` lists each reading, and a row whose columns hold one says so in `read_by`. No record shows that Mischa Sigtermans, who drafts VLRS, read any of these units or rows.

## Files

- `input.csv`: the 304 rows as extracted, with lean-ch-law's verdict, significance and note.
- `results/results.csv`: one row per fault with the result, the case, S, the end and its window, the versions read and the caveats, then the columns the correction added.
- `results/rows.jsonl`: the same rows with every request the program made for each (`calls`); `results/summary.json`: both counts, also by lean-ch-law's verdict.
- `correction-2026-12-23/`: the original results in `published/`, what changed, the evidence for each reading, and the program that writes `results/`.
- `pilot/`: the pilot's 60 rows in the same shape.
- `ANNEX-QUESTIONS.md`: what an Annex CH would have to settle.

## Check it

`src/README.md` says how to replay the run. From a cache filled on 23 December 2026, `correct.py` makes no request and writes every file in `results/` byte for byte the same. On those answers the original program gives all 304 rows their original result, case, S and end. That test didn't use the cache of 11 December, which wasn't at hand. Fedlex has since replaced the file behind 27 fingerprints: `source_fingerprint` keeps the original, and `refetched_fingerprint` gives the new one with its day. Neither VLRS checker reads a trial folder: both exit 2.
