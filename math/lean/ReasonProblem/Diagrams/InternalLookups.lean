import ReasonProblem.Diagrams.ReadingRules

/-! Check the six sign lookup rules against the internally represented
assignments. The last rule uses both a lookup and a weakening of a term. -/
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

theorem inspectN (K : Carrier U) : Reflection.Closed K.alphabet readSign K.records := by
  refine ⟨?_,?_,?_,?_,?_,?_⟩
  · intro i
    apply (recordN keep i (letter i)).mpr
    intro ρ σ l r k
    have e := (K.termSupply.keep l r).mp k
    exact (pullEq e.symm (.refl i.val)).trans (valLetter l i.property).symm
  · intro i
    apply (recordN skip i (letter (after i))).mpr
    intro ρ σ l r k
    obtain ⟨x,_,e⟩ := (K.termSupply.skip l r).mp k
    exact ((tail r x K.blank i.property).symm.trans
      (pullEq e.symm (.refl _))).trans (valLetter l (joined K.blank i.property)).symm
  · intro t
    apply (recordN (give t) nil t).mpr
    intro ρ σ l r k
    have e := (K.termSupply.give l r t.property).mp k
    exact (pullEq e (.refl empty)).trans (K.head (valIn l t.property) ρ)
  · intro t i
    apply (recordN (give t) (after i) (letter i)).mpr
    intro ρ σ l r k
    have e := (K.termSupply.give l r t.property).mp k
    exact (pullEq e (.refl _)).trans ((tail l _ K.blank i.property).trans
      (valLetter l i.property).symm)
  · intro s
    apply (recordN (lift s) nil (letter nil)).mpr
    intro ρ σ l r k
    obtain ⟨a,b,x,_,_,t,p,q,_⟩ := (K.termSupply.lift l r s.property).mp k
    have u := (pullEq q (.refl empty)).trans (K.head t b)
    have v := (pullEq p (.refl empty)).trans (K.head t a)
    exact (u.trans v.symm).trans (valLetter l K.blank).symm
  intro s i t u f g
  have a := (recordN s i t).mp f
  have b := (recordMap skip t u).mp g
  apply (recordN (lift s) (after i) u).mpr
  intro ρ σ l r k
  obtain ⟨d,e,x,j,m,n,p,q,h⟩ := (K.termSupply.lift l r s.property).mp k
  have v := (pullEq q (.refl _)).trans (tail m x K.blank i.property)
  have w := b ρ d l j ((K.termSupply.skip l j).mpr ⟨x,n,p⟩)
  exact v.trans ((a d e j m h).trans w)

theorem inspectP (K : Carrier U) : Reflection.Closed K.alphabet readPredicate K.records := by
  refine ⟨?_,?_,?_,?_,?_,?_⟩
  · intro i
    apply (recordP keep i i).mpr
    intro ρ σ l r k
    exact pullEq ((K.rowSupply.keep l r).mp k).symm (.refl _)
  · intro i
    apply (recordP skip i (after i)).mpr
    intro ρ σ l r k
    obtain ⟨x,_,e⟩ := (K.rowSupply.skip l r).mp k
    exact (tail r x K.blank i.property).symm.trans (pullEq e.symm (.refl _))
  · intro i
    apply (recordP (give i) nil i).mpr
    intro ρ σ l r k
    have e := (K.rowSupply.give l r i.property).mp k
    exact (pullEq e (.refl empty)).trans (K.head (applyIn l i.property) ρ)
  · intro t i
    apply (recordP (give t) (after i) i).mpr
    intro ρ σ l r k
    have e := (K.rowSupply.give l r t.property).mp k
    exact (pullEq e (.refl _)).trans (tail l _ K.blank i.property)
  · intro s
    apply (recordP (lift s) nil nil).mpr
    intro ρ σ l r k
    obtain ⟨a,b,x,_,_,t,p,q,_⟩ := (K.rowSupply.lift l r s.property).mp k
    have u := (pullEq q (.refl empty)).trans (K.head t b)
    have v := (pullEq p (.refl empty)).trans (K.head t a)
    exact u.trans v.symm
  intro s i j f
  have a := (recordP s i j).mp f
  apply (recordP (lift s) (after i) (after j)).mpr
  intro ρ σ l r k
  obtain ⟨d,e,x,m,n,_,p,q,h⟩ := (K.rowSupply.lift l r s.property).mp k
  have v := (pullEq q (.refl _)).trans (tail n x K.blank i.property)
  have w := (pullEq p (.refl _)).trans (tail m x K.blank j.property)
  exact v.trans ((a d e m n h).trans w.symm)

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
