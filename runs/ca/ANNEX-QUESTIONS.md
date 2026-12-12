# What an Annex CA would have to settle

Questions from the trial run on lean-canadian-law (REPORT.md). None is answered here, and the standard is unchanged. Federal law only.

## Identifiers

1. **An Act.** The XML gives a consolidated number (`A-1`), an official number (`2019, c. 10`), a lookup id (`167e`, `167f` per language) and a file name. Which is the regulation's identifier, and how does it cross languages?
2. **A regulation.** `InstrumentNumber`, `AlphaNumber` in `lookup.xml`, the file name and the `link` attribute differ. For a regulation made by a section of an Act, `InstrumentNumber` is that section (`2018, c. 12, s. 187`) while the lookup and the link say `SOR/2018-12187`. Which one names the regulation? 31 of his 132 rows turn on this.
3. **A unit.** A section is context plus number in his data, because schedules and schedule Parts restart at 1. The XML also carries `lims:id` and `lims:fid`. Is either stable across consolidations, the way the Dutch stam-id is? If so, the annex could follow renumbering through it.
4. **Kinds of unit.** Section, subsection, paragraph, schedule, schedule Part, Standard (CARs 'Norme 421'), rule (court rules). Which are units, and how is each written in a citation?

## Languages and authority

5. **English and French.** Both are published, both are equally authoritative under the Official Languages Act, and the XML holds them as separate files with separate tags. Is a reference one reference in two renditions, or two references? His counts double most findings.
6. **What the consolidation is in law.** The Legislation Revision and Consolidation Act makes some consolidations evidence. The Canada Gazette and the annual statutes are the enacted texts. What goes in `not_authentic.authentic_in`, and does it differ for Acts and regulations?

## Dates

7. **The two days.** The XML gives `pit-date`, `current-date`, `lastAmendedDate` per file and `inforce-start-date`, `enacted-date` per fragment. Which one is S? Is the day a section applies the same as the day an amending Act was assented to? `enacted-date` and `inforce-start-date` often differ.
8. **The manifest and 'known on'.** There's no manifest. A git commit holds one consolidation per file, several commits can hold the same pit-date, and the first commit (2021-02-25) already held consolidations back to 2006. Is the commit the manifest? Is its commit date the first day of the shown window, though it's no publication date on the site? Does the Justice Laws Website's point-in-time index count as a second manifest, with dates the repository lacks?

## Tags

9. **Tags that name no unit.** `XRefInternal` wraps a reserved-number note ('[900.10 to 900.12 reserved]'), a schedule's originating reference ('(Subsection 19(3))') and fragments such as '(1)', 'q)' or '3,'. Is such a tag a reference at all? Does a tag outside every section have a source? Core 6.5 calls all 49 such rows here dangling. Does it need a result of its own for 'the register tagged this, and it names no unit'? That one is Mischa's to decide.
10. **Tags that split a designation.** 'B.' outside the tag and '25.013' inside, or '2' outside and '9.04' inside. Does the annex read the tag, or the tag with its neighbouring characters? Core 6.2's words check only sees the tag and passes all of them.
11. **Internal tags that cite another Act.** 'section 180 of the Jobs and Growth Act, 2012' is tagged as internal. The cited Act is often an amending Act that the consolidation doesn't hold. Is the target that Act, and which register holds it?
12. **Combined and ranged labels.** 'Sections 55 and 56' as one placeholder, 'Rules 16.02 to 16.05' as a reference. Does a unit with a combined label print each number in it?

## Ended units

13. **Repealed placeholders.** '[Repealed, 1998, c. 9, s. 29]' stays in the text with its own `inforce-start-date`. Is that the marker of core 6.3, and is its date the repeal day? In 52 of 83 rows it equals the first held pit-date, so it may be the day the publisher loaded the text.
14. **'Repealed before coming into force'.** 42 placeholders say so: 34 ended before coverage and 8 ended after the source. The unit never applied, though it was enacted. Yet Y-0.2 s. 4 was printed from 2013 to 2025 before its placeholder said it was repealed before coming into force by an Act of 2008. Does a unit that never applied need a case of its own?
15. **Repealed instruments.** `lookupfull.xml` lists repealed laws whose files can stay in the repository (SOR/2024-1597). Is an instrument in force on D when its file is there and the lookup says '[Repealed]'?
16. **Not in force.** `RelatedOrNotInForce` blocks and `in-force="no"` hold text that doesn't apply. Are they renditions that print a unit, with `not_commenced`?

## Scope

17. **Provinces.** He covers Ontario, Alberta, British Columbia and Manitoba in separate repositories, each from its own publisher. One annex per province, or one Annex CA with parts?
18. **The Constitution Acts.** They're not in the XML. He reads them from the site's HTML, without tags. Which register holds them?
