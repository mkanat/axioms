import Knowing.MissFraction

/-! # Search on a small marked fraction, including one query -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

namespace Lower

def mean (ρ : ℝ) (w : ℝ × ℝ) := w.2 - ρ*(w.1+w.2)
def iteration (ρ : ℝ) (w : ℝ × ℝ) :=
  (w.1 + 2*mean ρ w, w.2 - 2*ρ*(w.1+w.2))

def amps (ρ : ℝ) : ℕ → ℝ × ℝ
  | 0 => (1,1)
  | j+1 => iteration ρ (amps ρ j)

structure Bounds (ρ : ℝ) (j : ℕ) (w : ℝ × ℝ) : Prop where
  hit_lo : (j:ℝ)+1 ≤ w.1
  hit_hi : w.1 ≤ 2*j+1
  miss_lo : 1 - 2*ρ*j*(j+1) ≤ w.2
  miss_hi : w.2 ≤ 1

variable {ρ b : ℝ} {j T m : ℕ}

theorem Bounds.step (hρ : 0 ≤ ρ) (rare : ρ*(j+1:ℝ)^2 ≤ 1/16)
    {w : ℝ × ℝ} (prev : Bounds ρ j w) : Bounds ρ (j+1) (iteration ρ w) := by
  have t := Nat.cast_nonneg (α:=ℝ) j
  have hi : w.1+w.2 ≤ 2*(j+1:ℝ) := by linarith only [prev.hit_hi,prev.miss_hi]
  have pos : 0 ≤ w.1+w.2 := by
    linarith only [prev.hit_lo,prev.miss_lo,rare,t,hρ,mul_nonneg hρ t]
  have upper := mul_le_mul_of_nonneg_left hi hρ
  have lower := mul_nonneg hρ pos
  have ge : 1/2 ≤ mean ρ w := by
    unfold mean
    linarith only [prev.miss_lo,upper,rare]
  have le : mean ρ w ≤ 1 := by
    unfold mean
    linarith only [prev.miss_hi,lower]
  constructor <;> simp only [iteration,Nat.cast_add,Nat.cast_one] <;>
    linarith only [prev.hit_lo,prev.hit_hi,prev.miss_lo,prev.miss_hi,lower,upper,le,ge]

theorem amplify (hρ : 0 ≤ ρ) (small : ρ*(T:ℝ)^2 ≤ 1/16) (le : j ≤ T) :
    Bounds ρ j (amps ρ j) := by
  induction j with
  | zero => constructor <;> norm_num [amps]
  | succ j ih =>
    rw [amps]
    refine Bounds.step hρ (le_trans ?_ small) (ih (Nat.le_of_succ_le le))
    exact mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (by positivity)
      (by exact_mod_cast le) 2) hρ

def score (T : ℕ) (ρ : ℝ) := ρ*(amps ρ (T-1)).1^2

theorem zero (T : ℕ) : score T 0 = 0 := by simp [score]

theorem high (ht : 1 ≤ T) (hb : 0 < b) (weak : b ≤ 1/128) (hm : 1 ≤ m)
    (lo : (T:ℝ)^2 / b ≤ 16*m) (hi : 8*m ≤ (T:ℝ)^2 / b) :
    4*b ≤ score T (1/(2*(m:ℝ))) := by
  let r := 1/(2*(m:ℝ))
  have pos : 0 < r := by unfold r; positivity
  have upper : r*(T:ℝ)^2 ≤ 8*b := by
    have u := (div_le_iff₀ hb).mp lo
    unfold r
    field_simp
    linarith only [u]
  have lower : 4*b ≤ r*(T:ℝ)^2 := by
    have l := (le_div_iff₀ hb).mp hi
    unfold r
    field_simp
    linarith only [l]
  have step := amplify pos.le (show r*(T:ℝ)^2 ≤ 1/16 by linarith only [upper,weak])
    (Nat.sub_le T 1)
  have yes := step.hit_lo
  rw [Nat.cast_sub ht,Nat.cast_one,sub_add_cancel] at yes
  exact lower.trans (mul_le_mul_of_nonneg_left
    (pow_le_pow_left₀ (Nat.cast_nonneg _) yes 2) pos.le)

end Lower

end Knowing.SparseQueries
