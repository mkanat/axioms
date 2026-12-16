import Knowing.LocalSize

/-! # An all-size bound for half CLIQUE with arbitrary monotone real gates -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

open Knowing.Packing.Split Cslib.Circuits.Monotone.RealWPluck
variable {N k s l : ℕ} {p q : ℝ}

theorem no_space (gap : 1 ≤ 3*(p-q)) (solve : onClique N ((N+1)/2) k s p q) :
    min ((N+1)/2) (N-(N+1)/2) < space (length s k) 1 := by
  by_contra! fit
  obtain ⟨r,h⟩ := le_min_iff.mp fit
  have d := digits_pos s
  exact size_conflict gap (graph_gap (length_large s k) (by omega : 0 < 4*digits s)
    (length_capacity s k) ((area _ 1 (by decide)).1.trans r) h (by omega) solve)

theorem area_bound (big : 10 ≤ l)
    (h : min ((N+1)/2) (N-(N+1)/2) < space l 1) :
    N^2 < 2^72*(l*digits N)^3 := by
  by_cases small : l ≤ N
  · have le : N < 3*space l 1 := by omega
    have cap : hrQ 2 l ≤ 8192*l*digits N :=
      (alphabet_small big).trans (Nat.mul_le_mul_left _ (Nat.add_le_add_right
        (Nat.log_mono_right small) 2))
    apply (Nat.pow_lt_pow_left le (by decide : 2 ≠ 0)).trans_le
    rw [mul_pow]
    apply (Nat.mul_le_mul_left _ ((area_sq l 1 (by decide)).trans
      (Nat.mul_le_mul_left _ (Nat.pow_le_pow_left cap 3)))).trans
    calc
      _ = (3^2*(2*8194^2*1^2)*8192^3)*(l*digits N)^3 := by ring
      _ ≤ _ := Nat.mul_le_mul_right _ (by decide)
  have d := digits_pos N
  have lo : N < l*digits N := lt_of_not_ge small |>.trans_le
    (Nat.le_mul_of_pos_right _ (by omega))
  apply (Nat.pow_lt_pow_left lo (by decide : 2 ≠ 0)).trans_le
  exact (Nat.pow_le_pow_right (by positivity) (by decide : 2 ≤ 3)).trans
    (Nat.le_mul_of_pos_left _ (by decide))

theorem price (gap : 1 ≤ 3*(p-q)) (solve : onClique N ((N+1)/2) k s p q) :
    N^4 < 2^252*(digits s*(digits s+k))^3 * (digits N)^6 := by
  have h := area_bound (length_large s k) (no_space gap solve)
  rw [show N^4 = (N^2)^2 by ring]
  apply (Nat.pow_lt_pow_left h (by decide : 2 ≠ 0)).trans_le
  calc
    _ = (2^72)^2 * ((length s k)^2)^3 * (digits N)^6 := by
      rw [mul_pow,mul_pow,mul_pow]
      ring
    _ ≤ (2^72)^2 * (2^36 * sizeTerm s k)^3 * (digits N)^6 :=
      Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ (Nat.pow_le_pow_left (length_upper s k) 3))
    _ = _ := by rw [mul_pow _ (sizeTerm s k),← mul_assoc]; rfl

end Knowing.Packing.Local
