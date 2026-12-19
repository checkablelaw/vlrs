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

/-- A reader (a model) found a reference to article 7 of EX-4, which was last printed on
31 December 2012, before S. On W, in 2010, it was still printed. -/
def readerFound : Reference where
  asOf := ⟨2026, 12, 1⟩
  asKnownOn := ⟨2026, 12, 10⟩
  source := source
  targetRegulation := "EX-4"
  targetUnit := some { kind := "article", number := "7" }
  asserted := .reader
  basis := .reading
  readBy := some { kind := .model, name := "example-model 1", on := some ⟨2026, 12, 9⟩ }
  resolution :=
    { result := .atOtherDate .endedBeforeSource
      sourceInForceFrom := some ⟨2015, 1, 1⟩
      sourceCoverageFrom := some ⟨2005, 1, 1⟩
      wordsInSourceFrom := some ⟨2010, 3, 1⟩
      caseAtWords := some .endedAfterSource
      sourceRegulationDated := some ⟨2009, 6, 1⟩
      targetRegulationDated := some ⟨2001, 1, 1⟩
      coverageFrom := some ⟨2002, 1, 1⟩
      targetLastRendition := some "EX-4@2008-01-01"
      targetEndedOn := some ⟨2013, 1, 1⟩ }
  caveats := [.foundInWords "example-model 1"]

/-- A resolved reference is no fault and yields no row (10.3). -/
def resolved : Reference :=
  { dangling with resolution := { result := .resolved source } }

/-- The row of a reference that is a fault, checked when the row is built. -/
def rowOf (id : String) (x : Reference) (h : (x.toRow id).isSome := by decide) : FaultRow :=
  (x.toRow id).get h

def rowAtOtherDate : FaultRow := rowOf "xx-example-0001" atOtherDate
def rowDangling : FaultRow := rowOf "xx-example-0002" dangling
def rowReader : FaultRow := rowOf "xx-example-0003" readerFound

/-- The rows `lake exe vlrs-row` prints. -/
def rows : List FaultRow := [rowAtOtherDate, rowDangling, rowReader]

example : (resolved.toRow "xx-example-0004").isNone := by decide

/-- The rows meet the rules. -/
theorem rowAtOtherDate_meets : rowAtOtherDate.MeetsRules := by decide
theorem rowDangling_meets : rowDangling.MeetsRules := by decide
theorem rowReader_meets : rowReader.MeetsRules := by decide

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

/-- Rows that each break one rule and meet the others. -/
def rowNoEnd : FaultRow := { rowAtOtherDate with id := "xx-example-0096", targetEndedOn := none }
def rowHeldLate : FaultRow :=
  { rowAtOtherDate with id := "xx-example-0097", heldFrom := some ⟨2015, 2, 1⟩ }
def rowPlaceholder : FaultRow :=
  { rowAtOtherDate with id := "xx-example-0098", sourceCoverageFrom := some ⟨1001, 1, 1⟩ }
def rowUnread : FaultRow := { rowReader with id := "xx-example-0095", readBy := none }

theorem rowNoEnd_rule2 : ¬ rowNoEnd.Rule2 := by decide
theorem rowNoEnd_rest : rowNoEnd.DaysReal ∧ rowNoEnd.Rule3 ∧ rowNoEnd.Rule4 ∧ rowNoEnd.Rule7 ∧
    rowNoEnd.Rule11 := by decide
theorem rowHeldLate_rule3 : ¬ rowHeldLate.Rule3 := by decide
theorem rowHeldLate_rest : rowHeldLate.DaysReal ∧ rowHeldLate.Rule2 ∧ rowHeldLate.Rule4 ∧
    rowHeldLate.Rule7 ∧ rowHeldLate.Rule11 := by decide

/-- A row that states no held window meets rule 3: 10.5 applies a rule only to the values a
row states. -/
theorem noHeld_meets :
    { rowAtOtherDate with heldFrom := none, heldUntil := none }.MeetsRules := by decide
theorem rowPlaceholder_rule7 : ¬ rowPlaceholder.Rule7 := by decide
theorem rowPlaceholder_rest : rowPlaceholder.DaysReal ∧ rowPlaceholder.Rule2 ∧
    rowPlaceholder.Rule3 ∧ rowPlaceholder.Rule4 ∧ rowPlaceholder.Rule11 := by decide
theorem rowUnread_rule11 : ¬ rowUnread.Rule11 := by decide
theorem rowUnread_rest : rowUnread.DaysReal ∧ rowUnread.Rule2 ∧ rowUnread.Rule3 ∧
    rowUnread.Rule4 ∧ rowUnread.Rule7 := by decide

/-- The case on W is one of the first three. -/
theorem caseAtWords_three :
    ¬ { rowReader with resolutionCaseAtWords := some .printedAfterSource }.Rule2 := by decide

/-- The rows that break a rule, for checking against `checker/check.py`. -/
def brokenRows : List FaultRow := [rowBroken, rowNoEnd, rowHeldLate, rowPlaceholder, rowUnread]

/-- The exception of rule 4: W after S is fine where S is before the day of issue and W is
on or after it. -/
theorem retroactive_rule4 : { rowAtOtherDate with
    wordsInSourceFrom := some ⟨2015, 3, 1⟩
    caveats := [.retroactiveCommencement ⟨2015, 1, 1⟩ ⟨2015, 2, 15⟩] }.Rule4 := by decide

end VLRS.Examples
