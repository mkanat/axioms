import ReasonGCD

/-! A single mobile helper cannot certify a unit on arms 9 and 13.
Write squared distances as d² + t e, where d is the distance after
collapsing the helper onto the proposed endpoint. -/
noncomputable section
namespace ReasonGCD.Helper

def Base (d : ℝ) := d = 0 ∨ d = 9 ∨ d = 13 ∨ d = 22

def Edge (d e : ℝ) := Base d ∧ (d = 0 → e = 1) ∧ |e| ≤ 1+2*d

theorem fixed {d : ℝ} (h : Base d) (nz : d ≠ 0) : Edge d 0 := by
  refine ⟨h, fun h => (nz h).elim, ?_⟩
  rcases h with h|h|h|h <;> norm_num [h]

/-- The signed coordinate x is measured from the proposed endpoint.
a is the projection of the unit vector to the old helper. -/
theorem mobile {x a : ℝ} (hx : Base |x|) (ha : |a| ≤ 1) :
    Edge |x| (1-2*a*x) := by
  refine ⟨hx, by simp +contextual, ?_⟩
  calc
    _ ≤ |(1:ℝ)| + |2*a*x| := abs_sub _ _
    _ ≤ _ := by
      rw [abs_mul, abs_mul, abs_one, abs_of_pos (by norm_num : (0:ℝ)<2)]
      gcongr
      simpa using mul_le_mul_of_nonneg_left ha (by norm_num : (0:ℝ) ≤ 2)

/-- Realization in a plane, for every surviving point x simultaneously. -/
theorem planar {a t : ℝ} (ha : |a| ≤ 1) (lo : 0 < t) (hi : t ≤ 1) :
    ∃ y : ℝ, ∀ x : ℝ, (t*a-x)^2 + y^2 = |x|^2 + t*(1-2*a*x) := by
  have small : (t*a)^2 ≤ t := by
    rw [mul_pow]
    have sq : a^2 ≤ 1 := by nlinarith [abs_le.mp ha |>.1, abs_le.mp ha |>.2]
    nlinarith [mul_le_mul_of_nonneg_left sq (sq_nonneg t)]
  refine ⟨Real.sqrt (t-(t*a)^2), fun x => ?_⟩
  rw [Real.sq_sqrt (by linarith), sq_abs]
  ring

theorem amplitude {d e t : ℝ} (h : Edge d e) (lo : 0 < t) (hi : t ≤ 1) :
    |t*e| ≤ 1+2*d := by
  rw [abs_mul, abs_of_pos lo]
  exact (mul_le_of_le_one_left (abs_nonneg _) hi).trans h.2.2

/-- Either scale factor can be 4 since the comparisons use squares. -/
private theorem gap {d f k l : ℝ} (hd : Base d) (hf : Base f)
    (hk : k = 1 ∨ k = 4) (hl : l = 1 ∨ l = 4) (lt : k*d^2 < l*f^2) :
    k*(d^2+(1+2*d)) < l*(f^2-(1+2*f)) := by
  rcases hd with rfl|rfl|rfl|rfl <;> rcases hf with rfl|rfl|rfl|rfl <;>
    rcases hk with rfl|rfl <;> rcases hl with rfl|rfl <;> norm_num at *

private theorem strict {d e f g k l t : ℝ} (a : Edge d e) (b : Edge f g)
    (hk : k = 1 ∨ k = 4) (hl : l = 1 ∨ l = 4) (lt : k*d^2 < l*f^2)
    (lo : 0 < t) (hi : t ≤ 1) : k*(d^2+t*e) < l*(f^2+t*g) := by
  have up := (abs_le.mp (amplitude a lo hi)).2
  have low := (abs_le.mp (amplitude b lo hi)).1
  exact lt_of_le_of_lt (mul_le_mul_of_nonneg_left (add_le_add_right up _)
    (by rcases hk with rfl|rfl <;> norm_num)) ((gap a.1 b.1 hk hl lt).trans_le
    (mul_le_mul_of_nonneg_left (by linarith) (by rcases hl with rfl|rfl <;> norm_num)))

/-- Preserves all comparisons, including ties, by also swapping sides. -/
theorem same {d e f g k l t : ℝ} (a : Edge d e) (b : Edge f g)
    (hk : k = 1 ∨ k = 4) (hl : l = 1 ∨ l = 4)
    (lo : 0 < t) (hi : t ≤ 1) :
    k*(d^2+t*e) < l*(f^2+t*g) ↔ k*(d^2+e) < l*(f^2+g) := by
  rcases lt_trichotomy (k*d^2) (l*f^2) with lt|eq|gt
  · exact iff_of_true (strict a b hk hl lt lo hi)
      (by simpa using strict a b hk hl lt zero_lt_one le_rfl)
  · simp only [mul_add, eq, add_lt_add_iff_left]
    rw [mul_left_comm k t, mul_left_comm l t]
    exact mul_lt_mul_iff_right₀ lo
  · exact iff_of_false (not_lt_of_ge (strict b a hl hk gt lo hi).le)
      (by simpa using not_lt_of_ge (strict b a hl hk gt zero_lt_one le_rfl).le)

theorem no_unit {d e t : ℝ} (a : Edge d e) (lo : 0 < t) (hi : t < 1) :
    0 < d^2+t*e ∧ d^2+t*e ≠ 1 := by
  have low := (abs_le.mp (amplitude a lo hi.le)).1
  rcases a.1 with h|h|h|h
  · simp [h, a.2.1 h, lo, hi.ne]
  all_goals rw [h] at low ⊢; constructor <;> linarith

/-- Avoid the old squared distance as well, even if the last action
was a Change and the new system must be different. -/
theorem alternative (old : ℝ) : ∃ t : ℝ, 0 < t ∧ t < 1 ∧ t ≠ old ∧
    (∀ d e, Edge d e → 0 < d^2+t*e ∧ d^2+t*e ≠ 1) ∧
    (∀ d e f g k l, Edge d e → Edge f g → (k = 1 ∨ k = 4) → (l = 1 ∨ l = 4) →
      (k*(d^2+t*e) < l*(f^2+t*g) ↔ k*(d^2+e) < l*(f^2+g))) := by
  obtain ⟨t,lo,hi,ne⟩ : ∃ t : ℝ, 0 < t ∧ t < 1 ∧ t ≠ old := by
    by_cases h : old = 1/2
    · exact ⟨1/3, by norm_num, by norm_num, by linarith⟩
    · exact ⟨1/2, by norm_num, by norm_num, Ne.symm h⟩
  exact ⟨t,lo,hi,ne, fun _ _ a => no_unit a lo hi,
    fun _ _ _ _ _ _ a b hk hl => same a b hk hl lo hi.le⟩

end ReasonGCD.Helper
