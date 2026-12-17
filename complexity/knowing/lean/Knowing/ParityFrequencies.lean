import Knowing.RareParity
import Knowing.LogWidth

/-! # One deterministic list of checks that rarely hits any address -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Blocks Batch Hash Fast

variable {m b h k t : ℕ}

abbrev Tests (m t : ℕ) := Fin t → Bits m

def failures (x : Tests m t) (y : Masks m) :=
  (univ.filter fun j => parity (x j) y = true).card

def frequency (v : Board m) (x : Tests m t) (a : Word) := failures x (entry v a)

def schedule (v : Board m) (r : Bits m) (b h : ℕ) : (j : ℕ) → Tests m j
  | 0 => Fin.elim0
  | j+1 =>
    let x := schedule v r b h j
    Fin.cons (check v r (frequency v x) b h) x

def rounds (v : Board m) (k : ℕ) := 32*(k+1) * logWidth (sites v).card

theorem rounds_pos (v : Board m) (k : ℕ) : 0 < rounds v k := by
  have p : 0 < logWidth (sites v).card :=
    Nat.clog_pos (by decide) (by omega)
  unfold rounds
  positivity

theorem doubling (v : Board m) (x : Tests m t) (s : Bits m) :
    mass (sites v) (frequency v (Fin.cons s x)) =
      mass (sites v) (frequency v x) + mass (hits v s) (frequency v x) := by
  unfold mass hits
  rw [sum_filter,← sum_add_distrib]
  refine sum_congr rfl fun a ha => ?_
  simp only [frequency,failures,card_filter,Fin.sum_univ_succ,Fin.cons_zero,Fin.cons_succ]
  cases z : parity s (entry v a) <;> simp [pow_add,two_mul]

variable {v : Board m} {r : Bits m}

theorem schedule_spec (ok : Valid v r b h k) (j : ℕ) :
    let x := schedule v r b h j
    (∀ i, (x i).Nonempty ∧ x i ⊆ r) ∧
     (64*(k+1))^j * mass (sites v) (frequency v x) ≤
       (64*(k+1)+1)^j * (sites v).card := by
  induction j with
  | zero =>
    refine ⟨fun i => Fin.elim0 i,?_⟩
    simp [mass,frequency,failures]
  | succ j ih =>
    let x := schedule v r b h j
    let l := frequency v x
    let s := check v r l b h
    let D := 64*(k+1)
    obtain ⟨ne,sub,small⟩ := rare ok l
    change (∀ i, ((Fin.cons s x : Tests m (j+1)) i).Nonempty ∧
       (Fin.cons s x : Tests m (j+1)) i ⊆ r) ∧
       D^(j+1) * mass (sites v) (frequency v (Fin.cons s x)) ≤ (D+1)^(j+1) * (sites v).card
    refine ⟨fun i => ?_,?_⟩
    · cases i using Fin.cases with
      | zero => simpa using And.intro ne sub
      | succ i => simpa [x] using ih.1 i
    have step : D * (mass (sites v) l + mass (hits v s) l) ≤ (D+1) * mass (sites v) l := by
      rw [mul_add,add_mul,one_mul]
      exact Nat.add_le_add_left small _
    rw [doubling,pow_succ,pow_succ' (D+1),mul_assoc]
    refine (Nat.mul_le_mul_left _ step).trans ?_
    rw [mul_left_comm,mul_assoc (D+1)]
    exact Nat.mul_le_mul_left _ ih.2

theorem infrequent (ok : Valid v r b h k) (a : Word) :
    frequency v (schedule v r b h (rounds v k)) a ≤ 2 * logWidth (sites v).card := by
  let d := logWidth (sites v).card
  let D := 64*(k+1)
  let t := 32*(k+1)*d
  let l := frequency v (schedule v r b h t)
  have size : (sites v).card < 2^d :=
    lt_of_lt_of_le (by omega : (sites v).card < (sites v).card+2) (Nat.le_pow_clog (by decide) _)
  have scale : (D+1)^(32*(k+1)) ≤ 2*D^(32*(k+1)) :=
    Auxiliary.twice (by unfold D; omega) (by unfold D; omega)
  have bound : (D+1)^t * (sites v).card < D^t*2^(2*d) := by
    unfold t
    rw [pow_mul _ (32*(k+1)) d,pow_mul _ (32*(k+1)) d,pow_mul 2 2 d]
    refine lt_of_le_of_lt (Nat.mul_le_mul_right _ (Nat.pow_le_pow_left scale d))
      (lt_of_lt_of_eq (Nat.mul_lt_mul_of_pos_left size (by unfold D; positivity)) ?_)
    rw [mul_pow,show (2:ℕ)^2 = 2*2 by decide,mul_pow 2 2 d]
    ring
  by_cases mem : a ∈ sites v
  · have single : 2^l a ≤ mass (sites v) l :=
      single_le_sum (f:=fun c => 2^l c) (fun _ _ => Nat.zero_le _) mem
    have rare := Nat.lt_of_mul_lt_mul_left
      (((Nat.mul_le_mul_left (D^t) single).trans (schedule_spec ok t).2).trans_lt bound)
    change l a ≤ 2*d
    exact le_of_not_ge fun ge => rare.not_ge (Nat.pow_le_pow_right (by decide) ge)
  have no (s : Bits m) : parity s (entry v a) ≠ true :=
    fun e => mem (mem_filter.mp ((in_hits v s a).mpr e)).1
  simp [frequency,failures,no]

end Knowing.SparseParity
