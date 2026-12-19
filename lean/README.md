# VLRS for Lean

A small Lean 4 package that states a dated reference in VLRS terms. It is ours. It is a draft for comment. It is not part of the standard, and it is not LawLib.

A Lean law project can prove that a reference resolves. This package adds what VLRS asks of the answer: the two dates `as_of` (D) and `as_known_on` (K), the source citation pinned by fingerprint and span, a resolution with one of the four results of core 6.5, the caveats of 7.2, and the fault row of 10.2. It needs only Lean core, so it builds in seconds.

## What it holds

- `VLRS.Day`: a calendar day, with `Day.Valid`, a decidable check that it is a real day.
- `VLRS.Types`: `Citation` (5.1), `Resolution` with its four results, five cases, held window and `target_ended_on` (6.5), `Reference` with D and K (6.1), `Caveat` as the closed list of 7.2, and `FaultRow` with the columns of 10.2 that these fill.
- `VLRS.Rules`: rules 2, 3, 4 and 7 of core 10.5 as decidable propositions over a row, and `MeetsRules` for all of them.
- `VLRS.Json`: `FaultRow.toJson`, with the column names of 10.2 and `schema/fault-row.schema.json`.
- `VLRS.Examples`: made-up rows, one proved to meet the rules and one proved to break them.

`lake exe vlrs-row` prints the example rows as JSON Lines, ready for `results/faults.jsonl`.

## Add it to your project

In `lakefile.toml`:

    [[require]]
    name = "VLRS"
    git = "https://github.com/checkablelaw/vlrs"
    rev = "main"
    subDir = "lean"

Use the Lean version in `lean/lean-toolchain`, then run `lake update VLRS`. Pin `rev` to a full commit hash for a build you can repeat; Lake doesn't fetch a short one.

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

A resolved or undetermined reference is no fault, so `Reference.toRow` gives `none` for it (10.3).

## What it leaves out

- It does not resolve a reference. It states the result a project computed or proved.
- It does not check a fingerprint against the publisher's bytes. Run the check of core 5.4 for that.
- Rules 1, 5, 6, 8, 9, 10 and 11 of 10.5 are not stated here. `checker/check.py` tests all of them.
- `read_by`, `reads`, `broken_by` and a few other columns are not in `FaultRow` yet. A row whose basis is `reading` needs `read_by`, so state it yourself.
- The basis of a row is never `proved`. VLRS never yields it (8.1). A proof you build over these rows keeps its own basis.

## Build

    cd lean
    lake build
    lake exe vlrs-row
