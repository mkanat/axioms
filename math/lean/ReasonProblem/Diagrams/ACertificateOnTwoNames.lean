import ReasonProblem.Diagrams.UnfoldingAClosedRule

/-! The certificate is an actual external writing. The verifier
may be any formula in the model with arbitrary fixed parameters. It takes
the bracket of both names and a proposed certificate. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

structure Verifier (K : Carrier U) where
  test : Obj U → Obj U → Prop
  formula : Relation test

namespace Verifier

variable (V : Verifier K) {f : Sign → Obj U} {x y a b d : Obj U}

def Lists (f : Sign → Obj U) :=
  ∀ i j, f i ∈ᵛ f j ↔ ∃ w, V.test (K.literal (fork i j)) (K.literal w)

def Seen (d x y : Obj U) := ∃ w, w ∈ᵛ d ∧ V.test (K.bracket x y) w

theorem seenFormula {C : Context U} {u v t : C.X → Obj U}
    (p : Term C u) (q : Term C v) (g : Term C t) :
    Says C (fun w => V.Seen (u w) (v w) (t w)) := by
  unfold Seen
  apply Says.existsOne
  have z := Term.here C
  exact (z.mem p.old).and (V.formula (K.bracketTerm q.old g.old) z)

variable {V}

theorem Lists.complete (h : V.Lists f) (p : Names K f x a) (q : Names K f y b) (m : a ∈ᵛ b) :
    Enough K (fun d => V.Seen d x y) := by
  obtain ⟨i,e,t⟩ := p
  obtain ⟨j,u,v⟩ := q
  obtain ⟨w,g⟩ := (h i j).mp ((memEq t v).mpr m)
  have k := (Relation.respects V.formula (K.bracketEq e u) (.refl _)).mpr g
  exact (Enough.literal K w).map (fun _ l => ⟨_,l,k⟩)

theorem Lists.sound (h : V.Lists f) (s : Spelled K d)
    (p : Names K f x a) (q : Names K f y b) (m : V.Seen d x y) : a ∈ᵛ b := by
  obtain ⟨i,e,t⟩ := p
  obtain ⟨j,u,v⟩ := q
  obtain ⟨w,k,z⟩ := m
  obtain ⟨l,g⟩ := s _ k
  exact (memEq t v).mp ((h i j).mpr ⟨l,(Relation.respects V.formula (K.bracketEq e u) g).mp z⟩)

end Verifier

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
