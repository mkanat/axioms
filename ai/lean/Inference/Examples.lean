import Inference.Collections

/-! Explicit constructions for Part III. -/

noncomputable section
namespace Inference.Collections

open scoped RealInnerProductSpace

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

theorem distances (p : ℕ → E) (k : ℕ)
    (h : ∀ i < k, p (i+1) = mid (p i) (p (i+2))) (i j : ℕ)
    (hi : i ≤ k+1) (hj : j ≤ k+1) :
    dist (p i) (p j) = |(i : ℝ) - j| * dist (p 1) (p 0) := by
  have diff : p i - p j = ((i : ℝ) - j) • (p 1 - p 0) := by
    calc
      _ = (p 0 + (i : ℝ) • (p 1 - p 0)) - (p 0 + (j : ℝ) • (p 1 - p 0)) :=
        congrArg₂ (· - ·) (progression p k h i hi) (progression p k h j hj)
      _ = _ := by module
  rw [dist_eq_norm, diff, norm_smul,Real.norm_eq_abs,dist_eq_norm]

/-- Every individual answer on k+2 labels follows from k nested ties. -/
theorem line_answers (p : ℕ → E) (k : ℕ) (ne : p 1 ≠ p 0)
    (ties : ∀ i < k, dist (p (i+1)) (mid (p i) (p (i+2))) =
      dist (p (i+1)) (mid (p (i+1)) (mid (p i) (p (i+2)))))
    (i j l : ℕ) (hi : i ≤ k+1) (hj : j ≤ k+1) (hl : l ≤ k+1) :
    dist (p i) (p j) ≤ dist (p i) (p l) ↔ |(i : ℝ) - j| ≤ |(i : ℝ) - l| := by
  have h := fun i hi => (nested _ _ _).mp (ties i hi)
  rw [distances p k h i j hi hj, distances p k h i l hi hl,
    mul_le_mul_iff_left₀ (dist_pos.mpr ne)]

theorem line_witness (i : ℕ) :
    ((i+1 : ℕ) : ℝ) = mid (i : ℝ) ((i+2 : ℕ) : ℝ) := by
  simp [mid]
  ring

private theorem angles (b c d : E) (first : ‖b+c‖ < ‖b‖)
    (second : ‖c+d-(2:ℝ) • b‖ < ‖c‖) :
    ‖b‖ < ‖b-c‖ ∧ ‖c‖ < ‖b-c‖ ∧ ‖b‖ < ‖d‖ ∧ ‖c‖ < ‖d‖ ∧
    ‖d-b‖ < ‖d‖ ∧ ‖d‖ < ‖d-c‖ := by
  have angle := (sq_lt_sq₀ (norm_nonneg _) (norm_nonneg _)).mpr first
  rw [norm_add_sq_real] at angle
  have bpos : 0 < ‖b‖ := (norm_nonneg _).trans_lt first
  have estimate (x : E) :
      |⟪c,x⟫ + ⟪d,x⟫ - 2*⟪b,x⟫| ≤ ‖c‖ * ‖x‖ := by
    have le := (abs_real_inner_le_norm (c+d-(2:ℝ) • b) x).trans
      (mul_le_mul_of_nonneg_right second.le (norm_nonneg x))
    rwa [inner_sub_left,inner_add_left,real_inner_smul_left] at le
  have dc := (abs_le.mp (estimate c)).2
  rw [real_inner_self_eq_norm_sq] at dc
  have db := (abs_le.mp (estimate b)).1
  rw [real_inner_comm b c,real_inner_self_eq_norm_sq] at db
  have lower : ‖c‖ * ‖b‖ < ⟪d,b⟫ := by nlinarith [sq_nonneg (2*‖b‖-‖c‖)]
  have lower' : 3 * ‖b‖^2 < 2 * ⟪d,b⟫ := by nlinarith [sq_nonneg (‖b‖-‖c‖)]
  have upper := (le_abs_self _).trans (abs_real_inner_le_norm d b)
  have bd : ‖b‖ < ‖d‖ := by
    apply (mul_lt_mul_iff_left₀ bpos).mp
    nlinarith
  refine ⟨?_,?_,bd,(mul_lt_mul_iff_left₀ bpos).mp (lower.trans_le upper),?_,?_⟩ <;>
    apply (sq_lt_sq₀ (norm_nonneg _) (norm_nonneg _)).mp <;>
    rw [norm_sub_sq_real] <;> nlinarith

