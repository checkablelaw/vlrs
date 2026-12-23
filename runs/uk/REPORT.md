# Recheck of welsh-law-lean's reference faults: a pilot

This is a trial run under no annex, not reviewed. VLRS 0.1.0-beta.1 has an annex for the Netherlands only, so this isn't a VLRS run: it claims no conformance level and writes no `formalisation.json`. With 11 rows and no review it makes no precision claim.

On 23 December 2026 this report stopped saying that three cited units never existed, which a dangling result doesn't show. No count, result or row changed.

welsh-law-lean reports 11 reference faults in the Acts and Measures of the Senedd as at 9 December 2026. Read against legislation.gov.uk's point-in-time versions, **6 point at a unit the register printed at another date, and 5 at a unit no version in force ever printed**. In 5 of the 6 the reference worked when its text took effect and broke later; in 1 it was broken on its first day. Of the 5 dangling rows, 3 cite a unit not even the text as enacted prints, and 2 a section the register prints only in the text as enacted. The results are mechanical: a program computed them from the register's versions. The comparisons with welsh-law-lean's own reasons are reading.

## What was checked

`SOURCE.md` says what welsh-law-lean publishes and which commit this run read. Each of its 11 faults names an instrument, a citing unit and a cited unit in the same instrument, such as `anaw/2016/6`, `section/187A/1/e` and `section/172/1/d`.

The run asks of each row: on the day the citing unit took the words it has now, did the register print the cited unit? If not, when did it print it, and when did that end?

## The method in short

1. D is welsh-law-lean's own date, 2026-12-09. K, the day the register was read, is 2026-12-11.
2. legislation.gov.uk serves each unit at any date, as `/{instrument}/{unit}/{date}/data.xml`, and lists the dates on which its text changed. A unit is printed at a date when the publisher serves it with words other than its number and heading, and doesn't mark it 'Prospective'. An omitted unit is served as its heading and a row of dots, or not at all.
3. S is the first version date from which the citing unit has, without a break, the words it has on D.
4. The cited unit is read at every version date of its own document, or of its nearest ancestor when the unit itself isn't served, and on S and D. Printed on S and not on D: ended after the source. Printed only before S: ended before the source, or on the source's date. Printed in no version: dangling. Where it's dangling, the run also reads the text as enacted.
5. The run quotes the register's own note on what ended the unit, where there is one (`broken_by_note`).

Every row's requests are in `results/rows.jsonl`. The program is in `src/`.

## Counts

| Result | Case | Rows |
|---|---|---:|
| resolved at another date | ended after the source | 5 |
| | ended on the source's date | 1 |
| dangling | never printed, not even as enacted | 3 |
| | printed only in the text as enacted | 2 |

## Against welsh-law-lean, row by row

| Row | Instrument | Cites | Ours | Theirs |
|---|---|---|---|---|
| 01, 02 | Tax Collection and Management (Wales) Act 2016, s. 187A(1)(e) | s. 172(1)(d) and (e) | dangling | 'never existed' |
| 03 | Visitor Accommodation (Register and Levy) Etc. (Wales) Act 2025, Sch. 1 para. 4(2) | para. 4(b) | dangling | 'never existed' |
| 04 | Tax Collection and Management (Wales) Act 2016, s. 193 | s. 159(2) | dangling, printed only as enacted | omitted 2018 |
| 05 | Local Government (Wales) Measure 2009, s. 19(1)(d) | s. 33 | ended 2021-04-01, after S (2010-04-01) | omitted 1.4.2021 |
| 06 | the same, s. 25(5)(c) | s. 23(7) | ended 2021-04-01, after S (2009-07-17) | omitted 1.4.2021 |
| 07 | Education (Wales) Measure 2011, s. 32(3) | s. 30 | ended 2013-10-01, after S (2011-07-10) | omitted 1.10.2013 |
| 08 | Local Government and Elections (Wales) Act 2021, s. 1(d) | s. 18 | dangling, printed only as enacted | omitted 5.11.2026 |
| 09, 10 | Abolition of the Right to Buy and Associated Rights (Wales) Act 2018, s. 1(2) and 1(3) | ss. 3 and 5 | ended 2019-01-26, after S (2018-01-24) | repealed 26.1.2019 |
| 11 | Democracy and Boundary Commission Cymru etc. Act 2013, s. 2(3) | s. 2(2) | ended 2024-06-25, on S | omitted 25.6.2024 |

**The two agree on every date both give.** Where welsh-law-lean names a day and an act, the register's note on our row names the same ones (rows 05 to 07 and 09 to 11). Reading.

**Rows 04 and 08 cite a section the register prints only as enacted.** The register marks section 18 of the 2021 Act 'Prospective' in both versions read, on S and on D, and its note says it was omitted on 5 November 2026 by the Elections and Elected Bodies (Wales) Act 2024. So it was never in force, and welsh-law-lean's 'omitted' is true as well. Section 159 of the 2016 Act is printed in the text as enacted and in no dated version; the version in force from 2016-04-26 already shows it as dots. welsh-law-lean says it was omitted on 25 January 2018. Whether it was in force before then, the register's versions don't show, because they restate the past (see Limits). Reading of the register's versions and notes.

**Row 11 was broken on its first day.** Section 2(3) of the 2013 Act, with the words 'first renamed by subsection (2)', isn't served before 25 June 2024. On that day the register serves it for the first time, and its note says subsection (2) was omitted that same day by the Senedd Cymru (Members and Elections) Act 2024. So the reference and the end of its target came into force together. welsh-law-lean's reason says subsection (3) 'still' names (2); by the register's versions, it never named a subsection in force.

## Limits

- 11 rows is a pilot, not a sample. They are the faults welsh-law-lean kept after its own hand check, so they say nothing about how often the register's references break.
- The register restates the past. A version for a past date carries notes about later changes, and section 18 shows as dots in versions from before it was omitted. Every date here is as the register states it on 2026-12-11 (`windows_as_stated_now`).
- The register states no hash. `source_fingerprint` is the SHA-256 of the bytes served on D, and those bytes change whenever a later version is added, because each file lists every version (`version_bytes_change`).
- A unit is printed when it has words other than its number and heading. Dots, a 404 and 'Prospective' on the unit or its group all count as not printed. No row here tests a unit that is partly in force.
- The register gives no version history before its base date, 1 February 1991. Every instrument here is from 2009 or later.
- The comparison with welsh-law-lean's reasons is my reading of its `why` field and the register's notes.

## A larger list

`modikalch42-oss/uk-lean-formalation` publishes a larger UK list, but it has no licence, so this run publishes nothing drawn from it. `SOURCE.md` records its shape.

## Files

- `input.csv`: the 11 faults as extracted, with welsh-law-lean's reason.
- `pilot.csv`: one row per fault with the result, the case, S, the end, the versions that print the target and the register's note.
- `results/rows.jsonl`: the same rows with every request each one rests on (`calls`); `results/summary.json`: the counts.
- `ANNEX-QUESTIONS.md`: what an Annex UK would have to settle.

## Check it

`src/README.md` says how to replay the run. From the cache, the replay makes no request and writes `pilot.csv` byte for byte the same. Neither VLRS checker reads a trial folder: both exit 2.
