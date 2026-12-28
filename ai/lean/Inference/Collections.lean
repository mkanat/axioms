import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.Tactic.Module
import Mathlib.Tactic.Linarith

/-! Part III in the Euclidean representation. Points are marks, so two
participants with different contributions can have the same mark. -/

noncomputable section
namespace Inference.Collections

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

def mid (a b : E) : E := (1/2 : ℝ) • (a + b)

theorem mid_comm (a b : E) : mid a b = mid b a := by rw [mid, add_comm, mid]

theorem half (a b c : E) : dist (mid a c) (mid b c) = dist a b / 2 := by
  have h : mid a c - mid b c = (1/2 : ℝ) • (a-b) := by unfold mid; module
  rw [dist_eq_norm, h, norm_smul, Real.norm_of_nonneg (by norm_num), dist_eq_norm]
  ring

theorem radius (a b : E) : dist a (mid a b) = dist a b / 2 := by
  have h : mid a a = a := by unfold mid; module
  simpa only [h, mid_comm b a] using half a b a

/-- The sandwich example and the comparison of disjoint differences.
The identity also applies when one endpoint is shared. -/
theorem compare_pairs (a b c d : E) :
    (dist (mid a c) (mid b c) < dist (mid a c) (mid a d) ↔ dist a b < dist c d) ∧
    (dist (mid a c) (mid b c) = dist (mid a c) (mid a d) ↔ dist a b = dist c d) ∧
    (dist (mid a c) (mid a d) < dist (mid a c) (mid b c) ↔ dist c d < dist a b) := by
  rw [half, mid_comm a c, mid_comm a d, half]
  constructor
  · constructor <;> intro <;> linarith
  constructor <;> constructor <;> intro <;> linarith

theorem preferences (a b c : E) (h : dist a b < dist a (mid a c)) :
    dist a b < dist a c ∧ dist b a < dist b c := by
  rw [radius] at h
  rw [dist_comm b a]
  constructor <;> linarith [dist_nonneg (x := a) (y := b), dist_triangle a b c]

theorem eliminate (a b c : E) (ne : a ≠ c) (h : dist a b = dist a (mid a c)) :
    dist a b < dist a c ∧ dist b a ≤ dist b c := by
  rw [radius] at h
  rw [dist_comm b a]
  constructor <;> linarith [dist_pos.mpr ne, dist_triangle a b c]

/-- Negative means D is favored, zero means neither, positive means E. -/
def gap (a d e : E) : ℝ := dist a d ^ 2 - dist a e ^ 2

omit [InnerProductSpace ℝ E] in
theorem gap_sign (a d e : E) :
    (gap a d e < 0 ↔ dist a d < dist a e) ∧
    (gap a d e = 0 ↔ dist a d = dist a e) ∧
    (0 < gap a d e ↔ dist a e < dist a d) := by
  have h := @dist_nonneg E _ a d
  have k := @dist_nonneg E _ a e
  unfold gap
  simp [sub_neg, sub_eq_zero, sub_pos, sq_lt_sq₀ h k, sq_lt_sq₀ k h, sq_eq_sq₀ h k]

theorem gap_mid (a c d e : E) :
    2 * gap (mid a c) d e = gap a d e + gap c d e := by
  simp only [gap, dist_eq_norm, norm_sub_sq_real, mid, real_inner_smul_left, inner_add_left]
  ring

/-- Seven forced cases in the reverse Agreement table. -/
theorem reverse_agreement (a c d e : E) :
    let x := gap a d e
    let y := gap (mid a c) d e
    let z := gap c d e
    (x < 0 → 0 ≤ y → 0 < z) ∧
    (x = 0 → (y < 0 ↔ z < 0) ∧ (y = 0 ↔ z = 0) ∧ (0 < y ↔ 0 < z)) ∧
    (0 < x → y ≤ 0 → z < 0) := by
  have := gap_mid a c d e
  dsimp only
  grind

