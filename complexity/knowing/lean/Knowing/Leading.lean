import Knowing.Switching
import Mathlib.Data.Fintype.Sigma
import Mathlib.Algebra.BigOperators.Group.Finset.Sigma

/-! # Addresses that shrink as we erase the word

The address offset of a binary string sums the values of its prefixes.
In particular the distance to the parent recovers the string itself.
-/

namespace Knowing.Inversions.Layers

def part (a i : ℕ) := a / 2^i

def shift (a : ℕ) : ℕ := if a = 0 then 0 else a + shift (a/2)
termination_by a
decreasing_by omega

variable {a b k r u v : ℕ}

@[simp] theorem nil : shift 0 = 0 := by rw [shift]; simp

theorem shift_eq (a : ℕ) : shift a = a + shift (a/2) := by
  by_cases h : a = 0
  · simp [h]
  conv => lhs; rw [shift, ite_eq_right h]

theorem short (a : ℕ) : shift a ≤ 2*a := by
  induction a using Nat.strong_induction_on with
  | ind a ih =>
    by_cases h : a = 0
    · simp [h]
    rw [shift_eq]
    have := ih (a/2) (by omega)
    omega

theorem grows : Monotone shift := by
  intro a b
  induction b using Nat.strong_induction_on generalizing a with
  | ind b ih =>
    intro le
    by_cases h : b = 0
    · subst b
      simp [Nat.eq_zero_of_le_zero le]
    have := ih (b/2) (by omega) (a := a/2) (by omega)
    rw [shift_eq a,shift_eq b]
    omega

@[simp] theorem first (a : ℕ) : part a 0 = a := by simp [part]

theorem small (lt : a < 2^k) : part a k = 0 := Nat.div_eq_of_lt lt

theorem ordered (le : b ≤ a) (r : ℕ) : part b r ≤ part a r := Nat.div_le_div_right le

theorem prior (lt : part b r < part a r) : b < a := by
  by_contra! le
  exact lt.not_ge (ordered le _)

theorem next (a r : ℕ) : part a (r+1) = part a r / 2 := by
  rw [part,part,pow_succ,Nat.div_div_eq_div_mul]

theorem sibling (e : part b (r+1) = part a (r+1))
    (lt : part b r < part a r) : part b r + 1 = part a r := by
  rw [next,next] at e
  omega

def edge (v a r : ℕ) := v + shift (part a r)

theorem diff (v a r : ℕ) : edge v a r = edge v a (r+1) + part a r := by
  unfold edge
  rw [next,shift_eq (part a r)]
  omega

theorem unique (s : edge v a r = edge u b r)
    (t : edge v a (r+1) = edge u b (r+1)) : v = u ∧ part a r = part b r := by
  have eq : part a r = part b r := by rw [diff v a r,diff u b r,t] at s; omega
  rw [edge,edge,eq] at s
  exact ⟨Nat.add_right_cancel s,eq⟩

end Knowing.Inversions.Layers
