import Knowing.DistinctTests

/-! # A common scale for estimating the choices of tests over one path -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

def gap (X c : ℕ) := X - 4*bits c
def localCost (X h c : ℕ) := bits c + 11 + 2*h + 2*gap X c
def unitCost (X h : ℕ) := 2*X*2^h
def chargeRows (X h n : ℕ) := n/(2*unitCost X h)
def refund (X h n : ℕ) := (2^h-1)*n/unitCost X h

variable {n k h X : ℕ}

theorem ratio (k h n X : ℕ) (pos : 0 < k) (large : 0 < X) :
    n/bits k+1 ≤ 2^(4+h+gap X k+chargeRows X h n) := by
  have b : 0 < bits k := Nat.clog_pos (by decide) (by omega)
  let z := gap X k
  let r := chargeRows X h n
  have p : 0 < 2*unitCost X h := by unfold unitCost; positivity
  have small : n < (r+1) * (2*unitCost X h) :=
    (Nat.div_lt_iff_lt_mul p).mp (Nat.lt_succ_self _)
  have cap : X ≤ (4+z)*bits k := by
    have t := Nat.le_mul_of_pos_right z b
    have hz : X ≤ 4*bits k+z := by unfold z gap; omega
    rw [add_mul]
    omega
  apply Nat.succ_le_of_lt
  apply (Nat.div_lt_iff_lt_mul b).mpr
  apply small.trans_le
  calc
    _ = 4*2^h*X*(r+1) := by unfold unitCost; ring
    _ ≤ 4*2^h*((4+z)*bits k)*(r+1) := by gcongr
    _ = 4*2^h*(4+z)*(r+1)*bits k := by ring
    _ ≤ 4*2^h*(4*2^z)*2^r*bits k := by
      have t : 4+z ≤ 4*2^z := by have aux : z < 2^z := Nat.lt_pow_self (by decide : 1 < 2); omega
      have u : r+1 ≤ 2^r := Nat.lt_pow_self (by decide : 1<2)
      gcongr
    _ = 2^(4+h+z+r)*bits k := by rw [pow_add,pow_add,pow_add]; ring

theorem local_tests {A I : Type} [Fintype I] {M : I → Finset A} (size : ∀ i, (M i).card ≤ k)
    (pos : 0 < k) (large : 0 < X) (h : ℕ) :
    (tests M).card ≤ 2^(localCost X h k + 2*chargeRows X h (Fintype.card I)) := by
  let n := Fintype.card I
  have b : 0 < bits k := Nat.clog_pos (by decide) (by omega)
  have t : n ≤ (n/bits k+1)*bits k :=
    ((Nat.div_lt_iff_lt_mul b).mp (Nat.lt_succ_self _)).le
  apply (distinct_tests size pos (Nat.succ_pos _) t).trans
  have r := ratio k h n X pos large
  apply le_trans (Nat.mul_le_mul_right _ (Nat.mul_le_mul_left 8 (Nat.pow_le_pow_left r 2)))
  rw [show 8 = 2^3 by decide,← pow_mul,← pow_add,← pow_add]
  apply Nat.pow_le_pow_right (by decide)
  unfold n localCost
  omega

theorem add_refund {l r : ℕ} (large : 0 < X) (eq : l + r = n) (h : ℕ) :
    2*chargeRows X (h+1) n + (refund X h l + refund X h r) ≤ refund X (h+1) n := by
  let d := unitCost X h
  have pos : 0 < d := by unfold d unitCost; positivity
  have step : unitCost X (h+1) = 2*d := by unfold d unitCost; ring
  have a : chargeRows X (h+1) n*(2*(2*d)) ≤ n := by
    unfold chargeRows
    rw [step]
    exact Nat.div_mul_le_self ..
  have b := Nat.div_mul_le_self ((2^h-1)*l) d
  have c := Nat.div_mul_le_self ((2^h-1)*r) d
  have u : 2^(h+1)-1 = 1+2*(2^h-1) := by
    have : 0 < 2^h := by positivity
    rw [pow_succ]
    omega
  unfold refund
  rw [step,u]
  apply (Nat.le_div_iff_mul_le (by positivity)).mpr
  change (2*chargeRows X (h+1) n + ((2^h-1)*l/d + (2^h-1)*r/d))*(2*d) ≤ _
  have e : (1+2*(2^h-1))*n = n+2*((2^h-1)*l+(2^h-1)*r) := by rw [← eq]; ring
  rw [e]
  nlinarith

end Knowing.Capacity