/-- The zoo and Main Street examples, including midpoint substitution. -/
theorem opposite {a b c d e : E} (hb : b = mid a c) (tie : dist b d = dist b e)
    (favor : dist a d < dist a e) : dist c e < dist c d := by
  subst b
  exact (gap_sign c d e).2.2.mp ((reverse_agreement a c d e).1
    ((gap_sign a d e).1.mpr favor) ((gap_sign _ d e).2.1.mpr tie).ge)

theorem nested (a b c : E) :
    dist b (mid a c) = dist b (mid b (mid a c)) ↔ b = mid a c := by
  rw [radius, ← dist_eq_zero (x := b) (y := mid a c)]
  constructor <;> intro <;> linarith

/-- Equality of the two steps and of the first step with half the chord
forces the actual midpoint, even in higher dimensions. -/
theorem straight {a b c : E} (h : dist a b = dist a (mid a c))
    (same : dist a b = dist b c) : b = mid a c := by
  rw [radius, dist_eq_norm, dist_eq_norm a c] at h
  rw [dist_eq_norm, dist_eq_norm] at same
  have sum : a - b + (b - c) = a - c := by abel
  have p := norm_add_sq_real (a-b) (b-c)
  rw [sum, ← same] at p
  have q := norm_sub_sq_real (a-b) (b-c)
  rw [← same] at q
  have h0 : ‖a - b - (b - c)‖ ^ 2 = 0 := by rw [h] at p q; linarith
  have v := sub_eq_zero.mp (norm_eq_zero.mp (sq_eq_zero_iff.mp h0))
  calc
    b = mid a c - (1/2 : ℝ) • ((a-b) - (b-c)) := by unfold mid; module
    _ = mid a c := by rw [v, sub_self, smul_zero, sub_zero]

theorem four {a b c d : E} (h : dist a b = dist a (mid a c))
    (k : dist b c = dist b (mid b d))
    (j : dist (mid a c) (mid b c) = dist (mid a c) (mid a d)) :
    b = mid a c ∧ c = mid b d := by
  have eq := (compare_pairs a b c d).2.1.mp j
  have ab := h.trans (radius a c)
  have bc := k.trans (radius b d)
  constructor
  · apply straight h
    linarith [dist_triangle a b c,dist_triangle b c d]
  · apply straight k
    linarith [dist_triangle a b c,dist_triangle b c d]

/-- k simple ties and one closing comparison force all k midpoints. -/
theorem simple_line (p : ℕ → E) (k : ℕ)
    (ties : ∀ i < k, dist (p i) (p (i+1)) = dist (p i) (mid (p i) (p (i+2))))
    (close : dist (p 0) (p 1) = dist (p k) (p (k+1))) :
    ∀ i < k, p (i+1) = mid (p i) (p (i+2)) := by
  let d (i : ℕ) := dist (p i) (p (i+1))
  have mono : ∀ j ≤ k, ∀ i ≤ j, d i ≤ d j := by
    intro j
    induction j with
    | zero => intro _ i hi; simp [Nat.eq_zero_of_le_zero hi]
    | succ j ih =>
      intro hj i hi
      rcases Nat.eq_or_lt_of_le hi with rfl | lt
      · exact le_rfl
      apply (ih (by omega) i (by omega)).trans
      unfold d
      linarith [(ties j hj).trans (radius _ _),dist_triangle (p j) (p (j+1)) (p (j+2))]
  intro i hi
  apply straight (ties i hi)
  exact (mono _ hi i (by omega)).antisymm
    ((mono k le_rfl _ hi).trans (le_trans close.ge (mono i hi.le 0 (Nat.zero_le _))))

/-- Hence every displacement is determined up to a single common vector. -/
theorem progression (p : ℕ → E) (k : ℕ)
    (h : ∀ i < k, p (i+1) = mid (p i) (p (i+2))) :
    ∀ i ≤ k+1, p i = p 0 + (i : ℝ) • (p 1 - p 0) := by
  intro i
  induction i using Nat.twoStepInduction with
  | zero => simp
  | one => simp
  | more i ih jh =>
    intro hi
    calc
      p (i+2) = (2 : ℝ) • mid (p i) (p (i+2)) - p i := by unfold mid; module
      _ = _ := by
        rw [← h i (by omega), jh (by omega), ih (by omega)]
        push_cast
        module

end Inference.Collections
