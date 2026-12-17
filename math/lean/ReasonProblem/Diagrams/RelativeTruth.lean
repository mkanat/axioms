import ReasonProblem.Diagrams.ClausesOfDecisions

/-! Interpret falsity by a variable proposition. Use the corresponding double
negation on atoms, alternatives and witnesses. This interpretation is stable
and specializes to ordinary truth with classical cases and falsity. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Check Coding
open FiniteProof hiding no

open Henkin

variable {R P Q : Prop} {V W : Type} {B : Candidate}

theorem coverCongr (h : P ↔ Q) : Cover R P ↔ Cover R Q :=
  ⟨fun g => g.map h.mp,fun g => g.map h.mpr⟩

def Truth (R : Prop) (B : Candidate) : {V : Type} → Formula V → (V → B.D) → Prop
  | _,.equal i j,ρ => Cover R (B.eq (ρ i) (ρ j))
  | _,.member i j,ρ => Cover R (B.mem (ρ i) (ρ j))
  | _,.bot,_ => R
  | _,.and p q,ρ => Truth R B p ρ ∧ Truth R B q ρ
  | _,.or p q,ρ => Cover R (Truth R B p ρ ∨ Truth R B q ρ)
  | _,.imp p q,ρ => Truth R B p ρ → Truth R B q ρ
  | _,.all p,ρ => ∀ x, Truth R B p (place ρ x)
  | _,.ex p,ρ => Cover R (∃ x, Truth R B p (place ρ x))

def Reads (R : Prop) (B : Candidate) (p : Statement) := Truth R B p Empty.elim

theorem stable (R : Prop) (B : Candidate) (p : Formula V) (ρ : V → B.D) :
    Stable R (Truth R B p ρ) := by
  induction p with
  | equal | member | or | ex => exact .covered _ _
  | bot => exact .base _
  | and _ _ l r => exact (l ρ).both (r ρ)
  | imp _ _ _ r => exact (r ρ).arrow _
  | all _ k => exact .all (fun x => k (place ρ x))

theorem ordinary (em : Space.ClassicalCases) (B : Candidate) (p : Formula V) (ρ : V → B.D) :
    Truth False B p ρ ↔ Holds B.eq B.mem p ρ := by
  induction p with
  | equal | member => exact Cover.allCases em _
  | bot => exact Iff.rfl
  | and _ _ l r => exact and_congr (l ρ) (r ρ)
  | or _ _ l r => exact (Cover.allCases em _).trans (or_congr (l ρ) (r ρ))
  | imp _ _ l r => exact imp_congr (l ρ) (r ρ)
  | all _ k => exact forall_congr' fun x => k (place ρ x)
  | ex _ k => exact (Cover.allCases em _).trans (exists_congr fun x => k (place ρ x))

theorem truthRename (B : Candidate) (p : Formula V) (f : V → W)
    (ρ : W → B.D) (σ : V → B.D) (h : ∀ i, ρ (f i) = σ i) :
    Truth R B (rename p f) ρ ↔ Truth R B p σ := by
  induction p generalizing W with
  | equal i j =>
    apply coverCongr
    exact Iff.of_eq (congrArg₂ B.eq (h i) (h j))
  | member i j =>
    apply coverCongr
    exact Iff.of_eq (congrArg₂ B.mem (h i) (h j))
  | bot => exact Iff.rfl
  | and _ _ l r => exact and_congr (l _ _ _ h) (r _ _ _ h)
  | or _ _ l r => exact coverCongr (or_congr (l _ _ _ h) (r _ _ _ h))
  | imp _ _ l r => exact imp_congr (l _ _ _ h) (r _ _ _ h)
  | all _ k | ex _ k =>
    first | apply forall_congr' | apply coverCongr; apply exists_congr
    intro x
    apply k
    rintro (_|i)
    · rfl
    exact h i

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
