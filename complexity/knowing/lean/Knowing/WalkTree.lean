import Knowing.UsableColumn

/-! # An iterated guarantee for the full tree of admissible labeled columns -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open GraphCode.Parity

variable {V : Type} [Fintype V]

/-- Labeled paths. Require a clean input before every column.
At the very end the only condition is distinct rows. -/
def paths (m : ℕ) {I : Type} [Fintype I] (U : V → I → F) : ℕ :=
  match m with
  | 0 => if Function.Injective U then 1 else 0
  | k+1 => if Clean U then ∑ x ∈ fiber U 0, paths k (extend U x) else 0

def product (n j : ℕ) : ℕ → ℕ
  | 0 => 1
  | k+1 => 2^(n-j) * product n (j+1) k

def loss (n j : ℕ) : ℕ → ℕ
  | 0 => 0
  | k+1 => loss n (j+1) k + (n.choose 2 + 1) * 4^j

variable {I : Type} [Fintype I] {U : V → I → F}

theorem Clean.count_pow (h : Clean U) (b : I → F)
    (p : Fintype.card I ≤ Fintype.card V) :
    (fiber U b).card = 2^(Fintype.card V-Fintype.card I) := by
  apply Nat.eq_of_mul_eq_mul_left (show 0 < 2^Fintype.card I by positivity)
  rw [h.count,←pow_add,Nat.add_sub_of_le p]

theorem Clean.last (h : Clean U) {q : ℕ}
    (w : 2 * q = 2^Fintype.card V) :
    (fiber U 0).card * (2^Fintype.card V - q * (tied U).card) ≤
    paths 1 U * 2^Fintype.card V := by
  rw [paths,ite_eq_left h,sum_mul]
  refine (h.final_column 0 q).trans ?_
  apply sum_le_sum
  intro x _
  rw [w,paths]
  split
  · simp
  next bad => exact (Nat.eq_zero_of_not_pos (mt (distinct _ _) bad)).le.trans (Nat.zero_le _)

theorem Clean.tree (m : ℕ) (q : ℕ) (h : Clean U)
    (room : Fintype.card I + m ≤ Fintype.card V)
    (w : 2^(m+1) * q = 2^Fintype.card V) :
    product (Fintype.card V) (Fintype.card I) (m+1) *
      (2^Fintype.card V - (q * (tied U).card + loss (Fintype.card V) (Fintype.card I) m)) ≤
    paths (m+1) U * 2^Fintype.card V := by
  induction m generalizing I q with
  | zero =>
    rw [product,product,mul_one,loss,add_zero,← h.count_pow 0 (by omega)]
    exact h.last (by simpa using w)
  | succ m ih =>
    let B := product (Fintype.card V) (Fintype.card I + 1) (m+1)
    let future := loss (Fintype.card V) (Fintype.card I + 1) m
    rw [product,← h.count_pow 0 (by omega),loss,← add_assoc,
      mul_comm (fiber U 0).card,mul_assoc,paths,ite_eq_left h,sum_mul]
    refine (Nat.mul_le_mul_left B (h.column 0 q future)).trans ?_
    rw [mul_sum]
    apply sum_le_sum
    intro x _
    by_cases good : 0 < 2^Fintype.card V - fee U x q future
    · have gx := h.positive q future good
      have step := ih (2*q) gx (by rw [Fintype.card_option]; omega)
        (by rw [←mul_assoc,←pow_succ]; exact w)
      rw [Fintype.card_option] at step
      refine le_trans (Nat.mul_le_mul_left B (Nat.sub_le_sub_left ?_ _)) step
      exact Nat.le_add_right _ _
    rw [Nat.eq_zero_of_not_pos good,mul_zero]
    exact Nat.zero_le _

end Knowing.Unnamed
