import ReasonProblem.Diagrams.SpansOfAssignments

/-! For any two linear expressions, one of the two outside quarters
has strict order at both ends or equality at both ends. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

variable {a b : Ratio} {f g : Trace}

theorem leaning (l : Linear f) (r : Linear g) (m : f (mean a b) <ᵣ g (mean a b)) :
    (f a <ᵣ g a ∧ f (mean a (mean a b)) <ᵣ g (mean a (mean a b))) ∨
    (f (mean (mean a b) b) <ᵣ g (mean (mean a b) b) ∧ f b <ᵣ g b) := by
  rcases Ratio.trichotomy (f a) (g a) with h|h
  · exact .inl ⟨h,l.lower r h m.le⟩
  have k : f b <ᵣ g b := Ratio.Lt.of_not_le fun e => m.not_le (r.weak l h e)
  exact .inr ⟨l.lower r m k.le,k⟩

theorem oneQuarter (l : Linear f) (r : Linear g) (a b : Ratio) :
    Uniform f g a (mean a (mean a b)) ∨ Uniform f g (mean (mean a b) b) b := by
  rcases compare (f (mean a b)) (g (mean a b)) with m|m|m
  · exact (leaning l r m).imp Or.inl Or.inl
  · exact (leaning r l m).imp (fun t => .inr (.inl t)) (fun t => .inr (.inl t))
  left
  rcases compare (f a) (g a) with h|h|h
  · exact .inl ⟨h,l.lower r h m.1⟩
  · exact .inr (.inl ⟨h,r.lower l h m.2⟩)
  exact .inr (.inr ⟨h,l.weak r h.1 m.1,r.weak l h.2 m.2⟩)

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
