import Knowing.AdviceAddresses

/-! # Per-call errors summed over all possible hidden strings -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Look
open SparseQueries Hybrid

variable {J W : Type} [Fintype J] [Fintype W] {n : ℕ} {g : ℕ → Gate J}
    {x : W → ℕ → J → Bool} {f : ℕ → J → Bool} {u v h : W → ℕ → J → ℝ} {D : ℝ}

def Paid (x : W → ℕ → J → Bool) (f : ℕ → J → Bool) (v : W → ℕ → J → ℝ)
    (n : ℕ) (D : ℝ) := ∀ t < n, ∑ w, missed (x w t) (f t) (v w t) ≤ D

theorem errors (run : ∀ w, Forward n g (x w) f (u w) (v w)) (cost : Paid x f v n D)
    (t : ℕ) (le : t ≤ n) :
    ∑ w, gap (u w t) (v w t)^2 ≤ 4*(t:ℝ)^2*D := by
  have small (w : W) : Forward t g (x w) f (u w) (v w) :=
    ⟨(run w).start,fun i hi => (run w).actual _ (hi.trans_le le),
      fun i hi => (run w).approx _ (hi.trans_le le)⟩
  have total : ∑ w, lost t (x w) f (v w) ≤ t*D := by
    unfold lost
    rw [sum_comm]
    exact (sum_le_sum (s:=range t) fun i hi => cost i
      ((mem_range.mp hi).trans_le le)).trans_eq (by simp)
  apply (sum_le_sum (s:=univ) fun w _ => (small w).state_bound).trans
  rw [←mul_sum]
  exact (mul_le_mul_of_nonneg_left total (by positivity : 0 ≤ 4 * (t:ℝ))).trans_eq (by ring)

theorem cross (run : ∀ w, Forward n g (x w) f (u w) (v w)) (cost : Paid x f v n D)
    (rev : Paid x f h n D) (pos : 0 ≤ D) (t : ℕ) (lt : t < n) :
    (∑ w, gap (phase (x w t) (h w t)) (phase (f t) (h w t)) * gap (u w t) (v w t)) ≤
      4*t*D := by
  let A w := gap (phase (x w t) (h w t)) (phase (f t) (h w t))
  let B w := gap (u w t) (v w t)
  have one : ∑ w, (A w)^2 ≤ 4*D := by
    simp only [A,phase_loss,←mul_sum]
    exact mul_le_mul_of_nonneg_left (rev t lt) (by norm_num)
  have both := (sum_mul_sq_le_sq_mul_sq univ A B).trans
    (mul_le_mul one (errors run cost t lt.le) (sum_nonneg fun _ _ => sq_nonneg _)
      (by positivity))
  change ∑ w, A w * B w ≤ 4*t*D
  nlinarith only [both,show 0 ≤ 4*(t:ℝ)*D by positivity]

end Look

end Knowing.MarkedOracle
