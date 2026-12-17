import ReasonProblem.Diagrams.AFormulaForResults

/-! Build a table for a new result from tables for the two inputs. Each
entry keeps its earlier justification. No global table of values is assumed. -/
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

variable {g h s z : Obj U}

theorem Justifies.more (t : P.Justifies K g s z) (k : g ⊆ᵛ h) : P.Justifies K h s z := by
  rcases t with a|⟨_,_,_,_,_,a,b,c,d,e,f,i⟩
  · exact .inl a
  exact .inr ⟨_,_,_,_,_,a,b,c,d,k _ e,k _ f,i⟩

theorem Valid.both (t : P.Valid K g) (k : P.Valid K h) : P.Valid K (combine g h) := by
  intro s z a
  rcases combineAt.mp a with b|b
  · exact (t _ _ b).more (fun _ v => combineAt.mpr (.inl v))
  exact (k _ _ b).more (fun _ v => combineAt.mpr (.inr v))

theorem Valid.add (t : P.Valid K g) (k : P.Justifies K g s z) :
    P.Valid K (combine g (single (ordered s z))) := by
  intro r v a
  apply Justifies.more _ (show g ⊆ᵛ combine g (single (ordered s z)) from
    fun _ v => combineAt.mpr (.inl v))
  rcases combineAt.mp a with b|b
  · exact t _ _ b
  obtain ⟨e,u⟩ := orderedInj (singleAt.mp b)
  rcases k with ⟨p,q⟩|⟨_,_,_,_,_,i,j,d,f,c,l,m⟩
  · have o := orderedEq (Equal.refl empty) u
    exact .inl ⟨p.left u.symm,e.trans (q.trans (pairEq o o).symm)⟩
  exact .inr ⟨_,_,_,_,_,i,j,d,e.trans f,c,l,(P.change (.refl _) (.refl _) (.refl _) u).mpr m⟩

theorem Valid.produce (t : P.Valid K g) (k : P.Justifies K g s z) : P.Result K s z :=
  ⟨_,t.add k,combineAt.mpr (.inr (singleAt.mpr (.refl _)))⟩

theorem baseResult (K : Carrier U) (h : z ∈ᵛ P.seeds) : P.Result K (leaf z) z :=
  have t : P.Valid K empty := fun _ _ k => (nothing k).elim
  t.produce (.inl ⟨h,.refl _⟩)

theorem stepResult {t p q x y : Obj U}
    (a : t ∈ᵛ P.labels) (b : p ∈ᵛ P.space K) (c : q ∈ᵛ P.space K)
    (l : P.Result K p x) (r : P.Result K q y) (e : P.run t x y z) :
    P.Result K (P.stepCode K t p q) z := by
  obtain ⟨_,m,d⟩ := l
  obtain ⟨_,n,f⟩ := r
  exact (m.both n).produce (.inr ⟨_,_,_,_,_,a,b,c,.refl _,
    combineAt.mpr (.inl d),combineAt.mpr (.inr f),e⟩)

end System

end Target.Generation

end ReasonProblem.Diagrams.Reflection
