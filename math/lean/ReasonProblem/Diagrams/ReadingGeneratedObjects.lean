import ReasonProblem.Diagrams.CombiningCertificates

/-! At the code of a finite construction, every certificate gives the
same value. Entries away from its subexpressions need no such guarantee. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Generation
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace System
variable {P : System U}

variable {p q i j t u x y z w : Obj U}

theorem stepInj (a : t ∈ᵛ P.labels) (b : p ∈ᵛ P.space K) (c : q ∈ᵛ P.space K)
    (d : u ∈ᵛ P.labels) (l : i ∈ᵛ P.space K) (r : j ∈ᵛ P.space K)
    (e : P.stepCode K t p q ≈ᵛ P.stepCode K u i j) : t ≈ᵛ u ∧ p ≈ᵛ i ∧ q ≈ᵛ j := by
  have f : leaf t ∈ᵛ P.space K := leafCode K (combineAt.mpr (.inr a))
  have g : leaf u ∈ᵛ P.space K := leafCode K (combineAt.mpr (.inr d))
  obtain ⟨h,k⟩ := branchInj f (branchCode _ _ _ _) g (branchCode _ _ _ _) e
  exact ⟨leafInj h,branchInj b c l r k⟩

def Reads (P : System U) (K : Carrier U) (s v : Obj U) :=
  s ∈ᵛ P.space K ∧ P.Result K s v ∧ ∀ w, P.Result K s w → w ≈ᵛ v

theorem starts (K : Carrier U) (a : x ∈ᵛ P.seeds) : P.Reads K (leaf x) x := by
  refine ⟨leafCode K (combineAt.mpr (.inl a)),baseResult K a,?_⟩
  rintro w ⟨g,b,c⟩
  rcases b _ _ c with ⟨_,h⟩|⟨_,_,_,_,_,_,_,_,e,_⟩
  · exact (leafInj h).symm
  exact (noLeaf _ _ _ _ _ e).elim

theorem Reads.step (a : t ∈ᵛ P.labels) (e : P.run t x y z)
    (d : ∀ w, P.run t x y w → w ≈ᵛ z) (l : P.Reads K p x) (r : P.Reads K q y) :
    P.Reads K (P.stepCode K t p q) z := by
  refine ⟨P.stepIn _ _ _ _,stepResult a l.1 r.1 l.2.1 r.2.1 e,?_⟩
  rintro w ⟨g,f,k⟩
  rcases f _ _ k with ⟨_,h⟩|⟨u,i,j,m,n,h,s,v,o,il,jr,t'⟩
  · exact (noLeaf _ _ _ _ _ h.symm).elim
  obtain ⟨E,I,J⟩ := stepInj a l.1 r.1 h s v o
  have M := l.2.2 m ⟨g,f,(edgeEq (.refl _) I (.refl _)).mpr il⟩
  have N := r.2.2 n ⟨g,f,(edgeEq (.refl _) J (.refl _)).mpr jr⟩
  exact d _ ((P.change E.symm M N (.refl _)).mp t')

/-- Each application has a unique result on its particular inputs.
Other rules and other inputs may allow any number of results. -/
inductive Forced (P : System U) : Obj U → Prop where
  | start {x : Obj U} : x ∈ᵛ P.seeds → Forced P x
  | step {t x y z : Obj U} : t ∈ᵛ P.labels → Forced P x → Forced P y →
      P.run t x y z → (∀ w, P.run t x y w → w ≈ᵛ z) → Forced P z
  | same {x y : Obj U} : Forced P x → x ≈ᵛ y → Forced P y

omit [Fragment U] in
theorem Generated.forced (d : P.Unique) (b : P.Generated z) : P.Forced z := by
  induction b with
  | start h => exact .start h
  | same _ e h => exact .same h e
  | step a b c e i j => exact .step a i j e (fun _ f => d _ _ _ _ _ a b c f e)

theorem Forced.reads (K : Carrier U) (b : P.Forced z) :
    ∃ s, P.Reads K s z := by
  induction b with
  | start h => exact ⟨_,starts K h⟩
  | same _ e ih =>
    obtain ⟨s,a,h,k⟩ := ih
    exact ⟨s,a,(Relation.respects (P.resultFormula K) (.refl _) e).mp h,fun w t => (k w t).trans e⟩
  | step a _ _ e d i j =>
    obtain ⟨_,l⟩ := i
    obtain ⟨_,r⟩ := j
    exact ⟨_,Reads.step a e d l r⟩

end System

end Target.Generation

end ReasonProblem.Diagrams.Reflection
