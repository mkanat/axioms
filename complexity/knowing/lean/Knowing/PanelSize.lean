import Knowing.EdgeCount

/-! # Exact size and an additive loss of ten times the vertex count to the three halves -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability Batch
open scoped Knowing.SATBits

variable {n u N : ℕ}

def order (u n : ℕ) := (2^u)^2 + 8*2^u + 48*u^2*(n+1)
def goal (u n : ℕ) := 2 + 2^u*2 + 4*u^2*(n+1)

theorem vertices (u n : ℕ) : Fintype.card (Board u n) = order u n := by
  simp [Board,Vertex,Cell,Guard,Ticket,Row,Probe,Pos,Masks,Reply,order]
  ring

theorem target_count (u n : ℕ) :
    threshold (Masks u) (Fintype.card (Row (Probe u) n)) = goal u n := by
  simp [threshold,Masks,Row,Probe,Pos,goal]
  ring

theorem counts (q : Jobs (Probe u)) (B : Table (Masks u)) :
    (build n q B).1.1 = order u n ∧ (build n q B).2 = goal u n :=
  ⟨vertices _ _,target_count _ _⟩

def scale (N n : ℕ) := n+N+1024
def level (N n : ℕ) := 4*Nat.clog 2 (scale N n)

theorem level_eq (N n : ℕ) : 2^level N n = (2^Nat.clog 2 (scale N n))^4 := by
  rw [level,mul_comm,pow_mul]

theorem level_pos (N n : ℕ) : 0 < level N n := by
  unfold level
  have : 0 < Nat.clog 2 (scale N n) := Nat.clog_pos (by decide) (by unfold scale; omega)
  omega

theorem large_side (N n : ℕ) :
    N + 1024 ≤ 2^level N n ∧ 48*(level N n)^2*(n+1) ≤ 2^level N n := by
  let t := scale N n
  have big : 1024 ≤ t := by unfold t scale; omega
  have len : level N n ≤ 4*t := Nat.mul_le_mul_left _ (clog_le _)
  have grow : t^4 ≤ 2^level N n := by
    rw [level_eq]
    exact Nat.pow_le_pow_left (Nat.le_pow_clog (by decide) _) _
  have sz : N + 1024 ≤ t := by unfold t scale; omega
  refine ⟨(sz.trans (show t ≤ t^4 by simpa using Nat.pow_le_pow_right (by omega : 0 < t) (by decide : 1 ≤ 4))).trans grow,?_⟩
  calc
    _ ≤ 48*(4*t)^2*t := Nat.mul_le_mul (Nat.mul_le_mul_left _ (Nat.pow_le_pow_left len 2))
      (by unfold t scale; omega)
    _ = 768*t^3 := by ring
    _ ≤ t*t^3 := Nat.mul_le_mul_right _ (by omega)
    _ = t^4 := by ring
    _ ≤ _ := grow

structure Fits (u n : ℕ) : Prop where
  many : 1024 ≤ 2^u
  job : 48*u^2*(n+1) ≤ 2^u

theorem fits (N n : ℕ) : Fits (level N n) n :=
  ⟨(Nat.le_add_left _ N).trans (large_side N n).1,(large_side N n).2⟩

theorem Fits.lower (_h : Fits u n) : (2^u)^2 ≤ order u n := by
  unfold order
  omega

theorem Fits.range (h : Fits u n) :
    order u n ≤ (goal u n)^2 ∧ (goal u n)^2 ≤ 9*order u n ∧ goal u n ≤ order u n := by
  have d := h.many
  have cover : order u n ≤ (2^u)^2 + 9*2^u := by unfold order; linarith [h.job]
  have le : goal u n ≤ 3*2^u := by unfold goal; linarith [h.job]
  have lo : 2*2^u ≤ goal u n := by unfold goal; omega
  have low := h.lower
  refine ⟨?_,?_,?_⟩
  · exact (cover.trans (by nlinarith : _ ≤ (2*2^u)^2)).trans (Nat.pow_le_pow_left lo 2)
  · exact (Nat.pow_le_pow_left le 2).trans (by nlinarith)
  nlinarith

theorem Fits.budget (h : Fits u n) :
    (order u n).choose 2 ≤ (entries u).card + 10*(2^u)^3 := by
  have high : order u n ≤ (2^u)^2 + 9*2^u := by unfold order; linarith [h.job]
  have charge : 81*(2^u)^2 ≤ (2^u)^3 := by
    rw [show (2^u)^3 = 2^u*(2^u)^2 by ring]
    exact Nat.mul_le_mul_right _ (le_trans (by decide) h.many)
  have step : 2*(order u n).choose 2 ≤ ((2^u)^2 + 9*2^u)^2 := by
    rw [Nat.two_mul_choose_two]
    exact (Nat.mul_le_mul_left _ (Nat.sub_le _ 1)).trans
      (by rw [← sq]; exact Nat.pow_le_pow_left high 2)
  linarith only [charge,step,entry_count u]

theorem Fits.additive (h : Fits u n) :
    ((order u n).choose 2 - (entries u).card)^2 ≤ 100*(order u n)^3 := by
  have pay := h.budget
  have cost : (order u n).choose 2 - (entries u).card ≤ 10*(2^u)^3 := by omega
  calc
    _ ≤ (10*(2^u)^3)^2 := Nat.pow_le_pow_left cost _
    _ = 100*((2^u)^2)^3 := by ring
    _ ≤ _ := Nat.mul_le_mul_left _ (Nat.pow_le_pow_left h.lower 3)

end Knowing.CliqueBits
