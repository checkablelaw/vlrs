# Ontario and Toronto: a trial run under no annex, not reviewed

This run reads Ontario's public register for one question. A building plan in Toronto is judged on a date, so which text did the register print on the day that counts? This run takes the rows of Richardson Dackam's `lean-ontario-law` that cite from four instruments a Toronto building touches and carries them into the shared row shape with a small adapter. For the 23 rows that point at a section it reads e-Laws' own versions. It carries the 346 rows that name a whole Act as they are, and reads no register page for them. For Toronto it carries one source record and fetches none of the city's Municipal Code. Every result is mechanical: a program computed it from the register's versions, dates and bytes. Nothing here is proved, and no person has checked a row.

The run's rows name VLRS 0.1.0-beta.2, which is published for comment and not released yet; only 0.1.0-beta.1 is released. The run names the draft because it states who read a row, with `read_by`, which 0.1.0-beta.1 has no field for. That draft has an annex for the Netherlands only. This run uses the core rules without one, claims no level and states no precision.

## The law points at itself on a day

O. Reg. 163/24, the Building Code, s. 2 (1), whole, as the current version serves it:

> (1) Subject to subsection (2), Ontario Regulation 332/12 (Building Code) made under the Act, as it read on December 31, 2024, is deemed to continue in force with respect to construction,
>
> (a) for which a permit has been issued on or before December 31, 2024; or
>
> (b) for which the working drawings, plans and specifications are substantially completed on or before December 31, 2024, and for which an application for a permit is made on or before March 31, 2025 under that regulation, as it read on December 31, 2024.
>
> O. Reg. 163/24, s. 2 (1); O. Reg. 203/24, s. 2.

**The register serves O. Reg. 332/12 as it read on 2024-12-31 (mechanical).** Version `regulation/120332/v38` covers 2024-04-10 to 2024-12-31. Its bytes have sha256 `06a18a497559b3c4e05770961f8d0eb3bf037c70eb69a11363c77f814c8edf30` (5,593,548 bytes, served 2026-12-19). The register says it updated that version on 2025-01-23 and notes 'This Regulation is revoked on January 1, 2025. (See: O. Reg. 163/24, s. 3)'.

**The sentence itself has two versions (mechanical).** Of the 11 versions of O. Reg. 163/24 the register serves:

| Versions | Period | Words |
|---|---|---|
| v1 to v3 | 2024-04-10 to 2024-12-31 | 'is made before March 31, 2025' |
| v4 to current | 2025-01-01 on | 'is made on or before March 31, 2025', credited 'O. Reg. 163/24, s. 2 (1); O. Reg. 203/24, s. 2.' |

Each version's period, hash and `updatedAt` is in `results/o-reg-163-24-versions.csv`. The row `ca-on-dated-0001` in `results/not-faults.csv` holds the reference, with its dated check in the column `dated_check`. A model wrote it from the words of s. 2 (1), and it is marked so (`asserted: reader`, `read_by`). Its dated check is mechanical. A whole regulation as it read on a day names no unit, so core 6.5 gives it no result; the row states what the register serves. What the transition means for a permit is not read here.

## His rows

From his two fault files at commit `691a99f`, the run took every row whose citing instrument is the Building Code Act, 1992, O. Reg. 163/24, the Planning Act or the City of Toronto Act, 2006. That is 369 rows. None cites from O. Reg. 163/24.

| Rows | What they are | Result |
|---:|---|---|
| 14 | Internal, read against every version of the citing instrument | `dangling` (`danglingRef`) |
| 9 | Internal, French City of Toronto Act, read against its current version only | `undetermined`, `renditions_unread` |
| 346 | External: the target is the name of an Act, such as 'that Act' or 'More Homes Built Faster Act, 2022' | outside core 6.5, `act_level_reference`; no register page read |

`summary.json` counts 347 rows under `act_level_reference`: these 346 and the dated reference `ca-on-dated-0001` above, which also names a whole regulation and no unit. With the 14 dangling and 9 undetermined rows, the run carries 370 rows, which `summary.json` gives as `rows`.

**The 14 dangling rows (mechanical).** No version the register holds, from the first on, prints or marks the target section in the citing instrument:

