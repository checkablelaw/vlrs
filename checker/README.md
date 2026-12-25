# The standard's checker

`checker/run` checks the standard itself or a run's folder. It needs Python 3 and one package, `jsonschema`, which it installs into `checker/.venv` on its first run: one download, then it runs offline. Run every command on this page from the repository's root.

| What it checks | The standard's checker | Checkable CLI |
|---|---|---|
| The standard: its schemas, vectors and controls | `checker/run` | `check law .` |
| A run's folder | `checker/run runs/nl` | `check law runs/nl` |

Release 0.1.0 of Checkable CLI can't check this draft; its `main` can. Both exit 0 when everything passes, 1 when a file fails and 2 when they couldn't run. The check of the standard:

- validates every schema as JSON Schema 2020-12, and every vector against `vector.schema.json`;
- re-hashes every fingerprint and span from the publisher's bytes;
- checks that each `reference_span` cuts an `<extref>` that names the target;
- replays each resolution by the rules of core 6.5;
- turns the fault vectors into fault rows and validates them against `fault-row.schema.json`;
- tests each reference vector, each fault row it makes and each vector under `vectors/rows/` against the rules of core 10.5, where a vector of rows passes only if they break exactly the rules it lists;
- runs negative controls that must be refused.

The check of a run's folder reads `formalisation.json`, every fault row, every seeded control and every reference, each against its schema, offline. It checks a folder against the version the folder names, with that version's schemas from `releases/`, so a folder made under 0.1.0-beta.1 keeps passing as it did. From 0.1.0-beta.2 on, it also tests every row against the rules of core 10.5. A file that names another version than the folder's fails, as core 9 says. So does a missing file, and a `.jsonl` file the checker doesn't read. A folder without `formalisation.json` that holds anything but the checker's own cache files is refused with exit 2, as `check law` refuses it. A trial run's folder, such as `runs/eu`, `runs/it`, `runs/uk` or `runs/ch`, is one of those: with no annex it has no `formalisation.json`, so neither checker reads it.

`checker/test` runs the checker's own tests. With `CHECK` set to the path of Checkable CLI's `check`, it also compares the two checkers' output on the Dutch run, line for line.

## The publisher's bytes

`checker/cache/` holds the publisher's files the vectors cite: 32 documents and 16 manifests from repository.officiele-overheidspublicaties.nl, 64 MB, each named by its fingerprint or its regulation. They're in this repository so the vectors check offline, against the bytes their fingerprints name. They're the register's data, which its publisher makes available under [CC0 1.0](https://data.overheid.nl/dataset/basis-wetten-bestand).

To rebuild them, delete `checker/cache/` and run `checker/run`. For each file it lacks, it:

- fetches the file once, from the address the vector names;
- waits 0.6 seconds before each request;
- sends the User-Agent `vlrs-checker (+https://checkablelaw.org/standards/vlrs)`, or the value of `VLRS_USER_AGENT`.

A document whose bytes don't match its fingerprint fails the check. A manifest the publisher has since changed is reported as not checkable: the publisher serves only its current manifest (core 4.4). Pass another folder as the first argument to use a cache you already hold.
