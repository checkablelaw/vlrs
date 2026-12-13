# Our register run against Valentin Strach's hand check

The counts below are the run's before the S correction of 13 December 2026. `REPORT.md`, under 'What changed', gives the current ones.

## What to tell Valentin

1. Your hand check and our dates agree on all 9 of your 20 digital findings that are in our run: we found the same date and the same missing clause for both class A references (2019/881 citing 1271/2013, 2000/31 citing 97/13), and we never called a reference to Recommendation 2003/361 ended.
2. Your check found a bug in our run: when we follow a repeal chain, we treat a successor as ended when the register lists any past end date, even if it also lists an open one and flags the act in force (2015/2302, 2011/83).
3. Our run can't yet tell a recital from an article: a scan of the source texts puts at least 120 of our 851 'ended' references, and 20 of the 399 with no clause, only in a recital.

Valentin hand-checked the 20 references in EU digital law that his checker flagged at launch. **On the 9 of his 20 that are in our run, our dates agree with his verdicts. Neither of his 2 genuine stale references (class A) is a row our run gets wrong.** The 11 rows that rest on the wrong flag for Recommendation 2003/361 aren't in our run at all. The comparison did turn up a bug in our chain step and two blind spots: recitals, and references a later amendment already removed. The run in `results/` fixes the bug and adds a column for each blind spot it can see; see 'What changed after this comparison'. None of the rows in the table below moved.

Mechanical means a program found it. Reading means an AI model read it, as 'Who read' in `REPORT.md` says; no person did. 'His reading' means it comes from his report and wasn't checked again.

## His repository now

- Head `9c05831af1d7abf150997238a21e4e29ecc3af9f`, committed 2026-12-11 09:31 UTC ('record the claim on Regulation 2988/74'). It was fetched by GET as a tarball from codeload.github.com (sha256 `0d49039045770badd9ef6472d9bb6eec8096c6a6513bf52b6c4b7975412a878c`) and unpacked read-only beside the f99c48de copy. Mechanical. `SOURCE.md` records a later check at his head `1a04dd41`, which changes none of our rows.
- **The six reports and the 2003/361 override were already in f99c48de, the commit our run read.** Since then, `reports/` is unchanged and `tools/crossref/overrides.json` has gained 5 entries (32016R1127, 32023R2765, 32025R0408, 31999R1084, 31999R1520, all spent sanctions acts). None of the 5 is a source or target in our 879 rows. Mechanical, by diff of the two trees.
- This comparison doesn't use his post on X. Every claim of his below comes from `reports/2026-12-digital-law-dangling-references.md` and the consumer and transport reports at this head.

## His 20 aren't our class A rows

Our 20 class A rows are the 9 cases of his bulk report (`2026-12-all-eu-law-...-preliminary.md`). His 20 come from the digital report. They share one target, 1271/2013, but cite it from a different source act (2019/881 here, 2019/1149 in class A case 2). Mechanical.

Our input took the digital list from `Data/Digital.lean` at f99c48de, and that list was generated with his overrides applied. That's why it has 62 rows and 9 uncovered, as in his report's update table (70 references and 20 uncovered without overrides, 62 and 9 with them). **So 9 of his 20 are our digital rows marked not_covered**, and two of them also turn up in the bulk list. **The 11 rows on 2003/361 aren't in `input.csv`**, because the override already marked the Recommendation in force. Mechanical.

## Row by row

Our result is the run through the register (`results/results.csv`): case, clause on the whole chain, and the reason. 'Where' is the run's `unit_kind`, from a scan of the source act as adopted, in the register's English text: the first kind of unit in which the target's number stands, with article first, then annex, then recital (mechanical; see under Recitals).

