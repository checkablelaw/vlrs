import VLRS.Types

/-!
# Rules a row meets (core 10.5)

Rules 2, 3, 4, 7 and 11, each a decidable `Prop` over one fault row. A rule whose values a
row does not state does not apply to it: `Stated o p` holds where `o` is `none`. Where 10.5
says a row states a value, the rule asks for `some`.
-/

namespace VLRS

/-- `p` holds of the value, where one is stated. -/
def Stated (o : Option α) (p : α → Prop) : Prop :=
  match o with
  | none => True
  | some a => p a

instance {p : α → Prop} [DecidablePred p] : (o : Option α) → Decidable (Stated o p)
  | none => isTrue trivial
  | some a => inferInstanceAs (Decidable (p a))

/-- A value is stated and `p` holds of it. -/
def Has (o : Option α) (p : α → Prop) : Prop :=
  match o with
  | none => False
  | some a => p a

instance {p : α → Prop} [DecidablePred p] : (o : Option α) → Decidable (Has o p)
  | none => isFalse id
  | some a => inferInstanceAs (Decidable (p a))

namespace FaultRow

def hasNotCommenced (r : FaultRow) : Bool :=
  r.caveats.any (·.kind == .notCommenced)

/-- The `issued_on` of every `retroactive_commencement` for S that is after S (rule 4). -/
def issuedAfter (r : FaultRow) (s : Day) : List Day :=
  r.caveats.filterMap fun c => match c.commencement with
    | some (f, i) => if f = s ∧ s < i then some i else none
    | none => none

/-- Every date column of 10.2 the row states, and `as_of`: the set of `DATE_COLUMNS` in
`checker/check.py`. -/
def dates (r : FaultRow) : List Day :=
  [some r.asOf, some r.asKnownOn, r.sourceInForceFrom, r.wordsInSourceFrom,
   r.sourceCoverageFrom, r.sourceRegulationDated, r.targetRegulationDated, r.targetEndedOn,
   r.targetTextInForceFrom, r.heldFrom, r.heldUntil, r.coverageFrom].filterMap _root_.id

/-- The case `c`, on the start day `x`, fits the end `e` (rule 2). Under the first three
cases the end is stated; where `x` is stated too, the comparison holds. -/
def EndFits (c : Option Case) (x e : Option Day) : Prop :=
  (c = some .endedAfterSource → Has e fun e => Stated x fun s => s < e) ∧
  (c = some .endedOnSourceDate → Has e fun e => Stated x fun s => e = s) ∧
  (c = some .endedBeforeSource → Has e fun e => Stated x fun s => e < s)

instance (c : Option Case) (x e : Option Day) : Decidable (EndFits c x e) := by
  unfold EndFits; infer_instance

/-- Rule 2: the case follows from S and the end, and the case on W, one of the first three,
from W and the end. In a resolution at another date the end is on or before D. -/
def Rule2 (r : FaultRow) : Prop :=
  EndFits r.case r.sourceInForceFrom r.targetEndedOn ∧
  EndFits r.resolutionCaseAtWords r.wordsInSourceFrom r.targetEndedOn ∧
  r.resolutionCaseAtWords ≠ some .printedAfterSource ∧
  r.resolutionCaseAtWords ≠ some .endedBeforeCoverage ∧
  (r.case.isSome → Stated r.targetEndedOn fun e => e ≤ r.asOf)

/-- Rule 3: under `ended_after_source`, `held_from` is S, and `held_until` is on or after S
and before the end. A row that states no held window meets it, as 10.5 says. A dangling
row, and the other cases with an end, state no held window. -/
def Rule3 (r : FaultRow) : Prop :=
  (r.case = some .endedAfterSource →
    (Stated r.heldFrom fun f => Stated r.sourceInForceFrom fun s => f = s) ∧
    Stated r.heldUntil fun u =>
      (Stated r.sourceInForceFrom fun s => s ≤ u) ∧ (Stated r.targetEndedOn fun e => u < e)) ∧
  ((r.resolution = .dangling ∨ r.case = some .endedOnSourceDate ∨
      r.case = some .endedBeforeSource ∨ r.case = some .endedBeforeCoverage) →
    r.heldFrom = none ∧ r.heldUntil = none)

/-- Rule 4: S and W are not after D, and W is not after S unless the text commenced
before it was issued; then W is on or after the day of issue. -/
def Rule4 (r : FaultRow) : Prop :=
  (r.hasNotCommenced = false → Stated r.sourceInForceFrom fun s => s ≤ r.asOf) ∧
  (Stated r.wordsInSourceFrom fun w => w ≤ r.asOf) ∧
  (Stated r.wordsInSourceFrom fun w => Stated r.sourceInForceFrom fun s =>
    (r.issuedAfter s = [] → w ≤ s) ∧ ∀ i ∈ r.issuedAfter s, i ≤ w)

/-- Rule 7: no date the row states is before 1 January 1200. -/
def Rule7 (r : FaultRow) : Prop :=
  ∀ d ∈ r.dates, Day.mk 1200 1 1 ≤ d

/-- Rule 11: a row whose basis is `reading`, or whose `asserted` is `reader`, says who read. -/
def Rule11 (r : FaultRow) : Prop :=
  (r.basis = .reading ∨ r.asserted = .reader) → r.readBy.isSome

/-- Not a rule of 10.5: every date the row states, and the day in `read_by`, is a real day,
as the schemas need. -/
def DaysReal (r : FaultRow) : Prop :=
  ∀ d ∈ r.dates ++ (r.readBy.bind (·.on)).toList, d.Valid

instance (r : FaultRow) : Decidable r.Rule2 := by unfold Rule2; infer_instance
instance (r : FaultRow) : Decidable r.Rule3 := by unfold Rule3; infer_instance
instance (r : FaultRow) : Decidable r.Rule4 := by unfold Rule4; infer_instance
instance (r : FaultRow) : Decidable r.Rule7 := by unfold Rule7; infer_instance
instance (r : FaultRow) : Decidable r.Rule11 := by unfold Rule11; infer_instance
instance (r : FaultRow) : Decidable r.DaysReal := by unfold DaysReal; infer_instance

/-- The rules stated here, together. -/
def MeetsRules (r : FaultRow) : Prop :=
  r.DaysReal ∧ r.Rule2 ∧ r.Rule3 ∧ r.Rule4 ∧ r.Rule7 ∧ r.Rule11

instance (r : FaultRow) : Decidable r.MeetsRules := by unfold MeetsRules; infer_instance

end FaultRow

end VLRS
