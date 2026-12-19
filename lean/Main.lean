import VLRS

/-- Prints the example fault rows as JSON Lines. -/
def main : IO Unit :=
  for r in VLRS.Examples.rows do
    IO.println r.toJson.render
