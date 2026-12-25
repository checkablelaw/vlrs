# Verified Legal Reference Standard: core

VLRS 0.1.0-beta.2, core. Draft for consultation. Not legal advice.

## 1. Purpose and scope

Projects that check law by machine report that a provision cites a provision that does not exist, or no longer exists. Such a finding is a claim about a text on a day. Without the day, nobody can check it. Without the text, only the project that made it can.

VLRS sets how to state such a claim so that anyone can check it. It sets how to cite a text of law, down to the bytes the publisher served. It sets how to resolve a reference between provisions against a date, with the result, the dates it rests on and its limits.

It is a module on time and provenance. It extends the shared standards for projects that formalise law, draft 0.1 of 9 December 2026 (section 10).

Michael Bommarito names [five levels of compiling law for machines](https://michaelbommarito.com/blog/compiling-the-law/). VLRS covers the first two: the source and its provenance, and the graph of references between provisions. It leaves out:

- what a provision means, and whether a reference is the one the drafter meant;
- transitional law: which of two texts governs a case;
- typed quantities, executable rules and judgment;
- legal advice of any kind.

The core holds what is the same in every jurisdiction. Each register has an annex that maps it to the core (section 12).

## 2. How to read this standard

- **Must** is a condition of claiming a level under this standard (section 9). It is not a statement about the law.
- **Should** is good practice. Missing it withholds no level.
- **May** is a choice the implementation makes and states.
- A result is **mechanical** when a program computed it from stored values: dates, identifiers, bytes. It is **reading** when a person or an AI model found it in the words; `read_by` says which (6.2). VLRS never calls a result proved (section 8.1).
- Section 9 is a proposal for consultation, marked as such.

## 3. Terms

- **Register**: the publisher's collection of the texts of law in force, for one jurisdiction, as it serves them.
- **Publisher**: the body that runs the register.
- **Regulation**: one act, decree or other instrument in the register, under the register's identifier for it.
- **Rendition**: one text of a regulation as the register published it, under the register's label for it, with two windows: the days it applied (**in-force window**) and the days the register showed it (**shown window**).
- **Manifest**: the register's list of a regulation's renditions with their windows, as served on one day.
- **Unit**: a part of a rendition the register delimits and numbers: an article, a paragraph of an article (in Dutch, a lid), an annex. An annex names its register's kinds of unit.
- **Document**: the bytes of one rendition exactly as the publisher served them.
- **Fingerprint**: SHA-256 over bytes, such as a document, a span or a manifest, written `sha256:` followed by 64 lowercase hexadecimal characters. A fingerprint written any other way, bare, in capitals or with a line break after it, is refused, never trimmed. Every member that holds one is named `fingerprint`, or `source_fingerprint` in a fault row's flat columns. The publisher's own hash is not a fingerprint: it stays as the publisher gives it, with its algorithm named (5.4).
- **Span**: a start and an end in bytes from the start of a document, the end one past the last byte.
- **Citation**: the regulation, the rendition, the unit, the fingerprint of the document and the span of the unit inside it (section 5).
- **Verified**: a citation is verified when the check of 5.4 has been run against the publisher's bytes and has passed. A reference is verified when every citation it rests on is, its source and its target where the resolution cites one, and anyone can run the check again without trusting whoever cited it. A reference that has not been checked is not a VLRS reference (section 9). Verified means that the cited text is the publisher's text for that date, and nothing more: the law and its meaning are not verified, a resolution (section 6) is computed and can be wrong, and 'verified' is never a synonym for 'proved'. The basis of a result stays `mechanical` or `reading` (8.1).
- **Reference**: a link from a unit of one rendition, the **source**, to a unit of a regulation, the **target**, stated by the register or found in the source's words (section 6).
- **Moment**: a pair of dates, `as_of` and `as_known_on` (section 4).
- **Resolution**: the result of resolving a reference at a moment (section 6.5).
- **Coverage**: the days for which the implementation holds the renditions of a regulation (section 6.4).
- **Caveat**: a stated limit on what an answer supports (section 7).
- **Implementation**: a program or a project that produces citations, references and resolutions under this standard.

A value the schemas give a pattern, such as a fingerprint, a date or a jurisdiction code, matches that pattern in full, as JSON Schema reads it (ECMA-262). A value that ends in a line break is refused, never trimmed, as Seal does.

## 4. Two dates

### 4.1 The question a reference asks

A legal question about a text names two days:

- **`as_of`**: the day whose text in force is asked for. It selects the text that applied on that day, by the in-force window. The day the conduct took place is the common case. Which day a question should use, such as the day of a decision or a day a static reference names, is transitional law, which VLRS leaves out (section 1).
- **`as_known_on`**: the day whose view of the register counts. It selects what the register showed on that day, by the shown window.

Every answer bound to a moment states both dates, or neither where it names a rendition by its label and so is bound to no day.

### 4.2 Why one date cannot ask the question

The two windows differ when a text is published with retroactive effect: it applies from a day on which nobody could read it. On that day the register showed an earlier text. A question with one date then has two answers, and an answer with one date does not say which one it gives.

The two windows also overlap. A register may hold several renditions with the same in-force window, each shown in a different period. One date alone then cannot pick a rendition.

An implementation never derives one window from the other. Copying the in-force window into the shown window claims that the register showed the text exactly while it applied. The two windows exist to keep those claims apart.

### 4.3 Resolving a moment to a rendition

An implementation resolves a moment to a rendition of a regulation by these rules, in this order:

1. A candidate's in-force window holds `as_of`, and its shown window holds `as_known_on`.
2. A rendition the publisher has withdrawn is never a candidate, whatever its windows say. An answer that passed one over carries `withdrawn_passed_over`.
3. Where more than one candidate remains, the one whose in-force window starts last answers; on the same day, the one whose shown window starts last; then the one whose label sorts last in byte order. The answer carries `several_renditions`, naming the one chosen and the ones passed over.
4. Where none remains, the answer is a not-found and says which: no rendition covers `as_of`, or only withdrawn renditions cover it. A not-found is an answer. It is never an empty list.

The rules are fixed so that the same moment always gives the same rendition, and an outsider can replay the choice from the manifest alone.

### 4.4 When the source keeps no record of the second date

A register may state no shown window for a rendition. Such a rendition matches any `as_known_on`, and every answer that resolves to it carries `no_shown_window`. The implementation states the gap and fills nothing in.

A register may serve its manifest only as it stands on the day it is read, so that a window it has since rewritten cannot be read back. An implementation that holds only the current manifest says so with `windows_as_stated_now` on every answer whose `as_known_on` is before the day it read the manifest. Where `as_of` falls after `as_known_on` and the current manifest gives no rendition for it, while the register showed one on `as_known_on`, the answer is a not-found of its own kind: the rendition cannot be reconstructed.

An implementation pins every manifest it reads by its fingerprint and the day it read it (section 10.1), so a later reader can replay its choices from the same manifest.

## 5. A citation that can be checked

### 5.1 What a citation holds

A citation names:

1. the register and its jurisdiction;
2. the regulation, by the register's identifier;
3. the rendition, by the register's label;
4. the unit, by its kind and its number as the register prints it, and the paragraph where the citation is narrowed to one;
5. the fingerprint of the document;
6. the span of the unit inside the document.

A citation bound to a moment also states `as_of` and `as_known_on`, and the windows of the rendition the moment resolved to. It may state the publisher's address for the document, the publisher's own hash of it, and the fingerprint of the bytes at the span. `schema/citation.schema.json` defines it.

### 5.2 The fingerprint

The fingerprint is taken over the document as the publisher served it, with no change: no new line ending, no new encoding, no markup removed. It names content, not an address: change one byte and the fingerprint changes. An implementation keeps every document it cites, so a citation stays checkable after the publisher stops serving the document.

### 5.3 The span

A span is measured on the document's bytes, not on characters and not on a rendering. It covers the unit the citation names: an article's span covers the whole article as the register delimits it, a paragraph's span that paragraph alone. Where the register delimits no smaller unit than the one cited, the span covers the smallest unit that holds it, and the citation carries `span_of_enclosing_unit`.

### 5.4 Checking a citation without trusting the implementation

A third party checks a citation in four steps, without using any part of the implementation:

1. Fetch the document from the publisher, at the address the annex gives, or from any copy.
2. Compute SHA-256 over the bytes. It equals the fingerprint, or the citation fails.
3. Cut the bytes from `start` to `end`. Where the citation states the fingerprint of the span, compute SHA-256 over them; it equals that fingerprint, or the citation fails.
4. Read the bytes: they are the unit the citation names, in the register's own markup.

Where the publisher states a hash of its own for the document, the third party may compare it too. A publisher's hash that differs is a second opinion and no verdict: the citation carries `publisher_hash_differs`, and the fingerprint still names the bytes.

### 5.5 What a checked citation does not show

A fingerprint that matches shows that the bytes are the document the implementation read. It does not show that the publisher still serves them, that the rendition applied on the day asked about, or that it is the right rendition for a case. A fresh fetch and the publisher's hash show the first. The moment and its rendition windows show the second. The third is transitional law, which VLRS leaves out.

## 6. A reference with a window

### 6.1 What a reference holds

A reference names:

1. its source: a citation of the unit that makes it (section 5), and the span of the reference itself inside that document where the register marks it. A reference whose tag sits outside every unit the implementation reads names no source citation (6.5, `source_outside_units`);
2. its target: the register, the regulation, and the unit by kind and number as the reference states them, and the register's identifier for the target where the reference carries one;
3. its kind: the register's own word for the link where the register states one, such as a citation in the text or a delegation of power;
4. who states it (6.2);
5. the window the register states for the link itself, where it states one, with both of its windows;
6. its resolution at a moment (6.5).

`schema/reference.schema.json` defines it.

### 6.2 Who states a reference

The reference's `asserted` says who states that the link exists:

- `register`: the publisher marks it in the document or states it in its own metadata;
- `program`: a program found it in the words of the source;
- `reader`: a person or an AI model found it in the words of the source, and `read_by` says which.

A reference the register states is a fact about the register. A reference found in the words is a reading of the source, by a program, a person or a model, and carries `found_in_words`. The annex says what its register marks and what it leaves in plain text.

`read_by` says who read: `kind` `person` or `model`, and optionally `name`, the person or the model and its version, and `on`, the day it read. A model's reading is not a person's, and a row never lets one pass for the other.

A person or a model may read the source's words to check that they cite the target at all. The reference then carries `words_check`: `cites_target` true or false, basis `reading`, who checked it, its `read_by` and the day. A tag can name a unit the words do not cite, such as article 509 for the words '509g', or a unit of one regulation for a word in another. A reference whose words do not cite its target states no link: it has no resolution, says nothing about the law, and yields no fault row (10.3). Where the register marks the reference, a `words_check` with `cites_target` false is a finding about the register's tag: not about the law, and not about the tool that carried the tag.

A program may check the tag against its words too. The reference then carries `tag_check`: `number_in_words` true or false, basis `mechanical`, and the day. The rule is this one, and no other: split the words the tag encloses into tokens, each a longest run of the letters A to Z and a to z, the digits 0 to 9, '.' and ':'; `number_in_words` is true when a token equals the number of the target's unit, compared without regard to case, as it stands or with one full stop at its end removed. False is a lead that the register's tag names another unit than its words. The check errs both ways. It says false for words that cite the unit without its number, such as 'that article' or a treaty's title. It says true for the right number under a wrong regulation, such as article 1 of one act tagged as article 1 of another, and for the right number under a wrong kind, such as 'Part XV, section 2' tagged as part 2. A `tag_check` never takes a reference's result away, and never stands in for a `words_check`. Where a reference carries both, the reader's decides.

### 6.3 The dates a resolution needs

A resolution at a moment uses these dates, each read from the register:

- **D**, the moment's `as_of`, and **K**, its `as_known_on`;
- **S**, the source date: the first day of the in-force window the register states for the source unit's text in the rendition the moment resolves to. Where the register states no such day for the unit, S is the first day of that rendition's in-force window, and the resolution carries `source_date_from_rendition`. Where that rendition is also the earliest the implementation holds of the source regulation, its first day marks where the holdings start and says nothing about the text, so the resolution states no S and the source's coverage start as `source_coverage_from`;
- **W**, the words' day, which a resolution may state: the first day from which the source unit holds the words that make the reference, without a break up to D. W is on or before S, unless S is before the source regulation was issued: the words exist only from the day of issue, so W is then on or after that day. Where W is before S, an older text of the unit already made the same reference;
- **C**, the start of coverage of the target regulation (6.4);
- **P**, the target's printed days: the union of the in-force windows of the held renditions, shown on K, that print the target unit. A window may start after D where the manifest names such a rendition. A text the register shows as future but its manifest does not name is no rendition, and never counts towards P; the annex says how its register shows one, and 7.2 gives its caveat.

S is the day the register states the text came into force, even where that day is before the source regulation was issued; such a resolution carries `retroactive_commencement` with both days, and states W. S is never a day the register lists without calling it the day the text came into force, such as a day from which an act applies, or a placeholder.

A rendition **prints** a unit when it holds the unit's text. A rendition that keeps only a marker that the unit has ended, or a heading with no text, does not print it. A marker is still the register's statement that the unit existed and ended, with the day and often the act, and 6.5 uses it. Registers mark an ended unit in different ways, and some drop it without a marker; the annex says how its register does both.

### 6.4 Coverage

Coverage is stated per regulation: the first day of the in-force window of the earliest rendition the implementation holds and has read, the number of renditions held, and the number the manifest names. A rendition the manifest names and the implementation has not read leaves a gap, which the resolution carries as `renditions_unread`.

A register itself may start at a day after a regulation was made. An implementation states the register's own start where its publisher documents one, and the annex gives it. Nothing printed before C is known to the implementation, so no result says what the target was before C, except where a held rendition states it in a marker that the unit ended (6.5).

### 6.5 Resolution results

A reference at a moment has exactly one of four results. The first test that holds decides it.

1. **Resolved**: the rendition of the target regulation that the moment resolves to (4.3) prints the target unit. It needs D and K, and states the target's citation.
2. **Undetermined**: the implementation cannot decide between the other results from what it holds. It states why, in `because`, with the first reason in this order that holds:
   - `target_regulation_unknown`: the register knows no regulation under the identifier the reference names;
   - `target_not_in_register`: the reference names a target that the register does not hold, such as an act of another jurisdiction;
   - `target_regulation_unread`: the register holds the target regulation and the implementation has read none of its renditions, so it holds no coverage of it;
   - `unit_ambiguous`: the number names more than one unit in a rendition read;
   - `source_outside_units`: the register marks the reference in a part of the source document that lies outside every unit the implementation reads, so there is no source unit and no S. It applies where P is not empty and does not hold D, since only the cases of item 4 need S;
   - `source_date_unknown`: the register states no day for the source unit's text, and the rendition the moment resolves to is the earliest the implementation holds of the source regulation, so there is no S (6.3). It applies where P is not empty and does not hold D, as `source_outside_units` does;
   - `renditions_unread`: a rendition the result depends on is known and not read;
   - `source_before_coverage`: S is before C and P is not empty, so whether the target was printed on S is unknown;
   - `date_before_coverage`: D is before C and P is not empty. Where S is before C as well, the reason is `source_before_coverage`.
3. **Dangling**: no held rendition, of any date, holds the target unit's text or a marker that it ended. It needs C and states it. 'Dangling' means neither printed nor marked as ended in any rendition held from C on. It does not mean that the unit never existed: before C nothing is known. Where S is before C, the resolution carries `source_before_coverage`. Where a text the register shows as future prints the target, the result stays dangling and carries `printed_in_future_text`.
4. **Resolved at another date**: P is not empty and does not hold D, or P is empty and a held rendition carries a marker that the target ended. It states one of five cases, which it keeps apart. The first four need S, D and P. In the first three, `target_ended_on` is the day after the last day of the last window in P, so the target was last printed on the day before it:
   - `ended_after_source`: P holds S. The target was printed on the day the source took its text, and stopped being printed before D;
   - `ended_on_source_date`: every window in P ends before S, and `target_ended_on` equals S. The target was last printed on the day before S and the source took its text on S, so the target stopped being printed on the very day the source's text began, as when one act repeals the target and makes or keeps the reference from the same day;
   - `ended_before_source`: every window in P ends before S, and `target_ended_on` is before S. The target had stopped being printed before the day the source took its present text, so the source kept a reference to a unit already gone. It does not say that the reference was written after the target ended: the same words may stand in an older text of the source unit, and only W tells which;
   - `printed_after_source`: P does not hold S and has a window that starts after S. The target was not printed on the day the source took its text, and was printed at some time after it, though not on D. The window may start after D (6.3);
   - `ended_before_coverage`: P is empty and a held rendition carries a marker for the target. The register states that the unit existed and ended on the day the marker gives, and no held rendition prints its text. It needs C and the marker, and no S.

A resolution at another date states the last rendition that printed the target, the day after its in-force window ends as `target_ended_on` where the case is `ended_after_source`, `ended_on_source_date` or `ended_before_source`, and the act that ended the target (6.6). In the case `ended_before_coverage` it states the earliest held rendition that carries the marker as `target_marker_rendition`, the day the marker gives as `target_ended_on`, and the act the marker names, with `broken_by_basis` `stated`.

A resolution that states W may state its case on W as `case_at_words`: the case of the first three that the same tests give with W in place of S. It changes no result and no case. Where the case on S is `ended_before_source` and the case on W is `ended_after_source`, the reference was written while the target was printed and kept after it ended.

A resolution states coverage, except where it is undetermined because of `target_regulation_unknown`, `target_not_in_register` or `target_regulation_unread`: then the implementation holds no rendition of the target regulation to state coverage from.

Where S is before C and the earliest held rendition that prints the target states an in-force day for the target's text, a resolution may state that day as `target_text_in_force_from`. It reports what the register states and changes no result: P is built from held renditions only, and a day before C is the register's statement about a text the implementation does not hold as it then stood. A resolution that is undetermined with `source_before_coverage` stays so even where that day is on or before S.

The order of the tests is part of the rule. A reason of item 2 never overrides item 1: a unit printed on D is resolved, whatever else the implementation could not read. A result that turns on a day before C is undetermined. Where P is empty and no held rendition carries a marker, the result is dangling even when S or D is before C, because on every day the implementation holds the target was neither printed nor marked as ended; C, stated beside it, bounds that claim. Where a held rendition carries a marker, the register's own statement decides, whatever S and D are.

A resolution without S whose P is not empty and does not hold D, with D on or after C and no reason of item 2, has no result: the first four cases of item 4 need S, and S is required except with `source_outside_units` or `source_date_unknown`. Such a resolution is invalid. A check refuses it with the error `source_in_force_from_missing`, and the schema refuses `source_before_coverage` without S.

The **window the reference held** is the part of the source text's in-force window, from S, that P covers. A resolved reference and a resolution at another date state it where it is not empty.

Whether a stated `target_text_in_force_from` should count towards P is open for reviewers.

Whether a reference is dangling or undetermined, where no held rendition prints the target or marks it as ended and S is before C, is open for comment. Item 3 makes it dangling, with `source_before_coverage`: on every day held, the target was neither printed nor marked. Against that, the target may have been printed on S and ended before C. Then whether the target was printed on S is unknown, which is the reason item 2 gives for `source_before_coverage`. Until this is settled, the Swiss trial run leaves 42 such rows undetermined and lean-swiss-law 73. `open/` holds a draft vector for each reading. Neither is a rule yet, and no checker reads them.

### 6.6 The act that ended a target

A register may state the act that ended a unit, for instance by printing the unit as repealed with the act and the day. The resolution then names that act, with `broken_by_basis` `stated`.

A register may instead stop printing the unit and name no act. An implementation may then list as candidates the acts whose texts came into force in the first rendition without the unit, with `broken_by_basis` `inferred`, and the resolution carries `act_inferred`. An inferred act is a candidate, never a finding: a reader confirms it in the act's own words.

Where neither holds, the resolution names no act.

### 6.7 What a resolution does not say

A resolution says whether the register printed the target on given days. It does not say whether the reference is wrong, whether the drafter meant another unit, whether transitional law keeps the old text alive, or whether a court would apply it. A result of 'resolved at another date' is a lead for a reader, not a defect in the law.

## 7. Caveats

### 7.1 The rule

A caveat says what an answer does not support. Each answer, and each row of a list, carries every caveat that applies to it, with the fields the caveat names. Whoever passes an answer on passes its caveats on with the row they limit. Dropping one overstates the answer.

A caveat is never a result. A not-found is a result, and so is a resolution; a caveat bounds them.

### 7.2 The list

The list is closed. A caveat outside it is no caveat under this standard; an implementation that meets a limit this list does not name states it in the row's explanation and reports it for the next version.

| Code | It says | Fields |
|---|---|---|
| `withdrawn_passed_over` | A rendition covering the moment was withdrawn by the publisher and passed over (4.3) | `renditions` |
| `several_renditions` | More than one rendition covered the moment; one was chosen by 4.3 | `chosen`, `passed_over` |
| `no_shown_window` | The register states no shown window for the rendition, so it matches any `as_known_on` (4.4) | `rendition` |
| `windows_as_stated_now` | The windows are the register's current statement; an earlier statement cannot be read back (4.4) | `manifest_read_on` |
| `retroactive` | The rendition applied from a day before the register first showed it | `in_force_from`, `shown_from` |
| `retroactive_commencement` | The register states S before the day the source regulation was issued (6.3) | `in_force_from`, `issued_on` |
| `knowledge_revised` | The register has since shown another text for `as_of`; the answer is what it showed on `as_known_on` | `shown_until` |
| `publisher_hash_absent` | The register states no hash of its own for the document | |
| `publisher_hash_differs` | The register's own hash does not match the document; the fingerprint still names the bytes (5.4) | `algorithm` |
| `publisher_hash_rewritten` | The register's hash changed after the document was fetched; the answer is the earlier publication | `algorithm` |
| `not_authentic` | The register serves a consolidated text that is not the authentic publication of the law | `authentic_in` |
| `span_of_enclosing_unit` | The span covers a larger unit than the one cited (5.3) | `unit` |
| `not_commenced` | The rendition prints the unit and does not yet apply it | `units` |
| `found_in_words` | The reference was found in the source's words, not stated by the register (6.2) | `by` |
| `source_date_from_rendition` | The register states no day for the source unit's text; S is the rendition's first day (6.3) | |
| `source_before_coverage` | S is before the start of coverage of the target (6.5) | `coverage_from` |
| `ended_on_coverage_start` | The end is C, the first day of the earliest held rendition, so the target may have ended on any day before it (10.5, rule 5) | `coverage_from` |
| `renditions_unread` | Renditions the manifest names were not read, so a history may miss a text (6.4) | `renditions` |
| `act_inferred` | The act named as ending the target is a candidate, not stated by the register (6.6) | `acts` |
| `printed_in_future_text` | The register shows a text it marks as future, from a day after D, that prints the target. The manifest does not name it, so it is no rendition and no part of P, and the publisher may still change it before that day (6.3) | `from`, `url` |
| `truncated` | The list was cut | `window` |

## 8. Basis and authority

### 8.1 Basis

Each result states its basis in the terms of the shared standards' section 3:

- `mechanical`: a program computed it from the register's identifiers, dates and bytes. A citation, a resolution of a reference the register states, and an act the register states as ending a unit are mechanical;
- `reading`: a person or an AI model found it in the words, and the row's `read_by` says which (6.2). A reference a reader found, and the confirmation of an inferred act, are reading.

A reference a program found in the words is mechanical as a finding of the program and carries `found_in_words`, because the link itself is the program's reading of the text, not the register's statement.

VLRS never yields `proved`. A project that proves a statement over these results keeps that basis for its own statement, and its trust base then includes the documents and manifests the results rest on.

### 8.2 Where authority comes from

The authority of a text is its publisher's, never the implementation's. Every citation and every row names its register and jurisdiction, so the next reader knows whose text it is. An implementation reports the publisher's bytes, dates and statements; where it adds anything of its own, such as a reference found in the words, an inferred act or a chosen rendition, the row says so beside the field, by `asserted`, `broken_by_basis` or a caveat.

Where the register is a consolidation and not the authentic publication, every answer from it carries `not_authentic`, naming where the authentic text is published. The annex says which holds for its register.

## 9. Conformance

**This section is a proposal for consultation.** The levels, their names and their checks may change before a release.

A project claims one level, for one register, at one version of VLRS. Each level includes the one below it. At every level the implementation has run the check of 5.4 on every citation it publishes, and every one passed: a reference whose citations have not been checked is not a VLRS reference. The third party's check below runs it again.

| | Level 1: Citable | Level 2: Dated | Level 3: Resolved |
|---|---|---|---|
| What every row carries | A citation of section 5 for each text it rests on | Level 1, both dates of section 4, and every caveat of section 7 that applies | Level 2, and for every reference a resolution of 6.5 with the dates it needs, coverage, and the act that ended the target with its basis |
| Rendition choice | Named by label | By the rules of 4.3 | By the rules of 4.3 |
| Pinned | Every document cited, by fingerprint | Every document, and every manifest read, by fingerprint and day | Every document and every manifest |
| The check | A third party fetches every cited document, or 100 drawn at random where there are more, and runs 5.4 on every citation in them: every fingerprint and span holds | Level 1's check, and the third party replays the rendition choice of every row, or of 100 drawn at random, from the pinned manifests: every choice holds | Level 2's check, and the implementation gives the expected answer for every vector, and the third party recomputes 100 resolutions drawn at random, at least 10 of each result the project reports, from the pinned documents and manifests: every one holds |

A project states its level in `formalisation.json` (10.1) with the version of VLRS and the day of the check, and publishes who ran the check. Nobody certifies a level; the check is public and anyone may run it again.

A check runs against one version of VLRS: the version a folder names. That is the version in `formalisation.json`'s `conformance`, or, where it names none, the first version a row names. A version that is neither released (13) nor the current draft is passed over, and where none is left the check runs against the current draft. The check uses that version's schemas, and its rules where it has them, so a folder made under a released version keeps passing it after a later version comes out. The schemas accept any version's number in `standard`, in `formalisation.json`'s `conformance`, in a fault row and in a vector, so they don't tell which version a file was made under. The check reads that number in every file and reports, as a line of its own, each one that names another version than the one it checks against. That line fails the check, even where every schema passes.

From 0.1.0-beta.2 on, the check also tests every row against the rules of 10.5, each on a line of its own. A row that breaks one fails the check, even where every schema passes.

## 10. The extension to the shared files

VLRS adds fields to the shared standards' files and changes none of theirs. Every added field is optional for a project that claims no level; a project that claims a level fills in the fields that level needs.

### 10.1 `formalisation.json`

| Field | Example | Meaning |
|---|---|---|
| `as_known_on` | `"2026-12-10"` | The day whose view of the register counts, beside the file's `as_of` |
| `conformance` | `{"standard": "0.1.0-beta.2", "level": 2, "checked_on": "2026-12-10", "checked_by": "..."}` | The level claimed (9) |
| `sources[].register` | `"bwb"` | The register the source belongs to, as its annex names it |
| `sources[].manifest` | `{"regulation": "BWBR0001854", "fingerprint": "sha256:...", "retrieved": "2026-12-10"}` | Each manifest read, pinned (4.4) |
| `coverage` | `[{"regulation": "BWBR0001854", "from": "2002-04-01", "held": 126, "named": 126}]` | Coverage per regulation (6.4) |
| `register_starts` | `"2002-01-01"` | The register's own start, where its publisher documents one (6.4) |

`schema/formalisation.schema.json` defines the added fields.

### 10.2 A fault row

A row of `results/faults.csv` and `results/faults.jsonl` may add these columns. In the CSV a list is written as JSON in its cell.

| Column | Meaning |
|---|---|
| `as_known_on` | K, beside the row's `as_of` (D) |
| `register`, `jurisdiction` | Whose text it is (8.2) |
| `source_regulation`, `source_rendition`, `source_unit` | The source's citation (5.1) |
| `source_fingerprint`, `source_span_start`, `source_span_end` | The source document and the unit's span |
| `reference_span_start`, `reference_span_end` | The span of the reference itself, where the register marks it |
| `source_in_force_from` | S (6.3) |
| `source_coverage_from` | The first day of the earliest held rendition of the source regulation (6.3) |
| `words_in_source_from`, `resolution_case_at_words` | W, and the case on W (6.3, 6.5) |
| `source_regulation_dated`, `target_regulation_dated` | The day the register states each regulation was issued |
| `target_regulation`, `target_unit` | The target as the reference names it |
| `target_last_rendition`, `target_ended_on` | The last rendition that printed the target, and the day after its window ends, or the day a marker gives (6.5) |
| `target_marker_rendition` | The earliest held rendition that carries a marker that the target ended (6.5) |
| `coverage_from` | C (6.4) |
| `target_text_in_force_from` | The in-force day the register states for the target's text in the earliest held rendition that prints it (6.5) |
| `resolution`, `resolution_case`, `undetermined_because` | The result of 6.5 |
| `held_from`, `held_until` | The window the reference held (6.5) |
| `broken_by`, `broken_by_basis` | The act that ended the target, and whether the register stated it or it is inferred (6.6) |
| `asserted` | Who states the reference (6.2) |
| `read_by` | Who read, where the basis is `reading` or `asserted` is `reader`: `kind` `person` or `model`, with an optional `name` and `on` (6.2) |
| `tag_number_in_words` | The `number_in_words` of the reference's `tag_check`, where a program ran it (6.2) |
| `caveats` | Every caveat of section 7 that applies, as a list |
| `reads` | Each page of the register the result rests on, with the day it was read |
| `standard` | The version of this standard the row was produced under |

`schema/fault-row.schema.json` defines them.

### 10.3 The references file

A reference whose result is resolved or undetermined is no fault, and a fault row does not hold it. Nor is a reference whose `words_check` finds that its words do not cite the target (6.2); it has no result. A project at Level 3 publishes every reference it resolved in `results/references.jsonl`, one reference of section 6 per line, and adds to `results/summary.json` the count of each result and case, under `resolutions`, and the count of references whose words do not cite their target, as `not_cited`. A project that runs the `tag_check` of 6.2 adds the count of references whose tag's number is not in its words, under `tag_number_not_in_words`: the total, and the count of each result among them.

### 10.4 How a result maps to a fault

| Result | Family | Kind |
|---|---|---|
| Resolved | none | no fault |
| Undetermined | none | no fault; counted in the summary |
| Dangling | `reference` | `danglingRef` |
| Resolved at another date, any case | `reference` | `refToInactive` |

The case of a resolution at another date stands in `resolution_case`, so the five are counted apart within one kind.

### 10.5 Rules a row meets

Every row of `results/faults.jsonl`, `controls/seeded.jsonl` and `results/references.jsonl` meets the rules below. Each compares values the row states, so a program checks it from the rows alone. A rule whose values a row doesn't state doesn't apply to it. In a reference, the values are its resolution's members and its own `asserted` and `read_by`: S is `source_in_force_from`, W is `words_in_source_from`, the case on W is `case_at_words` and the held window is `held`. Its caveats are those of its resolution and its source.

1. **The source is the citing text.** The source rendition is a rendition of the source regulation, and `source_fingerprint` names its bytes (5.1). Where `source_rendition` and `official_url` are both addresses in the form of the European Legislation Identifier (ELI), they name the same work: the segments after `/eli/`, up to the first segment after the third that is eight digits or two lowercase letters.
2. **The case follows from S and the end.** A row whose case on S, or on W, is `ended_after_source`, `ended_on_source_date` or `ended_before_source` states `target_ended_on`. With `ended_after_source`, it is after S; with `ended_on_source_date`, it equals S; with `ended_before_source`, it is before S (6.5). The case on W meets the same test with W. In a resolution at another date, `target_ended_on` is on or before D.
3. **The held window follows from S and the end.** In a row with `ended_after_source`, `held_from` is S, and `held_until` is on or after S and before `target_ended_on` (6.5). A dangling row, and a row with `ended_on_source_date`, `ended_before_source` or `ended_before_coverage`, states no held window.
4. **S and W are not after D, and W is not after S unless the text commenced before it was issued.** S is on or before D, unless the row carries `not_commenced` (7.2). W is on or before D. W is on or before S, unless the row carries `retroactive_commencement` for S with an `issued_on` after S: then W is on or after that `issued_on` (6.3).
5. **No date from a coverage start.** A row that carries `source_date_from_rendition` and states `source_coverage_from` has an S other than that day (6.3). A row with `ended_before_coverage` whose `target_ended_on` is `coverage_from` carries `ended_on_coverage_start` (7.2).
6. **One row, one id.** No two rows of a folder's three files share an `id`.
7. **No placeholder for a day.** No date column of 10.2, and no `as_of`, that a row states holds a day before 1 January 1200. A register may write a placeholder such as 1001-01-01 where it has no day; the annex names the register's placeholders and its earliest real day.
8. **Nothing starts before its act.** Where S is before `source_regulation_dated`, the row carries `retroactive_commencement` with S as `in_force_from` and that day as `issued_on`, and states W (6.3). W is not before `source_regulation_dated`. A row has no case `ended_after_source`, `ended_on_source_date` or `ended_before_source` on S where S is before `target_regulation_dated`, and none on W where W is: a reference can't have stood before the act it cites existed.
9. **One end for each target at one S.** Among the rows of a folder's results files resolved at another date, rows that name the same target, at the same D, K and S, state the same `target_ended_on`. Rows at different S may state different ends, because a register that keeps versions can show a unit repealed, printed again and repealed again, with an end for each repeal. A row that states neither `target_unit` nor `coverage_from` dates a whole act from a register that keeps no versions of it (6.5), and the register states one end for that act. Such rows, where they name the same target at the same D and K, state the same `target_ended_on`, whatever their S. Rows name the same target when they state the same `target_regulation` and the same `target_unit`, or, where neither row states a unit, the same `target_citation`.
10. **No read after K without `windows_as_stated_now`.** Where a row carries `windows_as_stated_now`, its `manifest_read_on` is on or after K. A page in `reads` read after K needs `windows_as_stated_now` with a `manifest_read_on` on or after that day (4.4).
11. **A reading says who read.** A row whose basis is `reading`, or whose `asserted` is `reader`, states `read_by`, with `kind` `person` or `model` (6.2). So does every `words_check`.

A check of rule 1 sees only the addresses. The citation check of 5.4 shows that `source_fingerprint` names the bytes at `source_rendition`. That those bytes are the source unit rests on its step 4, which is reading.

Rules 7 and 8 are what the core can state for every register. Which days a register writes as placeholders, its earliest real day, and which of the days it lists are the day a text came into force are for the annex.

## 11. The open format

### 11.1 Schemas

`schema/` holds JSON Schemas (draft 2020-12) for a citation, a reference with its resolution, the fields added to `formalisation.json`, the columns added to a fault row, and a test vector. A date is written `YYYY-MM-DD`. An optional member that holds nothing is left out, never written as null.

### 11.2 Test vectors

`vectors/` holds real cases from a register, frozen with the answer each must give. A vector names the request that produced it, the day it was taken, and the expected citation or resolution. An implementation gives every vector's expected answer for the moment the vector states; a vector whose register has since changed what it shows is still answered for the `as_known_on` it states. The vectors are the contract: any implementation, in any language, is checked against them.

A vector under `vectors/rows/` holds rows in the columns of a fault row instead, as an implementation published them or a reader seeded them, and lists the rules of 10.5 those rows break, an empty list where they break none. A checker finds exactly those rules broken, no more and no fewer.

## 12. Annexes

An annex maps one register to the core: the register and its publisher; its identifiers for regulations, renditions and units; the two windows and where they are stated; how a withdrawn rendition is marked; the publisher's hash; what the register marks as a reference and what it leaves in plain text; how it records the end of a unit; where the authentic text is published; the register's own start; and what is unsettled. Every statement about the register cites the publisher's own documentation, with its address and the day it was read.

## 13. Citing this standard

Cite the version, the core and the annex, with the version's own address: 'VLRS 0.1.0-beta.2, core and Annex NL, <https://checkablelaw.org/standards/vlrs/v/0.1.0-beta.2>'. A section is cited by its number after the address: https://checkablelaw.org/standards/vlrs/v/0.1.0-beta.2#6.5. A released version stays unchanged at its own address.

VLRS 0.1.0-beta.1 was released with addresses on vlrs.org, and its files name them, its schemas' `$id` among them. Those files stay as released. The address at which 0.1.0-beta.1 cites itself in its own section 13, and the `$id` of each of its schemas, redirect to the same version on checkablelaw.org. Every other address on vlrs.org serves no VLRS page and redirects nothing, so a citation or a program that names one can stop working. Cite 0.1.0-beta.1 at <https://checkablelaw.org/standards/vlrs/v/0.1.0-beta.1>, and read its schemas from that version's own files.
