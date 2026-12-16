import Knowing.PowerTable
import Mathlib.Data.Nat.Log

/-! # A unary clock for short labels -/

noncomputable section
namespace Knowing.Fast
open Blocks

theorem clog_le (n : ℕ) : Nat.clog 2 n ≤ n :=
  Nat.clog_le_of_le_pow (Nat.lt_pow_self (by decide : 1 < 2)).le

theorem round_le (n : ℕ) : 2^Nat.clog 2 n ≤ 2*(n+1) := by
  by_cases big : 1 < n
  · have h := Nat.pow_pred_clog_lt_self 2 big
    have p : 0 < Nat.clog 2 n := (Nat.lt_clog_iff_pow_lt (by decide)).mpr big
    have e : (Nat.clog 2 n).pred + 1 = Nat.clog 2 n := Nat.succ_pred_eq_of_pos p
    have eq := pow_succ (2:ℕ) (Nat.clog 2 n).pred
    rw [e] at eq
    omega
  rw [Nat.clog_of_right_le_one (by omega : n ≤ 1),pow_zero]
  omega

variable {I : Type} {e : I → Word} {n : I → ℕ}

theorem E.clog (h : E e n) : E e (fun i => Nat.clog 2 (n i)) := by
  let z := fun i (j : ℕ) => min j (Nat.clog 2 (n i))
  let d := indexed e n
  let prev := fun x : Σ i, Fin (n i) => z x.1 x.2.val
  have init : E e (fun i => z i 0) := (fixed 0).congr (by simp [z])
  have step : E (given d prev) (fun x => z x.1 (x.2.val+1)) := by
    have a := state d prev
    have t := (h.ix n).more prev
    have cap := (fixed 2).mul t.succ
    have small : Sized (given d prev) (fun x => 2^prev x) := by
      exact cap.bound.le fun x =>
        (Nat.pow_le_pow_right (by decide) (min_le_right _ _)).trans (round_le _)
    have b := (a.pow_two small).lt t
    apply (b.choose a.succ a).congr
    intro x
    simp only [prev,z,← Nat.lt_clog_iff_pow_lt (by decide : 1 < 2)]
    split <;> omega
  have work := run z h init step h.bound (by
    intro i j le
    rw [length_nat]
    exact (min_le_left _ _).trans le)
  exact work.congr fun i => min_eq_right (clog_le _)

theorem E.round (h : E e n) : E e (fun i => 2^Nat.clog 2 (n i)) :=
  h.clog.pow_two (((fixed 2).mul h.succ).bound.le fun _ => round_le _)

theorem E.pow_const (h : E e n) (b : ℕ) : E e (fun i => n i^b) := by
  induction b with
  | zero => simpa using (fixed (e:=e) (1:ℕ))
  | succ b ih => exact (ih.mul h).congr fun _ => (_root_.pow_succ _ _).symm

end Knowing.Fast
