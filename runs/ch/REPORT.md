# Recheck of lean-ch-law's reference faults

This is a trial run under no annex, not reviewed. VLRS 0.1.0-beta.1 has an annex for the Netherlands only, so this isn't a VLRS run: it claims no conformance level and writes no `formalisation.json`, and it makes no precision claim.

> Dies ist keine amtliche Veröffentlichung. Massgebend ist allein die Veröffentlichung durch die Bundeskanzlei.

This is the notice that Art. 49 para. 1 let. c of the Swiss Publications Ordinance (PublV) asks of anyone who reuses Fedlex's data: this is not an official publication, and only the Federal Chancellery's publication is authoritative.

lean-ch-law reports 304 reference faults in Swiss federal law, on a Fedlex snapshot of 11 December 2026. This run reads every one of them against Fedlex's dated consolidations, in German, and asks when the reference broke. **172 cite a unit that was in force when the citing text took its words and ended later. 48 cite a unit that had already ended before that day (37) or ended on it (11). 31 cite a unit or act that no version read prints. 53 can't be dated**, 52 of them because Fedlex's versions of the cited act start after the citing text took its words. lean-ch-law's data states none of these four. The results are mechanical: a program computed them from Fedlex's versions, notes and act dates. Every comparison with lean-ch-law's own verdicts and notes below is reading.

## What was checked

`SOURCE.md` says what lean-ch-law publishes and which commit this run read. Each row names a citing unit, such as `SR 732.11 Art. 32a Abs. 2`, and a target: a unit, such as `SR 128.31 Art. 15 Abs. 4 Bst. a`, or a whole act, cited in a footnote. 253 rows cite a unit and 51 an act.

The run asks of each row: on the day the citing unit took the words it has now (S), did Fedlex print the cited unit? If not, when did it print it, and when did that end?

## The method in short

1. D is lean-ch-law's snapshot date, 2026-12-11. K, the day Fedlex was read, is also 2026-12-11.
2. Fedlex's SPARQL endpoint lists each act's consolidations with the dates they apply from and to, and serves each as Akoma Ntoso XML. The run reads the German XML with the highest manifestation number for each date. A unit is printed in a version when its element holds words other than its number, heading and notes. A repealed unit is printed as '...' or 'Aufgehoben', with a note.
3. S is the first version date from which the citing unit has, without a break, the words it has on D. Where the citing unit already has those words in the first version Fedlex holds, S comes from the notes instead: the latest 'in Kraft seit' date of a note that changed the unit, or the act's entry into force when no note did (`s_from_notes`, 165 rows). 22 rows take S from a note on the title or chapter that holds the article (`s_from_container_note`).
4. The cited unit is read on S and on D, and its end is found by binary search between them. Printed on S and not on D: ended after the source. Printed only before S: ended before the source, or on its date. The end is the first version that doesn't print the unit, or the date of a repeal note in that version where the note falls between the two versions (`end_from_note`). `target_last_printed` gives the last version that prints it, so each such end is a window. Where the unit isn't printed in any version read but carries an 'Aufgehoben ... mit Wirkung seit' note, the note gives the end (`target_dates_from_notes`). Printed in no version read and with no such note: dangling.
5. A cited act ends on its `dateNoLongerInForce`. Where Fedlex states none, it ends the day after its `dateEndApplicability` (`act_end_from_applicability`). Where the citing unit's footnote links an act under the cited SR number that was in force on S, the run reads that act (`target_act_from`: `footnote_link`); otherwise the act in force on S (`sr_number`).

Every row's requests are in `results/rows.jsonl`. The program is in `src/`.

## Counts

| Result | Case | Rows |
|---|---|---:|
| resolved at another date | ended after the source | 172 |
| | ended before the source | 37 |
| | ended on the source's date | 11 |
| dangling | not printed in any version read | 25 |
| | no act under the SR number | 6 |
| undetermined | the cited act's versions start after S | 52 |
| | the citing unit's notes give no date | 1 |

By lean-ch-law's verdict, counted:

| Their verdict | Ended after | Ended before or on | Dangling | Undetermined | Rows |
|---|---:|---:|---:|---:|---:|
| confirmed | 133 | 32 | 18 | 28 | 211 |
| known | 21 | 6 | 4 | 17 | 48 |
| not an error | 18 | 6 | 6 | 3 | 33 |
| false positive | 0 | 4 | 3 | 5 | 12 |
| all | 172 | 48 | 31 | 53 | 304 |

These counts are corrected. Some Fedlex files split an article's number over two elements, as in 'Art' and '. 31a', and the program didn't find those articles. 3 rows change. Rows 194 and 203 move from dangling to ended on the source's date, 1 January 2025: Art. 31a para. 3 of the PBG was last printed in the version of 1 September 2023. Row 037's end moves from 1 July 2021 to 1 January 2023, the day Fedlex notes Art. 663b<sup>bis</sup> OR as repealed. Mechanical.

## Against lean-ch-law's notes and verdicts (reading)

**Where his notes give an end date, most agree with ours.** Of the 220 rows with an end, lean-ch-law's note gives a date or year for the end in 164. In 132 the date matches ours, such as Art. 61a RVOG, Art. 12 VGG and Art. 50 StBOG, all repealed on 5 December 2011 (rows 074, 076 and 090). Of the other 32, 8 match a date of another event, such as the year the cited act was adopted, and 1 (row 093) falls inside our window: the German XML versions of the ZGB jump from 2011 to 2021, so our end is 'between 2011 and 2021', and his 2013 fits.

