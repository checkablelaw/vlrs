# What an Annex EU would have to settle

VLRS 0.1.0-beta.1 has one annex, for the Netherlands. Before an EU run could be a VLRS run, an Annex EU would have to answer each question below. Each item says what this trial run met, with row ids from `runs/eu/pilot/results.csv`. The standard is unchanged, and nothing here proposes a change to it.

## Identifiers
1. Which identifier names a regulation and a rendition: CELEX (`32013R0229`, consolidations `02011R0142-20251029`), ELI (`http://data.europa.eu/eli/reg/2013/229/oj`) or the Official Journal reference? Bron uses CELEX and states ELI beside it.
2. How a reference's words name an act: 'No 73/2009' before 2015, '2019/1149' after, two-digit years before 1999, and either order for decisions before 2015 (eu-ell-0183: 32013D1082 is written '1082/2013'). The annex would have to give the patterns a program may use to find them.

## The register and what it holds
3. Which register counts: Cellar, EUR-Lex's display of it, or both? Who states coverage C for an act the register holds and an implementation doesn't (BRON-GAPS.md 1)?
4. How to tell 'the register knows no such act' from 'the implementation doesn't hold it'. Core 6.5 tells them apart (`target_regulation_unknown` against `target_regulation_unread`), but the not-found this run met doesn't.
5. Whose in-force flag decides when readers of the same register disagree (eu-ell-0078, Directive 2008/48/EC)?

## Which text is authentic
6. Only the Official Journal text is authentic, and a consolidation is not (Bron's `consolidation_not_authentic`, 49 of 60 pilot rows). Does P use consolidations at all, or only the act and its amending acts as published?
7. A directive binds the Member States, not persons (Bron's `directive_binds_states`, 19 rows). Does a reference in a directive resolve like one in a regulation?

## Consolidations and their dates
8. Consolidations carry a date in their label, which is not always the in-force day. In 02011R0142, `-20121204` and `-20121214` both start on 2012-12-14. Which day starts a window, and how does the 4.3 tie-break apply (BRON-GAPS.md 2)?
9. Bron infers a window's end from the next consolidation (`window_end_inferred`, 7 rows) and its start from metadata (`window_start_from_metadata`, 16 rows). VLRS has no caveat for either.
10. Consolidations leave out the recitals. In 8 of the 40 random rows the target's number stands only in a recital of the act as adopted, never in a rendition in force on D (eu-ell-0020, 0033, 0087, 0090, 0111, 0200, 0208, 0219). Does a recital count as a unit, and what is its window?
11. Consolidations named but not held (Bron's `consolidations_unread`, eu-ell-0055 and 0056) map to `renditions_unread`. Confirm.

## The day a unit applies
12. EU acts enter into force on one day and apply from another, often unit by unit ('shall apply from'). Does the in-force window mean entry into force or application? Core 6.3's S needs one answer.

## Units
13. Which kinds count: article, paragraph, point, indent (eu-ell-0874, 'Art. 14(3), fourth indent'), annex, part of an annex (eu-ell-0865, 'Part 1 of Annex II'), recital?
14. A reference to a whole act. All 40 random rows name only the act, and so do 12 of the 20 class A rows. Core 6.1 needs a unit. Either the annex gives 'act' as a unit kind, with P as the act's own windows, or such a reference gets a reason core 6.5 doesn't name yet (eu-ell-0078).

## Corrigenda
15. A corrigendum changes the authentic text from the day of the act. Is it a rendition with a retroactive window, and is that `retroactive` or `knowledge_revised`?

## Language versions
16. Every language version is authentic. Bron reads Dutch by default. One consolidation had no Dutch text (eu-ell-0106, BRON-GAPS.md 2). Which language does a citation name, and does the fingerprint differ per language?

## Repeal with a correlation table
17. When a repealing act says references to the old act 'shall be construed as' references to the new one, per a correlation table, is the reference resolved, resolved at another date, or a case of its own? eu-law-lean's whole classification (`covered`) turns on this. Core 6.5 has no case for it.

## What stands in for the Dutch manifest and its hash
18. Cellar serves packages with no publisher hash (`upstream_hash_check: absent` on all 294 rendition entries in this run's answers). What is pinned as the manifest: the list of expressions, the SPARQL answer, the package URL with its version (`...0017.05/zip`)? What fingerprint, read on what day?
19. Cellar's metadata can be read only as it stands now, so `windows_as_stated_now` applies to every EU answer with K before the read day. Confirm.

## Acts with several stated ends
20. Cellar states more than one end of validity for 4 of the 41 target acts (2002/65/EC, 2001/81/EC, 2018/1046, 1271/2013), and for 2008/48/EC both a date and 9999-12-31 beside an in-force flag of 1. Which end does P take: the earliest, the latest, or none until the repealing act's words are read? This run took a case only when every stated end gave the same one, and left 5 rows undetermined (REPORT.md, 'The pilot through the register').
