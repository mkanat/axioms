import ReasonProblem.Diagrams.EliminatingNewLetters

/-! Double negation with a variable conclusion. Taking the conclusion to be
falsity recovers ordinary double negation. A covered disjunction need never be
turned into a decision in the metatheory. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Check Coding
open FiniteProof hiding no

variable {R P Q T : Prop}

def Cover (R P : Prop) := (P → R) → R

namespace Cover

theorem give (p : P) : Cover R P := fun k => k p

theorem done (r : R) : Cover R P := fun _ => r

theorem map (p : Cover R P) (f : P → Q) : Cover R Q := fun k => p fun t => k (f t)

theorem bind (p : Cover R P) (f : P → Cover R Q) : Cover R Q :=
  fun k => p fun t => f t k

theorem pair (p : Cover R P) (q : Cover R Q) : Cover R (P ∧ Q) :=
  p.bind fun t => q.map fun u => ⟨t,u⟩

theorem alternative (R P : Prop) : Cover R (P ∨ (P → R)) :=
  fun k => k (.inr fun t => k (.inl t))

theorem collapse (p : Cover R (Cover R P)) : Cover R P := p.bind id

theorem toGoal : Cover R R ↔ R := ⟨fun t => t id,give⟩

theorem repeated : Cover R (Cover R P) ↔ Cover R P := ⟨collapse,give⟩

theorem allCases (em : Space.ClassicalCases) (P : Prop) : Cover False P ↔ P := by
  refine ⟨fun h => ?_,give⟩
  exact (em P).elim id fun k => (h k).elim

end Cover

def Stable (R P : Prop) := Cover R P → P

namespace Stable

theorem base (R : Prop) : Stable R R := fun k => k id
theorem covered (R P : Prop) : Stable R (Cover R P) := Cover.collapse
theorem result (p : Stable R P) (r : R) : P := p (.done r)
theorem both (p : Stable R P) (q : Stable R Q) : Stable R (P ∧ Q) :=
  fun k => ⟨p (k.map And.left),q (k.map And.right)⟩
theorem arrow (q : Stable R Q) (P : Prop) : Stable R (P → Q) :=
  fun k h => q (k.map fun t => t h)
theorem all {D : Type} {F : D → Prop} (h : ∀ x, Stable R (F x)) : Stable R (∀ x, F x) :=
  fun k x => h x (k.map fun t => t x)

end Stable

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
