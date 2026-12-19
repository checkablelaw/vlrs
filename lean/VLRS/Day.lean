/-!
# Calendar days

A day of the proleptic Gregorian calendar, as the schemas write it: `YYYY-MM-DD`.
`Day.Valid` says it is a real day, and is decidable.
-/

namespace VLRS

structure Day where
  year : Nat
  month : Nat
  day : Nat
  deriving DecidableEq, Repr, Inhabited

namespace Day

def leap (y : Nat) : Bool :=
  (y % 4 == 0 && y % 100 != 0) || y % 400 == 0

def daysIn (y m : Nat) : Nat :=
  if m == 2 then (if leap y then 29 else 28)
  else if m == 4 || m == 6 || m == 9 || m == 11 then 30
  else if 1 ≤ m && m ≤ 12 then 31
  else 0

/-- A real day with a four-digit year, as the schemas' date pattern needs. -/
def Valid (d : Day) : Prop :=
  d.year ≤ 9999 ∧ 1 ≤ d.month ∧ d.month ≤ 12 ∧ 1 ≤ d.day ∧ d.day ≤ daysIn d.year d.month

instance (d : Day) : Decidable d.Valid := by unfold Valid; infer_instance

/-- Orders days; exact for real days, since a month is below 100 and a day below 100. -/
def key (d : Day) : Nat := d.year * 10000 + d.month * 100 + d.day

instance : LT Day := ⟨fun a b => a.key < b.key⟩
instance : LE Day := ⟨fun a b => a.key ≤ b.key⟩
instance (a b : Day) : Decidable (a < b) := inferInstanceAs (Decidable (a.key < b.key))
instance (a b : Day) : Decidable (a ≤ b) := inferInstanceAs (Decidable (a.key ≤ b.key))

private def pad (w n : Nat) : String :=
  let s := toString n
  String.ofList (List.replicate (w - s.length) '0') ++ s

/-- `YYYY-MM-DD`. -/
def iso (d : Day) : String :=
  s!"{pad 4 d.year}-{pad 2 d.month}-{pad 2 d.day}"

instance : ToString Day := ⟨iso⟩

example : (Day.mk 2024 2 29).Valid := by decide
example : ¬ (Day.mk 2023 2 29).Valid := by decide
example : ¬ (Day.mk 1900 2 29).Valid := by decide
example : Day.mk 2019 12 31 < Day.mk 2020 1 1 := by decide

end Day

end VLRS
