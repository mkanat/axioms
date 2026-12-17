import ReasonProblem.Diagrams.DiagonalTest

/-! Soundness of the finite diagonal proof. For any fixed rule book, parameters
and comparison, the omitted pattern is itself one formula using the original
rule book and parameters. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

namespace Comparison

variable {V : Type} (b : Book) (ρ : Env V)

def test (p : Unary V) (x : Sign) := Eval b (place ρ x) p
def run (q : Binary V) (c x : Sign) := Eval b (place (place ρ c) x) q

theorem coversIff (p : Unary V) (q : Binary V) (c : Sign) :
    test b ρ (covers q p) c ↔ ∀ x, run b ρ q c x ↔ test b ρ p x := by
  apply forall_congr'
  intro x
  have g : Eval b (place (place ρ c) x) (sub (under shift) p) ↔ test b ρ p x := by
    apply eval_sub
    rintro (_|i) <;> rfl
  exact ⟨fun h => ⟨fun u => g.mp (h.1 u),fun u => h.2 (g.mpr u)⟩,
    fun h => ⟨fun u => g.mpr (h.mp u),fun u => h.mpr (g.mp u)⟩⟩

theorem oppositeIff (q : Binary V) (x : Sign) :
    test b ρ (opposite q) x ↔ ¬run b ρ q x x :=
  not_congr (eval_put _ _ q head)

theorem omits (q : Binary V) (c : Sign) :
    ¬∀ x, run b ρ q c x ↔ test b ρ (opposite q) x :=
  fun h => (missing (b := b) (h := yes) q).sound ρ id c ((coversIff _ _ _ _ _).mpr h)

theorem noUniversal (q : Binary V) :
    ¬∀ p : Unary V, ∃ c, ∀ x, run b ρ q c x ↔ test b ρ p x := by
  intro g
  obtain ⟨c,k⟩ := g (opposite q)
  exact omits b ρ q c k

theorem atName (q : Binary V) (c : Sign) :
    ¬(run b ρ q c c ↔ test b ρ (opposite q) c) := by
  intro m
  have h := m.trans (oppositeIff b ρ q c)
  have n := fun p => h.mp p p
  exact n (h.mpr n)

end Comparison

end FiniteProof

end ReasonProblem.Diagrams.Reflection
