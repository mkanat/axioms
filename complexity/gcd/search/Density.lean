import Population

/-! A quadratic supply of distinct GCD positions in the top part of
every sufficiently large cutoff. -/
namespace GCDPopulation
open Finset

theorem upper (n : ℕ) : 2*total n ≤ n^2+1 := by
  induction n with
  | zero => simp [total]
  | succ n ih =>
    have e : total (n+1)=total n+(n+1).totient :=
      sum_Ico_succ_top (Nat.succ_pos n) Nat.totient
    rw [e]
    by_cases h : n=0
    · subst n;norm_num;omega
    have := Nat.totient_lt _ (show 1<n+1 by omega)
    nlinarith

/-- Discrete version of 1/(k+1)^2 ≤ 1/k − 1/(k+1). -/
theorem telescope_sq (n k : ℕ) (p : 0<k) :
    (n/(k+1))^2+n^2/(k+1) ≤ n^2/k := by
  have e := Nat.div_mul_le_self (n^2) (k+1)
  have a := Nat.pow_le_pow_left (Nat.div_mul_le_self n (k+1)) 2
  rw [mul_pow] at a
  have b : (n/(k+1))^2*k ≤ n^2/(k+1) := by
    apply (Nat.le_div_iff_mul_le (Nat.succ_pos _)).mpr
    rw [mul_assoc]
    apply le_trans _ a
    rw [sq (k+1)]
    gcongr;omega
  apply (Nat.le_div_iff_mul_le p).mpr
  rw [add_mul]
  linarith

theorem outside (n a : ℕ) (pa : 3≤a) :
    2*(∑ k ∈ Ico 3 a, total (n/k)) + n^2/(a-1) ≤ n^2/2 + (a-3) := by
  induction a,pa using Nat.le_induction with
  | base => simp
  | succ a ha ih =>
    rw [sum_Ico_succ_top ha, Nat.add_sub_cancel]
    have h := telescope_sq n (a-1) (by omega)
    rw [Nat.sub_add_cancel (by omega : 1≤a)] at h
    have e := upper (n/a)
    omega

theorem lower {n : ℕ} (pn : 2≤n) : n^2 ≤ 8*total n := by
  have full := convolution n
  rw [← sum_Ico_consecutive _ (by decide : 1≤3) (by omega : 3≤n+1),
      ← sum_Ico_consecutive _ (by decide : 1≤2) (by decide : 2≤3)] at full
  rw [show Ico 1 2 = ({1} : Finset ℕ) by decide,show Ico 2 3 = ({2} : Finset ℕ) by decide,
      sum_singleton,sum_singleton,Nat.div_one,tri] at full
  have tail := outside n (n+1) (by omega)
  have mid := upper (n/2)
  have sqle : 4*(n/2)^2 ≤ n^2 := by
    have := Nat.pow_le_pow_left (Nat.mul_div_le n 2) 2
    rw [mul_pow] at this
    exact this
  have tri_le : n^2+n ≤ 2*((n+1)*n/2)+1 := by
    rw [show (n+1)*n=n^2+n by ring];omega
  have z : 2*(∑ i ∈ Ico 3 (n+1), total (n/i)) + 2 ≤ n^2/2 + n := by
    have e := (Nat.le_add_right _ _).trans tail
    clear tail;omega
  have t : 2*(n^2/2) ≤ n^2 := by omega
  linarith only [z,t,mid,tri_le,sqle,full]

/-- Quantitative lower estimate in the range m < q ≤ n. -/
theorem density {n m : ℕ} (large : 8≤n) (small : 4*m≤n) :
    n^2 ≤ 16*∑ k ∈ Ico (m+1) (n+1), k.totient := by
  have h : total m + ∑ k ∈ Ico (m+1) (n+1), k.totient = total n :=
    sum_Ico_consecutive Nat.totient (Nat.succ_pos _) (by omega)
  have a := lower (show 2≤n by omega)
  have b := upper m
  have c := Nat.pow_le_pow_left small 2
  rw [mul_pow] at c
  have d := Nat.pow_le_pow_left large 2
  omega

end GCDPopulation
