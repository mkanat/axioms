import ReasonProblem.Diagrams.InspectionBinders

/-! Evaluation respects equality of internally represented values, and the
constructors satisfy their defining equations. In particular substitution needs
equality of values and no equality of their names. -/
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
variable {ρ : Obj U}

theorem pairV (l : ρ ∈ᵛ K.names) (a b : K.Token) :
    K.val ρ (Raw.combine a b).val ≈ᵛ K.bracket (K.val ρ a.val) (K.val ρ b.val) :=
  valPair l a.property b.property

theorem quoteV (l : ρ ∈ᵛ K.names) (a : K.Token) : K.val ρ (Raw.quote a).val ≈ᵛ a.val :=
  valQuote l a.property

theorem letterV (l : ρ ∈ᵛ K.names) (a : K.Token) : K.val ρ (letter a).val ≈ᵛ pull ρ a.val :=
  valLetter l a.property

theorem inspectEquations (K : Carrier U) :
    Reflection.Closed K.alphabet equations K.records := by
  refine ⟨?_,?_,?_,?_,?_⟩
  · intro t
    apply prove (p := eqn t t)
    intro ρ δ l r
    exact (sameH l r).mpr (.refl _)
  · intro p t u q s f g
    apply prove (p := arrow (eqn t u) (arrow q s))
    intro ρ δ l r
    apply (arrowH l r).mpr
    intro k
    have e := K.bindEq K.signs (Equal.refl ρ) ((sameH l r).mp k)
    apply (arrowH l r).mpr
    intro h
    have v := (atGive l r (p := p) (t := t) (q := q) f).mpr h
    exact (atGive l r (p := p) (t := u) (q := s) g).mp
      ((K.holdsEq (.refl _) e (.refl _)).mp v)
  · intro a b
    apply prove (p := eqn (Raw.quote (put a b)) (Raw.combine (Raw.quote a) (Raw.quote b)))
    intro ρ δ l r
    apply (sameH l r).mpr
    exact (quoteV l (put a b)).trans ((K.bracketEq (quoteV l a) (quoteV l b)).symm.trans
      (pairV l _ _).symm)
  · intro a b
    apply prove (p := no (eqn (Raw.combine a b) (Raw.quote nil)))
    intro ρ δ l r
    apply (noH l r).mpr
    intro h
    exact K.apart _ _ ((pairV l a b).symm.trans (((sameH l r).mp h).trans (quoteV l nil)))
  intro a b x y
  apply prove (p := arrow (eqn (Raw.combine a b) (Raw.combine x y))
    (both (eqn a x) (eqn b y)))
  intro ρ δ l r
  apply (arrowH l r).mpr
  intro h
  have e := (pairV l a b).symm.trans (((sameH l r).mp h).trans (pairV l x y))
  obtain ⟨u,v⟩ := parts (valIn l a.property) (valIn l b.property)
    (valIn l x.property) (valIn l y.property) e
  exact (bothH l r).mpr ⟨(sameH l r).mpr u,(sameH l r).mpr v⟩

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
