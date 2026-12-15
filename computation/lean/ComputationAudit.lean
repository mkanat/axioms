import Boundary
import ReasonComputation
import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean ReasonComputation ReasonSpace.Paper.Display

example :
    ∃ c : Program, ∀ f : ℕ →. ℕ, Partrec f → ∃ p : ℕ, ∀ n : ℕ, ∀ w : Row,
      Result (compile c) (input c p n) w ↔ ∃ m ∈ f n, output c m = w :=
  universal

example (b : Book) (x : Row) :
    ∃ d, History seed d ∧ Ready d ∧ Written d b ∧ Holds d x := prepare b x

-- Check the transitive dependencies just as in ReasonSpace/Audit.lean.
run_cmd do
  let env ← getEnv
  let mut count : Nat := 0
  for (name, info) in env.constants do
    unless (`ReasonComputation).isPrefixOf name do continue
    if info.isUnsafe then continue
    match info with
    | .axiomInfo _ => throwError "Unexpected axiom {name}"
    | .thmInfo _ | .defnInfo _ | .opaqueInfo _ =>
      for dep in ← Lean.collectAxioms name do
        unless [``propext, ``Classical.choice, ``Quot.sound].contains dep do
          throwError "{name} depends on unexpected axiom {dep}"
      count := count + 1
    | _ => pure ()
  logInfo m!"Checked {count} declarations in ReasonComputation."
