import Bisect
import Blocks
import Density

/-! At N = 2^n one path has almost 2n reads and, if restricted to two
helpers, almost 2n placements through isolation and n more afterwards. -/
namespace GCDHandoff
open Finset GCDPopulation

def bins (n s : ℕ) := 2^(2*n-3*s)
def slack (n s : ℕ) := 36*2^(n-3*s)
def start (n : ℕ) := 2^(n-2)+1

theorem pow_shift {n s : ℕ} (le : s≤n) : (2:ℕ)^(n-s)*2^s=2^n := by
  rw [← pow_add,Nat.sub_add_cancel le]

theorem exp_bound {s : ℕ} (big : 32≤s) : 64*(432*(s*s+2)+3888) ≤ 2^s := by
  induction s,big using Nat.le_induction with
  | base => decide
  | succ s h ih => rw [pow_succ];nlinarith

theorem heights (s : ℕ) : (H s)^2 = 9*2^(2*s) := by
  unfold H
  rw [mul_pow,← pow_mul,mul_comm s 2]
  norm_num

theorem ratio {n s : ℕ} (_big : 32≤s) (low : 20*s≤n) :
    4*(H s)^2*2^(2*n-8*s)*2^n ≤ slack n s * bins n s := by
  rw [heights]
  unfold slack bins
  simp only [mul_assoc,← pow_add]
  rw [show 2*s+(2*n-8*s)+n=n-3*s+(2*n-3*s) by omega]
  rw [← mul_assoc];exact le_refl _

theorem thresholds {n s : ℕ} (big : 32≤s) (low : 20*s≤n) :
    A s ≤ slack n s ∧ slack n s < start n ∧ 6<start n ∧ 3*2^(n-4)<start n := by
  unfold A slack start
  rw [heights]
  have step : 64*2^(n-3*s) ≤ 2^(n-2) := by
    rw [show 64=(2:ℕ)^6 by decide,← pow_add]
    exact Nat.pow_le_pow_right (by decide) (by omega)
  have lo : 2^(2*s) ≤ (2:ℕ)^(n-3*s) := Nat.pow_le_pow_right (by decide) (by omega)
  have add : (2:ℕ)^(n-2)=2^(n-4)*4 := by
    rw [show n-2=n-4+2 by omega,pow_add];rfl
  have pos : 0<(2:ℕ)^(n-3*s) := by positivity
  omega

theorem exceptions_price {n s : ℕ} (big : 32≤s) (low : 20*s≤n) (high : n≤s*s) :
    64*(allowance (n-s)+A s*(6*slack n s)) ≤ 2^n := by
  have eq : A s*(6*slack n s)=3888*2^(n-s) := by
    unfold A slack
    rw [heights,show n-s=2*s+(n-3*s) by omega,pow_add];ring
  rw [eq]
  have le := allowance_growth (n-s)
  have more := Nat.mul_le_mul_right (2^(n-s)) (exp_bound big)
  rw [mul_comm (2^s),pow_shift (by omega)] at more
  have sz : n-s+2≤s*s+2 := by omega
  have m := Nat.mul_le_mul_right (2^(n-s)) sz
  linarith

theorem enough {n s : ℕ} (big : 32≤s) (low : 20*s≤n) (high : n≤s*s) :
    2^(2*n-6) + bins n s * 2^(2*s) +
      (2^n+1-start n)*(allowance (n-s)+A s*(6*slack n s)) <
      ∑ q ∈ Ico (start n) (2^n+1), q.totient := by
  have four : 4*2^(n-2)=2^n := by rw [mul_comm];exact pow_shift (s:=2) (by omega)
  have t : 8≤(2:ℕ)^n := Nat.pow_le_pow_right (n:=2) (by decide) (show 3≤n by omega)
  have den := density t four.le
  change (2^n)^2 ≤ 16*∑ q ∈ Ico (start n) (2^n+1), q.totient at den
  have d : 64*2^(2*n-6)=(2^n)^2 := by
    rw [mul_comm,← pow_mul,mul_comm n 2];exact pow_shift (s:=6) (by omega)
  have b : 64*(bins n s*2^(2*s))≤(2^n)^2 := by
    unfold bins
    rw [show 64=(2:ℕ)^6 by decide,← pow_add,← pow_add,← pow_mul]
    exact Nat.pow_le_pow_right (by decide) (by omega)
  have prod := Nat.mul_le_mul (show 2^n+1-start n≤2^n by unfold start;omega)
    (exceptions_price big low high)
  rw [← sq] at prod
  have pos : 0 < ((2:ℕ)^n)^2 := by positivity
  linarith

