import Knowing.SparseMass

/-! # One summable overhead for all layers of an adaptive tree -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

def scale (c : ℕ) : ℝ := (c+5)*(c+7)
def bits (c : ℕ) := Nat.clog 2 (c+1)

theorem scale_ge (c : ℕ) : 1 ≤ scale c := by unfold scale; nlinarith

theorem overhead (k : ℕ) :
    (∏ j ∈ range k, rate (scale (k-j))) = (7/6:ℝ) * (k+6)/(k+7) := by
  induction k with
  | zero => norm_num
  | succ k ih =>
    rw [prod_range_succ']
    simp only [Nat.add_sub_add_right,Nat.sub_zero]
    rw [ih,rate,scale,Nat.cast_succ]
    field_simp
    ring

theorem overhead_cap (k : ℕ) : (∏ j ∈ range k, rate (scale (k-j))) ≤ (7/6:ℝ) := by
  rw [overhead,div_le_iff₀ (by positivity)]
  linarith

theorem price {c : ℕ} (pos : 0 < c) :
    charge c (scale c) ≤ (2:ℝ)^(14 * bits c) := by
  have bound : (c:ℝ)+1 ≤ 2^bits c := by exact_mod_cast Nat.le_pow_clog (by decide : 1 < 2) (c+1)
  have ge : 1 ≤ (c:ℝ) := by exact_mod_cast pos
  have a : (c:ℝ)+7 ≤ (c+1)^3 := by
    nlinarith [show 0 ≤ (c:ℝ)^2*(c-1) by exact mul_nonneg (sq_nonneg _) (sub_nonneg.mpr ge)]
  have b : (c:ℝ)+5 ≤ (c+1)^3 := by linarith
  rw [mul_comm 14,pow_mul]
  calc
    _ = 2*(c:ℝ)*((c+5)*(c+7))^2 := rfl
    _ ≤ ((c:ℝ)+1)^2 * (((c:ℝ)+1)^3*(c+1)^3)^2 := by
      apply mul_le_mul (by nlinarith) _ (by positivity) (by positivity)
      gcongr
    _ = ((c:ℝ)+1)^14 := by ring
    _ ≤ _ := by gcongr

def effort (q k : ℕ) := ∑ j ∈ range k, bits (k-j) * q.choose (j+1)

theorem bill (q k : ℕ) :
    (∏ j ∈ range k, charge (k-j) (scale (k-j)) ^ q.choose (j+1)) ≤
      (2:ℝ)^(14*effort q k) := by
  rw [effort,mul_sum,← prod_pow_eq_pow_sum]
  apply prod_le_prod₀
  · intro j _
    unfold charge scale
    positivity
  intro j h
  rw [← mul_assoc,pow_mul]
  apply pow_le_pow_left₀ (by unfold charge scale; positivity)
  exact price (Nat.sub_pos_of_lt (mem_range.mp h))

end Knowing.Capacity
