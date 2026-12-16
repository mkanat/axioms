import Knowing.Invariant
import Mathlib.Data.Nat.Choose.Vandermonde

/-! # A discount for drawing several elements from one smaller set -/

noncomputable section
namespace Knowing.Split
open Finset

private theorem falling {m l : ℕ} (hm : m ≤ l) (hl : 0 < l) (b : ℕ) :
    (m.descFactorial b : ℝ) ≤ l.descFactorial b * ((m:ℝ)/l)^b := by
  have h : (m:ℝ) ≤ l := Nat.cast_le.mpr hm
  have pos : (0:ℝ) < l := Nat.cast_pos.mpr hl
  induction b with
  | zero => simp
  | succ b ih =>
    rw [Nat.descFactorial_succ, Nat.descFactorial_succ,Nat.cast_mul,Nat.cast_mul]
    have step : ((m-b:ℕ) : ℝ) ≤ ((l-b:ℕ) : ℝ) * ((m:ℝ)/l) := by
      by_cases le : b ≤ m
      · rw [Nat.cast_sub le,Nat.cast_sub (le.trans hm), ← mul_div_assoc]
        exact (le_div_iff₀ pos).mpr (by nlinarith)
      · rw [Nat.sub_eq_zero_of_le (by omega : m ≤ b),Nat.cast_zero]
        positivity
    refine le_trans (mul_le_mul step ih (Nat.cast_nonneg _) (by positivity)) ?_
    rw [pow_succ]
    exact le_of_eq (by ring)

theorem ratio {a m l b k : ℕ} (ha : a ≤ m) (hm : m ≤ l) (hl : 0 < l) (hk : k ≤ b) :
    (a.choose b : ℝ) ≤ l.choose b * ((m:ℝ)/l)^k := by
  have h := falling hm hl b
  rw [Nat.descFactorial_eq_factorial_mul_choose,Nat.descFactorial_eq_factorial_mul_choose,
    Nat.cast_mul,Nat.cast_mul,mul_assoc] at h
  have a₀ := (mul_le_mul_iff_right₀ (Nat.cast_pos.mpr (Nat.factorial_pos b) :
    (0:ℝ) < b.factorial)).mp h
  have e : (m:ℝ)/l ≤ 1 := (div_le_one (Nat.cast_pos.mpr hl)).mpr (Nat.cast_le.mpr hm)
  exact le_trans (Nat.cast_le.mpr (Nat.choose_le_choose b ha)) (le_trans a₀
    (mul_le_mul_of_nonneg_left (pow_le_pow_of_le_one (by positivity) e hk) (Nat.cast_nonneg _)))

theorem bin_product {u v n : ℕ} (h : u+v ≤ n) (b r : ℕ) :
    u.choose b * v.choose r ≤ n.choose (b+r) := by
  refine le_trans ?_ (Nat.choose_le_choose (b+r) h)
  rw [Nat.add_choose_eq]
  exact single_le_sum (f := fun p : ℕ × ℕ => u.choose p.1 * v.choose p.2)
    (fun _ _ => Nat.zero_le _) (mem_antidiagonal.mpr (rfl : (b,r).1 + (b,r).2 = b+r))

def shrink (n d : ℕ) :=
  ((((n+1)/2 : ℕ) : ℝ) / ((n-d:ℕ):ℝ)) ^ minimum n d

theorem layer_cost {a s n b r d : ℕ} (hn : 0 < n) (hd : 2*d ≤ n) (ha : a ≤ (n+1)/2)
    (hs : s ≤ d) (hb : minimum n d ≤ b) :
    (a.choose b : ℝ) * s.choose r * (b+r).factorial * (n-(b+r)).factorial ≤
      n.factorial * shrink n d := by
  by_cases empty : n < b+r
  · have le := bin_product (show a+s ≤ n by omega) b r
    rw [Nat.choose_eq_zero_of_lt empty] at le
    rw [← Nat.cast_mul,Nat.eq_zero_of_le_zero le,Nat.cast_zero,zero_mul,zero_mul]
    unfold shrink
    positivity
  have one : (a.choose b : ℝ) ≤ (n-d).choose b * shrink n d :=
    ratio ha (by omega) (by omega) hb
  have two : ((n-d).choose b : ℝ) * s.choose r ≤ n.choose (b+r) := by
    exact_mod_cast bin_product (show n-d+s ≤ n by omega) b r
  have eq : (n.choose (b+r) : ℝ) * (b+r).factorial * (n-(b+r)).factorial = n.factorial := by
    exact_mod_cast Nat.choose_mul_factorial_mul_factorial (Nat.le_of_not_gt empty)
  have pos : 0 ≤ shrink n d := by unfold shrink; positivity
  calc
    _ ≤ ((n-d).choose b * shrink n d) * (s.choose r : ℝ) * (b+r).factorial *
        (n-(b+r)).factorial := by gcongr
    _ = ((n-d).choose b * (s.choose r : ℝ)) *
        ((b+r).factorial * ((n-(b+r)).factorial : ℝ) * shrink n d) := by ring
    _ ≤ (n.choose (b+r) : ℝ) *
        ((b+r).factorial * ((n-(b+r)).factorial : ℝ) * shrink n d) :=
      mul_le_mul_of_nonneg_right two (by positivity)
    _ = _ := by rw [← eq]; ring

end Knowing.Split
