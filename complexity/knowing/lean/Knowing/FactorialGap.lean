import Knowing.IntegerWindow
import Mathlib.Data.Nat.Prime.Basic

/-! # A gap between separated factorials close to powers of two -/

noncomputable section
namespace Knowing.GraphCode
open Finset
open scoped Classical

namespace Gap

/-- Proximity with a relative tolerance that can be checked in integers. -/
def Near (N x p : ℕ) := N*x < (N+1)*p ∧ N*p < (N+1)*x

theorem squeeze {N x p q D : ℕ} (h : Near N x p) (g : Near N (x*D) q)
    (large : 4*D ≤ N) (two : 2 ≤ D) : (D-1)*p < q ∧ q < (D+1)*p := by
  have pos : 0 < N := by omega
  have hd : 0 < D := by omega
  have ratio : (N+1)^2 * D ≤ N^2*(D+1) := by
    nlinarith [Nat.mul_le_mul_right N large]
  have left : (N+1)^2 * (D-1) ≤ N^2 * D := by
    have h' : (N+1)^2 * ((D-1)+1) ≤ N^2*(D+1) := by
      rw [Nat.sub_add_cancel (by omega)]
      exact ratio
    nlinarith
  constructor
  · apply Nat.lt_of_mul_lt_mul_left (a:=(N+1)^2)
    calc
      _ ≤ N^2 * (D*p) := by simpa only [mul_assoc] using Nat.mul_le_mul_right p left
      _ < (N+1)*N*(x*D) := by
        convert Nat.mul_lt_mul_of_pos_left h.2 (show 0 < N*D by positivity) using 1 <;> ring
      _ < _ := by
        convert Nat.mul_lt_mul_of_pos_left g.1 (show 0 < N+1 by omega) using 1 <;> ring
  · apply Nat.lt_of_mul_lt_mul_left (a:=N^2)
    calc
      _ < N*(N+1)*(x*D) := by
        convert Nat.mul_lt_mul_of_pos_left g.2 pos using 1 <;> ring
      _ < (N+1)^2 * (D*p) := by
        convert Nat.mul_lt_mul_of_pos_left h.1 (show 0 < (N+1)*D by positivity) using 1 <;> ring
      _ ≤ _ := by simpa only [mul_assoc] using Nat.mul_le_mul_right p ratio

theorem exact_ratio {N x r s D : ℕ} (h : Near N x (2^r)) (g : Near N (x*D) (2^s))
    (large : 4*D ≤ N) (two : 2 ≤ D) : D = 2^(s-r) := by
  obtain ⟨l,u⟩ := squeeze h g large two
  have rs : r ≤ s := by
    by_contra! bad
    have le := Nat.pow_le_pow_right (show 0 < 2 by decide) bad.le
    have sub := Nat.mul_le_mul_right (2^r) (show 1 ≤ D-1 by omega)
    rw [one_mul] at sub
    omega
  have e : 2^s = 2^(s-r)*2^r := by rw [← pow_add, Nat.sub_add_cancel rs]
  rw [e] at l u
  have := Nat.lt_of_mul_lt_mul_right l
  have := Nat.lt_of_mul_lt_mul_right u
  omega

theorem even_factor {x k : ℕ} (large : 2 ≤ x) (h : x ∣ 2^k) : 2 ∣ x := by
  obtain ⟨i,_,rfl⟩ := (Nat.dvd_prime_pow Nat.prime_two).mp h
  cases i with
  | zero => simp at large
  | succ => rw [pow_succ]; exact dvd_mul_left _ _

theorem upto (a k X : ℕ) (limit : a+k ≤ X) : (a+1).ascFactorial k ≤ X^k := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [Nat.ascFactorial_succ,pow_succ,mul_comm]
    exact Nat.mul_le_mul (ih (by omega)) (by omega)

