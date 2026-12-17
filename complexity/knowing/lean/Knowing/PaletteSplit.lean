import Knowing.PaletteBound

/-! # Trimming an integer allocation without losing a permitted message -/

noncomputable section
namespace Knowing.GraphCode
open Finset
open scoped Classical

namespace Palette

/-- Keep room for bad descendants, even though the number of good descendants
is expensive to compute. The estimate may give zero usable slots. -/
def slots (B h R : ℕ) := B*h-R

/-- It is enough to have an upper bound on child charges and a lower bound
on the sum of their raw sizes. -/
theorem split_slots {ι : Type} (S : Finset ι) (m h R : ι → ℕ) {H C : ℕ} (B : ℕ)
    (hs : H ≤ ∑ i ∈ S, m i*h i) (cs : (∑ i ∈ S, m i*R i) ≤ C) :
    slots B H C ≤ ∑ i ∈ S, m i*slots B (h i) (R i) := by
  apply Nat.sub_le_iff_le_add.mpr
  refine (Nat.mul_le_mul_left B hs).trans ?_
  refine le_trans ?_ (Nat.add_le_add_left cs _)
  rw [mul_sum,← sum_add_distrib]
  apply sum_le_sum
  intro i _
  rw [mul_left_comm,← mul_add]
  exact Nat.mul_le_mul_left _ (by unfold slots; omega)

theorem bucket {H : ℕ} (B A a b m : ℕ) (h : ℕ → ℕ)
    (hs : H = ∑ z ∈ range (m+1), m.choose z*h z) :
    slots B H (A * charge (a+b) m) ≤ ∑ z ∈ range (m+1),
      m.choose z * slots B (h z) (A * (charge a z * charge b (m-z))) := by
  refine split_slots _ _ _ _ B hs.le ?_
  rw [split, mul_sum]
  exact le_of_eq (sum_congr rfl fun _ _ => by ring)

theorem failed {h a q m : ℕ} (bad : a ≤ q) (raw : h ≤ m) :
    slots (8^a) h (charge q 0*m) = 0 := by
  rw [slots,unused]
  exact Nat.sub_eq_zero_of_le (Nat.mul_le_mul (Nat.pow_le_pow_right (by decide) bad) raw)

theorem at_leaf (B W R : ℕ) : W*slots B 1 R ≤ B*W := by
  simp only [slots,mul_one,mul_comm B W]
  exact Nat.mul_le_mul_left _ (Nat.sub_le _ _)

/-- If an entire level misses too many prefix colors, even charging only
the descendants of the empty classes suffices to cancel every slot. -/
theorem failed_level {ι : Type} (S : Finset ι) (m : ι → ℕ) {a s h : ℕ}
    (bad : a ≤ (S.filter (fun i => m i = 0)).card * s)
    (raw : h ≤ s^(∑ i ∈ S, m i)) :
    slots (8^a) h (∏ i ∈ S, charge s (m i)) = 0 := by
  apply Nat.sub_eq_zero_of_le
  calc
    _ ≤ 8^((S.filter (fun i => m i = 0)).card * s) * s^(∑ i ∈ S, m i) :=
      Nat.mul_le_mul (Nat.pow_le_pow_right (by decide) bad) raw
    _ = (∏ i ∈ S, if m i = 0 then 8^s else 1) * (∏ i ∈ S, s^m i) := by
      rw [← prod_filter,prod_const,← prod_pow_eq_pow_sum,pow_mul']
    _ ≤ _ := by
      rw [← prod_mul_distrib]
      refine prod_le_prod fun i _ => ?_
      by_cases hi : m i = 0
      · simp [hi,unused]
      simpa [hi] using letters s (m i)

end Palette

end Knowing.GraphCode
