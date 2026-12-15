import ReasonComplexity
import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean ReasonComplexity

variable {I : Type} [Fintype I] [DecidableEq I]
  {o : I} {x : I → ℝ} {s : Finset I}

example (h : Low o s x) (p : Strategy I)
    (ok : ∀ y, Low o s y → Same s x y → Nearest o y (run p y)) :
    ∃ y, Low o s y ∧ Same s x y ∧ s.card ≤ cost p y + 1 :=
  adaptive h p ok

example (h : Low o s x) (ts : List (Test I)) (report : List Ordering → I)
    (ok : ∀ y, Low o s y → Same s x y →
      Nearest o y (report (ts.map fun t => answer t y))) :
    s.card.choose 2 ≤ ts.length :=
  fixed_batch h ts report ok

example {n m r c} (h : Reduction n m r c) (start : 2 ≤ n) :
    c ≤ m ∧ r ≤ 2*m*(n-2) + m*(m-1) :=
  reduction_bound h start

example (out : o ∉ s) (ne : s.Nonempty) :
    ∃ p : Strategy I, Uses o p ∧ ∀ x, Best o s x (run p x) ∧ cost p x + 1 = s.card :=
  tournament out ne

example (out : o ∉ s) (ne : s.Nonempty) :
    ∃ (ts : List (Test I)) (report : List Ordering → I),
      (∀ t ∈ ts, Ordinary o t) ∧ ts.length = s.card.choose 2 ∧
      ∀ x, Best o s x (report (ts.map fun t => answer t x)) :=
  all_pairs out ne

run_cmd do
  let env ← getEnv
  let mut count : Nat := 0
  for (name, info) in env.constants do
    unless (`ReasonComplexity).isPrefixOf name do continue
    if info.isUnsafe then continue
    match info with
    | .axiomInfo _ => throwError "Unexpected axiom {name}"
    | .thmInfo _ | .defnInfo _ | .opaqueInfo _ =>
      for dep in ← Lean.collectAxioms name do
        unless [``propext, ``Classical.choice, ``Quot.sound].contains dep do
          throwError "{name} depends on unexpected axiom {dep}"
      count := count + 1
    | _ => pure ()
  logInfo m!"Checked {count} declarations in ReasonComplexity."
