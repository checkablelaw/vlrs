# Examples of the three levels

These are Steddle's examples. They are not part of the standard. Nothing in them is a rule, and no check of the standard reads them. A project may copy them as a starting point.

Steddle made them from the vectors at commit 14a0d87 of this repository:

- vectors/nl/dangling.json
- vectors/nl/ended-after-source.json
- vectors/nl/ended-before-source.json
- vectors/nl/resolved.json
- vectors/nl/undetermined.json

Every citation is real. Its document, fingerprint and spans come from those vectors. The publisher's bytes are kept in checker/cache, so anyone can re-hash them offline. The register is the Basiswettenbestand (bwb). Every row reads the register as it stood on 10 December 2026.

## What each level adds

Each folder is complete. Diff one folder against the one below it to see the step of core section 9.

- level-1, Citable. Three fault rows: one danglingRef and two refToInactive. Each row carries a citation of section 5: the source rendition by its label, the document's fingerprint, the span of the unit and the span of the reference. formalisation.json pins each cited document by its fingerprint.
- level-2, Dated. The same three rows. Each row adds `as_of` and `as_known_on` (section 4) and the caveats of section 7 that apply to its citation. formalisation.json also pins the manifest of each source regulation, by fingerprint and the day it was read. The source rendition of every row is the one 4.3 picks from those manifests.
- level-3, Resolved. The same three rows. Each row adds its resolution of 6.5: `resolution`, `resolution_case`, S as `source_in_force_from`, C as `coverage_from`, the target's end, the held window where there is one, the act that ended the target with its basis, and the caveats of the resolution. results/references.jsonl adds the references that are no fault: one resolved and one undetermined. formalisation.json adds the manifests of the target regulations, `coverage` and `register_starts`. results/summary.json adds the counts that 10.3 asks for.

## The rows

| id | Result | Case or reason | In which levels |
|---|---|---|---|
| ex-0001 | dangling | | faults, all levels |
| ex-0002 | resolved at another date | ended_after_source | faults, all levels |
| ex-0003 | resolved at another date | ended_before_source | faults, all levels |
| ex-0004 | resolved | | references.jsonl, level 3 |
| ex-0005 | undetermined | source_before_coverage | references.jsonl, level 3 |

At levels 1 and 2 the rows carry no result, only `family` and `kind`. The table gives the result they get at level 3.

controls/seeded.jsonl is empty in every folder. results/references.jsonl is empty at levels 1 and 2. The standard's checker reads all three files of a run's folder and fails a folder where one is missing.

## How to run both checks

From the root of this repository:

    checker/run examples/level-3

The last line must say `0 failure(s)`. This check is offline. It tests every row against the schemas and the rules of 10.5.

The shared check, with a checkout of checkablelaw/actions beside this one:

    VC_PATH=examples/level-3 VC_FAIL_ON=issues python3 -I -B ../actions/vlrs-check/vlrs_check.py

Every row of its table must count 0 issues, and it exits 0.

Replace level-3 with level-1 or level-2 to check the other folders.
