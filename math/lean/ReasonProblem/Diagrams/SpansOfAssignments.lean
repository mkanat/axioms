import ReasonProblem.Diagrams.AveragingPositions

/-! A span consists of all the finite averages obtained from its endpoints.
Inequalities on linear expressions persist throughout it. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

inductive Span (a b : Ratio) : Ratio → Prop where
  | first : Span a b a
  | last : Span a b b
  | mix {x y} : Span a b x → Span a b y → Span a b (mean x y)

variable {a b c d u v : Ratio} {f g : Trace}

theorem Span.nested (l : Span a b u) (r : Span a b v) (t : Span u v c) : Span a b c := by
  induction t with
  | first => exact l
  | last => exact r
  | mix _ _ i j => exact .mix i j

theorem Span.bounds (k : a <ᵣ b) (t : Span a b c) : a ≤ᵣ c ∧ c ≤ᵣ b := by
  induction t with
  | first => exact ⟨Ratio.refl _,k.le⟩
  | last => exact ⟨k.le,Ratio.refl _⟩
  | mix _ _ i j => exact ⟨belowMean (i.1.add j.1),aboveMean (i.2.add j.2)⟩

theorem Span.allowed (l : Allowed a) (r : Allowed b) (t : Span a b c) : Allowed c := by
  induction t with
  | first => exact l
  | last => exact r
  | mix _ _ i j => exact ⟨belowMean (i.1.add j.1),aboveMean (i.2.add j.2)⟩

theorem Span.strict (l : Linear f) (r : Linear g)
    (i : f a <ᵣ g a) (j : f b <ᵣ g b) (t : Span a b c) : f c <ᵣ g c := by
  induction t with
  | first => exact i
  | last => exact j
  | mix _ _ x y => exact l.lower r x y.le

theorem Span.equal (l : Linear f) (r : Linear g)
    (i : f a ≃ᵣ g a) (j : f b ≃ᵣ g b) (t : Span a b c) : f c ≃ᵣ g c := by
  induction t with
  | first => exact i
  | last => exact j
  | mix _ _ x y => exact ⟨l.weak r x.1 y.1,r.weak l x.2 y.2⟩

def Uniform (f g : Trace) (a b : Ratio) :=
  (f a <ᵣ g a ∧ f b <ᵣ g b) ∨ (g a <ᵣ f a ∧ g b <ᵣ f b) ∨
    (f a ≃ᵣ g a ∧ f b ≃ᵣ g b)

theorem compare (a b : Ratio) : a <ᵣ b ∨ b <ᵣ a ∨ a ≃ᵣ b := by
  rcases Ratio.trichotomy a b with l|l
  · exact .inl l
  exact .inr ((Ratio.trichotomy b a).imp id fun k => ⟨k,l⟩)

theorem uniformCases (f g : Trace) (a b : Ratio) :
    Uniform f g a b ∨ ¬Uniform f g a b := by
  have eq (u v : Ratio) : u ≃ᵣ v ∨ ¬(u ≃ᵣ v) := by
    rcases compare u v with k|k|k
    · exact .inr fun e => k.not_le e.2
    · exact .inr fun e => k.not_le e.1
    exact .inl k
  have both {p q : Prop} (h : p ∨ ¬p) (k : q ∨ ¬q) : (p ∧ q) ∨ ¬(p ∧ q) :=
    h.elim (fun u => k.imp (fun v => ⟨u,v⟩) (fun n t => n t.2)) fun n => .inr fun t => n t.1
  have either {p q : Prop} (h : p ∨ ¬p) (k : q ∨ ¬q) : (p ∨ q) ∨ ¬(p ∨ q) :=
    h.elim (fun u => .inl (.inl u)) fun n => k.imp Or.inr fun m t => t.elim n m
  exact either (both (ltCases _ _) (ltCases _ _))
    (either (both (ltCases _ _) (ltCases _ _)) (both (eq _ _) (eq _ _)))

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
