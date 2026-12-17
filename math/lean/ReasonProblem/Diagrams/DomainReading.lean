import ReasonProblem.Diagrams.ParticipantTest

/-! The subject and the alternatives are descriptions. Invariance under the
regrouping rules makes the comparison an answer about their participants. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Space
open Sign Raw.Build

def Domain (s : Sign) (r : Row) :=
  ∀ p x y, Weak r p x y → Ask s p x y

def Total (s : Sign) (r : Row) :=
  ∀ p x y, Ask s p x y → Weak r p x y ∨ Weak r p y x

def Congruent (s : Sign) (r : Row) :=
  ∀ p x y q a b, Same s p q → Same s x a → Same s y b → (Weak r p x y ↔ Weak r q a b)

def Transitive (s : Sign) (r : Row) :=
  ∀ p x y z, Weak r p x y → Weak r p y z → Ask s p x z → Weak r p x z

def Agrees (s : Sign) (r : Row) :=
  ∀ p q x y, ¬Same s p q → Weak r p x y → Weak r q x y → Ask s (bracket p q) x y →
    Weak r (bracket p q) x y ∧ (¬Weak r p y x → ¬Weak r (bracket p q) y x)

def Separates (s : Sign) (r : Row) :=
  ∀ i j k, Listed s i → Listed s j → Listed s k → Different i j k →
    Distinguish s r (point i) (point j)

def Balanced (s : Sign) (r : Row) :=
  ∀ x y, (Ask s (bracket x y) x y → Weak r (bracket x y) x y) ∧
    (Ask s x (bracket x y) y → Distinguish s r x y → ¬Weak r x y (bracket x y))

def Stable (s : Sign) (r : Row) :=
  ∀ p x y, Strict r p x y → ∃ t, Later p y t ∧ Ask s p x t ∧ Strict r p x t

def Lawful (s : Sign) (r : Row) :=
  Domain s r ∧ Total s r ∧ Congruent s r ∧ Transitive s r ∧ Agrees s r ∧ Separates s r ∧
    Balanced s r ∧ Stable s r

variable {N V : Type} (ρ : N → Sign) (δ : Assign V) (em : ClassicalCases)
  (s : Term N) (r : V)

theorem movedStock (x y z : Sign) :
    givenAt (place (place (place ρ x) y) z) (up3 s) = givenAt ρ s :=
  (shifted _ _ _).trans ((shifted _ _ _).trans (shifted _ _ _))

theorem congruentAt : sat ρ δ (congruent s r) ↔ Congruent (givenAt ρ s) (δ r) := by
  unfold congruent six Congruent
  refine forall_congr' fun p => forall_congr' fun x => forall_congr' fun y =>
    forall_congr' fun q => forall_congr' fun a => forall_congr' fun b => ?_
  apply (imp_congr (identifiesAt _ _ _ _ _) (imp_congr (identifiesAt _ _ _ _ _)
    (imp_congr (identifiesAt _ _ _ _ _) (agreeAt _ _ _ _)))).trans
  unfold up6 up5 up4 up3 up2
  repeat rw [shifted]
  exact Iff.rfl

include em

theorem domainAt : sat ρ δ (domain s r) ↔ Domain (givenAt ρ s) (δ r) := by
  unfold domain three Domain
  refine forall_congr' fun p => forall_congr' fun x => forall_congr' fun y => imp_congr Iff.rfl ?_
  apply (askAt _ _ em _ _ _ _).trans
  rw [movedStock]
  exact Iff.rfl

theorem totalAt : sat ρ δ (total s r) ↔ Total (givenAt ρ s) (δ r) := by
  unfold total three Total
  refine forall_congr' fun p => forall_congr' fun x => forall_congr' fun y => imp_congr ?_ ?_
  · apply (askAt _ _ em _ _ _ _).trans
    rw [movedStock]
    exact Iff.rfl
  exact eitherAt _ _ em _ _

theorem transitiveAt : sat ρ δ (transitivity s r) ↔ Transitive (givenAt ρ s) (δ r) := by
  unfold transitivity four Transitive
  refine forall_congr' fun p => forall_congr' fun x => forall_congr' fun y =>
    forall_congr' fun z => imp_congr Iff.rfl (imp_congr Iff.rfl (imp_congr ?_ Iff.rfl))
  apply (askAt _ _ em _ _ _ _).trans
  unfold up4
  rw [shifted,movedStock]
  exact Iff.rfl

end Space

end ReasonProblem.Diagrams.Reflection
