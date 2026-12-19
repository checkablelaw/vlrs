import VLRS.Rules
import VLRS.Json

/-!
# Examples

Made-up references in a made-up register (`example-register`, jurisdiction `xx`).
They show the shapes and the rules; they say nothing about any real law.
-/

namespace VLRS.Examples

/-- The source citation both references rest on. -/
def source : Citation where
  register := "example-register"
  jurisdiction := "xx"
  regulation := "EX-1"
  rendition := "EX-1@2015-01-01"
  unit := { kind := "article", number := "12", paragraph := some "2" }
  fingerprint := "sha256:50b9cb314f41cd241d9231a17fb58d2ff87f07f898cfbed307a278323ba5798a"
  span := { start := 1200, stop := 1830 }

/-- Article 4 of EX-2 was last printed on 30 June 2020; the source took its text on
1 January 2015, so the case is `ended_after_source`. -/
def atOtherDate : Reference where
  asOf := ⟨2026, 12, 1⟩
  asKnownOn := ⟨2026, 12, 10⟩
  source := source
  referenceSpan := some { start := 1402, stop := 1431 }
  targetRegulation := "EX-2"
  targetUnit := some { kind := "article", number := "4" }
  asserted := .register
  resolution :=
    { result := .atOtherDate .endedAfterSource
      sourceInForceFrom := some ⟨2015, 1, 1⟩
      coverageFrom := some ⟨2002, 1, 1⟩
      held := some { start := ⟨2015, 1, 1⟩, stop := some ⟨2020, 6, 30⟩ }
      targetLastRendition := some "EX-2@2018-01-01"
      targetEndedOn := some ⟨2020, 7, 1⟩ }
  caveats := [.noShownWindow "EX-1@2015-01-01"]

/-- No held rendition of EX-3 prints article 9 or marks it as ended. -/
def dangling : Reference where
  asOf := ⟨2026, 12, 1⟩
  asKnownOn := ⟨2026, 12, 10⟩
  source := source
  referenceSpan := some { start := 1500, stop := 1522 }
  targetRegulation := "EX-3"
  targetUnit := some { kind := "article", number := "9" }
  asserted := .register
  resolution :=
    { result := .dangling
      sourceInForceFrom := some ⟨2015, 1, 1⟩
      coverageFrom := some ⟨2010, 1, 1⟩ }

/-- A resolved reference is no fault and yields no row (10.3). -/
def resolved : Reference :=
  { dangling with resolution := { result := .resolved source } }

/-- The row of a reference that is a fault, checked when the row is built. -/
def rowOf (id : String) (x : Reference) (h : (x.toRow id).isSome := by decide) : FaultRow :=
  (x.toRow id).get h

def rowAtOtherDate : FaultRow := rowOf "xx-example-0001" atOtherDate
def rowDangling : FaultRow := rowOf "xx-example-0002" dangling

/-- The rows `lake exe vlrs-row` prints. -/
def rows : List FaultRow := [rowAtOtherDate, rowDangling]

example : (resolved.toRow "xx-example-0003").isNone := by decide

/-- The rows meet the rules. -/
theorem rowAtOtherDate_meets : rowAtOtherDate.MeetsRules := by decide
theorem rowDangling_meets : rowDangling.MeetsRules := by decide

/-- A row that breaks rules 2, 3 and 4: the target ended before S under
`ended_after_source`, the held window runs past the end, and W is after S with no
`retroactive_commencement`. -/
def rowBroken : FaultRow :=
  { rowAtOtherDate with
    id := "xx-example-0099"
    targetEndedOn := some ⟨2014, 6, 1⟩
    wordsInSourceFrom := some ⟨2016, 1, 1⟩ }

theorem rowBroken_rule2 : ¬ rowBroken.Rule2 := by decide
theorem rowBroken_rule3 : ¬ rowBroken.Rule3 := by decide
theorem rowBroken_rule4 : ¬ rowBroken.Rule4 := by decide
theorem rowBroken_fails : ¬ rowBroken.MeetsRules := by decide

/-- The exception of rule 4: W after S is fine where S is before the day of issue and W is
on or after it. -/
example : { rowAtOtherDate with
    wordsInSourceFrom := some ⟨2015, 3, 1⟩
    caveats := [.retroactiveCommencement ⟨2015, 1, 1⟩ ⟨2015, 2, 15⟩] }.Rule4 := by decide

end VLRS.Examples
