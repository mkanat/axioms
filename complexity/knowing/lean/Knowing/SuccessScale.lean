import Knowing.HiddenSelectors
import Mathlib.Data.Nat.Choose.Bounds
import Mathlib.Data.Nat.Log

/-! # When finitely many iterations reach a power of the logarithm -/

namespace Knowing.Isolation
open Layers

def Regular (g : ℕ → ℕ) :=
  ∀ k : ℕ, ∃ e : ℕ, ∀ x y : ℕ, x+2 ≤ (y+2)^k → g x+2 ≤ (g y+2)^e

def SmallIterate (g : ℕ → ℕ) :=
  ∃ j a N : ℕ, ∀ x ≥ N, g^[j] x + 2 ≤ (Nat.log 2 x + 2)^a

variable {g : ℕ → ℕ}

theorem regular (mono : Monotone g) (e : ℕ)
    (square : ∀ y, g ((y+2)^2) + 2 ≤ (g y+2)^e) : Regular g := by
  intro k
  have chain (j : ℕ) :
      ∃ c : ℕ, ∀ x y : ℕ, x+2 ≤ (y+2)^(2^j) → g x+2 ≤ (g y+2)^c := by
    induction j with
    | zero =>
      exact ⟨1,fun x y h => by
        simp only [pow_zero,pow_one] at h ⊢
        exact Nat.add_le_add_right (mono (by omega)) _⟩
    | succ j ih =>
      obtain ⟨c,h⟩ := ih
      refine ⟨e*c,fun x y le => ?_⟩
      rw [pow_mul]
      refine le_trans (h x ((y+2)^2) ?_) (Nat.pow_le_pow_left (square y) _)
      rw [pow_succ',pow_mul] at le
      exact le.trans (Nat.pow_le_pow_left (Nat.le_add_right _ _) _)
  obtain ⟨c,h⟩ := chain k
  refine ⟨c,fun x y le => h _ _ (le.trans ?_)⟩
  exact Nat.pow_le_pow_right (by omega) (Nat.lt_pow_self (by decide : 1 < 2)).le

theorem polylog (k : ℕ) : ∃ N : ℕ, ∀ x ≥ N, (Nat.log 2 x + 2)^k < x := by
  let r := k+1
  let c := 2^r * Nat.factorial r
  let N := 2*r + 4*c + 4
  refine ⟨2^N,?_⟩
  intro x hx
  let a := Nat.log 2 x
  have pos : 0 < x := lt_of_lt_of_le (by positivity) hx
  have big : N ≤ a := by
    have p := Nat.log_mono_right (b:=2) hx
    rwa [Nat.log_pow (by decide)] at p
  have small : 2^a ≤ x := Nat.pow_log_le_self 2 pos.ne'
  have l : (a+2)^r ≤ 2^r * (a+1-r)^r := by
    rw [← mul_pow]
    apply Nat.pow_le_pow_left
    unfold N at big
    omega
  have j := Nat.pow_sub_le_descFactorial a r
  rw [Nat.descFactorial_eq_factorial_mul_choose] at j
  have t : (a+2)^r ≤ c*x :=
    l.trans (by rw [show c = 2^r * Nat.factorial r from rfl,mul_assoc]
                exact Nat.mul_le_mul_left _ (j.trans (Nat.mul_le_mul_left _
                  ((Nat.choose_le_two_pow a r).trans small))))
  have less : c < a+2 := by unfold N at big; omega
  by_contra! bad
  rw [show r = k+1 from rfl,pow_succ] at t
  exact t.not_gt (calc
    c*x < (a+2)*x := Nat.mul_lt_mul_of_pos_right less pos
    _ ≤ (a+2)*(a+2)^k := Nat.mul_le_mul_left _ bad
    _ = _ := Nat.mul_comm _ _)

/-- If the first application loses at most a power on some input, then a
fixed number of iterations still loses at most a fixed power there. -/
theorem resistance (reg : Regular g) (k j : ℕ) :
    ∃ c : ℕ, ∀ x : ℕ, x+2 ≤ (g x+2)^k → x+2 ≤ (g^[j] x+2)^c := by
  induction j with
  | zero => exact ⟨1,fun x _ => by simp⟩
  | succ j ih =>
    obtain ⟨c,h⟩ := ih
    obtain ⟨e,p⟩ := reg c
    refine ⟨e*k,fun x le => ?_⟩
    rw [Function.iterate_succ_apply',pow_mul]
    exact le.trans (Nat.pow_le_pow_left (p _ _ (h x le)) _)

theorem subpower (reg : Regular g) (fast : SmallIterate g) (k : ℕ) :
    ∃ N : ℕ, ∀ x ≥ N, (g x + 2)^k ≤ x+1 := by
  obtain ⟨j,a,n,small⟩ := fast
  obtain ⟨c,loss⟩ := resistance reg k j
  obtain ⟨m,big⟩ := polylog (a*c)
  refine ⟨max n m,fun x hx => ?_⟩
  by_contra! bad
  have h := (loss x bad).trans (Nat.pow_le_pow_left (small x (by omega)) c)
  rw [← pow_mul] at h
  have := big x (by omega)
  omega



def jump (g : ℕ → ℕ) (e x : ℕ) := (g x + 2)^e

private theorem add_two (a k : ℕ) : (a+2)^k+2 ≤ (a+2)^(k+2) := by
  rw [pow_add]
  have h : 1 ≤ (a+2)^k := Nat.one_le_pow _ _ (by omega)
  have p : 4 ≤ (a+2)^2 := Nat.pow_le_pow_left (show 2 ≤ a+2 by omega) 2
  exact le_trans (show (a+2)^k+2 ≤ (a+2)^k*4 by omega) (Nat.mul_le_mul_left _ p)

theorem iteration (reg : Regular g) (e j : ℕ) :
    ∃ c : ℕ, ∀ x : ℕ, (jump g e)^[j] x + 2 ≤ (g^[j] x+2)^c := by
  induction j with
  | zero => exact ⟨1,fun x => by simp⟩
  | succ j ih =>
    obtain ⟨c,old⟩ := ih
    obtain ⟨k,step⟩ := reg c
    refine ⟨k*(e+2),fun x => ?_⟩
    rw [Function.iterate_succ_apply',Function.iterate_succ_apply',jump,pow_mul]
    exact (add_two _ _).trans (Nat.pow_le_pow_left (step _ _ (old x)) _)

/-- For a suitable exponent, the next tag length d fits inside q+1
bits and d/g((q+1)d) is at least the requested constant. -/
theorem enough (reg : Regular g) (fast : SmallIterate g) (K : ℕ) :
    ∃ e N : ℕ, ∀ x ≥ N, jump g e x ≤ x+1 ∧
      K*(g ((x+1)*jump g e x)+1) ≤ jump g e x := by
  obtain ⟨k,h⟩ := reg 2
  obtain ⟨n,le⟩ := subpower reg fast (K+k)
  refine ⟨K+k,n,fun x hx => ⟨le _ hx,?_⟩⟩
  have cap : (x+1)*jump g (K+k) x + 2 ≤ (x+2)^2 := by
    have b := Nat.mul_le_mul_left (x+1) (le x hx)
    unfold jump
    nlinarith
  have p : K ≤ (g x+2)^K := (Nat.lt_pow_self (by decide : 1 < 2)).le.trans
    (Nat.pow_le_pow_left (by omega) _)
  calc
    _ ≤ (g x+2)^K * (g x+2)^k := Nat.mul_le_mul p ((Nat.le_succ _).trans (h _ _ cap))
    _ = _ := by rw [jump,pow_add]

/-- The relative upper bound only needs a fixed number of calls. -/
theorem terminal (reg : Regular g) (fast : SmallIterate g) (e : ℕ) :
    ∃ j N : ℕ, ∀ x ≥ N, (jump g e)^[j] x ≤ Nat.log 2 x + 1 := by
  obtain ⟨i,k,N,old⟩ := fast
  obtain ⟨c,le⟩ := iteration reg e i
  obtain ⟨a,h⟩ := reg (k*c)
  obtain ⟨m,big⟩ := subpower reg (show SmallIterate g from ⟨i,k,N,old⟩) (a*e)
  refine ⟨i+1,max N (2^m),fun x hx => ?_⟩
  have l := (le x).trans (Nat.pow_le_pow_left (old x (by omega)) c)
  rw [← pow_mul] at l
  have p := Nat.log_mono_right (b:=2) (show 2^m ≤ x by omega)
  rw [Nat.log_pow (by decide)] at p
  rw [Function.iterate_succ_apply',jump]
  have u := big _ p
  rw [pow_mul] at u
  exact (Nat.pow_le_pow_left (h _ _ l) e).trans u

private theorem quarter (x : ℕ) : x+2 ≤ (x/4+2)^3 := by
  have h : 4 ≤ (x/4+2)^2 := Nat.pow_le_pow_left (show 2 ≤ x/4+2 by omega) 2
  rw [show (3:ℕ) = 2+1 from rfl,pow_succ]
  exact le_trans (show x+2 ≤ 4*(x/4+2) by omega) (Nat.mul_le_mul_right _ h)

theorem towers (reg : Regular g) (h : ℕ) :
    ∃ e : ℕ, ∀ n, g^[h] n + 2 ≤ (cutoff g n h + 2)^e := by
  induction h with
  | zero => exact ⟨3,quarter⟩
  | succ h ih =>
    obtain ⟨a,le⟩ := ih
    obtain ⟨k,step⟩ := reg a
    refine ⟨3*k,fun n => ?_⟩
    rw [Function.iterate_succ_apply',cutoff,pow_mul]
    exact (step _ _ (le n)).trans (Nat.pow_le_pow_left (quarter _) _)

/-- If no fixed iterate is polylogarithmic, every fixed stack of
simulation bands has enough room at arbitrarily large lengths. -/
theorem room (reg : Regular g) (slow : ¬SmallIterate g) (h a N : ℕ) :
    ∃ n ≥ N, (Nat.log 2 n+2)^a < cutoff g n h := by
  obtain ⟨e,le⟩ := towers reg h
  by_contra! bad
  apply slow
  refine ⟨h,(a+2)*e,N,fun x hx => ?_⟩
  rw [pow_mul]
  exact (le x).trans (Nat.pow_le_pow_left
    ((Nat.add_le_add_right (bad x hx) 2).trans (add_two _ _)) _)

end Knowing.Isolation
