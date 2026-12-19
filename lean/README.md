# VLRS for Lean

A small Lean 4 package that states a dated reference in VLRS terms. It is ours. It is a draft for comment. It is not part of the standard, and it is not LawLib.

A Lean law project can prove that a reference resolves. This package gives it types to write that reference down with the two dates `as_of` (D) and `as_known_on` (K), a source citation with a fingerprint and a span, one of the four results of core 6.5, and the caveats of 7.2. It turns a fault into a row of 10.2 and states five rules of 10.5 over that row. It needs only Lean core, so it builds in seconds.

## What it holds

- `VLRS.Day`: a calendar day, with `Day.Valid`, a decidable check that it is a real day.
- `VLRS.Types`:
  - `Citation`: the fields of 5.1 that a fault row carries. These are register, jurisdiction, regulation, rendition, unit (kind, number, optional paragraph), fingerprint and span. It does not hold the rest of `citation.schema.json`: no `as_of` or `as_known_on` on the citation, no in-force or shown window, no publisher address or hash, no caveats, no fingerprint of the span, no unit position. Nothing checks the fingerprint or the span.
  - `Resolution`: the four results, the five cases, the nine reasons a result is undetermined, S, W, the case on W, C, the held window, `target_ended_on` and the other dates of 6.3.
  - `Reference`: D and K, the source citation, the target, `asserted`, `basis` and `read_by`.
  - `Caveat`: the closed list of 7.2, each with the fields the list names.
  - `FaultRow`: the columns listed below.
- `VLRS.Rules`: rules 2, 3, 4, 7 and 11 of core 10.5 as decidable propositions over a row, and `MeetsRules` for all of them together with a check that every day is real.
- `VLRS.Json`: `FaultRow.toJson`, with the column names of 10.2 and `schema/fault-row.schema.json`. The writer keeps keys in the order of 10.2. `Lean.Json`'s `mkObj` stores them sorted by key, so this package does not use it.
- `VLRS.Examples`: made-up rows. Three are proved to meet the rules. Others are proved to break one rule each.

`lake exe vlrs-row` prints the three good rows as JSON Lines, ready for `results/faults.jsonl`. `lake exe vlrs-row --broken` prints the rows that break a rule.

The proofs in `VLRS.Examples` depend on no axioms at all; `#print axioms` says so for each.

## The columns of a row

`FaultRow.toJson` writes `id`, `family`, `kind` and `basis` and these columns of 10.2: `as_of`, `as_known_on`, `register`, `jurisdiction`, `source_regulation`, `source_rendition`, `source_unit`, `source_fingerprint`, `source_span_start`, `source_span_end`, `reference_span_start`, `reference_span_end`, `source_in_force_from`, `source_coverage_from`, `words_in_source_from`, `resolution_case_at_words`, `source_regulation_dated`, `target_regulation_dated`, `target_regulation`, `target_unit`, `target_last_rendition`, `target_ended_on`, `target_marker_rendition`, `coverage_from`, `target_text_in_force_from`, `resolution`, `resolution_case`, `held_from`, `held_until`, `asserted`, `read_by`, `caveats` and `standard`.

It lacks `undetermined_because`, `broken_by`, `broken_by_basis`, `tag_number_in_words` and `reads`. A resolved or undetermined reference is no fault, so `Reference.toRow` gives `none` for it (10.3), and a row never needs `undetermined_because`.

A unit is written as its kind and number, such as `article 12`, as `checker/check.py` writes it. The paragraph is left out there too.

## Add it to your project

In `lakefile.toml`:

    [[require]]
    name = "VLRS"
    git = "https://github.com/checkablelaw/vlrs"
    rev = "main"
    subDir = "lean"

Then run `lake update VLRS`. Pin `rev` to a full commit hash for a build you can repeat; Lake doesn't fetch a short one.

Lake builds VLRS from source with your project's toolchain. Use the Lean version in `lean/lean-toolchain`: it is the only one this package is tested on. Another version may build it, or may not. The package does not set Lake's `fixedToolchain`, because nothing in it needs one exact version.

## Usage

    import VLRS
    open VLRS

    def ref : Reference :=
      { asOf := ⟨2026, 12, 1⟩, asKnownOn := ⟨2026, 12, 10⟩
        source := Examples.source, targetRegulation := "EX-3", asserted := .register
        resolution := { result := .dangling, sourceInForceFrom := some ⟨2015, 1, 1⟩
                        coverageFrom := some ⟨2010, 1, 1⟩ } }

    def row : FaultRow := Examples.rowOf "my-0001" ref
    theorem row_ok : row.MeetsRules := by decide
    #eval IO.println row.toJson.render

## What it leaves out

- It does not resolve a reference. It states the result a project computed or proved.
- It does not check a fingerprint or a span against the publisher's bytes. Run the check of core 5.4 for that.
- Rules 1, 5, 6, 8, 9 and 10 of 10.5 are not stated here. `checker/check.py` tests all of them.
- The basis of a row is `mechanical` or `reading`, never `proved`. VLRS never yields it (8.1). A proof you build over these rows keeps its own basis.

## Build

    cd lean
    lake build
    lake exe vlrs-row
