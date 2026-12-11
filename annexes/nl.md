# Annex NL: the Netherlands (Basiswettenbestand)

VLRS 0.1.0-beta.1. Draft for consultation. Not legal advice. The publisher's documentation was read on 10 December 2026, and each statement below cites the document it rests on. A statement found only by reading the register's files, not its documentation, is marked 'observed' and is mechanical.

Not yet reviewed by the publisher or by anyone outside the drafters.

## 1. The register and its publisher

The register is the Basiswettenbestand (BWB). It holds the consolidated texts of national legislation. KOOP compiles them and serves them at wetten.overheid.nl, and as XML in the repository of officiële overheidspublicaties. Its content model has two parts: the **toestand**, 'de tekst van de geconsolideerde regelgeving', and the **WTI**, 'wettechnische informatie' for metadata and change history (standaarden.overheid.nl, 'Basiswettenbestand (BWB)', <https://standaarden.overheid.nl/bwb>). Every regulation also has a manifest file: 'elke regeling [heeft] nog een bestand met de wetstechnische informatie, een manifest-bestand en indien van toepassing een verzameling afbeeldingen' (overheid.nl, 'Een eigen kopie van het basiswettenbestand opbouwen', <https://www.overheid.nl/help/wet-en-regelgeving/een-eigen-kopie-van-het-basiswettenbestand-opbouwen>).

In this standard the register is named `bwb` and its jurisdiction `nl`.

## 2. Identifiers

| Core term | In the BWB | Example |
|---|---|---|
| Regulation | The BWB number | `BWBR0001854` |
| Rendition | The toestand's label: in-force day, underscore, ordinal | `2024-01-01_0` |
| Document | The toestand's XML file | `{repository}/bwb/BWBR0001854/2024-01-01_0/xml/BWBR0001854_2024-01-01_0.xml` |
| Manifest | The regulation's manifest file | `{repository}/bwb/BWBR0001854/manifest.xml` |
| Unit | An `artikel`, a `lid` within it, a `bijlage`, and the register's other elements | `artikel` 248a |

`{repository}` is `https://repository.officiele-overheidspublicaties.nl`. The addresses of the toestand, the WTI and the manifest are fields of the register's search interface: 'Locatie van de toestand op de repository', 'Locatie van de bijbehorende WTI op de repository', 'Locatie van het manifest op de repository' (overheid.nl, 'Gebruikersdocumentatie BWB: Zoeken binnen het basiswettenbestand', <https://www.overheid.nl/sites/default/files/pdf/Handleiding%2BSRU%2BBWB.pdf>, 'Response', page 7).

The register identifies units by Juriconnect: 'BWB volgt voor identificatie van (onderdelen van) wet- en regelgeving de standaard Juriconnect' and 'Het BWB gebruikt Juriconnect versie 1.3.1' (standaarden.overheid.nl, 'Basiswettenbestand (BWB)'). A Juriconnect identifier names the regulation and a location string, such as `jci1.3:c:BWBR0005289&boek=6&titeldeel=1&afdeling=11&artikel=119a`. 'Iedere Juriconnect verwijzing bevat verplicht een (1) BWB-nummer' (Juriconnect standaard BWB 1.3.1.1, <https://forumstandaardisatie.nl/sites/default/files/BFS/3-lijsten/Juriconnect_Standaard_BWB_1_3_1_1.pdf>, section 2).

The documentation read does not describe the rendition label. Its form is observed in every manifest.

### 2.1 Units of a treaty

The register holds a treaty's authentic text and, where there is one, its Dutch translation: 'Van alle verdragen wordt één authentieke taalversie opgenomen, Nederlands, Engels, Frans, Duits of Spaans. Is de authentieke tekst niet Nederlands, en is er een Nederlandse vertaling beschikbaar, dan wordt deze vertaling ook opgenomen.' (Procedurehandboek BWB 3.7, section 1.2.1). The toestand holds the two as separate units: the authentic text under `Verdrag_1` with `effect="nieuwe-regeling"`, the translation under `Verdrag_2` with `effect="vertaling"`, each unit's place written in `bwb-ng-variabel-deel` (observed). A code in square brackets after a label, such as `ANNEX 1C[B62]` beside `BIJLAGE IC[C62]`, is the Tractatenblad's rubric, B for 'tekst' and C for 'vertaling' (section 1.2.10), and no part of the unit's number.

A unit's kind is its element, never the word in its heading. The same word names different kinds: PART is a `deel` in the Convention on the Law of the Sea and in the Agreement establishing the World Trade Organization, and a `titeldeel` in the Fourth Geneva Convention. A Juriconnect key names the element, from the list the standard allows: 'aanwijzing', 'afdeling', 'artikel', 'bijlage', 'boek', 'deel', 'enig', 'hoofdstuk', 'inhoudsopgave', 'nummer', 'paragraaf', 'sub-paragraaf', 'titeldeel', and for treaties 'taal' and 'verdragsonderdeel' (Juriconnect standaard BWB 1.3.1.1, section 3, note 11). The key `bijlage` names a `verdragtekst` element: the register's own `intref` in the WTO Agreement addresses article 31 of the authentic ANNEX 1C as `bijlage=IC&deel=II&titeldeel=5&artikel=31` (observed).

The table below is closed. Each row is a pair of headings the register prints for one element at the same place in the authentic text and the translation, matched by `bwb-ng-variabel-deel`, counted in the documents named (observed). A pair is in the table only where those documents show it.

| Element | Authentic text | Translation | Pairs | Document |
|---|---|---|---|---|
| `deel` | PART | DEEL | 17 | BWBV0003172, 1996-07-28_0 |
| `deel` | PART | DEEL | 38 | BWBV0001160, 2017-01-23_0 |
| `titeldeel` | PART | TITEL | 4 | BWBV0005569, 1955-02-03_0 |
| `titeldeel` | SECTION | TITEL | 13 | BWBV0001160, 2017-01-23_0, where the path differs only in the annex's number, 1C and IC |
| `afdeling` | SECTION | AFDELING | 45 | BWBV0003172, 1996-07-28_0 |
| `afdeling` | SECTION | AFDELING | 7 | BWBV0005569, 1955-02-03_0 |
| `afdeling` | Section | Sectie | 2 | BWBV0001160, 2017-01-23_0 |
| `hoofdstuk` | CHAPTER | HOOFDSTUK | 12 | BWBV0005569, 1955-02-03_0 |
| `paragraaf` | SUBSECTION | ONDERAFDELING | 11 | BWBV0003172, 1996-07-28_0 |
| `verdragtekst` | ANNEX | BIJLAGE | 5, 3 and 3 | BWBV0003172, BWBV0005569, BWBV0001160 |
| `verdragtekst` | Annex | Bijlage or BIJLAGE | 27 and 2 | BWBV0001160, 2017-01-23_0 |
| `verdragtekst` | APPENDIX | AANHANGSEL | 4 | BWBV0001160, 2017-01-23_0 |
| `artikel` | Article or ARTICLE | Artikel | 401, 180 and 239 | BWBV0003172, BWBV0005569, BWBV0001160 |

One more pair in BWBV0001160, Annex beside Besluit, is left out: the two words name different things.

A reference resolves to the unit whose element and number its identifier names, in the text its identifier names: 'Een key “taal”. Indien het om waarde “nl” gaat dan mag deze key worden weggelaten' (Juriconnect standaard BWB 1.3.1.1, section 3), so an identifier without `taal` names the Dutch text. The number is compared as that text prints it. This annex equates no two elements and no two numbers: `deel` is not `titeldeel`, 2 is not II, and 1C is not IC, because the register's documents show no rule that would.

Where the register prints units of two kinds under the same number, the kind in the identifier decides. In the Convention on the Law of the Sea the register prints DEEL II, a `deel`, and PART XV SECTION 2, an `afdeling` under `deel` XV. An identifier `deel=2` names neither, so the reference is dangling, and its words, 'Part XV, section 2', cite the `afdeling`. Such a reference is a lead that the register's tag names another unit than its words (core 6.2). The tag check of core 6.2 does not find it, because the number 2 is in the words.

## 3. The two windows

Juriconnect 1.3.1 names both windows the core uses. The in-force window: 'Deze consolidatie heeft een geldigheidsperiode die loopt van de datum inwerkingtreding tot de in de tijd volgende datum inwerkingtreding van een wijzigingsinstructie'. The shown window: 'De 1.3 versie introduceert daarom het begrip zichtdatum. Hiermee wordt het moment van kijken bedoeld.' And why there are two: 'In de 1.3* versie kunnen op hetzelfde moment van geldigheid meerdere consolidaties bestaan' (Juriconnect standaard BWB 1.3.1.1, section 2).

| Core | Juriconnect key | Manifest element | Search field |
|---|---|---|---|
| `as_of` | `g`, geldigheidsdatum | `datum_inwerkingtreding`, `einddatum` | `geldigheidsperiode_startdatum`, `geldigheidsperiode_einddatum` |
| `as_known_on` | `z`, zichtdatum | `zichtdatum_start`, `zichtdatum_eind` | `zichtperiode_startdatum`, `zichtperiode_einddatum` |

The manifest elements are defined in the manifest schema (<https://repository.officiele-overheidspublicaties.nl/bwb/_manifest.xsd>), the search fields in the SRU documentation, page 7. An open end is written `9999-12-31`: 'wanneer de periode geen einde heeft, is dit veld gevuld met 9999-12-31' (SRU documentation, page 7). An implementation reads that value as an open end and writes no `until`.

Juriconnect sets two rules on the dates: 'Bij gebruik van de key \u201cz\u201d moet verplicht ook de key \u201cg\u201d aanwezig zijn. De waarde van \u201cz\u201d mag niet voor de waarde van \u201cg\u201d liggen en niet in de toekomst liggen' (section 3). An identifier the register prints in a toestand carries both, such as `&z=2019-04-01&g=2019-04-01` (observed).

The register writes the zicht date into every identifier inside the toestand. A rendition the register re-issues with a new shown window is therefore a new document with a new fingerprint even when no word changes. Vector `known-on-changes-the-document` shows one such pair (observed).

## 4. Withdrawn renditions

The manifest marks each file of a rendition with `_deleted`, `true` or `false` (observed in every manifest read). The documentation read does not describe it. An implementation treats a rendition whose file is marked `_deleted="true"` as withdrawn (core 4.3), and section 12 lists this as unsettled.

## 5. The publisher's hash

The manifest states, per file, a `hashcode` and a `size` (manifest schema, `ManifestationMetadata`). The schema names no algorithm. The value is 128 hexadecimal characters and equals the SHA-512 of the file in every vector here, for the Criminal Code, the Code of Civil Procedure and Book 6 of the Civil Code (observed). For the National Ombudsman Act's renditions of 2002 to 2005, the value matches neither the file's SHA-512 nor its size (observed), and a citation of them carries `publisher_hash_differs`.

## 6. What the register marks as a reference

The toestand marks a reference to another regulation with `extref` and one inside the regulation with `intref`, each carrying `bwb-id`, `label-id` and `verwijzing-id` (toestand schema 2016-1, <https://repository.officiele-overheidspublicaties.nl/Schema/BWB-toestand/2016-1/xsd/toestand_2016-1.xsd>, attribute groups `att.extref` and `att.intref`). The target's Juriconnect identifier stands in `doc` (observed).

The editorial rule for which references get a link: 'In alle regelingsoorten, met uitzondering van verdragen, is in verwijzingen zowel binnen de tekst als naar andere regelingen een hyperlink aangebracht. In het geval van herhaalde verwijzingen binnen (een onderdeel van) een artikel is de hyperlink alleen in de eerste verwijzing aangebracht. [...] Binnen een citeertitel, intitule, voetnoot, tussenkop en redactionele opmerking worden geen hyperlinks aangemaakt.' Treaties have links 'in de tekst van nieuwe verdragen vanaf Trb. 2008/120' (Procedurehandboek BWB 3.7, 26 November 2020, <https://overheid.nl/sites/default/files/wetten/Procedurehandboek_BWB_3.7.pdf>, section 1.2.11).

So the register leaves these in plain text:

- a reference repeated within one article, lid or list item after its first;
- a reference inside a title, intitule, footnote, intermediate heading or editorial note;
- a reference in an older treaty not yet amended.

A reference found in plain text is `asserted` `program` or `reader`, and carries `found_in_words` (core 6.2).

The WTI states relations between regulations with both windows each: under `gerelateerde-regelgeving` the kinds `grondslag-voor`, `wettelijke-bevoegdheid-voor`, `verwijzing-door` and `wetsfamilie`, per regulation and per element, each with the attributes `geldig-van`, `geldig-tot`, `zichtbaar-van` and `zichtbaar-tot` (WTI schema 2016-1, <https://repository.officiele-overheidspublicaties.nl/Schema/BWB-WTI/2016-1/xsd/wti_2016-1.xsd>). A reference read from the WTI states its kind with the register's element name, a hyphen read as an underscore, and its windows as `link_in_force` and `link_shown`.

## 7. How the register records the end of a unit

'Wanneer artikelen of bijlagen vervallen, dan wordt de tekst en het eventuele opschrift van die artikelen of bijlagen vervangen door een automatisch gegenereerde opmerking die aangeeft dat het artikel of de bijlage vervallen is en per wanneer.' And: 'Vervallen artikelen worden niet verwijderd, tenzij er sprake is van een vervanging van een structuur binnen de regeling' (Procedurehandboek BWB 3.7, section 3.6).

So the register does both:

- **A marker.** The unit's element stays, with `status="vervallen"`, and its attributes `bron` and `inwerking` name the act and the day (toestand schema 2016-1, attribute group `r2`; the status values `vervallen`, `goed` and `nogniet`). Such a rendition does not print the unit (core 6.3), and the act is `stated` (core 6.6). Where no held rendition prints the unit and one carries the marker, the result is a resolution at another date, case `ended_before_coverage`, with `target_ended_on` from `inwerking` (core 6.5). Vector `ended-before-coverage` is of this kind. In vector `ended-on-source-date` the marker follows renditions that print the unit, so P is not empty and the marker gives the act, `stated`.
- **No marker.** Where a structure is replaced, the element is gone from the next rendition, and the register names no act for the unit. An implementation may list as candidates the acts the next rendition's units name in `bron` with an `inwerking` on its first day, `inferred` (core 6.6). Vectors `ended-after-source` and `ended-before-source` are both of this kind.

An element with `status="nogniet"` is printed and not yet applied, and carries `not_commenced`.

**A future text.** wetten.overheid.nl also shows texts it marks as future: 'Let op: Dit is een toekomstige tekst. Deze tekst kan voor inwerkingtreding nog wijzigen.', with 'Toekomstige tekst vanaf' and the day, at an address of the form `https://wetten.overheid.nl/{regulation}/{day}/0`. Such texts were read on 10 December 2026 for the Youth Act from 1 January 2027 and for the Besluit prudentiële regels Wft from 10 January 2030 (observed). None of the 16 manifests read on 11 December 2026 names a rendition in force or shown from a day after that day (observed). The repository answers the XML address of a rendition `2027-01-01_0` of the Youth Act with a redirect to that same address (observed). So a future text is no rendition here and never counts towards P (core 6.3). Where an implementation knows of one that prints the target, the result carries `printed_in_future_text` with the day and the address. Vector `dangling-printed-in-future-text` is of this kind.

## 8. Retroactive effect

The register notes retroactive effect on the unit: '<bron>, datum inwerkingtreding <datum_iwtr>, bevat een wijziging met terugwerkende kracht van dit onderdeel. Deze wijziging werkt terug tot (en met) <datum_twk>.' (Procedurehandboek BWB 3.7, section 3.4). The manifest's `zichtdatum_start` after `datum_inwerkingtreding` gives the same fact per rendition, and an answer from such a rendition carries `retroactive`.

## 9. Comparing words

Where a vector states whether two units hold the same words, the words are the text of the unit's element with every `meta-data` element removed, every tag removed and white space folded to one space, hashed with SHA-256. This leaves out the zicht date that section 3 says the register writes into every identifier.

## 10. Where the authentic text is

The consolidated text is not the authentic publication: 'De informatie in Wet- en regelgeving vormt geen bekendmaking in de zin van de Grondwet. Alleen publicatie in het Tractatenblad, het Staatsblad, de Staatscourant en andere vanwege de overheid verkrijgbaar gestelde publicatiebladen heeft een officieel karakter.' (overheid.nl, 'Inhoud, actualiteit, volledigheid en betrouwbaarheid', <https://overheid.nl/help/wet-en-regelgeving/inhoud-actualiteit-volledigheid-en-betrouwbaarheid>). Every answer from the BWB carries `not_authentic`, naming the Staatsblad, the Staatscourant and the Tractatenblad.

## 11. The register's own start

The same page gives a start per kind of regulation: wetten, AMvB's and other Koninklijke Besluiten 'vanaf 1 mei 2002', ministeriële regelingen 'vanaf 1 mei 2003', verdragen 'vanaf 1 januari 2005', beleidsregels, circulaires and the rules of ZBO's 'vanaf 1 mei 2005'. The Procedurehandboek names an earlier day: '1 januari 2002 (de eerste datum waarop kan worden gezocht op elementen in het Basiswettenbestand)' (section 2.10). The manifests hold renditions in force from before 1 May 2002: the Code of Civil Procedure from 1 January 2002, the Criminal Code from 1 April 2002 (observed).

An implementation states coverage per regulation from the manifest (core 6.4) and does not take a start from these dates. It states `register_starts` as `2002-01-01`, the earliest the publisher documents.

## 12. Unsettled

- The documentation read does not describe `_deleted` in the manifest (section 4), nor the algorithm of `hashcode` (section 5).
- Whether a rewritten window in a manifest can be read back: the register serves the manifest as it stands on the day of reading, and the documentation read describes no history of it. An implementation that reads it today carries `windows_as_stated_now` for an earlier `as_known_on` (core 4.4).
- The two start dates of section 11.
- The documentation read does not describe the future texts of section 7, nor whether a manifest ever names a rendition before its first day.
- Whether a tag whose element the treaty does not use, such as `deel` in a treaty whose PART is a `titeldeel`, should be read as the element that heading names. Section 2.1 reads it as written, so such a reference is dangling.
- On 10 December 2026, 20 pairs were compared, every article of each. In all 20 the document differs and the words do not. The pairs are the 10 of vector `known-on-changes-the-document`, and 10 renditions of the Income Tax Act 2001 that the register first showed after the day they applied from, each against the rendition it showed the day before (in force from 1 January of 2013, 2016, 2017, 2020, 2021, 2022, 2023, 2024, 2025 and 2026). So no rendition was found whose words differ from those the register showed for the same `as_of` before it. Whether the register ever re-issues a rendition with retroactive effect on its words is unsettled.

## 13. Relation to other Dutch specifications

This section is not normative. It maps VLRS to two RFCs of RegelRecht, both read on 10 December 2026. RegelRecht is a project of the Nederlandse Digitale Dienst under the Ministry of Economic Affairs and Climate Policy.

- RFC-019, 'Law End Dates (valid_to) and Expired-Reference Handling', accepted and implemented (<https://docs.regelrecht.rijks.app/rfcs/rfc-019>).
- RFC-020, 'Date-Aware Reference Resolution (as_of)', a draft not implemented (<https://docs.regelrecht.rijks.app/rfcs/rfc-020>).

### 13.1 Terms

| RegelRecht | VLRS | Where they differ |
|---|---|---|
| Instrument validity, `valid_from` and `valid_to` (RFC-019 §1; RFC-020 §1) | The in-force window of a rendition (core 3, 4.1) | Per law in RegelRecht, per rendition and unit here (13.3) |
| `valid_to` from the BWB's `einddatum`, inclusive (RFC-019 §1) | `until` from `einddatum`, inclusive (section 3) | The same reading of the same field. RFC-019 takes it only from the final consolidation; VLRS takes it from every rendition |
| Version, newest `valid_from` on or before the date (RFC-019 §2) | Rendition, chosen by both windows (core 4.3) | 13.5 |
| `as_of` on a reference (RFC-020 §2) | The moment's `as_of` (core 4.1) | 13.4 |
| `NotFound`, `NotYetInForce`, `EndedOn(date)` (RFC-019 §3) | Not-found (core 4.3), resolution results (core 6.5) | Per law there, per unit here |
| The receipt's `loaded_regulations` (RFC-019 §4; RFC-020 §2) | A citation (core 5) | 13.6 |

### 13.2 Three axes, one covered

RFC-020 §1 separates three temporal axes: **instrument validity** ('When is this text in force?'), **substantive scope** ('Which period/facts does the norm govern?') and **applicable-date selection** ('Which version-date do we evaluate a reference against?'). VLRS covers the first alone, and adds a second date to it (13.5). Substantive scope is meaning, and applicable-date selection is transitional law; core 1 leaves both out.

### 13.3 The level of a unit

RFC-019 gives `valid_from` and `valid_to` per law and leaves the repeal of an article to the succession of versions: 'Article repeal is out of scope: repealing a single article is an ordinary amendment, already expressed by version succession' (RFC-019, 'Context', 'Scope'). It rejects article-level dates as an alternative, and gives as its example a repeal that 'materialises as the Gwwd’s 2018-11-01 consolidation with art. 76 as a “Vervallen” placeholder' (RFC-019, 'Alternatives Considered'). That is the marker of section 7.

VLRS resolves a reference at the level of a unit. P is the windows of the renditions that print the unit (core 6.3). So a reference to a repealed article in a law still in force has a result of its own (core 6.5), and the end of a unit is stated or inferred (core 6.6). Under RFC-019 the same reference selects the law, which is still in force, and 'a post-repeal lookup fails with the `OutputNotFound` data fact' (RFC-019, 'Alternatives Considered').

### 13.4 Two meanings of as_of

RFC-020's `as_of` on a reference decides at which date the referenced law is read, and the date is 'produced by executing the relevant rule (Awb 7:11 and/or the target law’s own overgangsrecht)' (RFC-020 §3): a literal date for a static reference, a parameter such as `$besluit_datum` for ex tunc or eerbiedigende werking (§2). Choosing that date is transitional law, which VLRS leaves out (core 1, 5.5, 6.7).

The two do not compete. The date RFC-020 computes becomes the `as_of` of the moment in VLRS: a reference resolved under RFC-020 at `$besluit_datum` is, in VLRS terms, a citation with that day as `as_of`.

### 13.5 The second date, and retroactive effect

Neither RFC names a second date for what the register showed. Version selection runs on `valid_from` and `valid_to` alone (RFC-019 §2; RFC-020 §2). RFC-020 lists retroactive effect as open: 'retroactivity is open (#1006)' (RFC-020, 'Context').

The `as_known_on` of VLRS and its `retroactive` caveat answer part of that. They let an implementation read the text the register showed before a retroactive change was published, and flag a rendition that applied from a day before it was shown (core 4.2, 7.2). They do not decide whether the retroactive text governs a case, which is transitional law. In this register no rendition re-issued with retroactive effect has been found whose words differ from those shown before it (section 12).

The register holds several renditions with the same in-force day, each shown in a different period, such as eight renditions of the Income Tax Act 2001 in force from 1 April 2002 (vector `known-on-changes-the-document`, notes). A rule on `valid_from` alone cannot tell them apart; the shown window can (core 4.2).

### 13.6 Pinning the version a receipt names

The receipt records 'which version of which law was used, on what date basis': `loaded_regulations` with `valid_from` and `valid_to` (RFC-019 §4), and per reference the resolved date and the selected version (RFC-020 §2). A version there is the project's own model of a law, harvested from the BWB (RFC-019, 'Implementation Notes', 'Harvester').

A citation of core 5 could pin the source of that version: the regulation, the rendition the model was harvested from, and the SHA-256 of the publisher's document. A reader then fetches the document, hashes it and checks that the model was made from those bytes (core 5.4). The fingerprint pins the publisher's text. It says nothing about whether the model reads that text faithfully.