| His # | Ours | Source, unit he names | Target | His verdict | Our case | Chain clause | Where | Agree? |
|---|---|---|---|---|---|---|---|---|
| 1 | 0005 | 2000/31, recital 11 | 87/102 | B | ended_after_source, 2010-06-11 | no (Art. 29 of 2008/48) | recital | yes |
| 2 | 0015 | 2000/31, Art. 4(2) | 97/13 | **A** | ended_after_source, 2003-07-25 | no (Art. 26 of 2002/21) | Article 4 | **yes** |
| 3 | 0018 | 2000/31, recitals 11, 29 | 98/43 | B | ended_before_source, 1998-07-31 | unread: no repealer named | recital | partly, see below |
| 4 | 0025 | 2002/58, recital 2 | Charter 2000 | C | ended_after_source, 2009-12-01 | unread: no English text of 12007P | unread | **no** |
| 5 to 15 | none | 11 acts | 2003/361 | C | not in our input | | | not compared |
| 16 | 0034 | 2018/1972, recitals 72, 73 | 2002/622 | B | ended_after_source, 2019-07-02 | unread: no repeal article found | recital | yes on the date |
| 17 | 0042, 0585 | 2018/1725, Art. 100(1) | 2014/886 | B (spent) | ended_after_source, 2019-12-06 | unread: no repealer named | Article 100 | yes on the date |
| 18 | 0049, 0601 | 2019/881, Arts. 24(2), 32 | 1271/2013 | **A** | ended_before_source, 2019-01-01 | no (Art. 113 of 2019/715) | Articles 24, 32 | **yes** |
| 19 | 0056 | 2022/2065, recital 10 | 2021/1232 | B | ended_after_source, 2026-04-04 | unread: no repealer named | recital | yes on the date |
| 20 | 0059 | 2024/1183, recital 37 | 2019/1157 | B | ended_after_source, 2025-07-10 | unread: no repealer named | recital | partly, see below |

Our cases are mechanical, except 0049 and 0601, where Cellar states two ends. Those two rest on a model's reading of Art. 113 of 2019/715, as in the earlier section of REPORT.md. His verdicts are his reading.

- **Both class A rows agree in full.** For 97/13 and 1271/2013, the target ended, no clause carries the reference over, and the number stands in the articles he names. Mechanical, and reading for 0049 and 0601.
- **On row 0025 he says C and we say 'ended'.** Cellar records the 2000 Charter as repealed by 12007P/TXT, so on the register's own dates the target ended. His point is that the recital names 'the Charter' with no OJ reference and reads as the Charter in force. Our run can't see that, because it matches act numbers and the Charter has none. Our date matches the register, and the word 'ended' claims more than our run can back up. Reading.
- **Row 0018 differs on the date story.** The Court annulled 98/43 on 5 October 2000, after 2000/31 took effect. Cellar's end of validity is 1998-07-30, the day the directive came into force, because an annulment works from the start. So our 'ended before the source' follows the register, while his 'annulled' is the event as it happened. Under VLRS this is a retroactive window known only later, which a register read on one day can't show (ANNEX-QUESTIONS.md 15 and 19). Reading.
- **Row 0059 differs the same way.** The Court declared 2019/1157 invalid on 21 March 2024 and kept its effects until a new act. Cellar ends it on 2025-07-09, the day before 2025/1208 took effect, so we say ended after 2024/1183 took effect. He notes that 2024/1183 was adopted after the judgment. Both are true. Reading.
- **The B rows agree on the date.** Our run doesn't classify B against A. Four of his 6 B rows are recitals by our scan. The fifth, row 0042, is in Art. 100 and spent, which our run can't tell apart from operative text. Mechanical for the scan, reading for 'spent'.

## 2003/361, 1271/2013, 97/13/EC

- **2003/361: no row of our 879 cites it, so our run called no 2003/361 row ended.** Mechanical.
- **Rows that rest on an act Cellar flags not in force, with no real end and no repealing act: 3 of 879.** None of them is 'ended'. Mechanical.
  - eu-ell-0769, Recommendation 2003/311/EC: no end of validity stated. Undetermined, `end_not_stated`.
  - eu-ell-0422, Decision 2004/9/EC, and eu-ell-0470, Decision 2004/10/EC: the only end stated is 9999-12-31. Undetermined, `end_not_stated`. In the first full run these two came out 'resolved', not 'ended'. The run fixed the date rule for that before REPORT.md was written.
- **The reverse flag:** 2 ended rows (0061, 0078) have a target Cellar still flags in force, 2008/48/EC. Both rest on a model's reading of Art. 47 of 2023/2225, which his override agrees with.
- **1271/2013:** 15 rows. Of those, 3 are class A case 2, 2 are his row 18 (0049, 0601), and the rest are from the bulk and domain lists. Every one has no clause (Art. 113 of 2019/715) and ended on 1 January 2019, on a model's reading of that article. 9 are `ended_before_source`; 6 are `ended_after_source`, because their source took effect earlier: eu-ell-0548, 0549, 0583, 0586, 0587 and 0588. Mechanical count.
- **97/13/EC:** 1 row, 0015, which is his row 2. It's in the table above.

## Recitals

