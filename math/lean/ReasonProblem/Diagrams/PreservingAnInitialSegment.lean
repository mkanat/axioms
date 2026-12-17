import ReasonProblem.Diagrams.PreservingAGivenSetOfNames

/-! There is a set in the original interpretation containing
every object whose name has a label below a given bound. Protect all of those objects at once. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility.Modification
open Sign Space Line Formation CollectionRatioSyntax
open Quantity CollectionOrderSyntax Target Target.Rearrangement Henkin SetProof

variable {s : Sign} {F : Axis s} {A B : OnSigns} {n : Count} {a : Record}

theorem contains {U : Universe} [Fragment U] (f : Sign → Obj U) :
    ∀ n, ∃ c, ∀ j : Sign, j.label <ₙ n → f j ∈ᵛ c := by
  apply Attach.every
  · exact ⟨Target.empty,fun _ t => (not_lt_zero _ t).elim⟩
  rintro m ⟨b,k⟩
  refine ⟨combine (single (f (Calculated.writing m))) b,fun j t => combineAt.mpr ?_⟩
  rcases (lt_next.mp t).cases with e|e
  · rw [← e,Calculated.atLabel]
    exact .inl (singleAt.mpr (.refl _))
  exact .inr (k j e)

def Matches (A B : OnSigns) (n : Count) :=
  (∀ i j, A.eq i j ↔ B.eq i j) ∧ ∀ j : Sign, j.label <ₙ n → ∀ i, A.mem i j ↔ B.mem i j

theorem matching (m : A.Model) (n : Count) :
    ∃ B : OnSigns, Fault B.view ∧ Splits B.bits ∧ Matches A B n := by
  have e : A.view.Sound := ⟨m.1.subst,m.2 _ (.tested .ext)⟩
  let _ := (oldFull e m.2).fragment
  obtain ⟨c,k⟩ := contains (Candidate.read e) n
  obtain ⟨r,t,d,w⟩ := preserve e m.1 m.2 c
  exact ⟨⟨A.eq,r⟩,t,fun _ => d _ _,fun _ _ => Iff.rfl,fun j l i => (w j (k j l) i).symm⟩

end Interval.Possibility.Modification

end ReasonProblem.Diagrams.Reflection
