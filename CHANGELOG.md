# Changelog

## [Unreleased]

**Added**
- `runs/nl/`: the run on Dutch law, with the program that made it in `src/`. Its data is CC0 1.0 and its program Apache-2.0, as `runs/nl/LICENSE.md` sets out. It is not part of the standard and changes no rule.
- `runs/eu/`: a trial run on EU law under no annex, not reviewed, laid out the way the Dutch run is. It has no `formalisation.json` and no fault rows, so neither checker reads it. Its results are CC0 1.0 and its program Apache-2.0, as `runs/eu/LICENSE.md` sets out.
- `runs/it/`: a trial run on Italian law under no annex, not reviewed, laid out the same way, so neither checker reads it. Its results are CC BY 4.0, like its sources, and its program Apache-2.0, as `runs/it/LICENSE.md` sets out.
- `runs/uk/`: a pilot on Welsh law, 11 rows, a trial run under no annex, not reviewed, laid out the same way, so neither checker reads it. Its results are CC0 1.0, the register's notes it quotes are under the Open Government Licence v3.0, and its program is Apache-2.0, as `runs/uk/LICENSE.md` sets out.
- `runs/ch/`: a trial run on Swiss federal law under no annex, not reviewed, laid out the same way, so neither checker reads it. Its results are CC0 1.0, what it carries over from lean-ch-law is Apache-2.0, and its program is Apache-2.0, as `runs/ch/LICENSE.md` sets out.
- `runs/ca/`: a run on federal law of Canada under no annex, not reviewed. It is the first folder under no annex with `formalisation.json`, fault rows and seeded controls, so both checkers read it by schema: its 196 fault rows, 54 references and 25 seeded controls, 0 failures. It covers 281 references. It claims no conformance level. Its rows, results and controls are CC0 1.0, the words it quotes are under the Open Government Licence of Canada, and its program is Apache-2.0, as `runs/ca/LICENSE.md` sets out.
- `CONTRIBUTING.md` and `SECURITY.md`, which point to the rules Checkable Law shares.
- Links: the README to vlrs.org, Steddle, Seal and `check law`, and a 'Part of Checkable Law' section the family shares; CONTRIBUTORS and GOVERNANCE to Steddle; the run's report to Bron, with the sentence that any reader of the register's own bytes will do. `composer.json` has a `homepage` and `support`.

**Changed**
- The checker is code, so it's under the Apache License 2.0, with a `NOTICE` and `checker/LICENSE.md`.
- `checker/run <folder>` checks a run's folder, offline: `formalisation.json`, the fault rows, the seeded controls and the references against their schemas, the version every file names (core 9), a missing file and a `.jsonl` file it doesn't read. It prints the same lines as `check law <folder>` in Checkable CLI and exits 0, 1 or 2 as it does. `checker/test` runs the checker's own tests. A run's folder holds no validator of its own any more. The publisher's files the vectors cite are in `checker/cache/`, CC0, so the vectors check offline. The text, schemas and vectors stay under CC BY 4.0. No normative change.
- The core, the annex and the README take VCRS's form for their title and status line. The core's opening paragraph on 'verified' is gone, because section 3 holds the same definition. The checker reads the version from the core's new status line. No normative change.
- Plainer wording in the core and Annex NL: shorter sentences, active voice, and two open points that sat inside core 6.5's list now follow it. Annex NL section 4 cites section 12 for what is unsettled, where it cited section 8. No rule, number or field changed.
- The governance and the README's 'Licence' use the same words as VCRS's: the opening sentence, 'test vectors', and CC BY 4.0 named in full. The governance and CONTRIBUTORS name Mischa Sigtermans as drafter of the core and the Dutch annex. The README opens with VLRS's banner, and `art/NOTICE.md` says who holds the names in it.
- `checker/run` refuses a folder without `formalisation.json` that holds anything but its own cache files, with exit 2. Before, it took such a folder for its cache, checked the test vectors, fetched the publisher's files into it and passed, without checking the folder at all.
- The README follows the form every Checkable Law README shares: What it is, What it asks, Apply it, Contents, Annexes, Check it with a table of runs, Citing, Changelog, Contributing, Part of Checkable Law, Licence.
- The Dutch run's program rebuilds its files byte for byte on any day: `tag_check.on` is the run's day, 2026-12-11, not the day of the rebuild, and the program writes the review line of `summary.json`. No result changed.
- The Italian trial run read Normattiva's notes to an article as the article's own text, so words quoted only in a note gave 8 rows a words' day they don't have. It now reads the article without its notes. No result or case changes; the rows that ended before both S and the words' day go from 12 to 11. It also stamped `tag_check.on` with the day it ran, not the run's day.
- The EU trial run published wrong numbers, and they are corrected. Its S was sometimes a date the register lists under entry into force that isn't one: a day from which the act applies, before it was adopted, or the placeholder 1002-02-02. Where the register states several ends, it settled the row by the latest end, an end nobody had shown to hold. Now S is the earliest listed date on or after the act's own date, and several ends leave a row undetermined unless a reading of the repealing act settles which holds. 39 of 879 rows change case. References to an ended act go from 851 to 829, those with no clause on the repeal chain from 399 to 390, and undetermined rows from 28 to 50. `runs/eu/REPORT.md` gives the counts as they stand now and what each of the three faults changed.
- The Swiss trial run missed articles whose number Fedlex splits over two elements. 3 of 304 rows change: dangling goes from 33 to 31, ended on the source's date from 9 to 11, and one end moves from 1 July 2021 to 1 January 2023.

