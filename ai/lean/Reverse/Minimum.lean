import Reverse.Laws
import Reverse.Four
import Reverse.Large
import Mathlib.Analysis.SpecialFunctions.Pow.NthRootLemmas

/-!
# The exact number of Entities for a unique shortest reconstruction

For k ≥ 2 the first sufficient universe is the least n with
k ≤ (n - 3) * (n choose 2) + 1. We count sets of individual prior answers.
All k targets must follow from the same set, and none can serve as a prior.

The lower bound applies to every feasible target set. For the converse,
choose the smallest support that can accommodate k. The three constructions
work unchanged inside any larger universe.
-/

namespace Reverse

/-- Exact feasibility, with both equality and preference answers allowed. -/
theorem possible_iff {n k : ℕ} (hk : 2 ≤ k) :
    Possible n k ↔ k ≤ capacity n := by
  rw [possible_iff_rank]
  refine ⟨possible_le, fun h => ?_⟩
  have hb := minimum_le_iff.mpr h
  have hlo := below_minimum hk
  have hhi := minimum_spec k
  have hfour := minimum_four hk
  by_cases h4 : minimumEntities k = 4
  · rw [h4] at hhi
    exact four (by omega) hk (hhi.trans (by decide))
  by_cases h7 : minimumEntities k ≤ 7
  · exact small hb (by omega) h7 hlo hhi
  exact large hb (by omega) hlo hhi

/-- Every universe at or above the minimum works, and no smaller one does. -/
theorem shortest_iff {n k : ℕ} (hk : 2 ≤ k) :
    Possible n k ↔ minimumEntities k ≤ n :=
  (possible_iff hk).trans minimum_le_iff.symm

theorem exact_minimum {k : ℕ} (hk : 2 ≤ k) :
    IsLeast {n | Possible n k} (minimumEntities k) :=
  ⟨(shortest_iff hk).mpr le_rfl, fun _ h => (shortest_iff hk).mp h⟩

private theorem twice_capacity (n : ℕ) :
    2 * capacity n = n * (n-1) * (n-3) + 2 := by
  unfold capacity
  rw [mul_add, mul_left_comm, Nat.two_mul_choose_two, mul_comm (n-3), mul_one]

/-- The explicit form of the count in Part II. -/
theorem capacity_formula (n : ℕ) :
    capacity n = n * (n-1) * (n-3) / 2 + 1 := by
  have := twice_capacity n
  omega

/-- The bound is attained, and no larger set has a unique shortest path. -/
theorem maximum_forced {n : ℕ} (hn : 4 ≤ n) :
    IsGreatest {k | Possible n k} (n * (n-1) * (n-3) / 2 + 1) := by
  rw [← capacity_formula]
  have h : 2 ≤ capacity n := le_trans (show 2 ≤ capacity 4 by decide) (capacity_mono hn)
  exact ⟨(possible_iff h).mpr le_rfl, fun _ hk => possible_le (possible_iff_rank.mp hk)⟩

/-- The least natural number whose cube is at least m. -/
def ceilCubeRoot (m : ℕ) : ℕ :=
  if m = 0 then 0 else Nat.nthRoot 3 (m-1) + 1

theorem ceilCubeRoot_le_iff {m r : ℕ} : ceilCubeRoot m ≤ r ↔ m ≤ r^3 := by
  unfold ceilCubeRoot
  split
  · subst m
    simp
  · rw [← Nat.lt_iff_add_one_le, Nat.nthRoot_lt_iff (by decide)]
    omega

private theorem minimum_test {k n : ℕ} (hk : 2 ≤ k) :
    minimumEntities k ≤ n ↔ 2*(k-1) ≤ n*(n-1)*(n-3) := by
  rw [minimum_le_iff]
  have := twice_capacity n
  omega

/-- The capacity at r falls short, while r+2 always suffices. -/
private theorem cube_bounds {k r : ℕ} (hk : 2 ≤ k)
    (lo : (r-1)^3 < 2*(k-1)) (hi : 2*(k-1) ≤ r^3) :
    r+1 ≤ minimumEntities k ∧ minimumEntities k ≤ r+2 := by
  constructor
  · by_contra! h
    have hr := minimum_four hk
    have hcap := (minimum_test hk).mp (show minimumEntities k ≤ r by omega)
    obtain ⟨x, rfl⟩ := Nat.exists_eq_add_of_le (show 3 ≤ r by omega)
    rw [show 3+x-1 = x+2 by omega] at lo hcap
    rw [show 3+x-3 = x by omega] at hcap
    nlinarith
  · have hr : 2 ≤ r := by
      by_contra! h
      have := Nat.pow_le_pow_left (show r ≤ 1 by omega) 3
      omega
    apply (minimum_test hk).mpr
    apply hi.trans
    obtain ⟨x, rfl⟩ := Nat.exists_eq_add_of_le hr
    rw [show 2+x+2-1 = x+3 by omega, show 2+x+2-3 = x+1 by omega]
    nlinarith

/-- The paper's two cases for the smallest universe, using integer arithmetic. -/
theorem minimum_piecewise {k : ℕ} (hk : 2 ≤ k) :
    minimumEntities k =
      let r := ceilCubeRoot (2*(k-1))
      if 2*(k-1) ≤ r*(r+1)*(r-2) then r+1 else r+2 := by
  let r := ceilCubeRoot (2*(k-1))
  have hi : 2*(k-1) ≤ r^3 := ceilCubeRoot_le_iff.mp le_rfl
  have lo : (r-1)^3 < 2*(k-1) := by
    have pos : 0 < r := by
      by_contra! h
      rw [show r = 0 by omega] at hi
      omega
    exact lt_of_not_ge (fun h => (show ¬ r ≤ r-1 by omega) (ceilCubeRoot_le_iff.mpr h))
  obtain ⟨lb, ub⟩ := cube_bounds hk lo hi
  have test := minimum_test (n := r+1) hk
  rw [Nat.add_sub_cancel, show r+1-3 = r-2 by omega, mul_comm (r+1) r] at test
  dsimp only [r] at lb ub test ⊢
  split <;> omega

end Reverse
