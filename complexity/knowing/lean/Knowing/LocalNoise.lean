import Knowing.LocalCapacity

/-! # A uniform error allowance for all output thresholds -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck

variable {l k t M v : ℕ}

theorem errors (tp : 1 ≤ t) (vp : 1 ≤ v) (sz : M ≤ (2^v)^2) (few : k ≤ (2^v)^2) :
    (2:ℝ)^t * (((M+t).choose t:ℝ)*(k*(1/2^precision v t)+1/2^precision v t)) ≤ 1 := by
  have bound : (2^v)^2 + 1 ≤ (2:ℕ)^(2*v+1) := by
    rw [← pow_mul,mul_comm v,pow_succ]
    have := pow_pos (by decide : 0 < (2:ℕ)) (2*v)
    omega
  have inputs := (Nat.choose_add_le_add_one_pow M t).trans
    (Nat.pow_le_pow_left ((Nat.add_le_add_right sz 1).trans bound) t)
  have slots := (Nat.add_le_add_right few 1).trans bound
  have cap : 2^t * ((M+t).choose t * (k+1)) ≤ 2^precision v t := by
    apply (Nat.mul_le_mul_left _ (Nat.mul_le_mul inputs slots)).trans
    rw [← pow_mul,← pow_add,← pow_add]
    apply Nat.pow_le_pow_right (by decide)
    unfold precision
    linarith only [Nat.le_mul_of_pos_right v tp,Nat.le_mul_of_pos_left t vp,tp]
  rw [← add_one_mul,← mul_assoc,← mul_assoc,← mul_div_assoc,mul_one,div_le_one (by positivity)]
  rw [mul_assoc]
  exact_mod_cast cap

def localNoise (big : 10 ≤ l) (tp : 0 < t) : Noise (l+l+1) where
  p := 1/8
  eps := 1/2^precision (hrBits 2 l) t
  R := 1024 * hrBits 2 l * t
  pos := by norm_num
  one := by norm_num
  tiny := by positivity
  scale := by have := (table_params big).1; positivity
  spread := by
    let E := precision (hrBits 2 l) t
    have c : ⌈1 / (1 / 2^E : ℝ)⌉₊ = 2^E := by
      rw [one_div_one_div,← (show ((2 : ℕ):ℝ) = 2 by norm_num),← Nat.cast_pow,Nat.ceil_natCast]
    rw [c,div_div_eq_mul_div,div_one]
    have h := table_params big
    exact_mod_cast local_spread h.1 tp h.2.2.1

set_option maxHeartbeats 450000 in
theorem calibrated (big : 10 ≤ l) (tp : 0 < t) (h : Capacity l k t) :
    ∃ c : Plan (hrGraph 2 l) (hrQ 2 l) l k t, Final c := by
  obtain ⟨vp,scale,col,cells⟩ := table_params big
  obtain ⟨eight,read⟩ := h.ratio (by omega) tp
  have q := (ratio_scale l (hrBits 2 l) t).trans scale
  have flat := table_flat big
  rw [two_mul] at flat
  have err := errors tp vp cells ((h.gates tp).trans (Nat.pow_le_pow_left (by omega : l ≤ hrQ 2 l) 2))
  have low := h.width (by omega)
  let c : Plan (hrGraph 2 l) (hrQ 2 l) l k t :=
    ⟨localNoise big tp,ratio l t,by omega,read,flat,by omega,q,by norm_num [localNoise,rate,mix],err⟩
  refine ⟨c,?_,?_,?_⟩
  · apply le_trans _ q
    change 16*(1024*hrBits 2 l*t) ≤ _
    rw [← mul_assoc 2]
    exact Nat.mul_le_mul_right _ (by omega)
  · change (1:ℝ)/2^precision (hrBits 2 l) t ≤ _
    have low' : 4 ≤ precision (hrBits 2 l) t := by
      unfold precision
      have z := Nat.le_mul_of_pos_right (16*hrBits 2 l) tp
      omega
    rw [div_le_div_iff₀ (by positivity) (by norm_num),one_mul,one_mul]
    exact (by norm_num : (16:ℝ) ≤ 2^4).trans (pow_le_pow_right₀ (by norm_num) low')
  change rate (1/8) 1 ≤ _
  norm_num [rate,mix]

end Knowing.Packing.Local