## [0.1.0-beta.1]

The first working draft, numbered 0.1.0-alpha.1 until now. 0.1.0-alpha.1 was never released, and no address cited it.

**Added**
- A check runs against one version, and fails on its own line any file whose `standard` names another (core 9). The schemas accept any version's number, the vector schema included, so a file from another version passes them and fails only that line. The checker takes its version from core.md, with a control for a vector, a fault row and a `formalisation.json`.
- A fifth case of a resolution at another date, `ended_on_source_date`: the target was last printed on the day before S, so it stopped being printed on the very day the source took its text, as when one act repeals the target and makes the reference (core 6.5). `ended_before_source` now needs `target_ended_on` before S. Review 2 of the Dutch run found seven rows with the two days equal that the run had called `ended_before_source`. Vector `ended-on-source-date`.
- A text the register shows as future, which its manifest does not name, is no rendition and never counts towards P (core 6.3). Where it prints the target, the result carries the new caveat `printed_in_future_text` (core 7.2, Annex NL section 7). `printed_after_source` covers a window that starts after D only where the manifest names that rendition. Vector `dangling-printed-in-future-text`.
- A program's check of a tag against its words, `tag_check`, basis `mechanical`, with its rule written out and what it misses (core 6.2), the fault-row column `tag_number_in_words` (10.2) and a count in the summary (10.3). It never takes a result away and never stands in for a reader's `words_check`. Every vector with a marked reference carries one, and the checker recomputes it from the tag's words.
- Annex NL section 2.1: a treaty's authentic text and its translation, and a closed table of the headings that name the same element in each, with the document each pair is counted in. A unit's kind is its element, never its heading's word, and the annex equates no two elements and no two numbers.
- `CONTRIBUTORS.md`: Steddle as host and first contributor, and the works VLRS builds on cited as sources. The governance says how a name is added.

**Changed**
- The standard is named the Verified Legal Reference Standard, VLRS for short, beside the Verified Claimant Register Standard (VCRS). The package is `checkablelaw/vlrs`. Earlier drafts called it 'the standard'; for one hour it carried the working name Legal Citation and Reference Standard (LCRS), and for ten minutes the name Verifiable Legal Reference Standard. The JSON fields named `standard`, which hold a version, keep their name.
- 'Verified' is defined in the core's opening and its terms: a reference is verified when the citation check of 5.4 has been run and has passed for every citation it rests on, and anyone can run it again without trusting whoever cited it. Every level of conformance requires that the check passed. Verified means the cited text is the publisher's text for that date and nothing more: the law and its meaning are not verified, a resolution is computed and can be wrong, and 'verified' is never a synonym for 'proved'. The basis values stay `mechanical` and `reading`.
- The address is vlrs.org: every schema `$id` and the citation form name it, in place of the placeholder host.
- The repository moved to `checkablelaw` on 2026-12-11, and its git history starts there. The checker moved into it as `checker/` and fetches the publisher's files it lacks.
- A SHA-256 value is written `sha256:` followed by 64 lowercase hexadecimal characters, the spelling VCRS and Seal give a fingerprint, in place of 64 bare hexadecimal characters (core 3). A bare or capitalised value is refused, and the checker holds a negative control for each. The publisher's own hash keeps its own form. VLRS hashes no JSON, so the RFC 8785 rule has nothing to apply to.
- A SHA-256 value is a fingerprint, as in VCRS 0.2.0-beta.1, and every member that holds one is named `fingerprint` (core 3, 5). The renamed members:
  - a citation's `digest` becomes `fingerprint`, and its `span_digest` becomes `span.fingerprint`;
  - a fault row's `source_digest` becomes `source_fingerprint`;
  - a vector's `sources[].sha256` becomes `sources[].fingerprint`, and `expected.words_digests` becomes `expected.words[].fingerprint`;
  - `sources[].manifest.sha256` in `formalisation.json` becomes `sources[].manifest.fingerprint`;
  - the schemas' `$defs/sha256` becomes `$defs/fingerprint`.

  `sources[].sha256` in `formalisation.json` belongs to the shared standards and keeps its name.
