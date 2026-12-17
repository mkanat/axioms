import ReasonProblem.Diagrams.TheTraceFormula

/-! Induction on the external certificate suffices for both
directions. It makes no assertion about traces that the model alone regards
as finite. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Machine

variable {r : Obj U → Obj U → Prop} {p : Sign → Sign}

theorem checked (t : Expresses K p r) (x y : Sign) :
    r (K.literal x) (K.literal y) ↔ p x = y := by
  apply (t x _).trans
  refine ⟨fun e => K.literalInj _ _ e.symm,?_⟩
  intro e
  rw [e]
  exact .refl _

theorem follows (h : Relation r) (t : Expresses K p r) (x w : Sign) :
    check K h (K.literal x) (K.literal w) ↔ Trace p x w := by
  induction w generalizing x with
  | tip =>
    apply (checkAt K h x tip).trans
    refine ⟨?_,fun e => .inl ⟨.refl _,(checked t x tip).mpr e⟩⟩
    rintro (⟨_,g⟩|⟨a,b,_,_,k,_⟩)
    · exact (checked t x tip).mp g
    exact (K.apart _ _ k.symm).elim
  | fork y w _ ih =>
    apply (checkAt K h x (fork y w)).trans
    constructor
    · rintro (⟨e,_⟩|⟨a,b,l,u,e,g,m⟩)
      · exact (K.apart _ _ e).elim
      obtain ⟨v,z⟩ := parts (K.lit y) (K.lit w) l u e
      have k := (Relation.respects h (.refl _) (K.bracketEq (.refl _) v)).mpr g
      exact ⟨(checked t x (fork tip y)).mp k,(ih y).mp ((edgeEq (.refl _) v z).mpr m)⟩
    intro e
    exact .inr ⟨_,_,K.lit y,K.lit w,.refl _,(checked t x (fork tip y)).mpr e.1,
      (ih y).mpr e.2⟩

end Machine

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
