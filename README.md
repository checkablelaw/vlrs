<picture>
  <source media="(prefers-color-scheme: dark)" srcset="art/readme-banner-dark.png">
  <img src="art/readme-banner-light.png" alt="VLRS: How a legal reference shows what the law said that day. Every citation names the version it read and a fingerprint of its bytes, so anyone can run the check again." width="1600">
</picture>

# VLRS

The Verified Legal Reference Standard: how a text of law is cited so that anyone can check the citation, and how a reference between provisions is resolved against a date.

Drafted by [Steddle](https://steddle.com). VLRS is a draft for consultation and not legal advice. Read it at [vlrs.org](https://vlrs.org).

## What it is

A project that checks law by machine and reports a broken reference makes a claim about a text on a day. VLRS makes that claim checkable. It covers the source and its provenance, and the graph of references. It says nothing about what a provision means, which text governs a case, or anything a court decides.

A reference is verified when every citation it rests on has passed the check of core 5.4 against the publisher's bytes. Anyone can run that check again. Verified covers the text, not the law or its meaning, and never means proved (core section 3).

VLRS extends Lexifina's draft of shared standards for formal law, 0.1 of 9 December 2026 (<https://github.com/lexifina/awesome-formal-law/blob/main/STANDARDS.md>). VLRS adds optional fields to their `formalisation.json` and their fault rows. It maps its results to their `reference` family and to the kinds `danglingRef` and `refToInactive`. It changes none of their fields.

## What it asks

- **Two dates.** Every answer names two days: the day whose text in force is asked for (`as_of`), most often the day of the conduct, and the day whose view of the register counts (`as_known_on`). A text with retroactive effect applies on days when the register showed another text.
- **A citation to the byte.** A citation names the regulation, the rendition, the unit, the SHA-256 of the document as the publisher served it, and the byte span of the unit. The hash is written as [Seal](https://github.com/checkablelaw/seal) writes a fingerprint. Anyone fetches the document, hashes it and cuts the span, without trusting whoever made the citation.
- **A reference with a window.** A reference at a moment has one of four results: resolved, undetermined, dangling or resolved at another date. Dangling means neither printed nor marked as ended on any day the implementation holds, with that coverage stated. A result at another date is one of five cases, kept apart:
  - ended after the source took its text;
  - ended on the very day it took it;
  - ended before it;
  - printed only after it;
  - ended before coverage starts, known only from the register's marker.
- **Caveats that travel.** A closed list of limits each answer carries. Dropping one overstates the answer.

## Apply it

VLRS is for projects that formalise or check law, and for readers of their findings: drafting offices, publishers, researchers, and anyone who wants to check a finding against the publisher's own text.

1. **Cite the text.** Cite each provision a finding rests on by the rendition the register served, with its fingerprint and span (core 5).
2. **Resolve the reference.** Resolve it at a moment with both dates, and state its result, its dates and its caveats (core 4, 6 and 7).
3. **Write the shared files.** Put VLRS's fields in `formalisation.json` and the fault rows (core 10).
4. **Check it.** Run either checker on the folder (below).

## Contents

- [The core](core.md): the same in every jurisdiction
- [`annexes/`](annexes): one annex per register, as markdown and as JSON
- [`schema/`](schema): a citation, a reference with its resolution, the fields added to `formalisation.json`, the columns added to a fault row, and a test vector, in JSON Schema 2020-12
- [`vectors/`](vectors): real cases from the Dutch register, frozen with the answer each must give and the publisher's files they rest on, and in `vectors/rows/` rows that runs published or a reader seeded, each with the rules of core 10.5 it breaks
- [`open/`](open): draft vectors for a question open for comment, one per reading; not rules, and no checker reads them
- [`checker/`](checker): the standard's own checker
- [`examples/`](examples): Steddle's example folders, one per level of core section 9, which both checkers pass; not part of the standard
- [`lean/`](lean): a small Lean 4 package that states a dated reference and its fault row in VLRS terms, with five rules of core 10.5 as decidable checks; a draft for comment, not part of the standard
- [`runs/`](runs): runs of VLRS on a register's law, and trial runs under no annex, which are not part of the standard

## Annexes

| | Register | Annex |
|---|---|---|
| Netherlands | Basiswettenbestand (BWB), published by KOOP | [Annex NL](annexes/nl.md) |

## Check it

Two checkers check VLRS, and either one is enough. Neither needs the other, and neither needs Steddle.

- The standard's own checker, `checker/run`, in this repository. It needs Python 3 and one package, `jsonschema`, which it installs into `checker/.venv` on its first run: one download, then it runs offline.
- `check law` in [Checkable CLI](https://github.com/checkablelaw/checkable-cli): one binary, no Python.

They were written apart, and they print the same lines on the vectors and on the Dutch run. If they disagree, open an issue: a disagreement is a bug in one of them or a gap in the text.

| What it checks | The standard's checker | Checkable CLI |
|---|---|---|
| The standard: its schemas, vectors and controls | `checker/run` | `check law .` |
| A run's folder | `checker/run runs/nl` | `check law runs/nl` |

Both exit 0 when everything passes, 1 when a file fails and 2 when they couldn't run. The check of the standard:

- validates every schema as JSON Schema 2020-12, and every vector against `vector.schema.json`;
- re-hashes every fingerprint and span from the publisher's bytes;
- checks that each `reference_span` cuts an `<extref>` that names the target;
- replays each resolution by the rules of core 6.5;
- turns the fault vectors into fault rows and validates them against `fault-row.schema.json`;
- tests each reference vector, each fault row it makes and each vector under `vectors/rows/` against the rules of core 10.5, where a vector of rows passes only if they break exactly the rules it lists;
- runs negative controls that must be refused.

The check of a run's folder reads `formalisation.json`, every fault row, every seeded control and every reference, each against its schema, offline. It checks a folder against the version the folder names, with that version's schemas from `releases/`, so a folder made under 0.1.0-beta.1 keeps passing as it did. From 0.1.0-beta.2 on, it also tests every row against the rules of core 10.5. A file that names another version than the folder's fails, as core 9 says. So does a missing file, and a `.jsonl` file the checker doesn't read. A folder without `formalisation.json` that holds anything but the checker's own cache files is refused with exit 2, as `check law` refuses it. A trial run's folder, such as `runs/eu`, `runs/it`, `runs/uk` or `runs/ch`, is one of those: with no annex it has no `formalisation.json`, so neither checker reads it.

`checker/test` runs the checker's own tests. With `CHECK` set to the path of Checkable CLI's `check`, it also compares the two checkers' output on the Dutch run, line for line.

### Runs

| Run | What it covers | Results | Read by | Check it |
|---|---|---|---|---|
| [`runs/nl/`](runs/nl/REPORT.md) | The 1 079 references that lean-dutch-law lists as dangling in Dutch law on 2026-12-09 | 796 resolved at another date, 137 dangling, 98 undetermined, 48 not cited | Every tag's words by Grok 4.7 and Claude Opus 5.5, each alone; 150 sampled results by both | `checker/run runs/nl` or `check law runs/nl` |
| [`runs/ca/`](runs/ca/REPORT.md) | Under no annex: the 149 references that lean-canadian-law counts as resolving only to a repealed section, and its 132 dangling references, in federal law of Canada, on 2026-12-11 | 95 resolved at another date, 101 dangling, 54 undetermined, 31 at act level, outside the core | Not reviewed | `checker/run runs/ca` or `check law runs/ca`, by schema only: no annex, no conformance level |
| [`runs/ca-on/`](runs/ca-on/REPORT.md) | Under no annex: the 369 rows of lean-ontario-law that cite from the Building Code Act, 1992, the Planning Act and the City of Toronto Act, 2006, and one dated reference in O. Reg. 163/24, in Ontario law, on 2026-12-19 | 14 dangling, 9 undetermined, 347 at act level, outside the core | Not reviewed | `checker/run runs/ca-on`, by schema only: no annex, no conformance level. Its rows name 0.1.0-beta.2, so the released `check` does not read it |
| [`runs/eu/`](runs/eu/REPORT.md) | A trial run under no annex: the 879 references between EU acts that eu-law-lean lists, on 2026-12-11 | 830 point at an act that had ended, 390 of them with no clause that carries the reference to an act in force; 49 undetermined | Not reviewed | Neither checker reads it. `src/README.md` says how to replay it |
| [`runs/it/`](runs/it/REPORT.md) | A trial run under no annex: the 682 references in Italian state law in force that dvns-law flags, on 2026-12-08 | 670 resolved at another date, 9 resolved, 2 dangling, 1 undetermined | Not reviewed | Neither checker reads it. `src/README.md` says how to replay it |
| [`runs/uk/`](runs/uk/REPORT.md) | A trial run under no annex, a pilot: the 11 reference faults that welsh-law-lean reports in the Acts and Measures of the Senedd, on 2026-12-09 | 6 resolved at another date, 5 dangling | Not reviewed | Neither checker reads it. `src/README.md` says how to replay it |
| [`runs/ch/`](runs/ch/REPORT.md) | A trial run under no annex: the 304 reference faults that lean-ch-law reports in Swiss federal law, read in German, on 2026-12-11 | 225 resolved at another date, 31 dangling, 48 undetermined | Not reviewed | Neither checker reads it. `src/README.md` says how to replay it |

A program computed every result from the register's identifiers, dates and bytes. The word checks and the result checks are reading. The Dutch report names each model that read. The EU, Italian and Swiss reports say under 'Who read' that AI models read and no person did, and name the model for the sessions whose model is recorded. The Canadian and Welsh reports mark which findings are reading and name no reader. Nothing in a run is proved, and a run claims no level of conformance. Its report says what it shows and what it does not.

### The publisher's bytes

`checker/cache/` holds the publisher's files the vectors cite: 32 documents and 16 manifests from repository.officiele-overheidspublicaties.nl, 64 MB, each named by its fingerprint or its regulation. They're in this repository so the vectors check offline, against the bytes their fingerprints name. They're the register's data, which its publisher makes available under [CC0 1.0](https://data.overheid.nl/dataset/basis-wetten-bestand).

To rebuild them, delete `checker/cache/` and run `checker/run`. For each file it lacks, it:

- fetches the file once, from the address the vector names;
- waits 0.6 seconds before each request;
- sends the User-Agent `vlrs-checker (+https://vlrs.org)`, or the value of `VLRS_USER_AGENT`.

A document whose bytes don't match its fingerprint fails the check. A manifest the publisher has since changed is reported as not checkable: the publisher serves only its current manifest (core 4.4). Pass another folder as the first argument to use a cache you already hold.

## Citing

'VLRS 0.1.0-beta.2, core and Annex NL, <https://vlrs.org/v/0.1.0-beta.2>'. A released version stays unchanged at its own address, as core section 13 sets out.

## Changelog

See [the changelog](CHANGELOG.md).

## Contributing

[CONTRIBUTING.md](CONTRIBUTING.md) says how to comment and propose a change, [SECURITY.md](SECURITY.md) how to report a vulnerability, [CONTRIBUTORS.md](CONTRIBUTORS.md) who has worked on it, and [GOVERNANCE.md](GOVERNANCE.md) who writes it and how versions change.

## Part of Checkable Law

[Checkable Law](https://checkablelaw.org) publishes open standards and tools for legal claims that anyone can check: each standard publishes its text and its test vectors, so anyone can run the check again.

Standards:

- [VCRS](https://vcrs.org): how a claimant register shows who stands behind a collective action. Source: [checkablelaw/vcrs](https://github.com/checkablelaw/vcrs).
- [VLRS](https://vlrs.org) (this repository): checkable citations of law, and references resolved against a date. Source: [checkablelaw/vlrs](https://github.com/checkablelaw/vlrs).
- [Seal](https://github.com/checkablelaw/seal): the fingerprint, canonical JSON and statement that VCRS and VLRS rest on.

Tools:

- [Checkable CLI](https://github.com/checkablelaw/checkable-cli): `check`, one binary that checks law against VLRS, registers against VCRS and seals against Seal.
- [VCRS for PHP](https://github.com/checkablelaw/vcrs-php): the PHP validator for VCRS.

## Licence

The text, the schemas and the test vectors are under the Creative Commons Attribution 4.0 International licence (CC BY 4.0). See [the licence](LICENSE.txt). The checker is code, under the Apache License 2.0, as [the checker's licence note](checker/LICENSE.md) and the NOTICE say. Each run's data carries its own licence: [the Dutch run's licence note](runs/nl/LICENSE.md) gives CC0 1.0 and lists which file is which, and so does [the EU trial run's](runs/eu/LICENSE.md). [The Italian trial run's](runs/it/LICENSE.md) gives CC BY 4.0, because its sources are under that licence. [The Welsh pilot's](runs/uk/LICENSE.md) gives CC0 1.0, with the register's notes it quotes under the Open Government Licence v3.0. [The Swiss trial run's](runs/ch/LICENSE.md) gives CC0 1.0 for its results, and the Apache License 2.0 for what it carries over from lean-ch-law. [The Canadian run's](runs/ca/LICENSE.md) gives CC0 1.0 for its rows, results and controls, with the words it quotes from federal law under the Open Government Licence of Canada. The publisher's files in `checker/cache/` are CC0 1.0.
