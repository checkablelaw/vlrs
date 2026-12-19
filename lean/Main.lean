import VLRS

/-- Prints the example fault rows as JSON Lines; with `--broken`, the rows that break a rule. -/
def main (args : List String) : IO Unit :=
  let rows := if args == ["--broken"] then VLRS.Examples.brokenRows else VLRS.Examples.rows
  for r in rows do
    IO.println r.toJson.render
