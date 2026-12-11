# dvns-law: what it reports

Repository: <https://github.com/dg996/dvns-law>, read at commit `9b8405d0da6652b0a49989480425d9c7cbe65e55` (2026-12-11 10:54, 'Merge pull request #13'), fetched read-only into `work/sources/dvns-law/`. The pilot was drawn at `5fec1e8de2da9004b7c9f15354a440f1f7b1cca6` (2026-12-10). Code MIT (`LICENSE`), data CC BY 4.0 (`LICENSE-DATI`). It is theirs: nothing here changes it, and nothing of it is copied into our folders beyond the id and the short words of each row, which `input.csv` carries.

Line numbers below are at `9b8405d`.

## What it reports

- 1,647 errors as of 8 December 2026 (`README.md` line 23, `METODO.md` line 3): 770 in state law in force, 302 in repealed state law, 575 regional (`README.md` lines 45 to 48). Counted again from `risultati/errori.csv`: the same.
- In state law in force (`README.md` lines 58 to 65, `METODO.md` lines 22 to 29): 670 references to a repealed provision, 3 to a provision that does not exist, 9 that break on 1 January 2027, and 88 rows of other kinds this run leaves out. Counted again: the same.
- 68 of the 670 carry `classe_storica` `salvato_da_clausola`: the repealing act says references to the repealed text now point to the provisions that replace it, so they treat the reference as superseded, not broken (`METODO.md` line 31). They stay published and don't count among the references to correct (`README.md` line 119). That leaves 602 (`README.md` line 52).
- Grade: 1,588 certo, 59 probabile (`README.md` line 50). Of the 682 rows this run takes, 654 are certo and 28 probabile (mechanical): the 9 '2027' rows, 1 of the 3 'does not exist' rows, the 7 clause rows PR #15 left probabile for an unchecked condition, and 11 others.

## What changed since the pilot's commit

PR #15 (merged 11 December) applied their issue #3 and point 1 of issue #9 (alan-yahya, Lexifina). Between `5fec1e8` and `9b8405d`, the 693 rows this run takes became 682 (mechanical, `input-changes.csv`):

- 11 rows left the list: E00183, E00246, E00352, E00438, E00465, E00524, E00597, E00736, E00744, E00756, E00757. PR #15 says these are no longer in the text in force. None was in the pilot.
- 68 rows became `salvato_da_clausola`, and probabile to certo with it. Two were in the pilot: E00247 and E00567.
- 420 other rows moved from probabile to certo, 36 of them in the pilot.
- No row changed category.

## Files and shape

- `risultati/errori.csv` and `errori.json`: one row per error, columns `id, blocco, categoria, classe_storica, grado, ente, citante, dove, citazione, rinvio, nota_ufficiale, data_rottura, link_citante, link_bersaglio, link_abrogante, verifica, teorema_lean`. `citante` is the codice redazionale of the citing act; `dove` the unit (`art_17__para_3`); `rinvio` the words of the reference; `nota_ufficiale` Normattiva's marker on the target; `data_rottura` a date from that note (see below); the three links are Normattiva URN addresses with `!vig=2026-12-08`, at article level, since Normattiva has no link to a comma (`README.md` line 115).
- All 682 rows taken here have `verifica` 'online' and a target link that names an article. Some cite an act of a ministry or another body under its own URN (`urn:nir:ministero...`), not `urn:nir:stato`.
- `data_rottura` is a date printed in their own `nota_ufficiale`: the only date in 635 of 670 rows, and the last of several in 35, where the note also names a conversion law or an amending act (mechanical, this run). Normattiva's end day falls later in 585 of their 602 rows without a clause. For E00399 it's 2018-08-10, the date of d.lgs. 101/2018, and Normattiva prints the target until 2018-09-18 and marks it repealed from 2018-09-19.

## Their method

Summarised from `METODO.md` lines 5 to 16: the corpus is every state act on Normattiva from 1861 and 46,919 regional acts; a parser per source finds references and resolves them to act, article and comma; rules in Lean say a reference must point to a provision that exists and is in force; one theorem per error, closed by `decide +kernel`; each sentence was checked again on the official text; samples were read by hand to measure precision per class; inconclusive cases were left out.

Their model asks one question at one date: is the target in force on 8 December 2026 (`Model.lean`, `METODO.md` line 10). The repealed-law block uses the same rule at a date (`Storico.lean`, `METODO.md` line 11). For the rows in force, the rule is not asked at the day the citing text took its words.

## Their own words on its limits

- 'DVNS Law è un esperimento: i numeri vengono da controlli automatici e da letture a campione e possono contenere errori.' (`METODO.md` line 3.)
- A theorem proves a statement about the text as read, not that the reading is right (`README.md` line 91).
- Both readings of the precision sample were made by the same AI agent, so agreement is an upper bound (`README.md` line 98, `METODO.md` line 86).
- Acts repealed without a dated note escape the checks (`METODO.md` line 84, `README.md` line 137).
- References to external sources (EU, codes outside the corpus) are not checked (`README.md` line 139).
- Normattiva is not official; the Gazzetta Ufficiale is.

## What the first brief said, checked at `5fec1e8`

| Claim | In the repository |
|---|---|
| 1,658 errors, columns as listed | Yes at `5fec1e8`; 1,647 at `9b8405d` |
| 781 in force, 681 / 3 / 10 / 60 / 17 / 9 / 1 | Yes at `5fec1e8`; 770 and 670 at `9b8405d` |
| Example: art. 17(3) d.lgs. 151/2015 cites art. 39 d.lgs. 196/2003 | That row exists, E00399. The README's own example is E00471, art. 32(5) d.lgs. 82/2005 citing art. 13 d.lgs. 196/2003. Both are read here |
| Same AI agent for both readings | Yes |
| External references not checked | Yes |
