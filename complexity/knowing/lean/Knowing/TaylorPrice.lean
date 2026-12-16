import Knowing.OrderDet
import Mathlib.Data.Nat.Choose.Basic
import Mathlib.Data.Nat.Log
import Mathlib.Data.Nat.Sqrt
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! # The price of the Taylor orders -/

noncomputable section
namespace Knowing.Deform
open Finset Polynomial
open scoped Classical

/-- A necessary condition for recovery at zero from jets through order q t.
We only ask that two tapes, one of them zero, can be distinguished when
their values at zero differ. This works over fields of any characteristic. -/
def Recovers {F : Type} [Field F] (T : Finset F) (q : F → ℕ) (D : ℕ) :=
  ∀ p : F[X], p.natDegree ≤ D → (∀ t ∈ T, (X - C t)^(q t+1) ∣ p) → p.eval 0 = 0

theorem many {F : Type} [Field F] {T : Finset F} {q : F → ℕ} {D : ℕ}
    (outside : 0 ∉ T) (good : Recovers T q D) : D < ∑ t ∈ T, (q t + 1) := by
  by_contra! e
  let f (t : F) := (X - C t)^(q t + 1)
  have deg : (∏ t ∈ T, f t).natDegree ≤ D :=
    (natDegree_prod_le T f).trans ((sum_le_sum (fun t _ => by
      simp [f,natDegree_pow])).trans e)
  have z := good _ deg (fun t ht => dvd_prod_of_mem f ht)
  rw [eval_prod] at z
  apply Finset.prod_ne_zero_iff.mpr _ z
  intro t ht
  have ne : t ≠ 0 := fun a => outside (a ▸ ht)
  simp [f,ne]

private theorem ratio {a b : ℕ} (ab : b ≤ a) {k n : ℕ} (size : a*k ≤ b*n) (kn : k ≤ n) :
    a^k ≤ n.choose k * b^k := by
  induction k generalizing n with
  | zero => simp
  | succ k ih =>
    cases n with
    | zero => omega
    | succ n =>
      have prev := ih (n:=n) (by rw [mul_add,mul_add] at size; omega) (by omega)
      apply Nat.le_of_mul_le_mul_right _ (show 0 < k+1 by omega)
      calc
        _ = a^k * (a*(k+1)) := by rw [pow_succ,mul_assoc]
        _ ≤ n.choose k * b^k * (b*(n+1)) := Nat.mul_le_mul prev size
        _ = (n+1) * n.choose k * b^(k+1) := by ring
        _ = _ := by rw [Nat.add_one_mul_choose_eq]; ring

theorem layer {n K q : ℕ} (large : 2*K+2 ≤ n)
    (cost : n.choose (min q (n/2)) ≤ 2^K) : q ≤ K := by
  let k := min q (n/2)
  have hk : k ≤ n/2 := min_le_right _ _
  have kK : k ≤ K := by
    have p := ratio (a:=2) (b:=1) (k:=k) (n:=n) (by decide) (by omega) (by omega)
    rw [one_pow, mul_one] at p
    exact (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp (p.trans cost)
  unfold k at kK
  omega

/-- If K bits pay for the subsets and K³ is still small, one Taylor
order already costs a constant fraction of log n bits. -/
theorem price {n K q : ℕ} (low : 2*K^3 < n^2) (large : 2*K+2 ≤ n)
    (cost : n.choose (min q (n/2)) ≤ 2^K) :
    Nat.clog 2 (n+1)*q ≤ 3*K := by
  have a := layer large cost
  rw [min_eq_left (by omega : q ≤ n/2)] at cost
  have pos : 0 < n := by omega
  have b : n^q ≤ 2^K * q^q :=
    (ratio (b:=q) (a:=n) (by omega) (Nat.mul_comm n q).le (by omega)).trans
      (Nat.mul_le_mul_right _ cost)
  by_cases z : q = 0
  · simp [z]
  have w : 2^Nat.clog 2 (n+1) ≤ 2*n := by
    have pl : 0 < Nat.clog 2 (n+1) := (Nat.lt_clog_iff_pow_lt (by decide)).mpr (by simp [pos])
    have t := Nat.pow_pred_clog_lt_self 2 (show 1 < n+1 by omega)
    have e : 2^Nat.clog 2 (n+1) = 2*2^(Nat.clog 2 (n+1)).pred := by
      rw [← pow_succ', show (Nat.clog 2 (n+1)).pred + 1 = Nat.clog 2 (n+1) from Nat.succ_pred_eq_of_pos pl]
    omega
  have unit : (2*n)*q^3 ≤ n^3 := by
    have t : 2*q^3 ≤ n^2 := (Nat.mul_le_mul_left _ (Nat.pow_le_pow_left a 3)).trans low.le
    nlinarith only [Nat.mul_le_mul_left n t]
  apply (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp
  apply Nat.le_of_mul_le_mul_right _ (show 0 < (q^3)^q by positivity)
  calc
    _ = (2^Nat.clog 2 (n+1) * q^3)^q := by rw [pow_mul,mul_pow]
    _ ≤ (n^3)^q := Nat.pow_le_pow_left ((Nat.mul_le_mul_right _ w).trans unit) q
    _ = (n^q)^3 := by rw [← pow_mul,← pow_mul,mul_comm]
    _ ≤ (2^K * q^q)^3 := Nat.pow_le_pow_left b 3
    _ = _ := by rw [mul_pow,← pow_mul,← pow_mul,← pow_mul,mul_comm K,mul_comm q]

end Knowing.Deform
