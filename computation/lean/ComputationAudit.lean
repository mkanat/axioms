import ReasonComputation
import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean ReasonComputation ReasonSpace.Paper.Display

example :
    ∃ c : Program, ∀ f : ℕ →. ℕ, Partrec f → ∃ p : ℕ, ∀ n : ℕ,
      (∃ u, History seed u.1 ∧ Start c [p,n] u) ∧
      ∀ u, Start c [p,n] u → ∀ z, Finishes c u z ↔ ∃ m ∈ f n, output m = z :=
  universal

example {c p n u} (hc : Interprets c) (s : Start c [p,n] u)
    (h : ¬ (interpret p n).Dom) (k : ℕ) : ∃ v, Prefix c u k v :=
  unbounded hc s h k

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
