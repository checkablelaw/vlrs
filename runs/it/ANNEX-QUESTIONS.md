# Questions an annex for Italy would have to settle

This trial run has no annex. Each question below is one this run met, with what it did for now. Nothing here changes the standard.

## Identifiers

Normattiva names an act by URN NIR (`urn:nir:stato:decreto.legislativo:2003-06-30;196`), an article by `~art13` and a day by `!vig=YYYY-MM-DD`; `@originale` gives the first text. It also documents ELI (`/eli/id/...`) and keys acts internally by the Gazzetta date and the codice redazionale (`003G0218`). The URN has no comma level, so a comma is found in the page, by its number (`comma-num-akn`). Ministry and agency acts carry their own authority (`urn:nir:ministero.giustizia:decreto:...`).

- Which of the three identifies a regulation, and which a unit, in a fault row?
- How is a comma named, given that no address reaches it?
- How is a comma found when the markup misses it? The full run met three gaps. An inserted comma prints as '((1. ...))' outside any `comma-num-akn` span (E00303). The spans can stop before the last comma, as in art. 3 of L. 537/1993, tagged to 56 while comma 57 follows in plain text (E00176, E00527). Older texts carry no comma numbers at all (E00100, E00283, E00284, E00491). This run searches the text for the number when no span holds it, and where the text holds no number either it decides the row on the article and adds the caveat `comma_not_located`.
- When is an article ended whose every comma is marked? Art. 82 of d.P.R. 616/1977 keeps its heading on D and prints only 13 comma markers, the latest '((COMMA SOPPRESSO DAL D.LGS. 26 MARZO 2008, N. 63))'. Normattiva marks no article repeal. This run counts such a page as a marker (E00747, E00748).
- Normattiva's own anchors in a citing text sometimes give an incomplete URN (`urn:nir:stato:decreto.legislativo:2003;196~art39`, or `urn:nir:::1933-08-31;1592~art352`). Does a reference count as 'stated by the register' when the register links it this way? This run treats every reference as found in words (`found_in_words`) and records the register's link beside it.

## Numbers with 'bis', 'ter', 'quater'

Italian units are numbered '61-bis', '29-quater', comma '9-bis'. Core 6.2's token rule splits on '-', so `number_in_words` is false for every such number even when the words cite it. In the full run that happened for 57 article numbers and 4 comma numbers, in 60 rows, and every one was hyphenated. The words carry the number in 60 of the 61 (mechanical, spaces removed); E00726 writes '61 bis', which cites art. 61-bis (reading). An annex would need to allow '-' inside a token, or to say how these suffixes compare (Normattiva's URN writes `~art29quater`, with no hyphen).

## Which text is authentic

Normattiva's legal notice says its texts are not official; the Gazzetta Ufficiale is, and prevails. Consolidated texts are not republished in the Gazzetta. Every row carries `not_authentic`, with `authentic_in` the Gazzetta Ufficiale.

## Multivigenza: from which day it reaches

Normattiva serves a text as in force on any day, and its FAQ says all numbered acts from 1861 are held 'sia nel testo originario che in versione multivigente'. An article page states 'Testo in vigore dal' and, for a version that ended, 'al'. Whether every version since the act's first text is held, for every act, is not documented per act. This run takes the article's first version reached by walking back (the day before which Normattiva answers 'NON ANCORA ESISTENTE O VIGENTE') as coverage. An annex would have to say whether that is the register's start or only the start of what it shows for that article.

## The day a unit applies

The 'in vigore dal' day is per article, not per comma. When a comma changes, the whole article gets a new version. S under core 6.3 is the first day of the version that holds the source text on D, so a later change to another comma of the same article moves S. This run also records the first day the citing words appear in the article (`words_in_source_from`, by walking back while the words stay), and the result at that day. For this run Mischa decided on 11 December that S is the first day of the article's present version, as core 6.3 reads, and that the words' day stands beside it as a second column. An annex still has to settle it, because for E00399 and others the two days give different cases (see the report).

Normattiva also shows future texts as ordinary versions: `!vig=2027-01-01` returns the text it already expects for that day. Under core 6.3 these are renditions with a window after D only if the register names them, and Normattiva publishes no manifest. This run records them beside the row and doesn't count them as renditions, as decided on 11 December. That holds until an annex says otherwise.

## Implicit and express repeal

Normattiva records express amendments only ('aggiornati con le modifiche esplicite', Regole di aggiornamento), and its FAQ says it does not handle implicit repeal. A unit ended by implicit repeal stays printed, and a reference to it resolves. The annex would say this as a limit, as Annex NL does for markers.

## How an end is marked

A repealed article keeps its heading and prints a marker such as '((ARTICOLO ABROGATO DAL D.LGS. 10 AGOSTO 2018, N. 101))', in an element with class `art_abrogato-akn`. A repealed comma keeps its number and prints '((COMMA ABROGATO ...))'. 'SOPPRESSO' is used too. A whole act repealed is marked 'PROVVEDIMENTO ABROGATO'. The marker names the act, not the day; the day is the 'in vigore dal' of the first version with the marker. This run reads both and calls the act `stated`.

## Regional law

575 of dvns-law's rows are regional, on 24 regional sources with their own licences and formats (their `FONTI.md`). Normattiva's 'Motore federato regionale' links them but does not hold their versions the same way. An annex for Italy would cover state law; each region would need its own, or be out of scope. This run reads none of it.

## What stands in for the Dutch manifest and its hash

The Dutch register publishes a manifest per regulation, naming each rendition with its windows, and the bytes can be fingerprinted. Normattiva publishes neither a list of versions per article at a stable address (its 'aggiornamenti all'articolo' is a fragment loaded by script) nor a hash. The open-data API serves zip collections with an `x-etag` that equalled the MD5 of the bytes in the survey's one sample, undocumented. This run fingerprints the HTML page it received; that page carries navigation and session markup, so the same text can give a different fingerprint on another day. Rows carry `publisher_hash_absent` and `windows_as_stated_now`. An annex would need a stable byte source, probably the AKN files of the open-data API, and a way to list an article's versions without walking back day by day.
