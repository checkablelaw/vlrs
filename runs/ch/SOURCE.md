# Source: lean-ch-law

`swissspidy/lean-ch-law`, <https://github.com/swissspidy/lean-ch-law>, Apache-2.0 (its `LICENSE`). The run read it and didn't change or run it.

- The run read commit `1891a1c3f0ce0a71ee5aaf1029f02d84462d35bf`, head of `main` on 11 December 2026, 20:52 UTC by `git ls-remote`. Its tarball came from codeload.github.com with GET only (sha256 `fa4bb93c84870fcc232bd4c0e2042274c25c7fa8064dfec52f39f72d273a8030`), unpacked read-only.
- The pilot read the earlier head, commit `e852623d667b84da550221ce950f7663da3ec2a5`, fetched the same way at 15:05 UTC (sha256 `ef5094150cdc3d2cf6d64188a9047ae0a4af1c17a70296f814bcd5bd5ee0c95a`).
- For `their_id` only, the run read `results/faults.csv` at commit `dd69f8a0a01aa869ec7308782bd686bb6fdb2f80` (12 December 2026), from a read-only clone of GitHub's repository (sha256 of the file `2e0dbc4420e44de04f370ae6d53f32c43aacd0b9b29f2a0e780b2827676b4a5a`).

## What it reports

It audits 2 129 of 2 130 Swiss federal acts from Fedlex's SPARQL metadata and Akoma Ntoso XML in German, French and Italian, on a Fedlex snapshot of 11 December 2026 (README, 'Verified cases'). Its findings are in `results/faults.csv`, one row per finding, with the columns `review, significance, review_note, family, kind, basis, sr, dst_sr, abbr, art_eid, site, fedlex_url, detail, quote, rechecked`.

The file has 690 rows. 304 are in the family `reference`: 194 `refToInactive` and 110 `danglingRef`. The survey counted 303. By its verdict, 211 are confirmed, 48 known, 33 not an error and 12 false positives; 25 are rated substantive.

## What changed since the pilot's commit

Between the two commits the file lost 8 rows, all of the editorial kind `labelMarkupDefect`, which its pull request 41 says Fedlex fixed. The 304 reference rows are the same at both commits, in the same order, with every column the same. Pull request 40 changed which acts count as repealed and pull request 41 moved the snapshot from 8 to 11 December; neither changed a reference row. Pull request 42, open on 11 December, adds a new kind for acts cited by date; this run reads none of it. Mechanical.

## The rows

The `detail` column states the target in four shapes:

- `subdivision '2/a' does not exist in SR 142.513 Art. 5`, a paragraph or letter that isn't there;
- `-> SR 172.220.111.3 Art. 33und34, which is repealed`, an article marked repealed;
- `... does not exist in SR N`, an article that isn't there;
- `Inline footnote cites SR N, which is officially repealed in Fedlex`, a whole act.

Its README says an AI assistant did every review, not a lawyer, and gives each row a verdict in `review`: `confirmed`, `known`, `not_an_error` or `false_positive`.

## Extraction into `input.csv`

`src/run.py` keeps the 304 reference rows in the file's order as `ch-lcl-001` to `ch-lcl-304`, with their row number as `their_row`, and their verdict, significance and note. Mechanical.

In `results/`, `their_id` is lean-ch-law's stable id for the finding, by `finding_id` in its `tools/export_results.py` (commit `582bc8a`): the first 12 hex digits of the SHA-256 of `reference`, kind, SR, site and detail, joined by U+001F. It's kept only where `results/faults.csv` at `dd69f8a` lists the id, in 302 rows; rows 045 and 057 have none. Mechanical.

The pilot, in `pilot/`, drew 60 of the same 304 with `random.Random(20261211).sample(range(304), 60)`, sorted, as `ch-lcl-01` to `ch-lcl-60`: 33 `refToInactive` and 27 `danglingRef`; by their verdict, 46 confirmed, 7 known, 5 not an error and 2 false positives.

## Two more Swiss lists, read and not used

Both are MIT ('Copyright (c) 2026 lean-swiss-law contributors'), which GitHub reports as `NOASSERTION`. The run read their licence, their file list and the first 2 KB of one results file each, on 11 December 2026, 15:16 UTC, and ran nothing on them.

- `johnb8005/lean-swiss-law`, tree `7e4ed5b97739d59c21a83ffd03b03b24d14c8549`. `results/faults-cites.csv` (738 711 bytes) has the columns `lang, sr, eli, version, site, cited_article, class, context`. A row names the citing act by SR number and ELI, the version as a date (`20160721`), the site (`body:1`), the cited article and a class such as `international-beyondRange`. It names no target act beside the citing one.
- `jessems/lean-swiss-law`, tree `4a90f959106a69e9a1cebd9beb8e156c5c239f6b`. `results/anomalies.csv` (2 248 665 bytes) has the columns `actid, sr, lang, source, type, eid, detail`, with types such as `ref_without_target`. It also covers cantonal law under `results/cantons/`.