**Three clusters differ.**

- SR 172.31 and SR 172.311, the Kommissionenverordnung and the per-diem ordinance, in 20 rows. Fedlex states both no longer in force from 1 January 2010. lean-ch-law's notes say 'repealed since 2009', and for row 182 'with effect 1 Jan 2009'. With his date, 9 of the 20 rows change case: 7 from 'ended after' to 'on' or 'before', 2 from 'on' to 'before'.
- ZentG Art. 2, in rows 033, 092 and 111. His notes say its letters moved to Art. 2a on 1 October 2021. Fedlex's versions of 1 October 2021 and 1 January 2022 still print Art. 2 with its letters; from 1 June 2022, Art. 2 is the old Art. 1 ('Ursprünglich: Art. 1'). No row changes case.
- JSV Art. 4bis, in row 275. His note says it was repealed with effect from 1 February 2025, by the same revision that gave the citing Art. 10a its words. Fedlex prints it as repealed from 1 December 2023: a note says the ordinance of 1 November 2023 repealed it from 1 December 2023 to 31 January 2025, and a later note dates the lasting repeal 1 February 2025. Both are true. By his date the reference broke on its first day; by Fedlex's versions it was broken before.

**lean-ch-law has since taken Fedlex's dates for all three.** Its pull request 53 changed the notes of the 24 rows they concern. Its pull request 68 gives each finding a stable id, which `their_id` holds here. A program matched 302 of the 304 rows to exactly one id at its commit dd69f8a. Pull request 67 removed the finding of row 045 and reported that of row 057 as a different finding, on a repealed range of articles, so those two have none.

**'Confirmed' and 'not an error' look the same by date.** 133 of his 211 confirmed rows ended after the citing text took its words, and so did 18 of his 33 'not an error' rows. His verdict turns on intent, such as a spent transitional rule that keeps old law on purpose; the run dates a reference and makes no judgement on whether it was meant. 5 of the 6 dangling 'not an error' rows cite provisions of the Anti-Money Laundering Act adopted in AS 2026 322 and not yet in force, which no version read prints.

**The run can't test his false positives.** It reads the target lean-ch-law's row names, so it can't show that a citation was parsed wrongly. Of his 12 false positives, 3 dangle, 4 ended before or on S, and 5 can't be dated.

**His 25 substantive reference rows.** 18 ended after the citing text took its words. 4 dangle: all cite Art. 91a StGB, which, by his note, a bill rejected on 14 June 2024 would have created (rows 080 to 083). Rows 018 and 084 ended on the citing text's own date. Row 191 can't be dated.

**One row agrees with him only after a fix to our reader.** Row 028 cites SR 974.1. The footnote links the act of 30 September 2016, which states no `dateNoLongerInForce` but an end of applicability of 31 December 2024, as his note says. An earlier version of this run read only `dateNoLongerInForce` and called the act in force.

## The pilot

Before this run, a pilot read 60 of the same rows, drawn with `random.Random(20261211)`, at lean-ch-law's earlier commit and with D on 8 December 2026. Its files are in `pilot/`. All 60 have the same case, S and end in this run.

## Does the method hold

It holds, with two changes from the Dutch method, both because Fedlex's German XML starts late. For 187 of the 304 rows, the citing unit already has its present words in the first version Fedlex holds, so S comes from its notes. And where the XML skips years, an end found between two versions is a window: 93 ends are, 28 of them wider than a year and 7 wider than three years. The notes are regular enough for a program to read, but a date read from a note is weaker than a version boundary, so each such row says so in its caveats.

## Limits

- The rows are the faults lean-ch-law reported, so they say nothing about how often Swiss references break.
- Every date is as Fedlex states it on 2026-12-11 (`windows_as_stated_now`).
- The consolidated text isn't binding; only the Official Compilation (AS, RO, RU) is, by Art. 15 PublG (`not_authentic`). Fedlex states no hash, so `source_fingerprint` is the SHA-256 of the bytes read (`publisher_hash_absent`).
- The run read German only. French and Italian are equally authoritative.
- A dangling row rests on the versions read: S, D and the steps of the search (`checked_dates_only`).
- S from a note assumes Fedlex notes every change to the unit. A unit unchanged since the act entered into force gets that date.
- A footnote link is the publisher's pointer today. The run follows it only when the linked act was in force on S.
- The comparison with lean-ch-law's verdicts and notes is my reading of its `review`, `significance` and `review_note` fields.

## Files

- `input.csv`: the 304 rows as extracted, with lean-ch-law's verdict, significance and note.
- `results/results.csv`: one row per fault with the result, the case, S, the end and its window, the versions read and the caveats.
- `results/rows.jsonl`: the same rows with every request each one rests on (`calls`); `results/summary.json`: the counts, also by lean-ch-law's verdict.
- `pilot/`: the pilot's 60 rows in the same shape.
- `ANNEX-QUESTIONS.md`: what an Annex CH would have to settle.

## Check it

`src/README.md` says how to replay the run. From the cache, the replay makes no request and writes every file in `results/` and `pilot/` byte for byte the same. Neither VLRS checker reads a trial folder: both exit 2.
