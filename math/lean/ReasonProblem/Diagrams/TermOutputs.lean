import ReasonProblem.Diagrams.TermEquations

/-! Comparison of an arbitrary internal sign with a fixed literal is decidable
by following the literal. Structural induction then proves that every term
code, including a malformed one, has a sign as its value. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

variable {x y ρ s : Obj U}

theorem literalCase (n : Sign) (i : x ∈ᵛ K.signs) :
    x ≈ᵛ K.literal n ∨ ¬x ≈ᵛ K.literal n := by
  induction n generalizing x with
  | tip =>
    rcases shape i with e|⟨a,b,_,_,e⟩
    · exact .inl e
    exact .inr (fun h => K.apart a b (e.symm.trans h))
  | fork n m ih jh =>
    rcases shape i with e|⟨a,b,l,r,e⟩
    · exact .inr (fun h => K.apart (K.literal n) (K.literal m) (h.symm.trans e))
    rcases ih l with p|p
    · rcases jh r with q|q
      · exact .inl (e.trans (K.bracketEq p q))
      exact .inr (fun h => q (parts l r (K.lit n) (K.lit m) (e.symm.trans h)).2)
    exact .inr (fun h => p (parts l r (K.lit n) (K.lit m) (e.symm.trans h)).1)

theorem defaultVal (i : ρ ∈ᵛ K.names) (j : s ∈ᵛ K.signs)
    (f : ∀ t, ¬K.Valuation s K.evaluate.table ρ t) : K.val ρ s ∈ᵛ K.signs :=
  K.blank.left (valSpec i j K.blankIn
    (fun t _ => ⟨fun p => (f t p).elim,fun k => (nothing k).elim⟩)).symm

theorem bracketValue (i : ρ ∈ᵛ K.names) (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs)
    (h : K.Below (fun t => K.val ρ t ∈ᵛ K.signs) y) :
    K.val ρ (K.bracket x y) ∈ᵛ K.signs := by
  rcases literalCase Ink.name l with p|p
  · have e := (K.valEq (Equal.refl ρ) (K.bracketEq p (.refl y))).trans (valLetter i r)
    exact (applyIn i r).left e.symm
  rcases literalCase Ink.literal l with q|q
  · have e := (K.valEq (Equal.refl ρ) (K.bracketEq q (.refl y))).trans (valQuote i r)
    exact r.left e.symm
  have bad (k : ∀ a b, a ∈ᵛ K.signs → b ∈ᵛ K.signs →
      ¬K.bracket x y ≈ᵛ K.two Ink.pair a b) : K.val ρ (K.bracket x y) ∈ᵛ K.signs := by
    apply defaultVal i (joined l r)
    rintro _ (⟨_,j,e,_⟩|⟨_,j,e,_⟩|⟨a,b,u,v,e,_⟩)
    · exact p (parts l r (K.lit _) j e).1
    · exact q (parts l r (K.lit _) j e).1
    exact k a b u v e
  rcases literalCase Ink.pair l with k|k
  · rcases shape r with m|⟨a,b,u,v,m⟩
    · exact bad fun a b u v e => K.apart a b
        ((parts l r (K.lit Ink.pair) (joined u v) e).2.symm.trans m)
    obtain ⟨f,g⟩ := h a b u v m
    have e := (K.valEq (Equal.refl ρ) (K.bracketEq k m)).trans (valPair i u v)
    exact (joined f g).left e.symm
  exact bad fun _ _ u v e => k (parts l r (K.lit _) (joined u v) e).1

theorem valIn (i : ρ ∈ᵛ K.names) (j : s ∈ᵛ K.signs) : K.val ρ s ∈ᵛ K.signs := by
  let P := fun x => K.val ρ x ∈ᵛ K.signs
  have f : Property P := fun k => (K.valTerm (.param _) k).mem (.param _)
  have u : FormulaFor (fun t => P t ∧ K.Below P t) :=
    (f (.here _)).and (K.belowFormula f (.here _))
  apply And.left (b := K.Below P s)
  apply K.induction u _ _ s j
  · refine ⟨defaultVal i K.blank ?_,Below.zero K⟩
    exact fun _ => denyBoth blankOne (denyBoth blankOne blankTwo)
  intro a b l r h k
  exact ⟨bracketValue i l r k.2,Below.pair (Property.form f) l r h.1 k.1⟩

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
