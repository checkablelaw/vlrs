# Recheck of lean-dutch-law's dangling references

Of the 1 079 references that lean-dutch-law reports as dangling on 2026-12-09, this run finds 796 that point at a unit the register printed, or marked as ended, at another date; 137 that point at a unit no held rendition prints or marks; and 98 it can't decide. For 48 more, every reader found that the tag's words don't cite its target, so those have no result. Every result is mechanical: a program computed it from the register's identifiers, dates and bytes. Every word check and result check is reading. Nothing here is proved.

## What was checked

[lean-dutch-law](https://github.com/degrootruben/lean-dutch-law) by Ruben de Groot (MIT) models Dutch law in Lean. At commit `dd815581`, its list `results/dangling-refs.csv.gz` names 1 079 tagged references in law text whose target it can't find in today's register. For each, the list gives the source regulation and unit, the tag's words, and the target the register's tag names: a regulation, a kind of unit and a number.

The run asks one question of each row: on the day the source took its words, did the register print the target? If not, when did it print it, and when did that end?

## The method in short

1. Find the tag in the source. The run reads the source regulation's current rendition and finds the tag by its target and its words. Where no tag has the list's words, the row gets no source and says why. The source's day, S, is the day the unit's text came into force.
2. Read the target's history. The run reads every rendition the register holds of the target regulation and notes which print the target unit, and which keep it as a 'vervallen' marker.
3. Compare the dates by core 6.5. Printed on S: no fault. Printed only before S, the case says whether it ended after S, on S or before S. Only a marker: ended before coverage. Neither printed nor marked in any held rendition: dangling. Where a date can't be fixed: undetermined, with one reason from the closed list.
4. Name the act that ended the unit: 'stated' where the register names it, 'inferred' where the run takes the acts that commenced on the day the unit was first missing.

The register is read through [Bron](https://bron.steddle.com); every span and fingerprint points into the publisher's own bytes. The program is in `src/`.

## Counts

| Result | Case or reason | Rows | Lexifina kind |
|---|---|---:|---|
| resolved at another date | ended after the source | 499 | `refToInactive` |
| | ended on the source's date | 68 | `refToInactive` |
| | ended before the source | 168 | `refToInactive` |
| | ended before coverage | 61 | `refToInactive` |
| dangling | | 137 | `danglingRef` |
| undetermined | source before coverage | 91 | |
| | source outside the units read | 5 | |
| | target regulation unread | 2 | |
| not cited | | 48 | |
| **All** | | **1 079** | |

The 933 rows with a dangling or ended result are fault rows, in `results/faults.csv` and `results/faults.jsonl`. The rest are in `results/not-faults.csv`, and `results/references.jsonl` gives each of them as a reference of core 6. `results/summary.json` holds every count.

For 6 rows the run found no tag to anchor the source on. In 3 (`nl-ldl-0245`, `nl-ldl-0331`, `nl-ldl-0332`), the source rendition holds no tag for the target in any unit. In 3 more (`nl-ldl-0395`, `nl-ldl-0396`, `nl-ldl-0404`), it holds tags for the target, but none with the list's words, so the run takes none of them. Without S, 5 of the 6 are undetermined; `nl-ldl-0332` is dangling anyway, because no held rendition prints or marks its target.

## How it was checked, and by whom

### The words

`results/readings.csv` holds every reading of a tag's words: one line per row and reader, with `cites_target` yes, no or unsure, the reader's own note, and the date. Each reader is named by model and tool, and each worked alone.

| Reading | By | Rows | How |
|---|---|---:|---|
| `grok-first` | Grok 4.7, Grok Build CLI | 386 | the words of rows in three stratified samples, read beside their results |
| `recheck` | Claude Opus 5.5, Amp (the recheck agent) | 12 | the rows `grok-first` marked as not citing in its last sample, read again |
| `recheck-it` | Claude Opus 5.5, Amp (the Italian recheck agent) | 12 | the rows citing 'Annexes to the Convention' that `grok-first` hadn't read |
| `grok-second` | Grok 4.7, Grok Build CLI (a second, fresh session) | 1 079 | every row, blind: words, sentence and target, nothing about any result |
| `claude` | Claude Opus 5.5, Claude Code 2.1.345 | 1 079 | every row, blind, as above |

A row is not cited only where every reading of it says no: 48 rows. The readings differ on 105 rows; each keeps its result, and `readings.csv` shows the split. The two blind readers agree on 989 of 1 079 rows, and both say no on 49; one of those, `nl-ldl-0992`, keeps its result, because the first Grok reading said yes.

The two blind readers both say no on 29 rows that tag 'Annexes to the Convention' to article 1 of BWBR0008858, a 1997 rule on an identity card. In 8 more the words cite another number of the same act, and in the other 12 another act, an implementing decree or another part of a treaty. Of the 90 rows the blind readers split on, 76 are one reader's unsure against the other's yes. The second Grok reading alone says no on 12 rows: 7 cells of the Meststoffenwet's conversion table (`nl-ldl-0283` to `nl-ldl-0289`), 4 rows naming the document 'Onderzoekskader 2017' (`nl-ldl-0786` to `nl-ldl-0789`), and `nl-ldl-0458`. The claude reading alone says no on `nl-ldl-0358` and `nl-ldl-0894`. Those rows keep their result.

### The results

`results/review.csv` holds 836 checks of sampled results against the publisher's pages. Each line gives the result the reader judged, the round it was judged in, the verdict and note, and this run's result for the same row. `same_as_final` is yes where the two results match; where they don't, the verdict judged a result this run no longer gives.

The last round drew 25 rows from each of the six strata, 150 in all, and both blind readers judged all of them:

| Reader | Rows | Right | Wrong | Unsure | Right of judged | Wilson 95% |
|---|---:|---:|---:|---:|---:|---|
| Grok 4.7, Grok Build CLI (a second, fresh session) | 150 | 130 | 10 | 10 | 130/140 | 0.8735 to 0.9607 |
| Claude Opus 5.5, Claude Code 2.1.345 | 150 | 136 | 11 | 3 | 136/147 | 0.8710 to 0.9577 |

The claude reader's own table, quoted as it stands from its review. Precision is right over n; 'with unsure' counts an unsure row as not right, and the intervals are Wilson 95%.

| Stratum | Right | Wrong | Unsure | With unsure | Unsure left out |
|---|---:|---:|---:|---|---|
| dangling | 17 | 7 | 1 | 0.680 (0.484 to 0.828) | 0.708 (0.508 to 0.851) |
| ended_after_source | 22 | 2 | 1 | 0.880 (0.700 to 0.958) | 0.917 (0.742 to 0.977) |
| ended_on_source_date | 24 | 1 | 0 | 0.960 (0.805 to 0.993) | 0.960 (0.805 to 0.993) |
| ended_before_source | 25 | 0 | 0 | 1.000 (0.867 to 1.000) | 1.000 (0.867 to 1.000) |
| ended_before_coverage | 25 | 0 | 0 | 1.000 (0.867 to 1.000) | 1.000 (0.867 to 1.000) |
| undetermined | 23 | 1 | 1 | 0.920 (0.750 to 0.978) | 0.958 (0.798 to 0.993) |
| all 150 | 136 | 11 | 3 | 0.907 (0.849 to 0.944) | 0.925 (0.871 to 0.958) |

The second Grok session's own table, quoted as it stands from its review. 'Right / all' counts an unsure row as not right; 'right / decided' leaves it out.

| Stratum | Right / all | Wilson 95% | Right / decided | Wilson 95% |
|---|---|---|---|---|
| dangling | 14/25 (56.0%) | 37.1% to 73.3% | 14/21 (66.7%) | 45.4% to 82.8% |
| ended_after_source | 23/25 (92.0%) | 75.0% to 97.8% | 23/23 (100%) | 85.7% to 100% |
| ended_on_source_date | 23/25 (92.0%) | 75.0% to 97.8% | 23/25 (92.0%) | 75.0% to 97.8% |
| ended_before_source | 21/25 (84.0%) | 65.4% to 93.6% | 21/21 (100%) | 84.5% to 100% |
| ended_before_coverage | 25/25 (100%) | 86.7% to 100% | 25/25 (100%) | 86.7% to 100% |
| undetermined | 24/25 (96.0%) | 80.5% to 99.3% | 24/25 (96.0%) | 80.5% to 99.3% |

Grok 4.7's table from the last earlier round, as it stood. It judged 203 rows of an earlier build:

| Stratum | Right | Wrong | Unsure | n | Precision | Wilson 95% |
|---|---:|---:|---:|---:|---:|---|
| dangling | 38 | 2 | 0 | 40 | 0.950 | 0.8350 to 0.9862 |
| ended_after_source | 40 | 0 | 0 | 40 | 1.000 | 0.9124 to 1.0000 |
| ended_on_source_date | 40 | 0 | 0 | 40 | 1.000 | 0.9124 to 1.0000 |
| ended_before_source | 40 | 0 | 0 | 40 | 1.000 | 0.9124 to 1.0000 |
| ended_before_coverage | 28 | 0 | 0 | 28 | 1.000 | 0.8794 to 1.0000 |
| undetermined | 15 | 0 | 0 | 15 | 1.000 | 0.7961 to 1.0000 |

**The blind readers found more wrong rows than the earlier rounds.** The claude reader called 11 of 150 results wrong and the second Grok session 10; Grok's last earlier round called 2 of 203 wrong. That round judged an earlier build and gave no unsure verdict, so the tables don't measure the same thing. The two blind readers call 7 of the same rows wrong. Together they found 14 rows wrong, for six causes:

- **A unit printed under another label (5 rows; the TRIPS rows by both readers, `nl-ldl-0508` by claude).** The register prints TRIPS as a treaty text 'ANNEX 1C', where the tags name bijlage 1C (`nl-ldl-1019`, `nl-ldl-1025`, `nl-ldl-1030`, `nl-ldl-1051`). And from 2019 the register prints 'Bijlage 1' of the Uitvoeringsregeling energie-investeringsaftrek 2001 as an annex without a number (`nl-ldl-0508`), the same unit by the publisher's unit identity (`stam_id`). Annex NL matches a unit by its element and number, so the run keeps these results. Whether another element or a dropped number is the same unit is a question for the annex.
- **A future text prints the unit (3 rows, both readers).** The Jeugdwet text from 2027-01-01 prints artikelen 2.18 and 2.19 (`nl-ldl-0316`, `nl-ldl-0680`, `nl-ldl-0681`). P holds only the renditions the register holds, so the rows stay dangling and carry `printed_in_future_text`.
- **A number printed again with a new text (2 rows, claude).** This was a bug, and it's fixed. The run took the last day the number was printed as the end, even where the number lapsed and came back later. It now ends the cited text with the printed window that holds S. Of the 737 ended rows with a printed end, 30 have a number printed in more than one window, and 6 change: `nl-ldl-0272` to `nl-ldl-0275` (WEB 1.5.2, now ended 2015-06-18) and `nl-ldl-0307` and `nl-ldl-0313` (Wm 7.26a, now ended 2012-03-30). The reader puts the end of 7.26a on 2010-07-01, while the register prints its text until 2012-03-29; that difference stands.
- **A source the run reported missing (1 row, claude).** In `nl-ldl-0245` the reader found the tag's words in a heading of the circulaire, which lies outside every unit the run reads. The row is undetermined with `source_outside_units`, and its explanation says the source holds no tag for the target in any unit.
- **An end date the register now states differently (1 row, Grok).** For `nl-ldl-0199`, Wm 10.16b, the run ends the article on 2002-05-08, the first rendition without its text. The marker the register prints on D states 2012-01-01. The row carries both, in `target_ended_on` and `marker_on_d_ended_on`.
- **A reason or a reading the run doesn't settle (2 rows, Grok).** `nl-ldl-0473` is undetermined with `target_regulation_unread`: the publisher serves BWBW33099, but Bron refuses the identifier, and the explanation names both. In `nl-ldl-0783` the words write 5.4.3 where the tag names Sv 5:4:3. On the source's own day the register prints 5:4:3 as 5.8.3 and a new article 5.4.3 begins. Grok judged the new article and called the end wrong; the claude reader called the row right on the rule but held that the words likely cite the new article. Both readings of the words said yes, so the row keeps its result, with `tag_number_in_words` false and an explanation that the words may cite another unit.

Where the readers' verdict on a row differs from this run's result, `review.csv` keeps both.

### Corrected in rounds

The run was corrected in rounds before publication. In each round, a reader judged a fresh stratified sample against the publisher's pages, and the program changed where the reader, or the work on the next round, showed it wrong. The rounds found five kinds of error: a 'vervallen' marker read as no trace at all, so units that had ended were called dangling; a target printed only in a later text; a source's own day counted as before or after it; a tag found at another tag in the same unit; and tags whose words name another unit, a cell of a correlation table or a treaty heading. That last kind is a finding about the register's tags (core 6.2), and the readings above settle it row by row. `review.csv` keeps every earlier verdict beside the result it judged.

## Controls

The controls ran through the same code, with seed 20261209, drawn from 386 207 tagged references in law text that lean-dutch-law reports as sound and whose target is an artikel.

| Set | n | Expected | Passed |
|---|---:|---|---:|
| Sound | 25 | resolved | 25 |
| Seeded: the target's number with 'zq' added | 25 | dangling | 25 |

They test the not-found path through the program. They test no marker, renumbering, empty history, known-on gap, future text or correlation-table cell, and they caught none of the errors the rounds found.

## Limits

- Coverage starts per regulation, from 2002 at the earliest. 91 rows are undetermined for it, and a dangling row whose source predates coverage can't rule out a removal before it.
- Future texts are read from the site's HTML, because the publisher's repository serves no bytes for them. They have no fingerprint, and the site says they can still change.
- The rows rest on Bron's reading of the register's dates, histories, contents and parts. VLRS asks for no particular reader: any reader of the register's own bytes will do. The manifests are not pinned by digest, and every row carries `windows_as_stated_now`.
- The consolidated text is not the authentic publication; every row carries `not_authentic`.
- For 505 rows `broken_by` lists candidates inferred from commencement on the day the unit was first missing. A 'stated' act is the register's statement, not a reading of the act.
- Renumbering is followed through the publisher's unit identity (`stam_id`) for artikelen and bijlagen only. Structural parts are matched by element and number in each table of contents. Annex NL equates no kinds, numbers or letter case: `deel` is not `titeldeel`, 2 is not II, and 1C is not IC.
- `lean_decl` was found for all 1 079 rows by parsing `NlLaw/C/*.lean`. `lake build` was not run.
- The 30 368 references to a regeling no longer in force are not checked.

## What this does not show

- That a reference is wrong. A result says whether the register printed or marked the target on given days, not what the drafter meant, whether transitional law keeps an old text alive, or whether a court would apply it (core 6.7).
- That a unit never existed. 'Dangling' means neither printed nor marked as ended in any held rendition from the start of coverage.
- That an inferred act ended the unit.
- That a tag cites its target where the readers split or were unsure.
- That a result is right where no reader judged it. The intervals above bound each reader's share of right results in a sample of 150; they say nothing about any one row outside it.
- Anything about references the register doesn't tag, or about lean-dutch-law's list beyond its 1 079 rows.

## Check it

Two checkers check the run, and either one is enough. Neither needs the other, and neither needs Steddle. From the standard's folder:

```
checker/run runs/nl
check law runs/nl
```

The first is the standard's own checker, which needs Python 3 and installs `jsonschema` on its first run. The second is `check law` in Checkable CLI, one binary. Both check this folder offline and print the same lines. If they disagree, open an issue: a disagreement is a bug in one of them or a gap in the text.

| File | Schema | Rows | Valid |
|---|---|---:|---:|
| `results/faults.jsonl` | `fault-row.schema.json` | 933 | 933 |
| `controls/seeded.jsonl` | `fault-row.schema.json` | 25 | 25 |
| `formalisation.json` | `formalisation.schema.json` | 1 | 1 |
| `results/references.jsonl` | `reference.schema.json` | 146 | 146 |

Every fault row carries `standard` 0.1.0-beta.1, checked against the schemas of VLRS 0.1.0-beta.1 in this repository's `schema/` folder. Both checkers report: 1104 row(s), 2063 check(s), 0 failure(s).

To check the results themselves from the register, use the program in `src/`. Its README says what it needs and what a check from an empty cache costs.
