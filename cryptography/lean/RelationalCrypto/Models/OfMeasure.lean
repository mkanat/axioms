import RelationalCrypto.Betweenness

/-! Interpret primitive comparisons by ordered values assigned to pairs in a model. -/

namespace RelationalCrypto.Comparison

/-- Build a model by comparing measurements of pairs. The abstract interface exposes only
the comparison. -/
def ofMeasure {P M : Type*} [LinearOrder M] (f : P × P → M)
    (swap : ∀ a b, f (a,b) = f (b,a)) (diag : ∀ a b, f (a,a) = f (b,b))
    (pos : ∀ {a b}, a ≠ b → f (a,a) < f (a,b)) : Comparison P where
  lt p q := f p < f q
  decidableLt _ _ := inferInstance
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

end RelationalCrypto.Comparison
