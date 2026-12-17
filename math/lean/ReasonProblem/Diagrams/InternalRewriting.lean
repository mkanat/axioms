import ReasonProblem.Diagrams.InternalLookups

/-! Substitution in the interpreted alphabet respects term evaluation and all
the truth clauses, including the changes made at quantifiers. -/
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

theorem inspectTerm (K : Carrier U) : Reflection.Closed K.alphabet writeTerm K.records := by
  refine ⟨?_,?_,?_⟩
  · intro s i t f
    apply (recordMap s (letter i) t).mpr
    intro ρ σ l r k
    exact (valLetter r i.property).trans ((recordN s i t).mp f ρ σ l r k)
  · intro s x
    apply (recordMap s (Raw.quote x) (Raw.quote x)).mpr
    intro ρ σ l r _
    exact (valQuote r x.property).trans (valQuote l x.property).symm
  intro s a b x y f g
  apply (recordMap s (Raw.combine a b) (Raw.combine x y)).mpr
  intro ρ σ l r k
  have p := (recordMap s a x).mp f ρ σ l r k
  have q := (recordMap s b y).mp g ρ σ l r k
  exact (valPair r a.property b.property).trans ((K.bracketEq p q).trans
    (valPair l x.property y.property).symm)

theorem inspectAtom (K : Carrier U) : Reflection.Closed K.alphabet writeAtom K.records := by
  refine ⟨?_,?_,?_⟩
  · intro s z
    apply (recordMove s z nil nil).mpr
    intro ρ σ δ ε l r i j _ _
    exact ⟨fun h => (absurdAt r j h).elim,fun h => (absurdAt l i h).elim⟩
  · intro s z a b x y f g
    apply (recordMove s z (eqn a b) (eqn x y)).mpr
    intro ρ σ δ ε l r i j k _
    have p := (recordMap s a x).mp f ρ σ l r k
    have q := (recordMap s b y).mp g ρ σ l r k
    exact (holdsSame r j a.property b.property).trans
      ((eqEq p q).trans (holdsSame l i x.property y.property).symm)
  intro s z a b x y f g
  apply (recordMove s z (bit a x) (bit b y)).mpr
  intro ρ σ δ ε l r i j k u
  have p := (recordP z a b).mp f δ ε i j u
  have q := (recordMap s x y).mp g ρ σ l r k
  exact (holdsBit r j a.property x.property).trans
    ((memEq q p).trans (holdsBit l i b.property y.property).symm)

theorem inspectFormula (K : Carrier U) :
    Reflection.Closed K.alphabet writeFormula K.records := by
  refine ⟨?_,?_,?_,?_⟩
  · intro s z a b p q f g
    apply (recordMove s z (both a b) (both p q)).mpr
    intro ρ σ δ ε l r i j k u
    have t := (recordMove s z a p).mp f ρ σ δ ε l r i j k u
    have v := (recordMove s z b q).mp g ρ σ δ ε l r i j k u
    exact (holdsBoth r j a.property b.property).trans
      ((and_congr t v).trans (holdsBoth l i p.property q.property).symm)
  · intro s z a b p q f g
    apply (recordMove s z (arrow a b) (arrow p q)).mpr
    intro ρ σ δ ε l r i j k u
    have t := (recordMove s z a p).mp f ρ σ δ ε l r i j k u
    have v := (recordMove s z b q).mp g ρ σ δ ε l r i j k u
    exact (holdsArrow r j a.property b.property).trans
      ((imp_congr t v).trans (holdsArrow l i p.property q.property).symm)
  · intro s z p q f
    apply (recordMove s z (allN p) (allN q)).mpr
    intro ρ σ δ ε l r i j k u
    apply (holdsEach r j p.property).trans
    apply Iff.trans _ (holdsEach l i q.property).symm
    have t (x : Obj U) (h : x ∈ᵛ K.signs) :=
      (recordMove (lift s) z p q).mp f _ _ δ ε (bindIn l h) (bindIn r h) i j
        (K.termSupply.liftIn l r s.property h k) u
    exact ⟨fun a x h => (t x h).mp (a x h),fun a x h => (t x h).mpr (a x h)⟩
  intro s z p q f
  apply (recordMove s z (allP p) (allP q)).mpr
  intro ρ σ δ ε l r i j k u
  apply (holdsEvery r j p.property).trans
  apply Iff.trans _ (holdsEvery l i q.property).symm
  have t (x : Obj U) (h : x ∈ᵛ power K.signs) :=
    (recordMove s (lift z) p q).mp f ρ σ _ _ l r (bindIn i h) (bindIn j h)
      k (K.rowSupply.liftIn i j z.property h u)
  exact ⟨fun a x h => (t x h).mp (a x h),fun a x h => (t x h).mpr (a x h)⟩

theorem inspectRewrite (K : Carrier U) :
    Reflection.Closed K.alphabet rewriteBook K.records :=
  ⟨K.inspectN,K.inspectP,K.inspectTerm,K.inspectAtom,K.inspectFormula⟩

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
