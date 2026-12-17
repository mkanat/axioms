import ReasonProblem.Diagrams.ActionsRepresentedOnLiterals

/-! On an actual bracket, decomposing the internal literal gives
its actual two parts. Comparing those parts internally agrees with the
external comparison of writings. -/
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

def side {D : Type} (b : Bool) (x y : D) := if b then x else y

theorem readPart (K : Carrier U) (b : Bool) : Expressible K (part b) := by
  refine ⟨fun x z => (x ≈ᵛ empty ∧ z ≈ᵛ empty) ∨
     ∃ a c, a ∈ᵛ K.signs ∧ c ∈ᵛ K.signs ∧ x ≈ᵛ K.bracket a c ∧ z ≈ᵛ side b a c,?_,?_⟩
  · intro C x z i j
    apply Says.or ((i.eq (.param _)).and (j.eq (.param _)))
    apply Says.existsOne
    apply Says.existsOne
    have a := (Term.here C).old
    have c := Term.here C.more
    apply Says.and (a.mem (.param _))
    apply Says.and (c.mem (.param _))
    apply Says.and (i.old.old.eq (K.bracketTerm a c))
    cases b
    · exact j.old.old.eq c
    exact j.old.old.eq a
  rintro (_|⟨x,y⟩) z
  · refine ⟨?_,fun e => .inl ⟨.refl _,e⟩⟩
    rintro (⟨_,v⟩|⟨a,c,_,_,t,_⟩)
    · exact v
    exact (K.apart a c t.symm).elim
  constructor
  · rintro (⟨t,_⟩|⟨a,c,g,h,t,u⟩)
    · exact (K.apart _ _ t).elim
    obtain ⟨l,r⟩ := parts (K.lit x) (K.lit y) g h t
    cases b
    · exact u.trans r.symm
    exact u.trans l.symm
  intro v
  refine .inr ⟨_,_,K.lit x,K.lit y,.refl _,?_⟩
  cases b <;> exact v

theorem sameParts (x y : Sign) : equalParts (fork x y) = true ↔ x = y := by
  change @decide (x = y) (Patterns.isEqual x y) = true ↔ x = y
  cases Patterns.isEqual x y with
  | isTrue h => exact ⟨fun _ => h,fun _ => rfl⟩
  | isFalse h => exact ⟨fun e => (Bool.false_ne_true e).elim,fun t => (h t).elim⟩

theorem checkParts (K : Carrier U) : Available K equalParts := by
  refine ⟨fun x => ∃ y, y ∈ᵛ K.signs ∧ x ≈ᵛ K.bracket y y,?_,?_⟩
  · intro C x i
    apply Says.existsOne
    have y := Term.here C
    exact (y.mem (.param _)).and (i.old.eq (K.bracketTerm y y))
  rintro (_|⟨x,y⟩)
  · exact ⟨fun ⟨z,_,e⟩ => (K.apart _ _ e.symm).elim,fun e => (Bool.false_ne_true e).elim⟩
  apply Iff.trans _ (sameParts x y).symm
  constructor
  · rintro ⟨_,m,e⟩
    obtain ⟨l,r⟩ := parts (K.lit x) (K.lit y) m m e
    exact K.literalInj _ _ (l.trans r.symm)
  rintro rfl
  exact ⟨_,K.lit _,.refl _⟩

end Machine

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