| Rows | Citing | Target | Versions read | Words since |
|---:|---|---|---:|---|
| 2 | Building Code Act, 1992, s. 17.1 | s. 379 and s. 350 | 30, from 2003-09-01 | every version for 379; 2006-12-20 for 350 |
| 10 | City of Toronto Act, 2006, s. 24, 114.2, 291, 425 | s. 17.1, 49.3, 447.26, 447.26.1, 462 to 467 | 89, from 2006-06-12 | 2007-01-01; 2024-06-06 for s. 114.2; none for 463 to 466 |
| 2 | Planning Act (French), s. 50 | s. 114 | 68, from 2003-01-01 | 2022-11-28 |

In 7 of the 14, the program finds that the words after the number name another Act. In s. 17.1 (3) of the Building Code Act they read 'clause 379 (7) (b) of the *Municipal Act, 2001* or clause 350 (7) (b) of the *City of Toronto Act, 2006*'. In s. 50 of the French Planning Act they read 'paragraphe 114 (2) de la *Loi de 2006 sur la cité de Toronto*'. That pattern is a program's regular expression that nobody has checked. In 4 rows (s. 425, targets 463 to 466) no token of the section's words equals the number: the words say 'Sections 462 to 467'.

A dangling result says the register printed no such section in the citing instrument on any day it holds. It does not say the reference is wrong.

**The 9 undetermined rows.** The French City of Toronto Act lists 89 versions; the run read the current one only. None of the 9 targets is printed in it, so core 6.5 makes them `undetermined` with `renditions_unread`, naming the 88 unread versions. They mirror 9 of the English rows. Reading the 88 would have cost 88 more requests for rows the English history already covers.

## Toronto

One row, through the adapter with a second map: his source record for Toronto Municipal Code, Chapter 813, § 813-12 F, with his edition day 2026-09-01 and his sha256 `44a50d16...`, in `results/sources.csv`. **The run did not fetch the city's PDF.** Whether the city's copyright terms allow a program to download and keep it is not settled for this run, so the run made no request for the file. His record's sha256 and edition day are carried as his record states them and are not compared, and no citation in § 813-12 was looked for.

## Controls

Two targets the register prints on 2026-12-19 came out `resolved`: Building Code Act s. 17.1 to s. 8, and City of Toronto Act s. 114.2 to s. 113. Two made-up targets came out `dangling`: '8zq' and '113zq'. 4 of 4 passed (`controls/sound.csv`, and `controls/seeded.jsonl` with the same rows in `seeded.csv`).

Three more controls test the section parser. An earlier version of `run.py` skipped the class of each of these section headings and found the section in no class it did read, so it called the section absent. All three are now found in their version, under their own class: City of Toronto Act, 2006, s. 51.1 in `statute/06c11/v2` (`Yprocsection-e`), and O. Reg. 332/12, article 1.3.3.4 (`Psection-e`) and article 11.1.2.1 (`Ssection-e`) in `regulation/120332/v38`. 3 of 3 passed (`controls/parser.csv`). The parser change moved none of the 23 dated rows: their results are byte for byte as before.

## Caveats on every dated row

- `not_authentic`: e-Laws' JSON is not shown to be an official copy under the Legislation Act, 2006, s. 35.
- `windows_as_stated_now`: the register can edit historical versions after publication; the run knows only what it served on 2026-12-19.
- `publisher_hash_absent`: e-Laws states no hash of its own.
- `found_in_words`: his program found the reference in the words; e-Laws marks none.
- `source_date_from_rendition`: e-Laws states no in-force day per section, so S is the first day of the current version.
- Each version list reported one failed search shard and still listed as many versions as its own count.

## Check it

The 14 dangling rows are in `results/faults.jsonl` and `faults.csv`. The 9 undetermined rows are in `results/references.jsonl` in the reference shape; what that shape has no place for, such as his locators and the words, is in their lines of `results/references.csv`. The 347 rows outside the core are in `results/not-faults.csv`.

`python3 -I -B runs/ca-on/src/run.py` reruns everything from the cache with no network; two runs give the same bytes. The cache isn't in the repository: `src/reads.csv` lists the 209 pages the run reads, and `python3 -I -B runs/ca-on/src/fetch.py --fill` fetches them and says whether each still matches what we read: a document byte for byte, a version list by the versions it names. The standard's own checker, `checker/run runs/ca-on`, finds 0 failures. The released Checkable CLI, 0.1.0, knows 0.1.0-beta.1 only, so its `check law runs/ca-on` does not pass: it refuses the version the rows name. `results/vlrs-check.md` is the output of `vlrs_check.py` on this folder: 0 issues. `src/README.md` gives the commands and what an empty cache costs.
