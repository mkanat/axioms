import ReasonProblem.Diagrams.DecidingEachCondition

/-! When the existence or nonexistence of a finite proof is available for each
closed target, disjunctions split and existentials have witnesses in the same
model. This does not require arbitrary propositional cases. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Check Coding
open FiniteProof hiding no

open Approximation
namespace Specific

variable {t : Statement} {p q : Line} {b : Body} {V : Type} (g : ProofCases)
include g

theorem disjunction :
    (ask t).Accept (.or p q) ↔ ((ask t).Accept p ∨ (ask t).Accept q) := by
  constructor
  · intro h
    rcases decision g t p with k|k
    · exact .inl k
    exact .inr ((h.pair k).pass (.casesOf (.left .given)
      (.absurd (.applyTo (.right (.left .given)) (.right .given))) (.right .given)))
  exact fun h => Task.Accept.alternatives.mpr (Cover.give h)

variable (n : ¬Confirms t)
include n

theorem existential : (ask t).Accept (.ex b) ↔ ∃ i, (ask t).Accept (plug b i) := by
  constructor
  · intro h
    obtain ⟨c,u|u⟩ := point g t (.ex b)
    · exact ⟨fresh (.and c (.ex b)) b,u.pass (.right .given)⟩
    exact False.elim (Task.Accept.conflict (ready n) h (Task.Accept.forNegative u))
  rintro ⟨i,k⟩
  exact k.pass (.exhibit i .given)

theorem trueAt (p : Formula V) (f : V → Sign) :
    (ask t).Accept (rename p f) ↔ Holds (ask t).model.eq (ask t).model.mem p f := by
  induction p with
  | equal | member => exact Iff.rfl
  | bot => exact Task.Accept.bottom (ready n)
  | and _ _ l r => exact Task.Accept.conj.trans (and_congr (l f) (r f))
  | or _ _ l r => exact (disjunction g).trans (or_congr (l f) (r f))
  | imp _ _ l r => exact Task.Accept.implies.trans (imp_congr (l f) (r f))
  | all p k =>
    apply (Task.Accept.every (ready n)).trans
    apply forall_congr'
    intro i
    rw [show plug (rename p (liftVar f)) i = rename p (place f i) from expand p f i]
    exact k _
  | ex p k =>
    apply (existential g n).trans
    apply exists_congr
    intro i
    rw [show plug (rename p (liftVar f)) i = rename p (place f i) from expand p f i]
    exact k _

theorem source : ∀ a, assumptions a → (ask t).model.Tests a :=
  fun a h => (trueAt g n a Empty.elim).mp (Task.Accept.includes (ready n) h)

theorem all : Ordinary (ask t).model := fun a h => source g n a (.inl h)

theorem deniedConclusion : ¬(ask t).model.Tests t :=
  fun k => Task.Accept.fails (ready n) ((trueAt g n t Empty.elim).mpr k)

theorem truthCases (p : Formula V) (f : V → Sign) :
    Holds (ask t).model.eq (ask t).model.mem p f ∨ ¬Holds (ask t).model.eq (ask t).model.mem p f := by
  rcases decision g t (rename p f) with h|h
  · exact .inl ((trueAt g n p f).mp h)
  exact .inr (fun k => Task.Accept.conflict (ready n) ((trueAt g n p f).mpr k) h)

omit n in
theorem fromFinite (k : Finite) : Ordinary singleModel := all g (safe.mp (compact.mpr k))

omit n in
theorem fromConsistency (k : Consistent) : Ordinary singleModel := all g (safe.mp k)

end Specific

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
