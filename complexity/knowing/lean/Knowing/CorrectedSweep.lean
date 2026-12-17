import Knowing.SweepCost

/-! # Recovering the linear terms of a quantum amplitude -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle MarkedOracle.Hybrid

variable {J : Type} [Fintype J] {n : ℕ} {g : ℕ → Gate J}
    {x f b z : ℕ → J → Bool} {v u w h : ℕ → J → ℝ}

def repair (z f : J → Bool) (v h : J → ℝ) :=
  dot h (phase z v) - dot h (phase f v)

def estimate (n : ℕ) (z f : ℕ → J → Bool) (v h : ℕ → J → ℝ) (endVec : J → ℝ) :=
  dot endVec (v n) + ∑ t ∈ range n, repair (z t) (f t) (v t) (h t)

/-- The two defects in one step. The final table z may know phases
that were missing from either sweep when it ran. -/
theorem step_identity (p : Forward n g x f u v) (q : Backward n g b w h)
    (z : ℕ → J → Bool) (t : ℕ) (ht : t < n) :
    (dot (w (t+1)) (u (t+1)) - dot (w (t+1)) (v (t+1))) -
      (dot (w t) (u t) - dot (w t) (v t)) - repair (z t) (f t) (v t) (h t) =
    (dot (h t) (phase (x t) (v t)) - dot (h t) (phase (z t) (v t))) +
      ((dot (phase (x t) (h t)) (u t) - dot (phase (x t) (h t)) (v t)) -
      (dot (phase (b t) (h t)) (u t) - dot (phase (b t) (h t)) (v t))) := by
  rw [p.actual t ht,p.approx t ht,Gate.dual,Gate.dual,← q.gate t ht,q.approx t ht]
  unfold repair
  simp only [phase_dual]
  ring

theorem corrected (p : Forward n g x f u v) (q : Backward n g b w h)
    (both : ∀ t < n, ∀ j, x t j ≠ z t j → x t j ≠ f t j ∧ x t j ≠ b t j) :
    |dot (w n) (u n) - estimate n z f v h (w n)| ≤
      (2*n+1)*(lost n x f v + lost n x b h) := by
  let d t := dot (w t) (u t) - dot (w t) (v t)
  let c t := repair (z t) (f t) (v t) (h t)
  have total : dot (w n) (u n) - estimate n z f v h (w n) =
      ∑ t ∈ range n, (d (t+1) - d t - c t) := by
    rw [sum_sub_distrib,sum_range_sub]
    simp only [d,c,estimate,p.start]
    ring
  rw [total]
  refine (abs_sum_le_sum_abs _ _).trans ?_
  have each (t : ℕ) (ht : t ∈ range n) :
      |d (t+1) - d t - c t| ≤ missed (x t) (f t) (v t) + missed (x t) (b t) (h t) +
        gap (phase (x t) (h t)) (phase (b t) (h t)) * gap (u t) (v t) := by
    unfold d c
    rw [step_identity p q z t (mem_range.mp ht)]
    exact (abs_add_le _ _).trans (add_le_add
      (missing_linear _ _ _ _ _ _ (both t (mem_range.mp ht))) (dot_mixed ..))
  refine (sum_le_sum each).trans ?_
  rw [sum_add_distrib,sum_add_distrib]
  exact (add_le_add le_rfl (mixed_bound p b h)).trans_eq (by unfold lost; ring)

/-- The reflected path for a T-call algorithm has 2T calls. -/
theorem acceptance {T : ℕ} {ε prob : ℝ} (ht : 1 ≤ T) (he : 0 < ε)
    (p : Forward (2*T) g x f u v) (q : Backward (2*T) g b w h)
    (both : ∀ t < 2*T, ∀ j, x t j ≠ z t j → x t j ≠ f t j ∧ x t j ≠ b t j)
    (reflection : dot (w (2*T)) (u (2*T)) = 1 - 2*prob)
    (small : lost (2*T) x f v + lost (2*T) x b h ≤ ε / (3*T)) :
    |prob - (1 - estimate (2*T) z f v h (w (2*T))) / 2| < ε := by
  have r := corrected p q both
  rw [reflection] at r
  have t : (1:ℝ) ≤ T := by exact_mod_cast ht
  have d : (0:ℝ) < T := by linarith
  have bnd : (2*((2*T : ℕ):ℝ)+1) * (ε / (3*T)) < 2*ε := by
    push_cast
    field_simp
    linarith only [t]
  have a := lt_of_le_of_lt (r.trans (mul_le_mul_of_nonneg_left small (by positivity))) bnd
  rw [abs_lt] at a ⊢
  constructor <;> linarith only [a.1,a.2]

end Knowing.SparseQueries
