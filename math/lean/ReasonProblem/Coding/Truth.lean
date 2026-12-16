import ReasonProblem.Coding.Limits

/-! The precise soundness statements needed for an individual
sentence. No use of excluded middle about an unbounded search. -/
namespace ReasonProblem.Describe
open Current Arithmetic Quantity CollectionOrderSyntax Written Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Claim ClassicalProof

def numeral (i : Count) := Attach.iterate (Expr.base (V := Empty)) Expr.step i

theorem numeral_at : ∀ i, (numeral i).read absent = i :=
  Attach.every (fun i => (numeral i).read absent = i) rfl
    fun _ e => congrArg next e

namespace States
variable {P : Env (Option Empty) → Prop} (a : States P)

def sentence (i : Count) := put a.text (numeral i)

theorem actual (i : Count) : trueAt noRoles absent (a.sentence i) ↔ P (bind absent i) := by
  apply (truth_put noRoles _ _ _).trans
  rw [numeral_at]
  exact a.exactAt _

theorem negative (i : Count) :
    trueAt noRoles absent (change .empty (a.sentence i)) ↔ ¬¬P (bind absent i) := by
  have e := instance_at .empty a.text (numeral i)
  unfold sentence
  rw [← e]
  apply (truth_put noRoles _ _ _).trans
  rw [numeral_at]
  exact a.negativeAt _

theorem affirmed {i : Count} (d : PA (a.sentence i)) : ¬¬P (bind absent i) :=
  (a.negative i).mp (proven d.negative.toBook)

theorem denied {i : Count} (d : PA (deny (a.sentence i))) : ¬P (bind absent i) := by
  intro h
  have t : trueAt noRoles absent (change .empty (a.sentence i)) → ¬¬False :=
    proven d.negative.toBook
  exact t ((a.negative i).mpr (Double.refute h)) id

end States

namespace Question
open Thirds

theorem separate {P : Count → Prop} (a : States (fun ρ : Env (Option Empty) => P (here ρ)))
    (i : Count) (e : P i ↔ Nonempty (PA (deny (a.sentence i)))) :
    trueAt noRoles absent (deny (a.sentence i)) ∧
    ¬Nonempty (PA (a.sentence i)) ∧ ¬Nonempty (PA (deny (a.sentence i))) := by
  have missing : ¬P i := by
    intro h
    obtain ⟨d⟩ := e.mp h
    exact a.denied d h
  exact ⟨fun t => missing ((a.actual i).mp t),
    fun ⟨d⟩ => a.affirmed d missing,fun d => missing (e.mpr d)⟩

/-- The index is written from the test for provable denials. -/
theorem gap (s : Search)
    (recognizes : ∀ i, s.Appears i ↔ Nonempty (PA (deny (formula.sentence i)))) :
    let a := formula.sentence (index s)
    trueAt noRoles absent (deny a) ∧ ¬Nonempty (PA a) ∧ ¬Nonempty (PA (deny a)) :=
  separate (P := occurs) formula (index s) ((diagonal s).trans (recognizes _))

end Question
end ReasonProblem.Describe
