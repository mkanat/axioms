import ReasonProblem.Diagrams.OtherSpellings

/-! Certify an alternate code by a table in which every entry is justified by
its immediate inputs. A table for a literal is built by joining smaller tables
and adjoining one ordered pair. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.SelfNames
open Sign Carrier

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Spelling
variable {P : Spelling U} {g h s z w : Obj U}

theorem Justifies.more (t : P.Justifies K g s z) (k : g ⊆ᵛ h) : P.Justifies K h s z := by
  rcases t with a|⟨x,y,a,b,l,r,u,i,j,e⟩
  · exact .inl a
  exact .inr ⟨_,_,_,_,l,r,u,k _ i,k _ j,e⟩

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
  rcases k with ⟨p,q⟩|⟨x,y,m,n,i,j,f,c,d,l⟩
  · exact .inl ⟨e.trans p,u.trans q⟩
  exact .inr ⟨_,_,_,_,i,j,e.trans f,c,d,(Ternary.change P.formula (.refl _) (.refl _) u).mpr l⟩

theorem Valid.produce (t : P.Valid K g) (k : P.Justifies K g s z) : P.Encodes K s z :=
  ⟨_,t.add k,combineAt.mpr (.inr (singleAt.mpr (.refl _)))⟩

theorem literal (P : Spelling U) (K : Carrier U) (s : Sign) :
    P.Encodes K (K.literal s) (P.code s) := by
  induction s with
  | tip =>
    have t : P.Valid K empty := fun _ _ k => (nothing k).elim
    exact t.produce (.inl ⟨.refl _,.refl _⟩)
  | fork a b l r =>
    obtain ⟨g,t,e⟩ := l
    obtain ⟨h,k,f⟩ := r
    apply (t.both k).produce
    exact .inr ⟨_,_,_,_,K.lit a,K.lit b,.refl _,
      combineAt.mpr (.inl e),combineAt.mpr (.inr f),(P.correct a b _).mpr (.refl _)⟩

end Spelling

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
