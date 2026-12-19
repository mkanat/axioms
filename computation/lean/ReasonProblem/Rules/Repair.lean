import ReasonProblem.Rules.Uniform

/-! A single program transformation suffices to meet the hypothesis
about two possible replies. A reader of binary answers can be used
without assuming that we can recognize all binary programs. -/
namespace ReasonProblem.BinaryRule
open Current Arithmetic Quantity Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def asPattern (p : Code .num .num) :=
  numeral (eq (written p) (value .num one))

theorem binary (p : Code .num .num) : Binary (eval (asPattern p).code) := by
  intro i
  have e : eval (asPattern p).code i = number (agrees (eval p i) one) := (asPattern p).ok i
  rw [e]
  exact number_bit _

theorem same (p : Code .num .num) (b : Binary (eval p)) (i : Count) :
    eval (asPattern p).code i = eval p i := by
  have e : eval (asPattern p).code i = number (agrees (eval p i) one) := (asPattern p).ok i
  apply e.trans
  rcases alternative (b i) with h|h
  · rw [h]
    cases k : agrees zero one
    · rfl
    exact (no_zero _ ((agrees_iff _ _).mp k).symm).elim
  exact ((number_eq _).mpr ((agrees_iff _ _).mpr h)).trans h.symm

theorem same_run (r : Task) (p : Code .num .num) (b : Binary (eval p)) (n : Count) :
    atInput r n (eval (asPattern p).code) = atInput r n (eval p) :=
  depends r n _ _ (fun i _ => same p b i)

end ReasonProblem.BinaryRule
