import Mathlib.Algebra.Order.Archimedean.Real.Basic
import Mathlib.Topology.Instances.Real.Lemmas
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! Reading the same motion at different intervals. The invariance under
changing both the interval and the source separation is a physical hypothesis.
The discrete second-difference identity requires no such hypothesis. -/
set_option autoImplicit false
noncomputable section
namespace ReadingIntervals

/-- Displacement on the second block of m ticks minus that on the first. -/
def change (x : ℕ → ℝ) (k m : ℕ) : ℝ := x (k+m+m) - 2*x (k+m) + x k

/-- Constant change of step. There are m increments in each block and
each of the later increments differs from its earlier partner by m*a. -/
theorem blocks {x : ℕ → ℝ} {a : ℝ} (fixed : ∀ k, change x k 1 = a)
    (k m : ℕ) : change x k m = (m:ℝ)^2*a := by
  have inc (i j : ℕ) :
      x (i+j+1) - x (i+j) - (x (i+1) - x i) = j*a := by
    induction j with
    | zero => simp
    | succ j ih =>
      have next := fixed (i+j)
      unfold change at next
      rw [← Nat.add_assoc, Nat.cast_succ]
      linarith
  have span (n : ℕ) :
      x (k+m+n) - x (k+m) - (x (k+n) - x k) = n*(m:ℝ)*a := by
    induction n with
    | zero => simp
    | succ n ih =>
      have h := inc (k+n) m
      rw [show k+n+m = k+m+n by omega] at h
      rw [← Nat.add_assoc, ← Nat.add_assoc, Nat.cast_succ]
      linarith
  unfold change
  linarith [span m]

/-- The proposed response depends only on the ratio of the interval to
separation, in a fixed output unit. At x=h/R a block of n marks uses n*x. -/
def Scales (f : ℝ → ℝ) : Prop :=
  ∀ (n : ℕ), 0 < n → ∀ x, 0 < x → f (n*x) = (n:ℝ)^2 * f x

theorem fraction {f : ℝ → ℝ} (h : Scales f) {m n : ℕ} (hm : 0 < m) (hn : 0 < n) :
    f (m / (n:ℝ)) = (m / (n:ℝ))^2 * f 1 := by
  have a := h n hn (m / (n:ℝ)) (by positivity)
  have b := h m hm 1 zero_lt_one
  rw [mul_div_cancel₀ _ (by positivity : (n:ℝ) ≠ 0)] at a
  rw [mul_one] at b
  apply mul_left_cancel₀ (by positivity : (n:ℝ)^2 ≠ 0)
  rw [← a, b]
  field_simp

theorem rational {f : ℝ → ℝ} (h : Scales f) {q : ℚ} (hq : 0 < (q:ℝ)) :
    f (q:ℝ) = (q:ℝ)^2 * f 1 := by
  have hp : 0 < q.num := Rat.num_pos.mpr (Rat.cast_pos.mp hq)
  have e : (q:ℝ) = (q.num.toNat:ℝ) / q.den := by
    rw [Rat.cast_def, ← Int.cast_natCast q.num.toNat, Int.toNat_of_nonneg hp.le]
  rw [e]
  exact fraction h (by omega) q.den_pos

/-- Monotone response extends the result from rational inputs to positive
real ones. Continuity of the response is not assumed. -/
theorem unique {f : ℝ → ℝ} (h : Scales f) (inc : MonotoneOn f (Set.Ioi 0))
    {x : ℝ} (hx : 0 < x) : f x = x^2 * f 1 := by
  have cont : Continuous (fun y : ℝ => y^2 * f 1) :=
    (continuous_id.pow 2).mul continuous_const
  rcases lt_trichotomy (f x) (x^2*f 1) with lt | eq | gt
  · have near := (isOpen_lt (continuous_const (y := f x)) cont).mem_nhds lt
    obtain ⟨l, u, ⟨hl, hu⟩, sub⟩ := mem_nhds_iff_exists_Ioo_subset.mp near
    obtain ⟨q, hq, qx⟩ := exists_rat_btwn (max_lt hx hl)
    obtain ⟨pos, left⟩ := max_lt_iff.mp hq
    have narrow : f x < (q:ℝ)^2*f 1 := sub ⟨left, lt_trans qx hu⟩
    exact False.elim (narrow.not_ge ((rational h pos).symm.le.trans (inc pos hx qx.le)))
  · exact eq
  · have near := (isOpen_lt cont (continuous_const (y := f x))).mem_nhds gt
    obtain ⟨l, u, ⟨hl, hu⟩, sub⟩ := mem_nhds_iff_exists_Ioo_subset.mp near
    obtain ⟨q, xq, qu⟩ := exists_rat_btwn hu
    have pos := lt_trans hx xq
    have narrow : (q:ℝ)^2*f 1 < f x := sub ⟨lt_trans hl xq, qu⟩
    exact False.elim (narrow.not_ge ((inc hx pos xq.le).trans (rational h pos).le))

/-- The numerical normalization is independent of the scaling condition. -/
theorem free_multiplier (c : ℝ) : Scales (fun x => x^2*c) := by
  unfold Scales
  intros
  ring

theorem share_fails : ¬ Scales (fun x => x^2 / (1+x^2)) := by
  intro h
  have bad := h 2 (by decide) (1/2) (by norm_num)
  norm_num at bad

/-- The only nonzero symmetric inward step which keeps the two bodies
one unit apart exchanges their positions. -/
theorem keeps_unit {c : ℝ} (hc : 0 < c) :
    ((1-c)-c)^2 = 1 ↔ c = 1 := by
  constructor
  · intro e
    apply mul_left_cancel₀ (ne_of_gt hc)
    linarith
  · rintro rfl
    norm_num

/-- Starting from rest, the destinations of two equal contributors
coincide at a separation whose cube is twice the response at one. -/
theorem first_collision {r c : ℝ} (hr : 0 < r) :
    c / r^2 = r - c / r^2 ↔ r^3 = 2*c := by
  field_simp
  constructor <;> intro h <;> linarith

end ReadingIntervals
