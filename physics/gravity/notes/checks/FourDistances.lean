import Mathlib.Algebra.Order.Archimedean.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! The four-distance test for equal shares. All lengths are in ruler gaps.
The proof uses polynomial inequalities on the two possible ways the
number of parts can change when a distance doubles. -/

set_option autoImplicit false
noncomputable section

namespace FourDistances

def parts (r : ℝ) : ℝ := ↑(max 2 ⌈r⌉ : ℤ)
def denom (n : ℝ) : ℝ := n * (1 + n^2)
def pull (r : ℝ) : ℝ := r / denom (parts r)
def ratio (r : ℝ) : ℝ :=
  (pull r - pull (2*r)) / (pull (2*r) - pull (4*r))

lemma parts_ge (r : ℝ) : 2 ≤ parts r := by
  unfold parts
  exact_mod_cast le_max_left (2 : ℤ) ⌈r⌉

lemma parts_small {r : ℝ} (h : r ≤ 2) : parts r = 2 := by
  have hc : ⌈r⌉ ≤ 2 := Int.ceil_le.mpr (by norm_num; exact h)
  simp [parts, max_eq_left hc]

lemma parts_large {r : ℝ} (h : 1 < r) : parts r = (⌈r⌉ : ℝ) := by
  have hc : 1 < ⌈r⌉ := Int.lt_ceil.mpr (by norm_num; exact h)
  simp [parts, max_eq_right (show (2:ℤ) ≤ ⌈r⌉ by omega)]

lemma doubling {r : ℝ} (h : 1 < r) :
    parts (2*r) = 2*parts r ∨ parts (2*r) = 2*parts r - 1 := by
  rw [parts_large h, parts_large (show 1 < 2*r by linarith)]
  have u : ⌈2*r⌉ ≤ 2*⌈r⌉ := Int.ceil_le.mpr (by push_cast; linarith [Int.le_ceil r])
  have l : 2*⌈r⌉ - 2 < ⌈2*r⌉ :=
    Int.lt_ceil.mpr (by push_cast; linarith [Int.ceil_lt_add_one r])
  have hz : ⌈2*r⌉ = 2*⌈r⌉ ∨ ⌈2*r⌉ = 2*⌈r⌉ - 1 := by omega
  exact_mod_cast hz

lemma denominator_pos {n : ℝ} (h : 2 ≤ n) : 0 < denom n := by
  unfold denom
  positivity

lemma decreasing {r : ℝ} (h : 1 < r) : pull (2*r) < pull r := by
  have hr : 0 < r := by linarith
  have a := denominator_pos (parts_ge r)
  have b := denominator_pos (parts_ge (2*r))
  unfold pull
  rw [div_lt_div_iff₀ b a]
  have hn := parts_ge r
  rcases doubling h with hm | hm <;> rw [hm] <;> apply sub_pos.mp <;>
    unfold denom <;> generalize parts r = n at hn ⊢ <;>
    obtain ⟨x, hx, rfl⟩ := exists_nonneg_add_of_le hn <;> ring_nf <;> positivity

/-- If a doubling yields the full count on the second transition, or one
short on the first transition, the ratio is below four. -/
lemma below_four {r : ℝ} (h : 1 < r)
    (good : parts (4*r) = 2*parts (2*r) ∨ parts (2*r) = 2*parts r - 1) :
    ratio r < 4 := by
  have hr : 0 < r := by linarith
  have h2 : 1 < 2*r := by linarith
  have hm := doubling h
  have hl := doubling h2
  have hp := decreasing h2
  rw [show 2*(2*r) = 4*r by ring] at hl hp
  have a := denominator_pos (parts_ge r)
  have b := denominator_pos (parts_ge (2*r))
  have c := denominator_pos (parts_ge (4*r))
  unfold ratio
  rw [div_lt_iff₀ (sub_pos.mpr hp)]
  unfold pull
  have hn := parts_ge r
  generalize parts (4*r) = l at hl c good ⊢
  generalize parts (2*r) = m at hl hm b good ⊢
  generalize parts r = n at hm a hn good ⊢
  field_simp
  rcases hl with hl | hl <;> rcases hm with hm | hm
  all_goals
    first
    | exfalso; rcases good with hg|hg <;> linarith only [hg, hl, hm]
    | rw [hl,hm]
      apply sub_pos.mp
      unfold denom
      obtain ⟨x, hx, rfl⟩ := exists_nonneg_add_of_le hn
      ring_nf
      positivity

