import Knowing.ProbeSupply

/-! # Counting masks and all unpadded combinations at once -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

namespace History

/-- The constant column is present. There are r further independent steps
and d steps at which a combination of the current basis is transmitted. -/
def ways : ℕ → ℕ → ℕ
  | 0, _ => 1
  | d+1, 0 => 2^(d+1)
  | d+1, r+1 => ways (d+1) r + 2^(r+2)*ways d (r+1)
termination_by d r => d+r

def ratio : ℕ → ℕ
  | 0 => 1
  | d+1 => 4*(2^(d+1)-1)

theorem ratio_step (d : ℕ) :
    ratio (d+1) + 2*ratio d * 2^(d+1) ≤ ratio (d+1) * 2^(d+1) := by
  cases d with
  | zero => decide
  | succ d =>
    simp only [ratio]
    obtain ⟨x,h⟩ := Nat.exists_eq_succ_of_ne_zero
      (show (2:ℕ)^(d+1) ≠ 0 by positivity)
    rw [pow_succ (2:ℕ) (d+1),h,show x.succ*2 - 1 = 2*x+1 by omega,Nat.succ_sub_one]
    nlinarith

theorem upper (d r : ℕ) :
    ways d r * 2^d ≤ ratio d * 2^((r+1)*d) := by
  induction d generalizing r with
  | zero => simp [ways,ratio]
  | succ d ih =>
    induction r with
    | zero =>
      rw [ways,zero_add,one_mul,ratio]
      exact Nat.mul_le_mul_right _ (by
        have h : 0 < (2:ℕ)^d := by positivity
        rw [pow_succ]
        omega)
    | succ r prev =>
      let P := 2^((r+1)*(d+1))
      have a : 2^(r+2)*2^((r+2)*d) = P*2^(d+1) := by
        unfold P
        rw [←pow_add,←pow_add]
        congr 1
        ring
      have b : 2^((r+2)*(d+1)) = P*2^(d+1) := by
        unfold P
        rw [←pow_add]
        congr 1
        ring
      rw [ways,add_mul,b]
      calc
        _ ≤ ratio (d+1)*P + 2*2^(r+2)*(ratio d * 2^((r+2)*d)) := by
          apply add_le_add prev
          conv_lhs => rw [pow_succ (2:ℕ) d]
          exact le_trans (le_of_eq (by ring)) (Nat.mul_le_mul_left _ (ih (r+1)))
        _ = (ratio (d+1) + 2*ratio d * 2^(d+1))*P := by
          rw [show 2*2^(r+2)*(ratio d * 2^((r+2)*d)) =
            2*ratio d*(2^(r+2)*2^((r+2)*d)) by ring,a]
          ring
        _ ≤ _ := by
          simpa only [mul_assoc,mul_comm P] using Nat.mul_le_mul_right P (ratio_step d)

theorem four (d r : ℕ) : ways d r ≤ 4 * 2^((r+1)*d) := by
  have small : ratio d ≤ 4*2^d := by
    cases d
    · decide
    exact Nat.mul_le_mul_left _ (Nat.sub_le ..)
  exact Nat.le_of_mul_le_mul_right
    ((upper d r).trans ((Nat.mul_le_mul_right _ small).trans_eq (by ring)))
    (show 0 < (2:ℕ)^d by positivity)

end History

end Knowing.Unnamed