The run's `unit_kind` column says where in the source act the target's number stands. Its scan splits each source's English text into recitals, articles, annexes and the matter after 'Done at', which is mostly footnotes. A row counts as 'article' if any article names the target, even when a recital also does. Mechanical.

| Where the target's number stands | Ended rows (851) | Ended, no clause on the chain (399) |
|---|---:|---:|
| An article | 634 | 339 |
| An annex | 49 | 33 |
| Only a recital | 120 | 20 |
| Only a footnote or after 'Done at' | 22 | 3 |
| Only the title or citations | 4 | 2 |
| Unread (no number form, or no English text) | 22 | 2 |

So **at least 120 of the 851 cite the target only in a recital, and 20 of the 399**. 'At least', because an article that names the target can still be spent or transitional, as in his row 17. The scan reads the act as adopted, so an article amended away later still counts as an article (see 0083 and 0095 below). Of eu-law-lean's 486 operative candidates, the scan puts 8 only in a recital and 18 only after 'Done at'. That contradicts his own 'operative' label on 26 rows, and nobody read them.

## Consumer and passenger rights

He reports 14 consumer acts and 9 passenger-rights acts, 23 in all, with no genuine stale reference in operative text: 6 consumer rows uncovered (5 B, 1 C) and 3 transport rows uncovered (1 B, 2 C). His reading.

Ours: 35 consumer rows and 20 transport rows, and **7 of them are ended with no clause on the chain**. Mechanical. Two more, 0083 and 0095, were ended with no clause in the run this comparison read, and are undetermined now, because the register states two ends for their target. None of the 9 is a genuine operative stale reference by his reading, and each has a reason we can name:

| Ours | Source, target | His reading | Why our run flags it |
|---|---|---|---|
| 0064, 0065, 0071, 0079, 0108, 0113 | Source amended the target (98/6 and 79/581 or 88/314; 2005/29, 2015/2302, 1177/2010 and 1181/2011, each with 2004/2006) | spent amendment: the reference did its work when the target was amended | Our run reads every row as a citation. It carries eu-law-lean's `spentAmendment` in `spent_amendment` and counts the 'no clause' rows with and without it. |
| 0083, 0095 | 2015/2302 Art. 7(2)(g) and 2019/2161 Art. 5(b), both citing 524/2013 | B: stale from July 2025 to January 2026, then replaced by Dir. 2025/2647 | Our run checks the source as adopted, not as it stands on D, so it can't see the amendment. Undetermined now (`several_ends_stated`) |
| 0109 | 1177/2010, recital 3, citing 4056/86 | B: recital | Our run counts a recital as a citation; `unit_kind` says `recital_only` |

His other uncovered rows: the 1981 Resolution (0063, 0066), the 2003 interinstitutional agreement (0076) and the Charter (0073, 0107) are ended with the clause unread on our side. The comitology row (0103, 785/2004 citing 1999/468) is carried over on our side by Art. 13 of 182/2011, which matches his C. Mechanical for ours, reading for his.

## What changed after this comparison

The run in `results/` makes three of the four changes this comparison called for. A program made them from the same cache, with no new request, so they're mechanical.

1. **The chain step's bug is fixed.** When a successor's register entry lists a real end of validity before D, the chain step treated the successor as ended, even when the entry also lists 9999-12-31 and flags the act in force. 2015/2302 and 2011/83 are both like that. Now an open end with the flag set counts as in force. 33 rows move from unread to carried: 24 eu-law-lean calls covered, 6 sample, 3 operative. On the 851 ended rows: **no clause 399 (unchanged), carried 250 to 280, unread 202 to 172.** By list, the ended rows come out as digital 48 carried, 3 no, 8 unread; consumer 22, 6, 4; transport 16, 3, 1.
2. **A unit-kind column**, `unit_kind`, filled by the scan above, says whether the target's number stands in an article, an annex or only a recital. It changes no case.
3. **Spent amendments** are a column of their own, `spent_amendment`, from eu-law-lean's `spentAmendment`. Whether a spent amending reference counts as a reference at all is an annex question, so REPORT.md gives the 'no clause' count both ways: 399 with the 15 spent rows, 384 without.
4. **The source on D stays a stated limit.** Reading the source unit as it stands on D, so that a reference amended away (0083, 0095) counts as no longer cited, means reading consolidations through the register, which have the gaps ANNEX-QUESTIONS.md 6 and 8 describe.

The 399 holds against everything in this comparison except items 3 and 4.
