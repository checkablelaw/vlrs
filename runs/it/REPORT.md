# Recheck of dvns-law's state-law references

This is a trial run under no annex, not reviewed. There is no annex for Italy, so the run has no `formalisation.json`, no fault rows and no conformance level, and it makes no precision claim.

Of the 670 references dvns-law reports as pointing at a repealed provision in state law in force, this run finds that Normattiva marks every target as ended on 2026-12-08, by the act dvns-law names. On S, the first day of the citing article's present version, 593 targets were still printed and ended later, 71 had ended before, 3 ended on S, and 3 weren't in force yet. Of their 3 'does not exist' rows, 2 are dangling and 1 is undetermined. All 9 'breaks in 2027' rows resolve on 2026-12-08. Every result is mechanical: a program computed it from Normattiva's article pages, their 'Testo in vigore dal … al …' days and its repeal markers. The worked examples and the checks named below are reading. Nothing here is proved.

## What was checked

[dvns-law](https://github.com/dg996/dvns-law) by dg996 (MIT code, CC BY 4.0 data) checks references in Italian law against Normattiva. At commit `9b8405d`, its list `risultati/errori.csv` names 682 rows in the block `statale_vigente` with a reference category: 670 references to a repealed provision (`rinvio_a_norma_abrogata`), 3 to a provision that does not exist (`rinvio_a_disposizione_inesistente`) and 9 that break on 2027-01-01 (`rinvio_che_si_rompera_il_2027`). Each row gives the citing act and unit, the words, the target, Normattiva's repeal note (`nota_ufficiale`) and a date (`data_rottura`). Of the 670, 68 are now marked `salvato_da_clausola`: a clause keeps the old reference alive. This run keeps them and counts them apart.

The run asks of each row: on the day the citing article took its present text, did Normattiva print the target? If not, when did it print it, and when did that end?

Rows on repealed state law (302) and on regional law (575) are out of scope. `SOURCE.md` gives the commit, the files read and the licences.

## The method in short

1. Read the citing article on D, 2026-12-08. Find the words in it, with whitespace removed. S is the first day of that version ('Testo in vigore dal'), as core 6.3 reads.
2. Walk the citing article back, version by version, while the words still stand in it. The first day they stand is the words' day, `words_in_source_from`. The walk stops after 10 versions.
3. Read the target article on D. Find the comma by its number. A unit is ended where Normattiva prints '((ARTICOLO ABROGATO …))', '((COMMA ABROGATO …))' or 'SOPPRESSO' for it.
4. Walk the target back to the last version that prints the unit. The day after it is the day the unit ended, E.
5. Compare by core 6.5, once on S and once on the words' day. Printed on the day: `ended_after_source`. Ended on or before it: `ended_on_source_date` or `ended_before_source`. Not yet in force on the day: `printed_after_source`.
6. Name the act from the marker as `stated`, and compare it with dvns-law's note.

Every page read is in `results/reads.csv` with its address, the day asked, the window the page states and the `sha256:` fingerprint of the bytes received. The program is in `src/`.

## Counts

| Their category | Their class | Rows | Core 6 result | Case on S | Rows |
|---|---|---:|---|---|---:|
| Repealed provision | none | 602 | resolved at another date | ended after the source | 533 |
| | | | | ended before the source | 64 |
| | | | | ended on the source's date | 3 |
| | | | | printed after the source | 2 |
| Repealed provision | `salvato_da_clausola` | 68 | resolved at another date | ended after the source | 60 |
| | | | | ended before the source | 7 |
| | | | | printed after the source | 1 |
| Does not exist | | 3 | dangling | | 2 |
| | | | undetermined | `renditions_unread` | 1 |
| Breaks in 2027 | | 9 | resolved | | 9 |
| **All** | | **682** | | | **682** |

No read failed. `results/rows.jsonl` holds every field and every read of every row, and `results/rows.csv` holds one line per row. `results/summary.json` holds every count below.

## S and the words' day

S moves whenever any comma of the citing article changes, because Normattiva dates a version per article, not per comma. So every row also carries the words' day and the case on it. The report names S as the result, as core 6.3 reads.

| Case on S | Case on the words' day | Rows |
|---|---|---:|
| ended after the source | ended after the source | 578 |
| | printed after the source | 1 |
| | words walk stopped at 10 versions | 1 |
| | words not found on D | 13 |
| ended before the source | ended after the source | 45 |
| | ended before the source | 11 |
| | ended on the source's date | 1 |
| | printed after the source | 1 |
| | words walk stopped at 10 versions | 9 |
| | words not found on D | 4 |
| ended on the source's date | ended after the source | 3 |
| printed after the source | printed after the source | 3 |
| **Repealed provision, all** | | **670** |

On the words' day 626 of 670 targets were printed, against 593 on S. Of the 71 rows that ended before S, 45 were printed on the day the words came in: the reference worked when written, and a later change to another comma of the article moved S past the target's end. In 11 the target had ended before the words came in, so the reference never worked in Normattiva's record (E00023, E00060, E00087, E00101, E00158, E00228, E00300, E00333, E00437, E00534, E00645).

In 17 rows the words aren't found in the citing article on D (whitespace removed), so they get no words' day. They keep their case on S, with an explanation. In 8 of them the words stand only in Normattiva's notes to the article, which quote other texts (E00124, E00314, E00322, E00429, E00430, E00482, E00506, E00632).

## Where this reading and theirs agree and differ

**On D they agree.** For all 670 repealed-provision rows, Normattiva marks the target as ended on D, and the act in the marker equals the act in dvns-law's `nota_ufficiale` (mechanical, 670 of 670).

**The dates split the 602 they count.** dvns-law's METODO.md counts '602 rinvii a norme abrogate ancora presenti nel diritto statale in vigore e non salvati da una clausola'. This run reads the same 602. In 533 of them the target was printed on S and ended later: the reference worked when the citing article took its present text, and broke when the target was repealed and the citing text wasn't updated. On the words' day that's 562 of 602.

**Their `data_rottura` is a date from the repeal note, and in 585 of the 602 the target ended later.** In all 670 rows it's a date printed in their own `nota_ufficiale` (mechanical): the only date in 635, the last of several in 35, where the note also names a conversion law or an amending act. Normattiva's own end day, the first day of the version with the marker, differs. For the 602, it falls later in 585 rows, on the same day in 1, and earlier in 16. The median lag is 50 days, the quartiles 23 and 234, and 9 rows lag more than a year. E00399 shows it: `data_rottura` 2018-08-10, the date of d.lgs. 101/2018, and Normattiva prints art. 39 of d.lgs. 196/2003 until 2018-09-18. The earlier ends come from decree-laws, which end a target on the day they take effect while the note names the later conversion law (E00211: 2008-06-25 against 2008-08-06), and from repeals that reach back (E00630: the marker names d.P.R. 126/2003, and Normattiva's version with it starts on 1998-01-01). METODO.md gives the 602 a median of 12.7 years broken, counted 'dall'abrogazione del bersaglio'. If that day is `data_rottura`, the lag counts there too.

**Their 68 `salvato_da_clausola` rows read the same way.** 60 ended after S, 7 before, and 1 wasn't in force yet. This run doesn't judge the clauses.

**'Breaks in 2027' (9).** Every target is printed on D, and `!vig=2027-01-01` returns a text that marks it repealed (9 of 9). Under core 6.3 that future text counts only if a manifest names it, and Normattiva publishes none. So these rows resolve on D, and the future marker is recorded beside them in `target_state_on_2027_01_01`.

**'Does not exist' (3).** E00420 and E00564 are dangling: no version of the target article, from its first (2010-08-26 and 2006-01-01) to D, numbers a comma 9-bis or 3-ter. E00564's own words say the comma comes 'as amended by article 15' of the citing decree, so a reader should check whether Normattiva never applied that amendment before anyone calls the reference wrong. E00327 is undetermined: Normattiva answers art. 352 of R.D. 1592/1933 with art. 1, both on D and in the original text, and lists no versions in between.

## Not yet in force on S

In 3 rows the target act was published but not yet in force on S (mechanical: Normattiva answers 'NON ANCORA ESISTENTE O VIGENTE' for the target on S). The act's own page gives its start (reading):

- E00064: d.l. 67/1997 art. 20, in force from 1997-03-27, cites art. 20 of L. 59/1997. Normattiva: 'Entrata in vigore della legge: 1-4-1997'.
- E00070: d.lgs. 276/2003 art. 9, in force from 2003-10-24, cites art. 13 of d.lgs. 196/2003. Normattiva: 'Entrata in vigore del decreto: 1-1-2004', with exceptions that don't include art. 13.
- E00318 (`salvato_da_clausola`): d.l. 660/1973 art. 1, in force from 1973-12-29, cites art. 12 of d.P.R. 600/1973, which Normattiva answers as not yet in force on that day.

Core 6.5 names this case but says no live one was known. Each of these references named a text that stood in the Gazzetta but didn't apply yet.

## The pilot against the new head

The pilot drew 74 rows at `5fec1e8`: all 3 'does not exist', all 9 'breaks in 2027', 60 of the then 681 repealed-provision rows with seed 20261211, and the two named examples E00399 and E00471. At `9b8405d`, none of the 74 left the list, 2 became `salvato_da_clausola` (E00247, E00567), and 36 moved from `probabile` to `certo`. The full run gives the same result as the pilot for 74 of 74 (`results/pilot-compare.csv`, against `results/pilot-5fec1e8.jsonl`). One row changed its end day but not its case: E00328 now ends on 2016-01-01, the day L. 208/2015 took effect, after the comma fix below.

Between the two heads, 11 rows left the list (E00183, E00246, E00352, E00438, E00465, E00524, E00597, E00736, E00744, E00756, E00757), 68 became `salvato_da_clausola`, and 420 others moved from `probabile` to `certo`. None changed category. `input-changes.csv` lists each.

## Corrected during the run

Reading the odd rows of the first full pass showed four faults in how the program reads a page. Each was fixed, and all 682 rows were replayed from the cache. 12 rows changed; each was read against its pages.

- **An article whose every comma is marked.** Art. 82 of d.P.R. 616/1977 keeps its heading on D and prints only 13 comma markers, the latest '((COMMA SOPPRESSO DAL D.LGS. 26 MARZO 2008, N. 63))'. The program called it printed, so E00747 and E00748 resolved on D. Such a page now counts as a marker; both end on 2008-04-24.
- **Art. 1 opens with the preamble.** Normattiva's page for an act's art. 1 starts with 'IL PRESIDENTE DELLA REPUBBLICA …', so the article's marker wasn't seen. The program now reads from the article's own heading. E00156 and E00437 keep their case and gain the marker.
- **Commas the markup misses.** An inserted comma prints as '((1. …))' outside the comma markup (E00303), and art. 3 of L. 537/1993 is tagged only to comma 56 while comma 57 follows in plain text (E00176, E00527). The program now looks for the number in the text when the markup lacks it. E00303 and E00527 move from `printed_after_source` to `ended_after_source`, and art. 60, comma 4 of L. 289/2002 now ends on 2016-01-01 (E00328, E00642, E00745). From 2014-07-31 Normattiva prints that comma as '((4. A decorrere dal 2014, …))', a new text under the same number.
- **Older texts carry no comma numbers.** For E00100, E00283, E00284 and E00491, no version of the target prints comma numbers at all, so the comma was never found and the rows came out `ended_before_coverage`. Where a page has no comma markup and no number for the comma in its text, the program now decides on the article and adds the caveat `comma_not_located`. All 4 are now `ended_after_source`.

On 13 December one more fault was fixed and replayed from the cache with no new request. **The program read Normattiva's notes as the article's text.** The notes to an article (`note-akn`) quote other texts, so a comma number, a repeal marker or the cited words could be found in a note. Art. 2 of l. 349/1989 has one comma, and its notes quote a text that opens '2.'. The program now reads the article without its notes. No result or case changes. 8 rows lose a words' day that came from words found only in a note, so the rows that ended before both S and the words' day go from 12 to 11. 29 rows lose a `register_link` that pointed from a note, not from the article's words. The replay reads 3,697 pages, 2,427 of them distinct. The program also writes the run's day, 2026-12-11, as `tag_check.on`, where it wrote the day it ran.

On 23 December 2026 this report dropped a sentence that judged dvns-law's finding. No count, result or row changed.

## The words check, core 6.2

The `number_in_words` rule (mechanical) is false for 57 article numbers and 4 comma numbers, in 60 rows. Every one is hyphenated ('61-bis', '29-quater', comma '9-bis'), and the rule splits tokens on '-'. The words carry the number in 60 of the 61 (mechanical, spaces removed). E00726 writes '61 bis', which cites art. 61-bis (reading). `ANNEX-QUESTIONS.md` keeps this as a question for an annex. The standard is unchanged.

## Five example rows

**E00399, the brief's example. ended_before_source on S; ended_after_source on the words' day.** D.lgs. 151/2015 art. 17(3) cites 'articolo 39 del decreto legislativo n. 196 del 2003'. Its present version is in force from 2021-07-31; the words stand from 2015-09-24. Art. 39 of d.lgs. 196/2003 is printed until 2018-09-18 and marked '((ARTICOLO ABROGATO DAL D.LGS. 10 AGOSTO 2018, N. 101))' from 2018-09-19. Their `data_rottura`: 2018-08-10.
- `...2015-09-14;151~art17!vig=2026-12-08`: `sha256:b2783ebf61b238066704c975f122fb276eb5504d3bf8f396068bed434a40cf93`
- `...2015-09-14;151~art17!vig=2021-07-30`: `sha256:ae703f1e8666c53e7245916e49a54feb8758dbd3b32e46baa3fd0e72e9ad0408`
- `...2003-06-30;196~art39!vig=2026-12-08`: `sha256:71b6f5db6ddd80bfe0fe3ba3f957289de76f966fac52e2b296d24f8b1e5c056a`
- `...2003-06-30;196~art39!vig=2018-09-18`: `sha256:0066528d53684981a3a582bc146f745f3dec9c06364ad84e71011cfba3e33a72`

**E00471, the README's example. ended_after_source on both days.** D.lgs. 82/2005 art. 32(5) cites 'articolo 13 del decreto legislativo 30 giugno 2003, n. 196'. Its present version is in force from 2018-01-27; the words stand from 2006-01-01. Art. 13 is printed until 2018-09-18 and marked repealed by d.lgs. 101/2018 from 2018-09-19.
- `...2005-03-07;82~art32!vig=2026-12-08`: `sha256:1bbc391fcbefd2470167035352493ddc480af54edda2ea094121009bdedbe2bd`
- `...2003-06-30;196~art13!vig=2026-12-08`: `sha256:1cfc0e3614f078ef80d552212d7fe0211045598f5fde753a78cd4c0a08aece22`
- `...2003-06-30;196~art13!vig=2018-09-18`: `sha256:9b7d9ca2562b4bbfad2eaeb53b65a7ce7fa241246efd232d6bb9e9bcbfe5702e`
- `...2003-06-30;196~art13!vig=2006-01-01`: `sha256:4fac4784b128006b824358c4d830873c6da1e75ee3fd99daca60a28674ac844d`

**E00023. ended_before_source on both days.** L. 7/2018 art. 4, in force from 2018-02-25, the first version Normattiva gives it, cites 'articolo 3 del decreto legislativo 31 dicembre 2009, n. 213'. The words stand from that day. That article is printed until 2016-12-09 and marked '((ARTICOLO SOPPRESSO DAL D.LGS. 25 NOVEMBRE 2016, N. 218 ))' from 2016-12-10. The reference named a unit already gone when the law came into force.
- `...2018-01-11;7~art4!vig=2026-12-08`: `sha256:c5299fb04e6e4aa0785e74a0022210e434aaf12ebe92630aff87703523964b5f`
- `...2009-12-31;213~art3!vig=2026-12-08`: `sha256:3725c61296d9779f3eb28adcea53b3b48ba34a50a8c5b86cef37c2d3f7a1bd7b`
- `...2009-12-31;213~art3!vig=2016-12-09`: `sha256:da58eb250196f5668dd822a6383760c06ab65a15fe7c43b50de1ac74896e99c1`

**E00064. printed_after_source on both days.** D.l. 67/1997 art. 20, in force from 1997-03-27, cites 'articolo 20 della legge 15 marzo 1997, n. 59'. Normattiva answers that article on 1997-03-27 with 'NON ANCORA ESISTENTE O VIGENTE'; the law is in force from 1997-04-01. It's printed until 2025-11-28 and marked '((ARTICOLO ABROGATO DALLA L. 10 NOVEMBRE 2025, N. 167))' from 2025-11-29.
- `...decreto.legge:1997-03-25;67~art20!vig=2026-12-08`: `sha256:21a5f5a11bcadccd2d8dde2a634650753845424f02b69a0c7cbf67f78a4d8d02`
- `...legge:1997-03-15;59~art20!vig=1997-03-27`: `sha256:85ebf15449854e64ad4ee9c86d24fcf833575b70bae3987c234025d020d3f9e5`
- `...legge:1997-03-15;59~art20!vig=2026-12-08`: `sha256:2572069b2abb72aa6ec13635a1c981dfdad7a6bfa224390fc48aa5bd4aa3d4fe`
- `...legge:1997-03-15;59~art20!vig=2025-11-28`: `sha256:dc4fe4e1ef243f6f04a00951d489de236d9ae26a236bc2e3281a1068b56e97e7`

**E00747. ended_before_source on S; ended_after_source on the words' day.** L. 349/1986 art. 2(1)(d), in force in its present version from 2013-06-26, cites 'articolo 82 del decreto del Presidente della Repubblica 24 luglio 1977, n. 616'; the words stand from 1986-07-30. Art. 82 prints text until 2008-04-23. From 2008-04-24 it keeps only its heading, 'Beni ambientali', and comma markers, the latest '((COMMA SOPPRESSO DAL D.LGS. 26 MARZO 2008, N. 63))'. Their `data_rottura`: 2008-03-26.
- `...legge:1986-07-08;349~art2!vig=2026-12-08`: `sha256:fe2bf71a9d1c64e2a24fb089383b20ffc884e1e2f6f384f601bf3ffdca6b83cc`
- `...1977-07-24;616~art82!vig=2026-12-08`: `sha256:050cdc07a365e30d677286a5ae7a48eb23fdd69a72f1b48cfad3aed956b773b3`
- `...1977-07-24;616~art82!vig=2008-04-23`: `sha256:4fe427a52f092cf095fd31e0481d63272e03262c971e00f2636733f14f30dccd`
- `...1977-07-24;616~art82!vig=1986-07-30`: `sha256:63e89b6af81f93821733bd0e739de2a8720b5559677815980e73e9ab437fa5fb`

## Who read

No person read a page or a row for this run. An AI model working as an agent for Steddle did the readings this report names: the five worked examples, the start days of E00064, E00070 and E00318, the 14 rows checked against their pages after the reader fixes (E00747, E00748, E00156, E00437, E00303, E00176, E00527, E00328, E00642, E00745, E00100, E00283, E00284, E00491), and E00726's '61 bis'. The session that worked on the run on 13 December ran Anthropic's Claude Opus 5.5; which model ran its turns of 11 December isn't recorded. Everything in `results/` is mechanical, the words check and each row's explanation included: a program writes the explanation from the row's own fields. No record shows that Mischa Sigtermans, who drafts VLRS, read any page or row. His recorded part is a decision on the method: S is the first day of the citing article's present version, and the words' day is a second column.

## Limits

- Normattiva serves HTML pages with navigation and session markup, so a fingerprint names the bytes received that day, not a stable text. It states no hash of its own. Every row carries `publisher_hash_absent` and `windows_as_stated_now`.
- Normattiva's texts are not authentic; the Gazzetta Ufficiale is. Every row carries `not_authentic`.
- There is no version list per article at a stable address. The run walks back version by version through 'in vigore dal' days, at most 10 steps. The words walk reached that limit in 11 rows; the target walk in none.
- A comma is found by its number in the page's markup (`comma-num-akn`), else in the text. In 4 rows no page numbers the comma, so the row is decided on the article and carries `comma_not_located`.
- An end is found by Normattiva's '((… ABROGATO …))' or '((… SOPPRESSO …))' text. Normattiva records express repeal only, so an implicitly repealed target would resolve here.
- The rows found the reference in the words, as dvns-law's parser did (`found_in_words`). Normattiva links the words in 333 of the 682 rows, sometimes with an incomplete URN; that link is recorded in `register_link`, not used.
- Repealed state law (302 rows) and regional law (575 rows) are out of scope.

## What this does not show

- That a reference is wrong, or that it is right. A result says what Normattiva printed or marked on given days, not what the drafter meant, whether a clause keeps the old text alive, or whether a court would apply it.
- That a unit never existed. 'Dangling' means no version Normattiva serves for the article prints it.
- That a result is right. Nobody has reviewed a sample of these rows, so there is no measured precision.
- Anything about rows outside the 682.

## Check it

The standard's two checkers both refuse this folder, and that's expected: a run's folder holds `formalisation.json`, which only an annex can give. From a copy of the standard's folder with this run under `runs/it`:

```
checker/run runs/it    # exit 2: 'neither a standard's folder nor a run's folder'
check law runs/it      # exit 2: 'runs/it is neither a standard's folder nor a run's folder'
```

To check the results themselves against Normattiva, use the program in `src/`. Its README says what it needs and what a check from an empty cache costs. With the cache under `work/cache/it/`, this replay makes no request and writes the published `results/rows.jsonl`:

```
python3 -I -B runs/it/src/build_input.py
IT_OFFLINE=1 python3 -I -B runs/it/src/resolve.py
python3 -I -B runs/it/src/summarise.py
```

The live run read 3,710 pages, 2,433 of them distinct, at one request every 2 seconds in all, on 11 December 2026.
