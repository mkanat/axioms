import ReasonProblem.Diagrams.LocalRows

/-! Two partial tables which obey the equations agree wherever they have both
given an answer. Induction is applied only to a formula of the membership
language. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Operation
variable {Y D E g h x y : Obj U} {O : K.Operation Y}

def Good (O : K.Operation Y) (D g : Obj U) :=
  K.Down D ∧ ∀ x, x ∈ᵛ K.signs → x ∈ᵛ D → ∀ y, y ∈ᵛ Y → (Edge g x y ↔ O.run x g y)

theorem goodFormula (O : K.Operation Y) : Relation O.Good := by
  intro C d s k t
  unfold Good
  apply Says.and (K.downFormula k)
  apply Says.forallAll
  apply Says.imp ((Term.here _).mem (.param _))
  apply Says.imp ((Term.here _).mem k.old)
  apply Says.forallAll
  have f := (Term.here C).old
  have r := Term.here C.more
  exact (r.mem (.param _)).imp
    ((t.old.old.edge f r).iff (O.formula f t.old.old r))

def Compare (Y D g E h x : Obj U) :=
  x ∈ᵛ D → x ∈ᵛ E → Agree Y g h x

theorem compareFormula (Y D g E h : Obj U) : Property (Compare Y D g E h) :=
  fun k => (k.mem (.param _)).imp ((k.mem (.param _)).imp (agreeFormula Y g h k))

theorem agreeAt (l : O.Good D g) (r : O.Good E h)
    (i : x ∈ᵛ K.signs) (k : K.Needs (Compare Y D g E h) x) : Compare Y D g E h x := by
  intro p q y j
  apply (l.2 _ i p _ j).trans
  apply Iff.trans _ (r.2 _ i q _ j).symm
  apply O.uses i j
  have d := l.1.below p
  have e := r.1.below q
  intro a b u v w
  have t (s : Obj U) (f : s ∈ᵛ D) (m : s ∈ᵛ E)
      (z : Compare Y D g E h s ∧ K.Below (Compare Y D g E h) s) :
      Agree Y g h s ∧ K.Below (Agree Y g h) s := by
    refine ⟨z.1 f m,?_⟩
    intro c b i j eq
    obtain ⟨f₁,f₂⟩ := l.1.below f c b i j eq
    obtain ⟨m₁,m₂⟩ := r.1.below m c b i j eq
    obtain ⟨z₁,z₂⟩ := z.2 c b i j eq
    exact ⟨z₁ f₁ m₁,z₂ f₂ m₂⟩
  obtain ⟨d₁,d₂⟩ := d a b u v w
  obtain ⟨e₁,e₂⟩ := e a b u v w
  obtain ⟨s₁,s₂⟩ := k a b u v w
  exact ⟨t a d₁ e₁ s₁,t b d₂ e₂ s₂⟩

theorem compatible (l : O.Good D g) (r : O.Good E h) (i : x ∈ᵛ K.signs) :
    Compare Y D g E h x := by
  let P := Compare Y D g E h
  let Q := fun x => P x ∧ K.Below P x
  have f : Property P := compareFormula _ _ _ _ _
  have s : FormulaFor Q := (f (.here _)).and (K.belowFormula f (.here _))
  have t : Q x := by
    apply K.induction s _ _ x i
    · exact ⟨agreeAt l r K.blank (Below.zero K),Below.zero K⟩
    intro a b u v c d
    have e := Below.pair s u v c d
    exact ⟨agreeAt l r (joined u v) e,e.map (fun _ _ z => z.1)⟩
  exact t.1

end Operation

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
