# Governance

## Who writes VLRS

[Steddle Group B.V.](https://steddle.com/), Amsterdam, drafts and maintains the Verified Legal Reference Standard (VLRS). Mischa Sigtermans drafted the core and the Dutch annex. Steddle runs [Bron](https://bron.steddle.com/), a service that looks up Dutch and EU law by date, so it has an interest in VLRS. That interest is stated here and on every published version. [BRON.md](BRON.md) lists two ways in which Bron's answers differ from VLRS, each with the day it was seen.

## What Steddle never does under VLRS

- Certify a project, or state that a project meets a level. The project claims the level, and anyone can check it by running the public check (core, section 9).
- Make conformance depend on Steddle. The text, the schemas and the test vectors are free to use, and every check runs on the publisher's own files, without any Steddle product.

## How the text is held to the register

- The core states no rule of law. It sets what an implementation must do to claim a level.
- Every statement an annex makes about a register cites the publisher's own documentation, with its address and the day it was read. A statement found only in the register's files says so.
- An annex may tighten the core and never loosens it.

## Changes and versions

- Versions follow Semantic Versioning, `MAJOR.MINOR.PATCH`. Before 1.0, a change to a result, a caveat or a level raises the minor, and an editorial correction the patch. A pre-release such as `0.1.0-beta.1` is a draft for review.
- A result names the exact version it was produced under.
- Each released version is published at an address of its own and never changes.
- [The changelog](CHANGELOG.md) records what changed in each version.

## Contributors

[The contributors](CONTRIBUTORS.md) lists each person and organisation who has worked on VLRS: their name, what they did and who they are with. The maintainers add a name once a contribution of theirs is merged, and only with their own yes. The works VLRS builds on are cited there as sources, and their authors are not contributors.

## The review panel

The aim is a review panel that approves changes to the text, on which no implementer, Steddle included, holds a majority. Until it is seated, Steddle publishes each change for comment before a release.