- Core 6.5 closes three gaps that a second implementation found:
  - a reason for undetermined never overrides a resolved reference: a unit printed on D is resolved;
  - where S and D are both before C, the reason is `source_before_coverage`;
  - a resolution that needs S and has none is invalid, refused with `source_in_force_from_missing`, and the schema refuses `source_before_coverage` without S.

  The checker's replay follows that order, with a control for each.
- Core 3: a value with a pattern matches it in full, as ECMA-262 reads it, so a fingerprint, a date or a code that ends in a line break is refused. The checker read patterns as Python does, where `$` also matches before a final line feed, and let such values through. It now reads them as ECMA-262 does, with three controls.

**Added**
- The core: two dates, a citation that can be checked to the byte, a reference with a window and its four results, a closed list of caveats, basis and authority, three levels of conformance as a proposal for consultation, and the fields added to the shared standards' `formalisation.json` and fault rows.
- Annex NL: the Basiswettenbestand mapped to the core, each statement cited to the publisher's documentation.
- JSON Schemas for a citation, a reference with its resolution, the `formalisation.json` extension, the fault-row extension and a test vector.
- Ten vectors from the Dutch register: a citation that verifies, an article whose text differs between two dates, a pair of renditions for one day that differ in document and not in words, one reference for each result and each case of a resolution at another date that the register holds, and an undetermined reference whose target text has an in-force day stated before coverage.
- `as_of` is the day whose text in force is asked for. The day of the conduct is the common case. Which day to ask for is transitional law and stays out of scope.
- An optional `target_text_in_force_from` on a resolution and a fault row. It reports the in-force day the register states for the target's text in the first held rendition. It never changes the printed days or the result.
- Two codes in the closed `because` list: `source_outside_units`, for a tag outside every unit the implementation reads, and `target_regulation_unread`, for a target regulation the register holds and the implementation has not read. A reference with the first names no source. A resolution with the second states no coverage.

**Found by review**

A reader checked 40 dangling rows of the Dutch run against the publisher's pages.
- In 12 of 40 the register holds the target only as a marker that it ended, such as article 120 of the Code of Criminal Procedure, 'Vervallen per 01-01-1996'. The draft called that dangling, which reads as 'no such unit', while the register states that the unit existed and ended. A marker still does not print a unit, so the printed days do not change. Where a held rendition carries a marker for a target that no held rendition prints, the result is now a resolution at another date, case `ended_before_coverage`, with the marker's day as `target_ended_on`, the act it names as `broken_by` with basis `stated`, and the new field `target_marker_rendition`. Dangling is left for a target with neither text nor marker in any held rendition. Vector `ended-before-coverage` holds the case, and vector `dangling` now rests on a row the reader judged right.
- In 9 of 40, and in one more row read later, the source's words do not cite the target at all, such as the words '509g' tagged as article 509. In the nine of the sample, traced back, the target is the one the register's own tag names, so the fault is in the register's markup. That is no result about the law. A reference may now carry `words_check`, a person's reading of whether the words cite the target. Where they do not, the reference has no resolution and no fault row, and the summary counts it as `not_cited`. Where the register marks the reference, such a check is a finding about the register's tag, not about the law and not about the tool that carried it.

**Open question for reviewers**
- Should an in-force day the register states before its coverage count towards the printed days? The draft says no: the printed days come from held renditions only, and such a reference stays undetermined with `source_before_coverage`. In the Dutch run, 45 rows would change their result under the other rule.
