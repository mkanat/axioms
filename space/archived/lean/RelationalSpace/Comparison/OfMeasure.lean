import Mathlib.Order.Basic
import RelationalSpace.Comparison.Order

/-! Interpret primitive comparisons by ordered values assigned to pairs in a model. -/

namespace RelationalSpace.Comparison

/-- Build a model by comparing measurements of pairs. The abstract interface exposes only
the comparison. -/
def ofMeasure {P M : Type*} [LinearOrder M] (f : P × P → M)
    (swap : ∀ a b, f (a,b) = f (b,a)) (diag : ∀ a b, f (a,a) = f (b,b))
    (pos : ∀ {a b}, a ≠ b → f (a,a) < f (a,b)) : Comparison P where
  lt p q := f p < f q
  decidableLt _ _ := inferInstance
  decidableCongruent p q := decidable_of_iff (f p = f q) (by
    change _ ↔ ¬ f p < f q ∧ ¬ f q < f p
    simp only [not_lt, le_antisymm_iff, and_comm])
  order := {
    irrefl := fun p => lt_irrefl (f p)
    trans := fun _ _ _ => lt_trans
    incomp_trans := by
      intro p q r ⟨hpq, hqp⟩ ⟨hqr, hrq⟩
      exact ⟨not_lt_of_ge (_root_.le_trans (le_of_not_gt hqr) (le_of_not_gt hpq)),
             not_lt_of_ge (_root_.le_trans (le_of_not_gt hqp) (le_of_not_gt hrq))⟩ }
  reverse a b := by simp [Tied, swap a b]
  diagonal a b := by simp [Tied, diag a b]
  positive := pos

/-- Certify an executable strict comparison by agreement with a coherent ranking.
Use the supplied equality decision, or transport the model's direct decision. -/
def ofDecision {P : Type*} (test : P × P → P × P → Bool) (model : Comparison P)
    (agrees : ∀ p q, test p q = true ↔ model.lt p q)
    (equality : DecidableRel (Tied (fun p q => test p q = true)) := fun p q =>
      @decidable_of_iff _ (model.Congruent p q) (by simp only [Comparison.Congruent, Tied, agrees])
        (model.decidableCongruent p q)) : Comparison P where
  lt p q := test p q = true
  decidableLt _ _ := inferInstance
  decidableCongruent := equality
  order := {
    irrefl := fun p h => model.order.irrefl p ((agrees _ _).mp h)
    trans := fun p q r h k => (agrees p r).mpr
      (model.order.trans p q r ((agrees p q).mp h) ((agrees q r).mp k))
    incomp_trans := by
      simp only [agrees]
      exact model.order.incomp_trans }
  reverse := by intro a b; simpa only [Tied, agrees] using model.reverse a b
  diagonal := by intro a b; simpa only [Tied, agrees] using model.diagonal a b
  positive h := (agrees _ _).mpr (model.positive h)

end RelationalSpace.Comparison
