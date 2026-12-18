import ReasonProblem.Diagrams.ComparisonsWithinOneRow

/-! Expand the quantified representative test in the written question. Each bound
variable ranges over internal terms and has the equality of the model. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin.Drawing
open Sign
set_option linter.concreteInstances false

section
namespace Reading
open Space Answers
open FiniteProof (replace)
open Reflection.Change.Specification (upAt existsRow)
variable {N V : Type} (ρ : N → Word) (δ : V → Sign)

theorem someAt [Cases] (p : Sentence (Option N) V) :
    Means (someN p) ρ δ ↔ ∃ x, Means p (place ρ x) δ :=
  ⟨fun k => (Cases.em _).resolve_right (fun h => k fun x g => h ⟨x,g⟩),
    fun ⟨x,h⟩ k => k x h⟩

theorem byThree (p x y i j k : Pattern N) :
    Means (representatives p x y i j k) ρ δ ↔
      Grammar.Uses (replace ρ p) (replace ρ i) ∧
      Grammar.Uses (replace ρ x) (replace ρ j) ∧
      Grammar.Uses (replace ρ y) (replace ρ k) ∧
      Answers.Different (replace ρ i) (replace ρ j) (replace ρ k) :=
  and_congr (Grammar.tests ρ δ (uses p i)) (and_congr (Grammar.tests ρ δ (uses x j))
    (and_congr (Grammar.tests ρ δ (uses y k)) Iff.rfl))

variable [Cases]

theorem witnesses (p x y : Pattern N) :
    Means (represented p x y) ρ δ ↔ Witnesses (replace ρ p) (replace ρ x) (replace ρ y) := by
  apply (someAt _ _ _).trans
  apply exists_congr
  intro i
  apply (someAt _ _ _).trans
  apply exists_congr
  intro j
  apply (someAt _ _ _).trans
  apply exists_congr
  intro k
  apply (byThree _ _ _ _ _ _ _ _).trans
  have t (a : Pattern N) : replace (place (place (place ρ i) j) k) (up3 a) = replace ρ a :=
    (upAt _ _ _).trans ((upAt _ _ _).trans (upAt _ _ _))
  rw [t,t,t]
  exact Iff.rfl

theorem asked (s p x y : Pattern N) : Means (ask s p x y) ρ δ ↔
    Answers.Ask (replace ρ s) (replace ρ p) (replace ρ x) (replace ρ y) :=
  and_congr (Grammar.tests ρ δ (form s p))
    (and_congr (Grammar.tests ρ δ (form s x)) (and_congr (Grammar.tests ρ δ (form s y))
    (and_congr (not_congr (Grammar.tests ρ δ (same s p x)))
    (and_congr (not_congr (Grammar.tests ρ δ (same s p y)))
    (and_congr (not_congr (Grammar.tests ρ δ (same s x y))) (witnesses ρ δ p x y))))))

end Reading
end

/-! Two non-interchangeable subjects have one pair of alternatives for which both
questions are legal and the weak directions disagree. -/
section
namespace Reading
open Space Answers
open FiniteProof (replace)
open Reflection.Change.Specification (upAt existsRow)
variable {N V : Type} (ρ : N → Word) (δ : V → Sign)

theorem agreeAt (p q : Sentence N V) :
    Means (agree p q) ρ δ ↔ (Means p ρ δ ↔ Means q ρ δ) :=
  ⟨fun k => ⟨k.1,k.2⟩,fun k => ⟨k.mp,k.mpr⟩⟩

theorem transferIff {a b c d : Prop} (l : a ↔ b) (r : c ↔ d) : (a ↔ c) ↔ (b ↔ d) :=
  ⟨fun t => l.symm.trans (t.trans r),fun t => l.trans (t.trans r.symm)⟩

theorem tells [Cases] (s : Pattern N) (r : V) (p q : Pattern N) :
    Means (tellApart s r p q) ρ δ ↔
      Tells (replace ρ s) (δ r) (replace ρ p) (replace ρ q) := by
  unfold tellApart
  apply (someAt _ _ _).trans
  apply exists_congr
  intro x
  apply (someAt _ _ _).trans
  apply exists_congr
  intro y
  let σ := place (place ρ x) y
  have t (a : Pattern N) : replace σ (up2 a) = replace ρ a :=
    (upAt _ _ _).trans (upAt _ _ _)
  have i (a : Pattern N) : Means (ask (up2 s) (up2 a) (up newVar) newVar) σ δ ↔
      Answers.Ask (replace ρ s) (replace ρ a) x y := by
    apply (asked σ δ _ _ _ _).trans
    rw [t,t]
    exact Iff.rfl
  have j (a : Pattern N) : Means (weak r (up2 a) (up newVar) newVar) σ δ ↔
      Weak (δ r) (replace ρ a) x y := by
    change Weak (δ r) (replace σ (up2 a)) x y ↔ _
    rw [t]
  exact and_congr (i p) (and_congr (i q)
    (not_congr ((agreeAt σ δ _ _).trans (transferIff (j p) (j q)))))

abbrev AtInput (s : Word) (r : Sign) (p : Sentence (Option Empty) (Option Empty)) :=
  Means p (place Empty.elim s) (place Empty.elim r)

end Reading
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
