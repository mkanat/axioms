import ReasonSpace.Foundations.Formation
import ReasonSpace.Foundations.Regrouping
import ReasonSpace.Foundations.Questions
import Lean.Elab.Command

/-! Independent statement checks for §§3, 8 and 9. Check constructor types
directly so that adding, removing or changing a premise breaks the audit. -/
open ReasonSpace ReasonSpace.Paper
open Term
universe u

-- Pin the constructors as well as their signatures. A new formation rule
-- would otherwise leave the types of all the old constructors unchanged.
run_cmd do
  let env ← Lean.getEnv
  for (name, expected) in [
    (``Term, [``Term.point, ``Term.joint]),
    (``Formed, [``Formed.single, ``Formed.group]),
    (``Legal, [``Legal.single, ``Legal.group]),
    (``Regroup, [``Regroup.refl, ``Regroup.symm, ``Regroup.trans, ``Regroup.inside,
      ``Regroup.keep, ``Regroup.swap, ``Regroup.exchange])] do
    let some (.inductInfo info) := env.find? name | throwError "Missing inductive {name}"
    unless info.ctors == expected do throwError "Unexpected constructors for {name}"

section
variable {I : Type u}

example : I → Term I := point
example : Term I → Term I → Term I := joint
example (a i : I) [DecidableEq I] : atom a i = if a = i then 1 else 0 := atom_apply a i
example (x y : W I) : pair x y = (2:ℝ)⁻¹ • (x+y) := rfl
example (x y : Term I) : weights (joint x y) = pair (weights x) (weights y) := rfl
example (p y : W I) (k : ℕ) : mix p y k = y + ((2:ℝ)⁻¹)^k • (p-y) := rfl

example : ∀ i : I, Formed (atom i) := Formed.single
example : ∀ {x y : W I}, Formed x → Formed y → x ≠ y → Formed (pair x y) := @Formed.group I
example : ∀ i : I, Legal (point i) := Legal.single
example : ∀ {x y : Term I}, Legal x → Legal y → ¬Regroup x y → Legal (joint x y) :=
  @Legal.group I
example : ∀ x : Term I, Regroup x x := Regroup.refl
example : ∀ {x y : Term I}, Regroup x y → Regroup y x := @Regroup.symm I
example : ∀ {x y z : Term I}, Regroup x y → Regroup y z → Regroup x z := @Regroup.trans I
example : ∀ {x y a b : Term I}, Regroup x a → Regroup y b →
    Regroup (joint x y) (joint a b) := @Regroup.inside I
example : ∀ x : Term I, Regroup (joint x x) x := Regroup.keep
example : ∀ x y : Term I, Regroup (joint x y) (joint y x) := Regroup.swap
example : ∀ x y a b : Term I,
    Regroup (joint (joint x y) (joint a b)) (joint (joint x a) (joint y b)) := Regroup.exchange

variable [Fintype I]

open Filter in
example : ∀ {p : W I}, (∀ᶠ n : ℕ in atTop, ∀ i, ∃ m : ℤ, (m:ℝ) = 2^n * p i) →
    (∑ i, p i) = 1 → (∀ i, 0 ≤ p i) → Valid p := @Valid.mk I _

example : ∀ {p x y : W I}, Valid p → Valid x → Valid y → p ≠ x → p ≠ y → x ≠ y →
    (∃ i j k, 0 < p i ∧ 0 < x j ∧ 0 < y k ∧ i ≠ j ∧ i ≠ k ∧ j ≠ k) → Ask p x y :=
  @Ask.mk I _

example (r : Weak I) (p q : W I) : SameAnswers r p q ↔
    (∀ x y, Ask p x y → Ask q x y → (r p x y ↔ r q x y)) ∧
    (∀ x y, Ask x p y → Ask x q y → (r x p y ↔ r x q y)) ∧
    (∀ x y, Ask x y p → Ask x y q → (r x y p ↔ r x y q)) := Iff.rfl

example : (r : W I → W I → W I → Prop) →
    (∀ {p x y}, r p x y → Ask p x y) →
    (∀ {p x y}, Ask p x y → r p x y ∨ r p y x) →
    (∀ {p x y z}, r p x y → r p y z → Ask p x z → r p x z) →
    (∀ {p q x y}, p ≠ q → r p x y → r q x y → Ask (pair p q) x y →
      r (pair p q) x y ∧ (¬ r p y x → ¬ r (pair p q) y x)) →
    (3 ≤ Fintype.card I → ∀ {i j : I}, i ≠ j → ¬ SameAnswers r (atom i) (atom j)) →
    (∀ {x y}, Ask (pair x y) x y → r (pair x y) x y) →
    (∀ {x y}, Ask x (pair x y) y → ¬ SameAnswers r x y → ¬ r x y (pair x y)) →
    (∀ {p x y}, Ask p x y → ¬ r p y x →
      ∃ k, 0 < k ∧ Ask p x (mix p y k) ∧ ¬ r p (mix p y k) x) →
    Laws I := @Laws.mk I _

end
