import ReasonAlgorithm
import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean ReasonAlgorithm ReasonComputation

example {n : ℕ} (p : Prefix n)
    (ok : ∀ u, Valid u → (p.creates u = false ↔ count u = 0)) :
    n ≤ (p.path (base n)).length :=
  prefix_lower p ok

example {n : ℕ} (u : Space n) :
    Run.count .read (Run.family (outcomes u)) = n ∧
    Run.count .create (Run.family (outcomes u)) = count u ∧
    Run.peak (n+2) (Run.family (outcomes u)) = n+2+count u :=
  sufficient u

example (bs : List Bool) (price : Action → Nat) :
    Run.cost price (Run.family bs) =
      bs.length * price .read + bs.count true * price .create :=
  Run.family_cost bs price

example {f : ℕ →. ℕ} (hf : Partrec f) :
    ∃ c : Program, ∀ n y, Result (compile c) (initial c n) y ↔
      ∃ m ∈ f n, output c m = y :=
  direct hf

run_cmd do
  let env ← getEnv
  let mut count : Nat := 0
  for (name, info) in env.constants do
    unless (`ReasonAlgorithm).isPrefixOf name do continue
    if info.isUnsafe then continue
    match info with
    | .axiomInfo _ => throwError "Unexpected axiom {name}"
    | .thmInfo _ | .defnInfo _ | .opaqueInfo _ =>
      for dep in ← Lean.collectAxioms name do
        unless [``propext, ``Classical.choice, ``Quot.sound].contains dep do
          throwError "{name} depends on unexpected axiom {dep}"
      count := count + 1
    | _ => pure ()
  logInfo m!"Checked {count} declarations in ReasonAlgorithm."