abbrev testSet (n s : ℕ) := selected (start n) (2^n) (n-s) s (slack n s)

theorem leading {n s : ℕ} (big : 32≤s) (low : 20*s≤n) (high : n≤s*s)
    {tree : Indexed (testSet n s)} (blocks : Blocks tree s (2*n-8*s) (bins n s) (2*s)) :
    ∃ i, let r := tree.run i
         2*n ≤ r.reads+5 ∧ n ≤ r.m+3 ∧ 2≤r.c ∧
           (r.c=2 → 2*n < r.m+8*s ∧ n < r.j+s ∧ 8*n < work r+18*s) := by
  obtain ⟨ab,bl,large,deep⟩ := thresholds big low
  obtain ⟨i,h⟩ := concurrent blocks bl (by unfold bins;positivity) (ratio big low)
    ab large deep (enough big low high)
  refine ⟨i,?_⟩
  dsimp [work] at *
  omega

/-- Choose a block length without rounding real logarithms or roots. -/
theorem choose_length {n : ℕ} (large : 1024≤n) :
    let s := n.sqrt+1
    32≤s ∧ 20*s≤n ∧ n≤s*s := by
  have h : 32≤n.sqrt := Nat.le_sqrt.mpr large
  have e := Nat.sqrt_le n
  have f := Nat.lt_succ_sqrt n
  exact ⟨by omega,by nlinarith,by simpa only [Nat.succ_eq_add_one] using f.le⟩

/-- The two-helper lower bound already exceeds the simpler bisection
upper bound at the next power of two. Thus the separation applies in
between powers, even when a different solver is selected at each N. -/
theorem separation {n : ℕ} (large : 1024≤n)
    (s : ℕ) (eq : s=n.sqrt+1)
    {tree : Indexed (testSet n s)} (blocks : Blocks tree s (2*n-8*s) (bins n s) (2*s))
    (cap : ∀ i, (tree.run i).c ≤ 2) :
    ∃ i, ∀ x y : ℕ, 0<x → x≤y → x+y≤2^(n+1) →
      ∃ w, GCDBisect.Run 0 x y (Nat.gcd x y) w ∧ w+6 < work (tree.run i) := by
  have sz := choose_length large
  dsimp only at sz
  rw [← eq] at sz
  obtain ⟨i,h⟩ := leading sz.1 sz.2.1 sz.2.2 blocks
  specialize cap i
  dsimp only at h
  have low := (h.2.2.2 (by omega)).2.2
  refine ⟨i,?_⟩
  intro x y pos ord bound
  obtain ⟨w,run,cost⟩ := GCDBisect.run 0 x y (by decide) pos ord
  have gp := Nat.gcd_pos_of_pos_left y pos
  have power : 2^w ≤ (2^(n+1))^7 :=
    (Nat.le_mul_of_pos_right _ (by positivity)).trans
      (cost.trans (Nat.pow_le_pow_left bound _))
  rw [← pow_mul] at power
  have maxw : w≤(n+1)*7 := by
    by_contra! gt
    exact power.not_gt ((Nat.pow_lt_pow_iff_right (by decide : 1<2)).mpr gt)
  exact ⟨w,run,by omega⟩

end GCDHandoff
