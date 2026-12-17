import Knowing.BatchSearch

/-! # Alternating digit comparisons encode order in a transition position -/

noncomputable section
namespace Knowing.Comparison
open Finset
open scoped Classical

variable {b x y d j : ℕ}

/-- Count positions from the right, beginning at zero. Check equality above
the chosen position and alternate weak comparisons at the chosen digit. -/
def test (b x y j : ℕ) :=
  x / b^(j+1) = y / b^(j+1) ∧
    if j % 2 = 0 then y / b^j ≤ x / b^j else x / b^j ≤ y / b^j

theorem higher (eq : x / b^j = y / b^j) :
    x / b^(j+1) = y / b^(j+1) := by rw [pow_succ,← Nat.div_div_eq_div_mul,← Nat.div_div_eq_div_mul,eq]

theorem equal_top (eq : x / b^j = y / b^j) : test b x y j :=
  ⟨higher eq,by simp [eq]⟩

theorem test.mono {i : ℕ} (h : test b x y i) (le : i ≤ j) : test b x y j := by
  induction j,le using Nat.le_induction with
  | base => exact h
  | succ j _ ih => exact equal_top ih.1

theorem quotient_order (e : x / b < y / b) : x < y :=
  lt_of_not_ge fun h => e.not_ge (Nat.div_le_div_right h)

theorem first_parity (ok : test b x y j) (first : ∀ i < j, ¬test b x y i) :
    y ≤ x ↔ j % 2 = 0 := by
  have h := ok.2
  by_cases eq : x / b^j = y / b^j
  · cases j with
    | zero => simp at eq; simp [eq]
    | succ j =>
      have bad : ¬ (if j % 2 = 0 then y / b^j ≤ x / b^j else x / b^j ≤ y / b^j) :=
        fun g => first j (by omega) ⟨eq,g⟩
      split at bad
      · have lt := quotient_order (lt_of_not_ge bad)
        omega
      have lt := quotient_order (lt_of_not_ge bad)
      omega
  split at h
  · have lt := quotient_order (h.lt_of_ne (Ne.symm eq))
    omega
  have lt := quotient_order (h.lt_of_ne eq)
  omega

theorem transition (small : x < b^d) (other : y < b^d) :
    ∃ r ≤ d, (∀ i, test b x y i ↔ r ≤ i) ∧ (y ≤ x ↔ r % 2 = 0) := by
  have endok : test b x y d := equal_top (by rw [Nat.div_eq_of_lt small,Nat.div_eq_of_lt other])
  have existsTest : ∃ r, test b x y r := ⟨d,endok⟩
  have minimal := Nat.find_spec existsTest
  exact ⟨_,Nat.find_min' existsTest endok,fun i => ⟨Nat.find_min' existsTest, minimal.mono⟩,
    first_parity minimal (fun i h => Nat.find_min existsTest h)⟩

end Knowing.Comparison