lemma small_ratio {r : ℝ} (hr : 0 < r) (h : r ≤ 1) : ratio r < 4 := by
  unfold ratio pull
  rw [parts_small (show r ≤ 2 by linarith), parts_small (show 2*r ≤ 2 by linarith)]
  by_cases h4 : 4*r ≤ 2
  · rw [parts_small h4]
    rw [div_lt_iff_of_neg (by unfold denom; linarith)]
    unfold denom
    linarith
  · have hi : 2 < ⌈4*r⌉ := Int.lt_ceil.mpr (by norm_num; linarith)
    have hn : 3 ≤ parts (4*r) := by
      unfold parts
      exact_mod_cast (show (3:ℤ) ≤ max 2 ⌈4*r⌉ by omega)
    have hd : 20 < denom (parts (4*r)) := by
      unfold denom
      generalize parts (4*r) = n at hn ⊢
      obtain ⟨x,hx,rfl⟩ := exists_nonneg_add_of_le hn
      apply sub_pos.mp
      ring_nf
      positivity
    have hp : 4*r / denom (parts (4*r)) < 2*r / denom 2 := by
      rw [div_lt_div_iff₀ (by linarith) (by norm_num [denom])]
      norm_num [denom] at *
      nlinarith [mul_lt_mul_of_pos_left hd hr]
    apply lt_trans (div_neg_of_neg_of_pos _ (sub_pos.mpr hp)) (by norm_num : (0:ℝ) < 4)
    norm_num [denom]
    linarith

theorem four_distances {r : ℝ} (hr : 0 < r) : ratio r < 4 ∨ ratio (2*r) < 4 := by
  by_cases h : 1 < r
  · have h2 : 1 < 2*r := by linarith
    have hmid := doubling h2
    rw [show 2*(2*r) = 4*r by ring] at hmid
    rcases hmid with hh | hh
    · exact Or.inl (below_four h (Or.inl hh))
    · right
      apply below_four h2
      right
      rwa [show 2*(2*r) = 4*r by ring]
  · exact Or.inl (small_ratio hr (le_of_not_gt h))

theorem different {r : ℝ} (hr : 0 < r) : pull r ≠ pull (2*r) := by
  by_cases h : 1 < r
  · exact (decreasing h).ne'
  · unfold pull
    rw [parts_small (show r ≤ 2 by linarith), parts_small (show 2*r ≤ 2 by linarith)]
    unfold denom
    linarith

def reading (gain offset r : ℝ) : ℝ := offset + gain * pull r

def measuredRatio (gain offset r : ℝ) : ℝ :=
  (reading gain offset r - reading gain offset (2*r)) /
  (reading gain offset (2*r) - reading gain offset (4*r))

lemma gain_cancels {g : ℝ} (hg : g ≠ 0) (b r : ℝ) :
    measuredRatio g b r = ratio r := by
  unfold measuredRatio reading ratio
  simp only [add_sub_add_left_eq_sub, ← mul_sub]
  exact mul_div_mul_left _ _ hg

theorem denominator_nonzero {g r : ℝ} (hg : g ≠ 0) (b : ℝ) (hr : 0 < r) :
    reading g b (2*r) - reading g b (4*r) ≠ 0 := by
  unfold reading
  rw [add_sub_add_left_eq_sub, ← mul_sub, show 4*r = 2*(2*r) by ring]
  exact mul_ne_zero hg (sub_ne_zero.mpr (different (by positivity)))

/-- An arbitrary nonzero common gain and fixed background are allowed. -/
theorem measured_four_distances {g r : ℝ} (hg : g ≠ 0) (b : ℝ) (hr : 0 < r) :
    measuredRatio g b r < 4 ∨ measuredRatio g b (2*r) < 4 := by
  rw [gain_cancels hg, gain_cancels hg]
  exact four_distances hr

end FourDistances
