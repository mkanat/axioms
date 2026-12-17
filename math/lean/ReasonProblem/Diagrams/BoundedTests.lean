import ReasonProblem.Diagrams.NoCoding

/-! If the numerical atoms are bounded formulas then one bounded instance of
Separation is already impossible. Track every quantifier in the translation. -/
namespace ReasonProblem.Diagrams.Coding
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

inductive Limited : {V : Type} → Formula V → Prop where
  | equal {V : Type} (x y : V) : Limited (.equal x y)
  | member {V : Type} (x y : V) : Limited (.member x y)
  | bot {V : Type} : Limited (V := V) .bot
  | and {V : Type} {p q : Formula V} : Limited p → Limited q → Limited (.and p q)
  | or {V : Type} {p q : Formula V} : Limited p → Limited q → Limited (.or p q)
  | imp {V : Type} {p q : Formula V} : Limited p → Limited q → Limited (.imp p q)
  | ex {V : Type} (x : V) {p : Formula (Option V)} :
      Limited p → Limited (.ex (.and (.member none (some x)) p))
  | all {V : Type} (x : V) {p : Formula (Option V)} :
      Limited p → Limited (.all (.imp (.member none (some x)) p))

variable {D O I N V W : Type} {E M : D → D → Prop} {F : Frame E M O I}

theorem Limited.move {p : Formula V} (h : Limited p) (f : V → W) : Limited (rename p f) := by
  induction h generalizing W with
  | equal => exact .equal _ _
  | member => exact .member _ _
  | bot => exact .bot
  | and _ _ ih jh => exact .and (ih _) (jh _)
  | or _ _ ih jh => exact .or (ih _) (jh _)
  | imp _ _ ih jh => exact .imp (ih _) (jh _)
  | ex x _ ih => exact .ex (f x) (ih (liftVar f))
  | all x _ ih => exact .all (f x) (ih (liftVar f))

def BoundedLanguage (s : Language I O) := ∀ o, Limited (s.text o)

theorem limited_translation {s : Language I O} (h : BoundedLanguage s)
    (q : Query O N V) (c : I → W) (n : N → W) (v : V → W) :
    Limited (translate s q c n v) := by
  induction q generalizing W with
  | atom o i j k => exact (h o).move _
  | bit => exact .member _ _
  | bot => exact .bot
  | and _ _ ih jh => exact .and (ih _ _ _) (jh _ _ _)
  | or _ _ ih jh => exact .or (ih _ _ _) (jh _ _ _)
  | imp _ _ ih jh => exact .imp (ih _ _ _) (jh _ _ _)
  | exN _ ih => exact .ex _ (ih _ _ _)
  | allN _ ih => exact .all _ (ih _ _ _)
  | exP _ ih => exact .ex _ (ih _ _ _)
  | allP _ ih => exact .all _ (ih _ _ _)

def LimitedSeparation (E M : D → D → Prop) :=
  ∀ (W : Type) (φ : Formula (Option W)), Limited φ → ∀ (ρ : W → D) (p : D),
    ∃ b, ∀ x, M x b ↔ M x p ∧ Holds E M φ (place ρ x)

namespace Presentation
variable (A : Presentation F V)

/-- A reassociation places the bound first, exactly as required by Limited. -/
def guarded : Formula (Option (Option I)) :=
  .imp (.ex (.and (.member first (up3 F.lang.predicates))
    (.and (.and (A.lookup third) A.compareDigits) (A.lookup second)))) .bot

theorem guarded_iff (ρ : Option (Option I) → D) :
    Holds E M A.guarded ρ ↔ Holds E M A.bad ρ := by
  constructor
  · rintro h ⟨s,⟨p,q⟩,k⟩
    exact h ⟨s,p,q,k⟩
  rintro h ⟨s,p,q,k⟩
  exact h ⟨s,⟨p,q⟩,k⟩

theorem guarded_limited (h : BoundedLanguage F.lang) : Limited A.guarded := by
  have lookupBound : ∀ t, Limited (A.lookup t) := fun t => limited_translation h _ _ _ _
  have digitBound : Limited A.digit := limited_translation h _ _ _ _
  have eqBound : Limited A.compareDigits := .all _
    (.and (.imp digitBound (.member _ _)) (.imp (.member _ _) digitBound))
  exact .imp (.ex _ (.and (.and (lookupBound third) eqBound) (lookupBound second))) .bot

include A in
theorem no_limited_separation (h : BoundedLanguage F.lang) : ¬LimitedSeparation E M := by
  intro sep
  obtain ⟨b,_,p⟩ := A.covers F.p
  obtain ⟨d,t⟩ := sep _ _ (A.guarded_limited h) (place F.env b) F.p
  exact A.omitted p ⟨d,fun x => (t x).trans (and_congr Iff.rfl (A.guarded_iff _))⟩

end Presentation

namespace Codes
variable (A : Codes F V) (ops : Numerals F.source)
include A ops in
theorem no_limited_separation (o : Ordinals F) (h : BoundedLanguage F.lang) :
    ¬LimitedSeparation E M := (A.presentation ops o).no_limited_separation h

end Codes

end ReasonProblem.Diagrams.Coding
