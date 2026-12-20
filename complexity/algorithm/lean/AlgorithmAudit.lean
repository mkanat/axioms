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

example {I : Type} [Fintype I] (s : ReasonSpace.Paper.Laws I) {x a b : I}
    (xa : x ≠ a) (xb : x ≠ b) (ab : a ≠ b) :
    ∃ t : ReasonSpace.Paper.Laws I, FixedExcept x s t ∧ Prefers t x a b :=
  writable s xa xb ab

open ReasonSpace.Paper in
example {I : Type} [Fintype I] {r : Answers I} (rules : Rules r) {x a b : I}
    (xa : x ≠ a) (xb : x ≠ b) (ab : a ≠ b) :
    ∃ t : Answers I, Rules t ∧
      (∀ u v w, ¬occurs x u → ¬occurs x v → ¬occurs x w → (r u v w ↔ t u v w)) ∧
      t (.point x) (.point a) (.point b) ∧ ¬t (.point x) (.point b) (.point a) :=
  writable_answers rules xa xb ab

example {n w c u : ℕ} (h : Gains w c u) (goal : n ≤ w) : n ≤ c + u :=
  h.bound goal

example (xs : List Bool) (n : ℕ) :
    Run.work (Run.writes xs) = xs.length + xs.count true ∧ Run.peak n (Run.writes xs) = n :=
  Run.writes_bound xs n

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
