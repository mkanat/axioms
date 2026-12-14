import ReasonSpace
import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean ReasonSpace

-- Regression check on the statement of the representation theorem.
example {P : Type} {E D : Type*} [Fintype P] [Nontrivial P] [LinearOrder D] [OrderBot D]
    (s : Stage P E D) :
    ∃ (V : Type) (_ : NormedAddCommGroup V) (_ : InnerProductSpace ℝ V),
      FiniteDimensional ℝ V ∧ Module.finrank ℝ V ≤ Fintype.card P - 1 ∧
      Nonempty (Realization s.toSystem V) :=
  s.representation

-- Check transitive dependencies of all public mathematical results.
run_cmd do
  let env ← getEnv
  let mut count : Nat := 0
  for (name, info) in env.constants do
    unless (`ReasonSpace).isPrefixOf name do continue
    if info.isUnsafe then continue
    match info with
    | .axiomInfo _ => throwError "Unexpected axiom {name}"
    | .thmInfo _ | .defnInfo _ | .opaqueInfo _ =>
      for dep in ← Lean.collectAxioms name do
        unless [``propext, ``Classical.choice, ``Quot.sound].contains dep do
          throwError "{name} depends on unexpected axiom {dep}"
      count := count + 1
    | _ => pure ()
  unless count > 100 do throwError "ReasonSpace declarations missing from audit"
  logInfo m!"Checked {count} ReasonSpace declarations against the standard Lean foundations."
