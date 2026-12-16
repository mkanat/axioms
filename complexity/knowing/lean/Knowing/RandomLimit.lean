import Knowing.CliqueLimit
import Knowing.RandomClique

/-! # A polynomial size bound even with inverse polynomial advantage -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck
variable {d x z s n k b : ℕ} {u v : ℝ}

theorem tiny_error (large : 3 ≤ x) (size : s ≤ x^d) (adv : z ≤ x^d)
    (few : 2^b ≤ x^2) :
    2*z*2^b*((b+1)*(s+1)+1) ≤ 4^((2*d+5)*digits x) := by
  have pos := Nat.pow_pos (show 0 < x by omega) (n:=d)
  have a : b+1 ≤ x^2 := (Nat.lt_pow_self (by decide : 1 < 2)).trans_le few
  have p : (b+1)*(s+1)+1 ≤ 3*x^2*x^d := by
    have t := Nat.mul_le_mul a (show s+1 ≤ 2*x^d by omega)
    have t' : 1 ≤ x^2*x^d := Nat.mul_pos (by positivity) pos
    linarith
  apply le_trans (Nat.mul_le_mul (Nat.mul_le_mul (Nat.mul_le_mul_left 2 adv) few) p)
  refine le_trans ?_ (polynomial_size (s:=x^(2*d+5)) (by omega) le_rfl).le
  calc
    _ = 6 * (x^d)^2 * x^4 := by ring
    _ ≤ 2*x * (x^d)^2 * x^4 := by gcongr; omega
    _ = 2*x^(2*d+5) := by rw [pow_add,mul_comm 2 d,pow_mul]; ring

theorem random_slack (d : ℕ) :
    ∃ N : ℕ, ∀ n k s b z : ℕ, ∀ u v : ℝ, N ≤ n-k → loss (2*d+5) (n-k) ≤ k →
      s ≤ (n-k)^d → z ≤ (n-k)^d → 1 ≤ (z:ℝ)*(u-v) → solvesRandom n k s b u v →
      (n-k)^2 < 2*z*(loss (2*d+5) (n-k))^2 * 2^b := by
  let e := 2*d+5
  obtain ⟨N,ready⟩ := parameters e (by unfold e; omega)
  refine ⟨N+3,?_⟩
  intro n k s b z u v large roles size adv gap solve
  let l := e * digits (n-k)
  obtain ⟨big,width,room⟩ := ready (n-k) (by omega)
  have fits : 7 * hrQ 2 l ≤ k := (Nat.mul_le_mul_right _ (by decide : 7 ≤ 16)).trans (width.trans roles)
  by_cases few : 2^b ≤ (n-k)^2
  · apply (random_trade big fits room solve gap (tiny_error (by omega) size adv few)).trans_le
    rw [show 512*z*(hrQ 2 l)^2 = 2*z*(16*hrQ 2 l)^2 by ring]
    exact Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ (Nat.pow_le_pow_left width _))
  have pos : 0 < z := by
    by_contra! bad
    norm_num [Nat.eq_zero_of_le_zero bad] at gap
  have budget : 0 < loss (2*d+5) (n-k) := by unfold loss digits; positivity
  exact (lt_of_not_ge few).trans_le (Nat.le_mul_of_pos_left _ (by positivity))


/-- A polynomial bound on the reciprocal advantage allows the loss of
one bit of the lower bound for each bit of reciprocal advantage. -/
theorem random_half (d : ℕ) :
    ∃ C N : ℕ, ∀ n s b z : ℕ, ∀ u v : ℝ, N ≤ n → s ≤ n^d → z ≤ n^d →
      1 ≤ (z:ℝ)*(u-v) → solvesRandom n ((n+1)/2) s b u v →
      2 * Nat.log 2 n < b + Nat.log 2 z + 2*digits (digits n) +
        2*digits (digits (digits n)) + C := by
  let e := 2*(2*d)+5
  obtain ⟨L,h⟩ := random_slack (2*d)
  obtain ⟨M,small⟩ := loss_small e
  let c := 18*(524288*e)^2
  refine ⟨digits c + 2, 2*(L+M+3),?_⟩
  intro n s b z u v hn hs hz gap solve
  let k := (n+1)/2
  let x := n-k
  have lo : L+M+3 ≤ x := by unfold x k; omega
  have few : loss e x ≤ k := (small x (by omega)).trans (by unfold x k; omega)
  have le : n ≤ 3*x := by unfold x k; omega
  have budget : n^d ≤ x^(2*d) := by
    rw [pow_mul]
    exact Nat.pow_le_pow_left (by nlinarith) _
  have hit : x^2 < 2*z*(loss e x)^2*2^b :=
    h n k s b z u v (show L ≤ x by omega) few (hs.trans budget) (hz.trans budget) gap solve
  have lim : loss e x ≤ loss e n := loss_mono e (Nat.sub_le ..)
  have result : n^2 < c*z*(digits n)^2*(digits (digits n))^2*2^b := by
    calc
      _ ≤ (3*x)^2 := Nat.pow_le_pow_left le _
      _ = 9*x^2 := by ring
      _ < 9*(2*z*(loss e x)^2*2^b) := Nat.mul_lt_mul_of_pos_left hit (by decide)
      _ ≤ 9*(2*z*(loss e n)^2*2^b) := by gcongr
      _ = _ := by unfold c loss; ring
  have upper := result.trans_le (Nat.mul_le_mul_right _
    (Nat.mul_le_mul (Nat.mul_le_mul (Nat.mul_le_mul (digits_limit c).le (digits_limit z).le)
      (Nat.pow_le_pow_left (digits_limit (digits n)).le 2))
      (Nat.pow_le_pow_left (digits_limit (digits (digits n))).le 2)))
  have r := (Nat.pow_le_pow_left (Nat.pow_log_le_self 2 (by omega : n ≠ 0)) 2).trans_lt upper
  rw [← pow_mul,← pow_mul,← pow_mul,← pow_add,← pow_add,← pow_add,← pow_add] at r
  have cmp := (Nat.pow_lt_pow_iff_right (by decide : 1 < 2)).mp r
  rw [show digits z = Nat.log 2 z + 2 from rfl] at cmp
  omega

end Knowing.Packing
