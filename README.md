<img src=".github/assets/header.webp" width="840" alt="VLRS">

# VLRS

The Verified Legal Reference Standard: how a text of law is cited so that anyone can check the citation, and how a reference between provisions is resolved against a date.

Drafted by [Steddle](https://steddle.com). VLRS is a draft for consultation and not legal advice. Read it at [checkablelaw.org/standards/vlrs](https://checkablelaw.org/standards/vlrs).

The latest release is 0.1.0-beta.1. This folder holds 0.1.0-beta.2, which is open for comment and changes until it is released. [The versions page](https://checkablelaw.org/standards/vlrs/versions) lists every release at its own address. Cite a released version, in the form [Citing](#citing) shows.

VLRS covers the source of a text, its provenance and the references between provisions. It says nothing about what a provision means, which text governs a case, or anything a court decides. When a program checks a citation, a pass shows that the cited bytes match the citation's fingerprints, and nothing more. 'Verified' never means that the law or its meaning is proved, as [core section 3](core.md#3-terms) says.

## What it asks

- **Two dates.** Every answer names two days: the day whose text in force is asked for (`as_of`), most often the day of the conduct, and the day whose view of the register counts (`as_known_on`). A text with retroactive effect applies on days when the register showed another text.
- **A citation to the byte.** A citation names the regulation, the rendition, the unit, the SHA-256 of the document as the publisher served it, and the byte span of the unit. The hash is written as [SEAL](https://github.com/checkablelaw/seal), the Standard for Evidence Anchoring and Linking, writes a fingerprint. Anyone fetches the document, hashes it and cuts the span, without trusting whoever made the citation.
- **A reference with a window.** A reference at a moment has one of four results: resolved, undetermined, dangling or resolved at another date. Dangling means neither printed nor marked as ended on any day the implementation holds, with that coverage stated. A result at another date is one of five cases, kept apart:
  - ended after the source took its text;
  - ended on the very day it took it;
  - ended before it;
  - printed only after it;
  - ended before coverage starts, known only from the register's marker.
- **Caveats that travel.** A closed list of limits each answer carries. Dropping one overstates the answer.

## Check it

The repository holds its own checker. It needs Python 3 and installs one package, `jsonschema`, on its first run:

```sh
git clone --depth 1 https://github.com/checkablelaw/vlrs
cd vlrs
checker/run examples/level-1
```

The last line of the output is the total:

```text
3 row(s), 13 check(s), 0 failure(s)
```

For a run's folder like this one, the check reads the format of each row and the rules between them. It doesn't compare the rows with the publisher's files. [What a check proves](https://checkablelaw.org/docs/what-a-check-proves) sets out the limits.

[Checking a citation](https://checkablelaw.org/docs/checking-a-citation) shows how to check one against the publisher's bytes with Checkable CLI, a second checker written apart from this one. Release 0.1.0 of Checkable CLI supports VLRS 0.1.0-beta.1, not the draft in this folder. [The checker's own README](checker/README.md) holds the details of `checker/run`.

## Annexes

| | Register | Annex |
|---|---|---|
| Netherlands | Basiswettenbestand (BWB), published by KOOP | [Annex NL](annexes/nl.md) |

## Citing

'VLRS 0.1.0-beta.1, core and Annex NL, <https://checkablelaw.org/standards/vlrs/v/0.1.0-beta.1>'. A released version stays unchanged at its own address, as core section 13 sets out.

## Contents

- [`core.md`](core.md), [`annexes/`](annexes): the text
- [`schema/`](schema), [`vectors/`](vectors): the JSON Schemas, and test cases with the answer each must give
- [`checker/`](checker): the standard's checker, with the publisher's files the vectors cite
- [`examples/`](examples), [`runs/`](runs), [`lean/`](lean), [`open/`](open): examples, applied runs, a Lean 4 package and open questions. None of them is part of the standard
- [`releases/`](releases): each released version, unchanged
- [`CHANGELOG.md`](CHANGELOG.md): what changed per version

## Contributing

[The contributing guide](CONTRIBUTING.md) says how to comment and propose a change, and [the governance](GOVERNANCE.md) who writes the text and how versions change. [CONTRIBUTORS.md](CONTRIBUTORS.md) names who has worked on it and the works it builds on, such as Lexifina's draft of shared standards for formal law.

## Security

Report a vulnerability privately, as [the security policy](SECURITY.md) says.

## Licence

The text, the schemas and the test vectors are under CC BY 4.0. See [the licence](LICENSE.txt). The checker is under [the Apache License 2.0](checker/LICENSE.md), and the publisher's files in `checker/cache/` are CC0 1.0. Our commands in the code blocks of this README and of the reports and READMEs under `runs/` are also available under the Apache License 2.0. Each run carries its own licence, in the `LICENSE.md` of its folder under [`runs/`](runs). [The notice](NOTICE) lists what comes from elsewhere. [A separate notice](.github/assets/NOTICE.md) covers the names in `.github/assets`.

## Part of Checkable Law

Checkable CLI checks law against VLRS, and SEAL defines the fingerprints it uses:

<a href="https://github.com/checkablelaw/cli"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/wordmark-cli-dark.png"><img src=".github/assets/wordmark-cli-light.png" height="50" alt="Checkable CLI"></picture></a>
<a href="https://github.com/checkablelaw/seal"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/wordmark-seal-dark.png"><img src=".github/assets/wordmark-seal-light.png" height="50" alt="SEAL"></picture></a>

[Read the guides](https://checkablelaw.org/docs) or see [all standards and tools](https://github.com/checkablelaw).