/-- Two simple preferences settle two questions at A, one at B and
all three at each of C and D. -/
theorem nine (a b c d : E) (first : dist a (mid b c) < dist a (mid a b))
    (second : dist (mid c d) b < dist (mid c d) (mid a d)) :
    dist a b < dist a d ∧ dist a c < dist a d ∧ dist a b < dist b c ∧
    dist a c < dist b c ∧ dist b c < dist c d ∧ dist a c < dist c d ∧
    dist b d < dist a d ∧ dist a d < dist c d ∧ dist b d < dist c d := by
  have h := first
  rw [dist_comm, radius,dist_eq_norm,dist_comm a b,dist_eq_norm] at h
  rw [show mid b c - a = (1/2 : ℝ) • (b-a+(c-a)) by unfold mid; module,
    norm_smul,Real.norm_of_nonneg (by norm_num)] at h
  rw [half,dist_comm c a] at second
  have t := second
  rw [dist_eq_norm,dist_comm a c,dist_eq_norm,
    show mid c d - b = (1/2 : ℝ) • (c-a+(d-a)-(2:ℝ) • (b-a)) by unfold mid; module,
    norm_smul,Real.norm_of_nonneg (by norm_num)] at t
  obtain ⟨ab,ac,bd,cd,db,dc⟩ := angles (b-a) (c-a) (d-a) (by linarith) (by linarith)
  simp only [sub_sub_sub_cancel_right, ← dist_eq_norm,dist_comm b a,dist_comm c a,
    dist_comm d a,dist_comm d b,dist_comm d c] at ab ac bd cd db dc
  have last : dist b c < dist c d := by
    linarith [dist_triangle c (mid c d) b, radius c d, dist_comm b c]
  exact ⟨bd,cd,ab,ac,last,ac.trans last,db,dc,db.trans dc⟩

theorem nine_witness :
    dist (0 : ℝ) (mid 1 (-1)) < dist (0 : ℝ) (mid 0 1) ∧
    dist (mid (-1 : ℝ) 3) 1 < dist (mid (-1 : ℝ) 3) (mid 0 3) := by
  norm_num [mid,Real.dist_eq]

/-- The two remaining rows of reverse Agreement really leave all three
choices. With A at -2, let C be -1, 0, or 1. Swap D and E for the other row. -/
theorem agreement_choices :
    (∀ c ∈ ([-1,0,1] : List ℝ),
      gap (-2 : ℝ) (-3) 3 < 0 ∧ gap (mid (-2) c) (-3) 3 < 0 ∧
      0 < gap (-2 : ℝ) 3 (-3) ∧ 0 < gap (mid (-2) c) 3 (-3)) ∧
    gap (-1 : ℝ) (-3) 3 < 0 ∧ gap (0 : ℝ) (-3) 3 = 0 ∧ 0 < gap (1 : ℝ) (-3) 3 ∧
    0 < gap (-1 : ℝ) 3 (-3) ∧ gap (0 : ℝ) 3 (-3) = 0 ∧ gap (1 : ℝ) 3 (-3) < 0 := by
  norm_num [gap,mid,Real.dist_eq]

/-- Witnesses for the non-forced entries in the preference table.
A and C are at 0 and 2. The point off the line is on the perpendicular
bisector but farther than the midpoint from A. -/
theorem preference_choices :
    (dist (0 : ℝ) (-1) = dist (0 : ℝ) (mid 0 2) ∧ dist (-1 : ℝ) 0 < dist (-1 : ℝ) 2) ∧
    (dist (0 : ℝ) 1 = dist (0 : ℝ) (mid 0 2) ∧ dist (1 : ℝ) 0 = dist (1 : ℝ) 2) ∧
    (dist (0 : ℝ) (mid 0 2) < dist (0 : ℝ) (-2) ∧ dist (-2 : ℝ) 0 < dist (-2 : ℝ) 2) ∧
    (dist (0 : ℝ) (mid 0 2) < dist (0 : ℝ) 3 ∧ dist (3 : ℝ) 2 < dist (3 : ℝ) 0) ∧
    (let b := 1 + Complex.I
     dist (0 : ℂ) (mid 0 2) < dist 0 b ∧ dist b 0 = dist b 2) := by
  refine ⟨?_,?_,?_,?_,?_⟩
  all_goals norm_num [mid,Real.dist_eq]

  constructor
  · apply (sq_lt_sq₀ (by norm_num : (0:ℝ) ≤ 1) (norm_nonneg _)).mp
    norm_num [dist_eq_norm,Complex.sq_norm,Complex.normSq_apply]
  · apply (sq_eq_sq₀ (norm_nonneg _) dist_nonneg).mp
    norm_num [dist_eq_norm,Complex.sq_norm,Complex.normSq_apply]

end Inference.Collections