/-- For two factorials in a short interval, the only possible pair of
near misses occurs at consecutive integers. -/
theorem separated {N a b r s : ℕ} (pos : 1 ≤ a)
    (x : Near N a.factorial (2^r)) (y : Near N b.factorial (2^s))
    (short : 4*b^(b-a) ≤ N) : b ≤ a+1 := by
  by_contra! far
  obtain ⟨k,hk⟩ := Nat.exists_eq_add_of_le (show a+2 ≤ b by omega)
  have h : b = a+(k+2) := by omega
  rw [h,← Nat.factorial_mul_ascFactorial] at y
  let D := (a+1).ascFactorial (k+2)
  have bound : 4*D ≤ N := by
    have e := upto a (k+2) b (by omega)
    rw [show b-a=k+2 by omega] at short
    exact (Nat.mul_le_mul_left 4 e).trans short
  have pair : a+1+(k+1) ∣ D ∧ a+1+k ∣ D := by
    dsimp [D]
    rw [Nat.ascFactorial_succ,Nat.ascFactorial_succ]
    exact ⟨dvd_mul_right _ _,dvd_mul_of_dvd_right (dvd_mul_right _ _) _⟩
  have small : 2 ≤ D := by
    have dp : 0 < D := lt_of_lt_of_le (by positivity) (Nat.pow_succ_le_ascFactorial (a+1) (k+2))
    exact le_trans (show 2 ≤ a+1+k by omega) (Nat.le_of_dvd dp pair.2)
  have e : D = 2^(s-r) := exact_ratio x y bound small
  rw [e] at pair
  have u := even_factor (by omega) pair.1
  have v := even_factor (by omega) pair.2
  omega

/-- If a power of two splits the interval between a lower and upper count
near 2^M / x, then x is close to a power of two. -/
theorem crosses {x M b P C N : ℕ} (lo : N*2^M < (N+1)*x*P)
    (hi : N*x*C < (N+1)*2^M) (l : P ≤ 2^b) (u : 2^b ≤ C) (exp : b ≤ M) :
    Near N x (2^(M-b)) := by
  have eq : 2^M = 2^(M-b) * 2^b := by rw [← pow_add,Nat.sub_add_cancel exp]
  rw [eq] at lo hi
  constructor
  · apply Nat.lt_of_mul_lt_mul_right (a:=2^b)
    rw [mul_assoc (N+1)]
    exact lt_of_le_of_lt (Nat.mul_le_mul_left _ u) hi
  · apply Nat.lt_of_mul_lt_mul_right (a:=2^b)
    rw [mul_assoc N]
    exact lt_of_lt_of_le lo (Nat.mul_le_mul_left _ l)

/-- At most two exceptional sizes on any interval whose factorial
changes by at most N/4 per the elementary power estimate. -/
theorem at_most_two {X w N : ℕ} (low : 1 ≤ X) (small : 4 * (X+w)^w ≤ N)
    (S : Finset ℕ) (range : ∀ a ∈ S, X ≤ a ∧ a ≤ X+w)
    (near : ∀ a ∈ S, ∃ r, Near N a.factorial (2^r)) : S.card ≤ 2 := by
  by_cases e : S.Nonempty
  · let a := S.min' e
    have mem : a ∈ S := S.min'_mem e
    obtain ⟨r,ha⟩ := near a mem
    suffices S ⊆ {a,a+1} from (card_le_card this).trans (by simp)
    intro b hb
    obtain ⟨s,hs⟩ := near b hb
    have bound : 4 * b^(b-a) ≤ N := by
      have bnd := range b hb
      have lo := range a mem
      refine le_trans (Nat.mul_le_mul_left 4 ?_) small
      exact (Nat.pow_le_pow_left bnd.2 _).trans
        (Nat.pow_le_pow_right (by omega) (by omega))
    have far := separated (low.trans (range a mem).1) ha hs bound
    have h : a ≤ b := S.min'_le _ hb
    simp only [mem_insert,mem_singleton]
    omega
  · simp [not_nonempty_iff_eq_empty.mp e]

end Gap

end Knowing.GraphCode
