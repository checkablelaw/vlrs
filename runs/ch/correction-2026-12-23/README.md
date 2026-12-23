# Correction of the Swiss trial run, 23 December 2026

Two of the 304 rows change because the program missed a number that Fedlex prints. Row 148 goes from dangling to ended after the source, on 1 July 2022. Row 133 goes from undetermined to printed on D. `../results/` holds the corrected rows and `../REPORT.md` the counts; this folder holds what they rest on.

No person has reviewed the correction. D stays 2026-12-11. Fedlex was read again on 2026-12-23.

> Dies ist keine amtliche Veröffentlichung. Massgebend ist allein die Veröffentlichung durch die Bundeskanzlei.

## The original run is the control

`published/` holds the three files of `results/` as they were before the correction, byte for byte. On today's answers the original program gives the result, case, S and end they state in all 304 rows. That test used the files Fedlex serves now, because the cache of 11 December wasn't at hand.

Two things differ without changing an outcome:

- Fedlex has replaced the file behind 27 fingerprints. Those rows keep the original `source_fingerprint`, and `refetched_fingerprint` and `refetched_on` give today's.
- 6 of the pilot's fingerprints differ for the same reason. `../pilot/` keeps the original ones, and `pilot-refetched.csv` gives both. All 60 pilot rows keep their outcome.

`changes.csv` lists each original field that changed. Every change of outcome is in rows 133 and 148, whose K is 2026-12-23. In 26 other rows only `target_act_from` changes.

## The program missed two numbers and crashed on an ended act

Art. 6 para. 2 let. a of SR 512.271 has an empty number field, `<num/>`, and its letter as a paragraph, `<p>a.</p>` (row 148). The program looked only in the number field. The citing words name the ordinance of 19 November 2003, which printed let. a until it ended on 1 July 2022.

Fedlex sets the heading of Art. 2 of SR 412.101.221.17 as bold text inside the element of Art. 1 (row 133). The program looked for an element of its own.

With row 148's letter read, the program stopped with an `IndexError`, because S falls in the last version of an act that has since ended. No original row reached that line.

`../src/run.py` now handles all three, and `../src/test_run.py` fails without each repair. A letter counts only as a whole paragraph, because Fedlex also leaves number fields empty for dashes and table cells: 4 660 times in the 885 XML files read.

## The program missed one of two forms of a footnote's link

In some files Fedlex puts the linked act in `href`. In others, 198 of the 863 XML files the run and the pilot read, it puts the act in `fedlex:rs-uri` and a taxonomy entry in `href`. The program knew only the first form, so for the second it took the act from the SR number. In 26 rows `target_act_from` goes from `sr_number` to `footnote_link`. The link names the same act in each, so no result, case, S or end changes. The same holds for 6 rows of the pilot, which keeps its original files.

## No other row prints its number outside the field

The program said 'not printed' in 612 readings of a cited unit. A search of those articles for the number outside its field found only rows 133 and 148. Rows 005, 021, 135 and 177 stay dangling:

| Row | Cited | What Fedlex prints |
|---|---|---|
| 005 | SR 128 Art. 45 para. 1 let. g | para. 1 has let. a to d; let. g is in para. 4 |
| 021 | SR 141.0 Art. 14 let. d | three paragraphs without letters, in the act in force on S |
| 135 | SR 412.106.141 Art. 14 para. 1 let. e | para. 1 has no letters; let. e is in para. 2 |
| 177 | SR 730.03 Art. 87w let. d | letters only in para. 2, let. d among them |

Row 021's words fit Art. 14 let. d of the BüG of 1952, which ended on 1 January 2018. Which act an SR number names is question 6 of `../ANNEX-QUESTIONS.md`.

## A model read PDFs for 21 undetermined rows

For these rows Fedlex's XML starts after S, but a PDF applies on S. The readings change no `result`; they have columns and a count of their own.

| Outcome | Rows |
|---|---|
| ended after the source | 025, 029, 038, 094, 095, 106, 109, 151, 158, 191, 215, 297 |
| ended on the source's date | 299 |
| ended before the source | 108 |
| dangling | 016, 017, 058, 172, 187, 207, 291 |

Row 172 dangles on a target its words don't cite; 'Limits' in `../REPORT.md` says which one they do. For the other 21 undetermined rows of this kind Fedlex serves no file that applies on S. Row 258 is one of them: a PDF of 2000 notes that the target was inserted on S, but a later note doesn't date the version on S.

## Three rows raised a question of date

Rows 008 and 163 have a late S because of an edit that left the citation alone. In 008 a full stop became a semicolon, and in 163 'Dez.' became 'Dezember'. `words_in_source_from` gives W (core 6.3): 2014-01-20 for 008, and 1997-01-01 for 163, read from the notes because Fedlex's first file is of 2002. On S both targets ended before the source; on W both ended after it.

Row 122 cites an ordinance that ended in two steps: most articles on 1 January 2009, which is S, and Art. 17 on 1 January 2010. Its case stands.

## Files

- `published/`: the original `results/`, as the control.
- `changes.csv` and `pilot-refetched.csv`: what differs, as above.
- `evidence.json`: 38 rows a model read, with what it found and each document's address, SHA-256 and days. It also covers the wrong targets that `../REPORT.md` lists under 'Limits', and the seven rows there whose S is late only because of a space or a full stop.
- `src/correct.py`: writes `../results/`, `changes.csv` and `pilot-refetched.csv`.

## Check it

```
python3 -I -B runs/ch/src/test_run.py
RECHECK_WORK=$PWD/work python3 -I -B runs/ch/correction-2026-12-23/src/correct.py
```

The tests make no request. The second command reads Fedlex, or the cache that `../src/README.md` describes. It doesn't fetch the PDFs. The licence is `../LICENSE.md`.
