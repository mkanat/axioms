import Knowing.Tradeoff
import Mathlib.Analysis.Complex.ExponentialBounds

/-! # An explicit exponential lower bound with both allowances positive -/

noncomputable section
namespace Knowing.Split
open Real Finset

theorem volume_bound (n r : ℕ) (hr : r ≤ n) {t : ℝ} (ht : 0 < t) (ht' : t ≤ 2) :
    (volume n r : ℝ) ≤ (2/t)^r * (t+1)^n := by
  rw [volume, Nat.cast_sum, add_pow, mul_sum]
  refine le_trans ?_ (sum_le_sum_of_subset_of_nonneg
    (range_mono (Nat.succ_le_succ hr)) (fun _ _ _ => by positivity))
  apply sum_le_sum
  intro j hj
  have h := pow_le_pow_right₀ ((le_div_iff₀ ht).mpr (by simpa using ht'))
    (Nat.le_of_lt_succ (mem_range.mp hj))
  refine le_trans (le_of_eq ?_) (mul_le_mul_of_nonneg_right h (by positivity))
  push_cast
  rw [one_pow, mul_one, ← mul_assoc, ← mul_pow, div_mul_cancel₀ _ ht.ne', mul_comm]

theorem volume_exp (n d : ℕ) (hd : 256*d ≤ n) :
    (volume n (3*d) : ℝ) ≤ exp (21*d + n/64) := by
  have e : (2:ℝ) ≤ exp 1 := by linarith [add_one_le_exp 1]
  have a : (2:ℝ)/(1/64) ≤ exp 7 := by
    have h := pow_le_pow_left₀ (by norm_num) e 7
    rw [← exp_times] at h
    norm_num at h ⊢
    exact h
  refine le_trans (volume_bound n (3*d) (by omega) (t := 1/64) (by norm_num) (by norm_num)) ?_
  have h := mul_le_mul (pow_le_pow_left₀ (by norm_num) a (3*d))
    (pow_le_pow_left₀ (by norm_num) (add_one_le_exp (1/64)) n) (by positivity) (by positivity)
  refine le_trans h (le_of_eq ?_)
  rw [← exp_times, ← exp_times, ← exp_add]
  push_cast
  congr 1
  ring

theorem central (n : ℕ) : (2:ℝ)^n ≤ (n+1:ℝ) * (n.choose (n/2) : ℝ) := by
  have h := sum_le_card_nsmul (range (n+1)) n.choose _ (fun i _ => Nat.choose_le_middle i n)
  rw [Nat.sum_range_choose, card_range, smul_eq_mul] at h
  exact_mod_cast h

theorem loss (n d w : ℕ) (hd : 256*d ≤ n) (hw : 4096*w ≤ n^2) :
    exp (n/2) * ((volume n (3*d) : ℝ) * exp (2*sqrt (6*w))) ≤ (2:ℝ)^n := by
  have a : 256*(d:ℝ) ≤ n := by exact_mod_cast hd
  have b : 4096*(w:ℝ) ≤ (n:ℝ)^2 := by exact_mod_cast hw
  have h : 2*sqrt (6*w) ≤ 5*n/64 := by
    have s : sqrt (6*w) ≤ 5*n/128 := (sqrt_le_iff.mpr ⟨by positivity,by nlinarith⟩)
    linarith
  have t := mul_le_mul_of_nonneg_left log_two_gt_d9.le (Nat.cast_nonneg (α := ℝ) n)
  refine le_trans (mul_le_mul_of_nonneg_left
    (mul_le_mul_of_nonneg_right (volume_exp n d hd) (exp_pos _).le) (exp_pos _).le) ?_
  rw [← exp_add, ← exp_add, ← exp_log (by norm_num : (0:ℝ) < 2), ← exp_times,
    exp_log (by norm_num : (0:ℝ) < 2)]
  exact exp_le_exp.mpr (by linarith)

variable {V I : Type} [Fintype V] [DecidableEq V] [Fintype I]

theorem exponential {F : I → Triple V} (hf : ∀ i, Sound (F i)) {d w : ℕ}
    (hd : 256*d ≤ Fintype.card V) (hw : 4096*w ≤ (Fintype.card V)^2)
    (all : ∀ σ : Equiv.Perm V, ∃ i s, Explains (F i) d w σ s) :
    exp ((Fintype.card V : ℝ)/2) ≤ (Fintype.card V+1:ℝ) * Fintype.card I := by
  let n := Fintype.card V
  have vol : 0 < (volume n (3*d) : ℝ) := by
    refine Nat.cast_pos.mpr (sum_pos ?_ nonempty_range_add_one)
    intro i hi
    exact mul_pos (Nat.choose_pos (by have := mem_range.mp hi; unfold n; omega)) (by positivity)
  refine (mul_le_mul_iff_left₀ (mul_pos vol (exp_pos (2*sqrt (6*w))))).mp ?_
  refine le_trans (loss n d w hd hw) (le_trans (central n) ?_)
  refine le_trans (mul_le_mul_of_nonneg_left (full_cover hf all) (by positivity)) ?_
  unfold n
  exact le_of_eq (by ring)

end Knowing.Split
