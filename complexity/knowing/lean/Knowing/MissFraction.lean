import Knowing.CostOfMissing

/-! # From collisions to a sharp confidence exponent -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

namespace Lower

variable {m n k : ℕ} {B : ℝ}

/-- n counts the ordinary columns. The remaining column is distinguished. -/
theorem no_hit (room : 4*m ≤ n+1) :
    ((n:ℝ)+1)^(2*m)/2 ≤ (n:ℝ)^(2*m) := by
  have card : (4:ℝ)*m ≤ n+1 := by exact_mod_cast room
  have pos : (0:ℝ) < n+1 := by positivity
  have ge : (-2:ℝ) ≤ -(1/(n+1:ℝ)) := by
    field_simp
    linarith only [Nat.cast_nonneg (α:=ℝ) n]
  have h := one_add_mul_le_pow ge (2*m)
  rw [show (1:ℝ) + -(1/((n:ℝ)+1)) = n/(n+1:ℝ) by field_simp; ring,div_pow] at h
  have left : (1:ℝ)/2 ≤ 1 + ((2*m:ℕ):ℝ) * -(1/((n:ℝ)+1)) := by
    push_cast
    field_simp
    linarith only [card]
  have a := (le_div_iff₀ (pow_pos pos (2*m))).mp (left.trans h)
  linarith only [a]

theorem confidence {E : ℕ} (pos : 0 < n) (room : 4*m ≤ n+1)
    (hb : 0 < B) (big : B ≤ 16*m)
    (counted : n^(2*m*k) * m^k ≤ E*n^k) :
    ((n:ℝ)+1)^(2*m*k)*(B/(32*((n:ℝ)+1)))^k ≤ E := by
  have left : B/(32*((n:ℝ)+1)) * n ≤ (m:ℝ)/2 := by
    calc
      _ ≤ B/(32*((n:ℝ)+1)) * ((n:ℝ)+1) :=
        mul_le_mul_of_nonneg_left (by linarith) (by positivity)
      _ = B/32 := by field_simp
      _ ≤ _ := by linarith only [big]
  have one : ((n:ℝ)+1)^(2*m)*(B/(32*((n:ℝ)+1))) * n ≤ (n:ℝ)^(2*m) * m := by
    rw [mul_assoc]
    refine (mul_le_mul_of_nonneg_left left (by positivity : 0 ≤ ((n:ℝ)+1)^(2*m))).trans ?_
    rw [show ((n:ℝ)+1)^(2*m)*(m/2:ℝ) = ((n:ℝ)+1)^(2*m)/2*m by ring]
    exact mul_le_mul_of_nonneg_right (no_hit room) (by positivity)
  have p := pow_le_pow_left₀ (by positivity) one k
  rw [mul_pow,mul_pow,mul_pow,← pow_mul,← pow_mul] at p
  apply le_of_mul_le_mul_right _ (by positivity : 0 < (n:ℝ)^k)
  exact p.trans (by exact_mod_cast counted)

theorem floor_range (low : 128 ≤ B) :
    let d := ⌊B/8⌋₊
    16 ≤ d ∧ B ≤ 16*(d:ℝ) ∧ 8*(d:ℝ) ≤ B := by
  let d := ⌊B/8⌋₊
  have lower : 16 ≤ d := Nat.le_floor (by push_cast; linarith)
  have u := Nat.lt_floor_add_one (B/8)
  have l := Nat.floor_le (show 0 ≤ B/8 by linarith)
  dsimp [d] at lower ⊢
  exact ⟨lower,by linarith,by linarith⟩

end Lower

end Knowing.SparseQueries
