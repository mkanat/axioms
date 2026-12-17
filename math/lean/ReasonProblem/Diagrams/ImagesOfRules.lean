import ReasonProblem.Diagrams.TestedPowers

/-! The same written families admit images by any written relation on rules
that respects answers. Even arbitrary relations can be used. The resulting
family remains a condition on rules. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Patterns.Formulas
open Sign FiniteProof FiniteProof.Comparison
open Space hiding up read

variable {V : Type} (ρ : Env V)

def Relation (q : Comparison.Binary V) :=
  ∀ i j a b, (Rule.fromText i).Same (Rule.fromText j) →
    (Rule.fromText a).Same (Rule.fromText b) →
    run grammar ρ q i a → run grammar ρ q j b

def swap : Option (Option V) → Expr (Option (Option V)) :=
  place (place (fun i => shift (some i)) head) (up head)

def image (p : Comparison.Unary V) (q : Comparison.Binary V) : Comparison.Unary V :=
  .ex (.both (sub (under shift) p) (sub swap q))

theorem imageAt (p : Comparison.Unary V) (q : Comparison.Binary V) (u : Sign) :
    test grammar ρ (image p q) u ↔ ∃ i, test grammar ρ p i ∧ run grammar ρ q i u := by
  apply exists_congr
  intro i
  refine and_congr ?_ ?_
  · apply eval_sub
    rintro (_|_) <;> rfl
  apply eval_sub
  rintro (_|_|_) <;> rfl

theorem imageRespects (p : Comparison.Unary V) {q : Comparison.Binary V} (k : Relation ρ q) :
    Extensional ρ (image p q) := by
  intro a b e t
  obtain ⟨i,h,g⟩ := (imageAt _ _ _ _).mp t
  exact (imageAt _ _ _ _).mpr ⟨i,h,k i i _ _ (Rule.self _) e g⟩

theorem images {p : Comparison.Unary V} {q : Comparison.Binary V}
    (h : Extensional ρ p) (k : Relation ρ q) :
    ∃ m, Extensional ρ m ∧ Together (For ρ m)
      (fun u => ∃ r : Rule, For ρ p r ∧ run grammar ρ q r.text u.text) := by
  refine ⟨_,imageRespects ρ p k,fun u => (imageAt ρ _ _ _).trans ⟨?_,?_⟩⟩
  · rintro ⟨i,g,d⟩
    have e : (Rule.fromText i).Same (Rule.fromText (Rule.fromText i).text) := by
      rw [Rule.retrieve]
      exact Rule.self _
    exact ⟨_,(canonical _ h _).mp g,k _ _ _ _ e (Rule.self _) d⟩
  rintro ⟨r,g,d⟩
  exact ⟨r.text,g,d⟩

end Patterns.Formulas

end ReasonProblem.Diagrams.Reflection
