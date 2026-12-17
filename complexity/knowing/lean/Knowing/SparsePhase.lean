import Knowing.HybridDistance

/-! # Amplitude and state errors for a controlled phase oracle -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle MarkedOracle.Hybrid

variable {J : Type} [Fintype J]

/-- Real coordinates may include separate real and imaginary parts.
The known inter-query gates are exactly the part that does not require probes. -/
structure Gate (J : Type) [Fintype J] where
  run : (J → ℝ) → J → ℝ
  back : (J → ℝ) → J → ℝ
  dual : ∀ v w, dot w (run v) = dot (back w) v
  iso : ∀ v w, gap (run v) (run w) = gap v w

def phase (x : J → Bool) (v : J → ℝ) (j : J) := if x j then -v j else v j

def missed (x f : J → Bool) (v : J → ℝ) := ∑ j, if x j = f j then 0 else (v j)^2

theorem missed_nonneg (x f : J → Bool) (v : J → ℝ) : 0 ≤ missed x f v := by
  exact sum_nonneg fun j _ => by split <;> first | exact le_rfl | positivity

theorem phase_iso (x : J → Bool) (v w : J → ℝ) :
    gap (phase x v) (phase x w) = gap v w := by
  unfold gap
  congr 1
  refine sum_congr rfl fun j _ => ?_
  cases e : x j <;> simp [phase,e]
  ring

theorem phase_dual (x : J → Bool) (v w : J → ℝ) :
    dot w (phase x v) = dot (phase x w) v := by
  exact sum_congr rfl fun j _ => by cases e : x j <;> simp [phase,e]

theorem phase_loss (x f : J → Bool) (v : J → ℝ) :
    gap (phase x v) (phase f v)^2 = 4 * missed x f v := by
  rw [gap_sq,missed,mul_sum]
  refine sum_congr rfl fun j _ => ?_
  cases e : x j <;> cases h : f j <;> simp [phase,e,h] <;> ring

/-- z is the table at the end. A missed phase there must have been
missed on *both* passes. No relationship is needed between f and b. -/
theorem missing_linear (x f b z : J → Bool) (v w : J → ℝ)
    (both : ∀ j, x j ≠ z j → x j ≠ f j ∧ x j ≠ b j) :
    |dot w (phase x v) - dot w (phase z v)| ≤ missed x f v + missed x b w := by
  unfold dot missed
  rw [← sum_sub_distrib,← sum_add_distrib]
  refine (abs_sum_le_sum_abs _ _).trans (sum_le_sum fun j _ => ?_)
  by_cases eq : x j = z j
  · simp only [phase,eq,sub_self,abs_zero]
    split_ifs <;> positivity
  obtain ⟨l,r⟩ := both j eq
  rw [ite_eq_right l,ite_eq_right r]
  have pos := sq_nonneg (v j + w j)
  have neg := sq_nonneg (v j - w j)
  cases e : x j <;> cases h : z j <;> simp [phase,e,h,abs_le] <;>
    first | constructor <;> nlinarith only [pos,neg] | positivity

theorem dot_mixed (v w a b : J → ℝ) :
    |(dot a v - dot a w) - (dot b v - dot b w)| ≤ gap a b * gap v w := by
  have eq : (dot a v - dot a w) - (dot b v - dot b w) =
      ∑ j, (a j - b j)*(v j - w j) := by
    unfold dot
    rw [← sum_sub_distrib,← sum_sub_distrib,← sum_sub_distrib]
    exact sum_congr rfl fun _ _ => by ring
  rw [eq]
  have h := sum_mul_sq_le_sq_mul_sq univ (fun j => a j - b j) (fun j => v j - w j)
  rw [← gap_sq,← gap_sq,← mul_pow] at h
  rw [← sq_le_sq₀ (abs_nonneg _) (mul_nonneg (nonneg _ _) (nonneg _ _)),sq_abs]
  exact h

end Knowing.SparseQueries
