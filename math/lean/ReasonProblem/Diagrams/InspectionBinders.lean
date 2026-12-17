import ReasonProblem.Diagrams.InspectionLogic

/-! Both generalizations, both specializations and both rules moving a premise
past a quantifier hold for every internal assignment. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

open Raw Raw.Build
variable {ρ δ : Obj U}

theorem atKeep (A : K.Supply δ) (i : ρ ∈ᵛ functions K.signs δ) :
    A.move empty ρ ρ := (A.keep i i).mpr (.refl _)

theorem atGive (l : ρ ∈ᵛ K.names) (r : δ ∈ᵛ K.rows) {t p q : K.Token}
    (h : K.records (moved (give t) keep p q)) :
    K.Check p (K.addN ρ (K.val ρ t.val)) δ ↔ K.Check q ρ δ := by
  have i := bindIn l (valIn l t.property)
  exact (recordMove (give t) keep p q).mp h _ _ δ δ l i r r
    ((K.termSupply.give l i t.property).mpr (.refl _)) (atKeep K.rowSupply r)

theorem inspectQuantifiers (K : Carrier U) :
    Reflection.Closed K.alphabet quantifiers K.records := by
  refine ⟨?_,?_,?_,?_,?_,?_⟩
  · intro p f
    apply prove (p := allN p)
    intro ρ δ l r
    exact (eachH l r).mpr fun _ h => proofAt (p := p) f (bindIn l h) r
  · intro p f
    apply prove (p := allP p)
    intro ρ δ l r
    exact (everyH l r).mpr fun _ h => proofAt (p := p) f l (bindIn r h)
  · intro p t q f
    apply prove (p := arrow (allN p) q)
    intro ρ δ l r
    apply (arrowH l r).mpr
    intro g
    exact (atGive l r (t := t) (p := p) (q := q) f).mp
      ((eachH l r).mp g _ (valIn l t.property))
  · intro p i q f
    apply prove (p := arrow (allP p) q)
    intro ρ δ l r
    apply (arrowH l r).mpr
    intro g
    have a := applyIn r i.property
    have u := bindIn r a
    have k := (K.rowSupply.give r u i.property).mpr (.refl _)
    exact ((recordMove keep (give i) p q).mp f ρ ρ _ _ l l r u
      (atKeep K.termSupply l) k).mp ((everyH l r).mp g _ a)
  · intro p s q f
    apply prove (p := arrow (allN (arrow s q)) (arrow p (allN q)))
    intro ρ δ l r
    apply (arrowH l r).mpr
    intro g
    apply (arrowH l r).mpr
    intro u
    apply (eachH l r).mpr
    intro x t
    have a := bindIn l t
    have e := (K.termSupply.skip a l).mpr ⟨x,t,.refl _⟩
    have k := (recordMove skip keep p s).mp f _ _ δ δ a l r r e (atKeep K.rowSupply r)
    exact (arrowH a r).mp ((eachH l r).mp g x t) (k.mp u)
  intro p s q f
  apply prove (p := arrow (allP (arrow s q)) (arrow p (allP q)))
  intro ρ δ l r
  apply (arrowH l r).mpr
  intro g
  apply (arrowH l r).mpr
  intro u
  apply (everyH l r).mpr
  intro x t
  have a := bindIn r t
  have e := (K.rowSupply.skip a r).mpr ⟨x,t,.refl _⟩
  have k := (recordMove keep skip p s).mp f ρ ρ _ _ l l a r (atKeep K.termSupply l) e
  exact (arrowH l a).mp ((everyH l r).mp g x t) (k.mp u)

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
