import Knowing.PackingCollision

/-! # Paying for the selector and all its private variables -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Fast Blocks

/-- Additional triples can be charged to one of their new coordinates. -/
theorem extra_triples (m e : ℕ) :
    (m+e).choose 3 ≤ m.choose 3 + e*(m+e)^2 := by
  induction e with
  | zero => simp
  | succ e ih =>
    rw [← Nat.add_assoc,Nat.choose_succ_succ' _ 2]
    have two : (m+e).choose 2 ≤ (m+e)^2 := by
      rw [Nat.choose_two_right,pow_two]
      exact (Nat.div_le_self _ _).trans (Nat.mul_le_mul_left _ (Nat.sub_le ..))
    calc
      _ ≤ (m+e)^2 + (m.choose 3 + e*(m+e)^2) := Nat.add_le_add two ih
      _ = m.choose 3 + (e+1)*(m+e)^2 := by ring
      _ ≤ _ := Nat.add_le_add_left (Nat.mul_le_mul_left _
        (Nat.pow_le_pow_left (Nat.le_succ (m+e)) _)) _

theorem many_triples (m : ℕ) (h : 4 ≤ m) : m^3 ≤ 24*m.choose 3 := by
  have eq : 6*m.choose 3 = (m-2)*((m-1)*m) := by
    rw [← show Nat.factorial 3 = 6 by decide,← Nat.descFactorial_eq_factorial_mul_choose]
    simp [Nat.descFactorial]
  calc
    _ = m * (m * m) := by ring
    _ ≤ (2*(m-2)) * ((2*(m-1))*m) := by gcongr <;> omega
    _ = 4* (6*m.choose 3) := by rw [eq]; ring
    _ = _ := by ring

theorem strict {m e K : ℕ} (big : 4 ≤ m) (small : 96*(K+1)*e < m) :
    K*(m+e).choose 3 < (K+1)*m.choose 3 := by
  have le : m+e ≤ 2*m := by nlinarith
  have loss : K*(e*(m+e)^2) < m.choose 3 := by
    have eq : 24*(K*(e*(m+e)^2)) < 24*m.choose 3 := calc
      _ ≤ 24*(K*(e*(2*m)^2)) := by gcongr
      _ = 96*K*e*m^2 := by ring
      _ < m*m^2 := Nat.mul_lt_mul_of_pos_right (by nlinarith) (by positivity)
      _ = m^3 := by ring
      _ ≤ _ := many_triples _ big
    omega
  exact (Nat.mul_le_mul_left K (extra_triples m e)).trans_lt (by
    rw [Nat.mul_add,Nat.add_mul,one_mul]
    exact Nat.add_lt_add_left loss _)

def scale (K N n : ℕ) := 4096*(K+1)*(n+N+2)
def level (K N n : ℕ) := Nat.clog 2 (scale K N n)
def side (K N n : ℕ) := Alphabet (level K N n)

theorem room {d K N n : ℕ} (large : scale K N n ≤ d) :
    N ≤ budget d n ∧ K*(budget d n).choose 3 < (K+1)*capacity d := by
  unfold scale at large
  have hd : N+2 ≤ d := by nlinarith
  let e := 6*(d+1) + 6*d + 12*d*(n+1)
  have eq : budget d n = d^2 + e := by unfold e budget; ring
  rw [eq]
  refine ⟨by nlinarith,strict (by nlinarith) ?_⟩
  have bound : e < 32*d*(n+N+2) := by unfold e; nlinarith
  calc
    _ < 96*(K+1)*(32*d*(n+N+2)) :=
      Nat.mul_lt_mul_of_pos_left bound (by positivity)
    _ = d*(3072*(K+1)*(n+N+2)) := by ring
    _ ≤ d*(4096*(K+1)*(n+N+2)) := by gcongr; decide
    _ ≤ d*d := Nat.mul_le_mul_left _ large
    _ = _ := by ring

theorem side_bound (K N n : ℕ) : scale K N n ≤ side K N n := by
  rw [side,alphabet,level]
  exact Nat.le_pow_clog (by decide) _

end Knowing.SATBits
