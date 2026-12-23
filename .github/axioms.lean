import Lean
import Main
open Lean Elab Command

/-! Fails when a theorem of the package uses an axiom, which `lean/README.md` says none does,
or when anything else in it uses one that isn't Lean's own. Prints the number of theorems. -/

#eval show CommandElabM Unit from do
  let env ← getEnv
  let mut theorems := 0
  for (name, info) in env.constants.toList do
    let some i := env.getModuleIdxFor? name | continue
    unless [`VLRS, `Main].contains env.header.moduleNames[i.toNat]!.getRoot do continue
    -- Lean's generated theorems, such as `Day.mk.injEq`, have no place in the source.
    let written := info matches .thmInfo _ && (← liftCoreM (findDeclarationRanges? name)).isSome
    if written then theorems := theorems + 1
    let allowed := if written then [] else [``propext, ``Classical.choice, ``Quot.sound]
    for used in ← liftCoreM (collectAxioms name) do
      unless allowed.contains used do logError m!"{name} uses the axiom {used}"
  IO.println s!"{theorems} theorems read"
