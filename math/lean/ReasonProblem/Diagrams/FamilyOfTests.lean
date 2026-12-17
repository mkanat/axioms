import ReasonProblem.Diagrams.SingletonTests

/-! To each written condition on addresses associate a written family of finite
rules. Its members give a single affirmative answer at an address that passes
the condition. Comparing this family to a singleton recovers the condition
itself. -/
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

def family (p : Comparison.Unary V) : Comparison.Unary V :=
  .ex (.both (sub (under shift) p) (pick head (up head)))

theorem familyAt (p : Comparison.Unary V) (s : Sign) :
    test grammar ρ (family p) s ↔
      ∃ x, test grammar ρ p x ∧ (Rule.just x).Same (Rule.fromText s) := by
  apply exists_congr
  intro x
  refine and_congr ?_ (pickIff _ _ _)
  apply eval_sub
  rintro (_|_) <;> rfl

theorem familyRespects (p : Comparison.Unary V) : Extensional ρ (family p) := by
  intro a b h m
  obtain ⟨x,k,n⟩ := (familyAt _ _ _).mp m
  exact (familyAt _ _ _).mpr ⟨x,k,n.link h⟩

theorem memberAt (p : Comparison.Unary V) (r : Rule) :
    For ρ (family p) r ↔ ∃ x, test grammar ρ p x ∧ (Rule.just x).Same r := by
  apply (familyAt ρ p r.text).trans
  rw [Rule.retrieve]

theorem sameAnswer {x y : Sign} (h : (Rule.just x).Same (Rule.just y)) : x = y :=
  Rule.only.mp ((h x).mp (Rule.only.mpr rfl))

theorem recovery (p : Comparison.Unary V) (x : Sign) :
    Meets (For ρ (family p)) (For ρ (singleton x)) ↔ test grammar ρ p x := by
  apply (exists_congr (fun r => and_congr Iff.rfl (singletonAt ρ x r))).trans
  apply (atOne (respects ρ (familyRespects _ _)) _).trans
  apply (memberAt _ _ _).trans
  refine ⟨?_,fun k => ⟨x,k,Rule.self _⟩⟩
  rintro ⟨y,k,m⟩
  cases sameAnswer m
  exact k

theorem missingFamily (q : Comparison.Binary V) :
    ∃ p : Comparison.Unary V, Extensional ρ p ∧
      ∀ c, ¬(run grammar ρ q c c ↔ Meets (For ρ p) (For ρ (singleton c))) :=
  ⟨family (opposite q),familyRespects _ _,
    fun c k => atName grammar ρ q c (k.trans (recovery _ _ _))⟩

theorem noUniform (q : Comparison.Binary V) :
    ¬∀ p : Comparison.Unary V, Extensional ρ p →
      ∃ c, ∀ x, run grammar ρ q c x ↔ Meets (For ρ p) (For ρ (singleton x)) := by
  intro h
  obtain ⟨p,k,u⟩ := missingFamily ρ q
  obtain ⟨c,t⟩ := h p k
  exact u c (t c)

end Patterns.Formulas

end ReasonProblem.Diagrams.Reflection
