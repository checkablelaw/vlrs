import VLRS.Types

/-!
# Rules a row meets (core 10.5)

Rules 2, 3, 4 and 7, each a decidable `Prop` over one fault row. A rule whose values a
row does not state does not apply to it: `Stated o p` holds where `o` is `none`.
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

namespace FaultRow

def hasNotCommenced (r : FaultRow) : Bool :=
  r.caveats.any fun | .notCommenced _ => true | _ => false

/-- The `issued_on` of every `retroactive_commencement` for S that is after S (rule 4). -/
def issuedAfter (r : FaultRow) (s : Day) : List Day :=
  r.caveats.filterMap fun
    | .retroactiveCommencement f i => if f = s ∧ s < i then some i else none
    | _ => none

/-- Every date column of 10.2 the row states, and `as_of`. -/
def dates (r : FaultRow) : List Day :=
  [some r.asOf, some r.asKnownOn, r.sourceInForceFrom, r.wordsInSourceFrom, r.targetEndedOn,
   r.coverageFrom, r.heldFrom, r.heldUntil].filterMap _root_.id

/-- The case `c`, on the start day `x`, fits the end `e` (rule 2). -/
def EndFits (c : Option Case) (x e : Option Day) : Prop :=
  (c = some .endedAfterSource → e.isSome ∧ Stated x fun s => Stated e fun e => s < e) ∧
  (c = some .endedOnSourceDate → e.isSome ∧ Stated x fun s => Stated e fun e => e = s) ∧
  (c = some .endedBeforeSource → e.isSome ∧ Stated x fun s => Stated e fun e => e < s)

instance (c : Option Case) (x e : Option Day) : Decidable (EndFits c x e) := by
  unfold EndFits; infer_instance

/-- Rule 2: the case follows from S and the end, and so does the case on W.
In a resolution at another date the end is on or before D. -/
def Rule2 (r : FaultRow) : Prop :=
  EndFits r.case r.sourceInForceFrom r.targetEndedOn ∧
  EndFits r.resolutionCaseAtWords r.wordsInSourceFrom r.targetEndedOn ∧
  (r.case.isSome → Stated r.targetEndedOn fun e => e ≤ r.asOf)

/-- Rule 3: the held window follows from S and the end. -/
def Rule3 (r : FaultRow) : Prop :=
  (r.case = some .endedAfterSource →
    (Stated r.sourceInForceFrom fun s => Stated r.heldFrom fun h => h = s) ∧
    (Stated r.heldUntil fun u =>
      (Stated r.sourceInForceFrom fun s => s ≤ u) ∧ (Stated r.targetEndedOn fun e => u < e))) ∧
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

/-- Not a rule of 10.5: every date the row states is a real day, as the schemas need. -/
def DaysReal (r : FaultRow) : Prop :=
  ∀ d ∈ r.dates, d.Valid

instance (r : FaultRow) : Decidable r.Rule2 := by unfold Rule2; infer_instance
instance (r : FaultRow) : Decidable r.Rule3 := by unfold Rule3; infer_instance
instance (r : FaultRow) : Decidable r.Rule4 := by unfold Rule4; infer_instance
instance (r : FaultRow) : Decidable r.Rule7 := by unfold Rule7; infer_instance
instance (r : FaultRow) : Decidable r.DaysReal := by unfold DaysReal; infer_instance

/-- The rules stated here, together. -/
def MeetsRules (r : FaultRow) : Prop :=
  r.DaysReal ∧ r.Rule2 ∧ r.Rule3 ∧ r.Rule4 ∧ r.Rule7

instance (r : FaultRow) : Decidable r.MeetsRules := by unfold MeetsRules; infer_instance

end FaultRow

end VLRS
