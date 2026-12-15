import ComputerBoundary
import ReasonComputer
import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean ReasonComputer ReasonSpace.Paper.Display

open ReasonComputation

example :
    ∃ c : Program, ∀ f : ℕ →. ℕ, Partrec f → ∃ p : ℕ, ∀ n : ℕ,
      (∃ d, History seed d ∧ ReasonComputer.Ready (compile c) (input c p n) d) ∧
      ∀ d, ReasonComputer.Ready (compile c) (input c p n) d → ∀ y,
        Returns d y ↔ ∃ m ∈ f n, output c m = y :=
  ReasonComputer.universal

example {w d e y} (h : Prints d w) (path : Relation.ReflTransGen Pulse d e) :
    Returns d y ↔ Returns e y := restart h path

example {d e w v} (h : Prints d w) (g : Prints e v)
    (r : d.labels ≃ e.labels) (obs : ∀ i j k, comparePoints d.decisions i j k ↔
      comparePoints e.decisions (r i) (r j) (r k)) : w = v :=
  anonymous h g r obs

-- Check the transitive dependencies just as in ReasonSpace/Audit.lean.
run_cmd do
  let env ← getEnv
  let mut count : Nat := 0
  for (name, info) in env.constants do
    unless (`ReasonComputer).isPrefixOf name do continue
    if info.isUnsafe then continue
    match info with
    | .axiomInfo _ => throwError "Unexpected axiom {name}"
    | .thmInfo _ | .defnInfo _ | .opaqueInfo _ =>
      for dep in ← Lean.collectAxioms name do
        unless [``propext, ``Classical.choice, ``Quot.sound].contains dep do
          throwError "{name} depends on unexpected axiom {dep}"
      count := count + 1
    | _ => pure ()
  logInfo m!"Checked {count} declarations in ReasonComputer."
