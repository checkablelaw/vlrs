# What this run read

## His two repositories

- `richardsondx/lean-ontario-law` at commit `691a99f98085aec315f9a587b594d2715f24e9e5`. Read through raw.githubusercontent.com on 2026-12-19: `results/faults-internal.csv` (sha256 `1d2c79e4...`, 437,836 bytes), `results/faults-external.csv` (sha256 `8e8fc979...`, 1,176,201 bytes), `README.md` (sha256 `e0b1c1aa848c9105189cf5042f07d6b8a7cb5df7b7f18eec1d1e29b67406fd85`, 27,532 bytes), `LICENSE` and `tools/fetch.py`. The full hashes are in `formalisation.json`.
- `richardsondx/lean-toronto-law` at commit `118081a92e67fabbe987c52ebf4422f54d8a1535`. Read: `docs/813-12f.json`, 756 bytes. GitHub reports no licence for it.

**His Ontario header differs from the federal one.** Ontario's two files have the header `group,chapter,site,target`; the federal files of `lean-canadian-law` add `context`. One map reads both: `context` is optional in it.

**How `chapter` names an instrument, from his own files.** His `tools/fetch.py` reads e-Laws through `GET /{lang}/doc-search/{alias}` and keeps the catalogue's `alias` per document. His README says the repository 'was built from exactly the endpoints the site itself uses, listed in `tools/fetch.py`', and calls `loi/12m02` a French statute's 'catalogue alias'. His fault files carry French statutes in the same form, such as `loi/06c11`. So `chapter` is the e-Laws alias: `statute/92b23` and `loi/92b23` are the Building Code Act, 1992 (S.O. 1992, c. 23), `statute/90p13` the Planning Act, `statute/06c11` the City of Toronto Act, 2006, and `regulation/240163` O. Reg. 163/24. The register confirms each alias whose version list the run read: `statute/92b23` 'Building Code Act, 1992, S.O. 1992, c. 23', `statute/06c11` 'City of Toronto Act, 2006, S.O. 2006, c. 11, Sched. A', `loi/90p13` 'aménagement du territoire (Loi sur l'), L.R.O. 1990, chap. P.13', `regulation/240163` 'BUILDING CODE' under the Building Code Act, 1992 (mechanical).

**Rows taken.** Every row of his two files whose `chapter` is one of those four instruments, in English or French: 369 rows. **23 internal** (10 English and 9 French on the City of Toronto Act, 2 English on the Building Code Act, 2 French on the Planning Act) and **346 external**. No row cites from O. Reg. 163/24.

**What his rows carry.** Locators only: the instrument, the section (`body:<n>`), the target number or, in the external file, the words that name an Act. No words around the reference, no offset, no version, no date and no hash. The words, dates, fingerprints and byte spans in `results/` come from this run.

**His generator reads today's consolidation.** README: the corpus was 'Fetched Dec 8, 2026. The consolidations are current to November 27, 2026'. Two of the instruments read here have a newer current version than that: the City of Toronto Act from 2026-11-30 and the French Planning Act from 2026-12-10.

## The register

Ontario e-Laws, <https://www.ontario.ca/laws>, the Office of Legislative Counsel's publication of consolidated statutes and regulations. The run reads the JSON the site itself calls, `/laws/api/v2/legislation`, from its script <https://www.ontario.ca/laws/static/js/main.dbd400db.js>. No documentation for it was found (a reading this run did not check).

- **Versions.** `/<lang>/act-versions/<kind>/<id>` lists the current version and every historical one, each with `dateFrom` and `dateTo` at local midnight in Toronto. Each list answered with one failed search shard (an index called 'note'), and each still listed as many versions as its own count. That is stated in every row it limits.
- **Text.** `/<lang>/doc-search/<kind>/<id>[/v<n>]` returns one version as JSON with its text as HTML, its period, `updatedAt` and `docSource`. Each row names the sha256 of the bytes served for the version it cites.
- **Coverage.** Historical versions exist only for law changed after 1 January 2004 (<https://www.ontario.ca/laws/e-laws-definitions>, a reading this run did not check). The earliest versions read: Building Code Act 2003-09-01, Planning Act (French) 2003-01-01, City of Toronto Act 2006-06-12. The City of Toronto Act's v1 marks all 459 sections as not yet in force, so under core 6.3 it prints none of them.
- **Edits after publication.** A change made under the change powers 'may, if appropriate, be read into historical versions of that law' (<https://www.ontario.ca/laws/e-laws-definitions>, a reading this run did not check). The register's own `updatedAt` shows versions touched after their period: O. Reg. 163/24 v4 (2025-01-01 to 2025-01-15) on 2025-08-19, and v8 and v9 (to 2026-07-21) on 2026-10-02. What changed is not stated. Every dated row carries `windows_as_stated_now`: the run knows only what the register served on 2026-12-19.
- **Authority.** Under the Legislation Act, 2006, s. 34 and 35, the assented bill and the filed regulation are official law, and a copy from e-Laws is official only in a prescribed form (<https://www.ontario.ca/laws/statute/06l21>, a reading this run did not check). The JSON is not shown to be one, so every row carries `not_authentic`.

## Toronto

The run did not fetch the city's PDF, <https://www.toronto.ca/legdocs/municode/1184_813.pdf>. Whether the city's copyright terms allow a program to download and keep it is not settled for this run, so the run made no request for the file. His record's sha256 and edition day are carried as his record states them and are not compared. `robots.txt` on toronto.ca closes nothing under `/legdocs/municode/`.
