# Correction candidate for the Swiss trial run, 23 December 2026

Two of the 304 rows change because the program missed a number that Fedlex prints. Row 148 goes from dangling to ended after the source, on 1 July 2022. Row 133 goes from undetermined to printed on D. Reading Fedlex's PDFs where it has no XML would settle 21 more rows; those are counted apart.

This is a candidate. Nobody has reviewed it, and the published results in `../results/` stay as they are until it's approved. D stays 2026-12-11. Fedlex was read again on 2026-12-23.

> Dies ist keine amtliche Veröffentlichung. Massgebend ist allein die Veröffentlichung durch die Bundeskanzlei.

## Counts

| Result | Case | Published | Candidate | Candidate with PDFs |
|---|---|---:|---:|---:|
| resolved at another date | ended after the source | 177 | 178 | 190 |
| | ended before the source | 37 | 37 | 38 |
| | ended on the source's date | 11 | 11 | 12 |
| resolved | printed on D | 0 | 1 | 1 |
| dangling | not printed in any version read | 25 | 24 | 31 |
| | no act under the SR number | 6 | 6 | 6 |
| undetermined | the cited act's versions start after S | 43 | 42 | 21 |
| | no German version of the act in force on S | 2 | 2 | 2 |
| | the notes don't date the citing words | 3 | 3 | 3 |
| all | | 304 | 304 | 304 |

The published program gives the published result, case, S and end in every row on today's answers. That test used the files Fedlex serves now, because the cache of 11 December wasn't at hand. Fedlex has since replaced the file behind 27 fingerprints. Those rows keep the published `source_fingerprint`, and `refetched_fingerprint` and `refetched_on` give today's.

## The program missed two numbers and crashed on an ended act

Art. 6 para. 2 let. a of SR 512.271 has an empty number field, `<num/>`, and its letter as a paragraph, `<p>a.</p>` (row 148). The program looked only in the number field. The citing words name the ordinance of 19 November 2003, which printed let. a until it ended on 1 July 2022.

lean-ch-law rightly confirms row 148 as a fault, but its note dates the loss to 1 June 2026 (AS 2026 174). The ordinance that replaced the one of 2003 has had no letters in para. 2 since 1 July 2022. AS 2026 174 changed only para. 4 of that article.

Fedlex sets the heading of Art. 2 of SR 412.101.221.17 as bold text inside the element of Art. 1 (row 133). The program looked for an element of its own.

With row 148's letter read, the program stopped with an `IndexError`, because S falls in the last version of an act that has since ended. No published row reached that line.

`../src/run.py` now handles all three, and `../src/test_run.py` fails without each repair. A letter counts only as a whole paragraph, because Fedlex also leaves number fields empty for dashes and table cells: 4 660 times in the 885 XML files read.

## No other row has the fault

The program said 'not printed' in 612 readings of a cited unit. A search of those articles for the number outside its field found only rows 133 and 148. Rows 005, 021, 135 and 177 stay dangling:

| Row | Cited | What Fedlex prints |
|---|---|---|
| 005 | SR 128 Art. 45 para. 1 let. g | para. 1 has let. a to d; let. g is in para. 4 |
| 021 | SR 141.0 Art. 14 let. d | three paragraphs without letters, in the act in force on S |
| 135 | SR 412.106.141 Art. 14 para. 1 let. e | para. 1 has no letters; let. e is in para. 2 |
| 177 | SR 730.03 Art. 87w let. d | letters only in para. 2, let. d among them |

## PDFs settle 21 of 42 undetermined rows

For these rows Fedlex's XML starts after S, but a PDF applies on S. The columns `read_from_pdf`, `read_from_pdf_sha256`, `pdf_result`, `pdf_case` and `pdf_ended_on` belong to this run; they aren't caveats of core 7.2.

| Outcome | Rows |
|---|---|
| ended after the source | 025, 029, 038, 094, 095, 106, 109, 151, 158, 191, 215, 297 |
| ended on the source's date | 299 |
| ended before the source | 108 |
| dangling | 016, 017, 058, 172, 187, 207, 291 |

For the other 21 Fedlex serves no file that applies on S, so they stay undetermined. Row 258 is one of them: a PDF of 2000 notes that the target was inserted on S, but a later note doesn't date the version on S.

## Three rows raise a question of date

Rows 008 and 163 have a late S because of an edit that left the citation alone. In 008 a full stop became a semicolon, and in 163 'Dez.' became 'Dezember'. `words_in_source_from` gives W (core 6.3): 2014-01-20 for 008, and 1997-01-01 for 163, read from the notes because Fedlex's first file is of 2002. On S both targets ended before the source; on W both ended after it.

Row 122 cites an ordinance that ended in two steps: most articles on 1 January 2009, which is S, and Art. 17 on 1 January 2010. Its case stands.

## Some rows name a target their words don't cite

These are errors in the choice of target. The candidate keeps each row's published target, so its counts don't correct for them.

- Row 269's words cite the Futtermittel-Verordnung, whose number the citing act's preamble gives as SR 916.307. Its Art. 8 is printed on S and D. lean-ch-law's `false_positive` is right, but its note gives SR 817.022.16, another ordinance.
- Row 133 is a heading and cites nothing.
- Rows 168, 169, 172 and 209 also name the wrong act. The target their words cite is printed on D.
- Row 021's words fit Art. 14 let. d of the BüG of 1952, which ended on 1 January 2018. Which act an SR number names is question 6 of `../ANNEX-QUESTIONS.md`.

Rows 133 and 269 carry `words_check`, a column of this run. The core doesn't define it for a fault row; it defines the check for a reference (6.2).

## Limits

- An AI model read every PDF and every citing text, and no person has. `read_by` says so in each row, and `evidence.json` gives each document's address, SHA-256 and days.
- The PDF of 2012 in row 109 has an unusable text layer. The model read its page as an image.
- Row 029's end lies between 1 December 2007 and 1 January 2008, because Fedlex serves no file for the version between them.
- Rows 031, 054, 070, 114, 115, 128 and 194 also have an S where only punctuation or spacing changed. Their W isn't established.
- The run read German only, and the consolidated text isn't binding.

## Check it

```
python3 -I -B runs/ch/src/test_run.py
RECHECK_WORK=$PWD/work python3 -I -B runs/ch/correction-2026-12-23/src/correct.py
```

The tests make no request. The second command reads Fedlex, or the cache that `../src/README.md` describes, and writes `results.csv`, `changes.csv` and `summary.json` here. It doesn't fetch the PDFs. The licence is `../LICENSE.md`: results and evidence CC0 1.0, the program Apache-2.0.
