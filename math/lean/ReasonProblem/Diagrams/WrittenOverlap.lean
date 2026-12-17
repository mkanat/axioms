import ReasonProblem.Diagrams.FamilyOfTests

/-! An overlap of two supplied extensional families has one finite formula. A
fixed family also has a formula comparing it with every one of the singleton
probes, with the address as an input. -/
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

def overlap (p q : Comparison.Unary V) : Claim V := .ex (.both p q)

theorem canonical {p : Comparison.Unary V} (h : Extensional ρ p) (s : Sign) :
    test grammar ρ p s ↔ For ρ p (Rule.fromText s) := by
  have k : (Rule.fromText s).Same (Rule.fromText (Rule.fromText s).text) := by
    rw [Rule.retrieve]
    exact Rule.self _
  exact ⟨h _ _ k,h _ _ k.flip⟩

theorem overlapAt {p q : Comparison.Unary V} (h : Extensional ρ p) (k : Extensional ρ q) :
    Eval grammar ρ (overlap p q) ↔ Meets (For ρ p) (For ρ q) :=
  ⟨fun ⟨s,a,b⟩ => ⟨_,(canonical _ h s).mp a,(canonical _ k s).mp b⟩,
    fun ⟨r,a,b⟩ => ⟨r.text,a,b⟩⟩

def probes (p : Comparison.Unary V) : Comparison.Unary V :=
  .ex (.both (sub (under shift) p) (pick (up head) head))

theorem probesAt {p : Comparison.Unary V} (h : Extensional ρ p) (x : Sign) :
    test grammar ρ (probes p) x ↔ Meets (For ρ p) (For ρ (singleton x)) := by
  apply Iff.trans _ (overlapAt _ h (singletonRespects _ _))
  apply exists_congr
  intro u
  refine and_congr ?_ ((pickIff _ _ _).trans (oneTest ρ x u).symm)
  apply eval_sub
  rintro (_|_) <;> rfl

theorem probingFamily (p : Comparison.Unary V) (x : Sign) :
    test grammar ρ (probes (family p)) x ↔ test grammar ρ p x :=
  (probesAt _ (familyRespects _ _) x).trans (recovery _ _ _)

theorem allSupplied :
    ∀ p : Comparison.Unary V, Extensional ρ p →
      ∃ q : Comparison.Unary V, ∀ x,
        test grammar ρ q x ↔ Meets (For ρ p) (For ρ (singleton x)) :=
  fun p k => ⟨probes p,probesAt _ k⟩

end Patterns.Formulas

end ReasonProblem.Diagrams.Reflection
