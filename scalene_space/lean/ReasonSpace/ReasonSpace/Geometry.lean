import ReasonSpace.Uniqueness

noncomputable section
open scoped RealInnerProductSpace
namespace ReasonSpace

def System.Mid {E D : Type*} [LinearOrder D] [OrderBot D] (s : System E D) (x t y : E) :=
  s.d x t = s.d t y ∧ s.d (s.j x t) (s.j t y) = s.d x t

variable {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

theorem midpoint_iff (x t y : V) :
    (dist x t = dist t y ∧ dist x y / 2 = dist x t) ↔ t = midpoint ℝ x y := by
  constructor
  · rintro ⟨h,k⟩
    have e := median x y t
    rw [dist_comm y t, ← h, ← k] at e
    apply dist_eq_zero.mp
    rw [dist_comm]
    nlinarith
  · rintro rfl
    have a : dist x (midpoint ℝ x y) = dist x y / 2 := by
      simpa [midpoint_comm] using mid_dist x y x
    have b : dist (midpoint ℝ x y) y = dist x y / 2 := by simpa using mid_dist x y y
    exact ⟨a.trans b.symm,a.symm⟩

namespace Realization
variable {E D : Type*} [LinearOrder D] [OrderBot D] {s : System E D} (F : Realization s V)
include F

theorem mid (x t y : E) : s.Mid x t y ↔ t = s.j x y := by
  unfold System.Mid
  rw [F.tie, F.tie, F.mean, F.mean, midpoint_comm (F.f t) (F.f y),
    mid_dist, midpoint_iff, ← F.mean, F.inj.eq_iff]

theorem flatness {x y z m n : E} (hm : s.Mid x m y) (hn : s.Mid x n z) :
    s.d m n = s.shrink (s.d y z) := by
  rw [(F.mid ..).mp hm, (F.mid ..).mp hn, s.comm x y, s.comm x z, s.halve]

theorem roundness {a b m x y : E} (hm : s.Mid a m b)
    (ha : s.d a x = s.d a y) (hb : s.d b x = s.d b y) :
    s.d m x = s.d m y := by
  rw [(F.mid ..).mp hm, F.tie, F.mean, ← dist_sq_eq, median, median,
    (F.tie ..).mp ha, (F.tie ..).mp hb]

/-- In particular DC₂ = EC₂ < BC₂ is already impossible in the old frame. -/
theorem exclude {d b e x : E} (de : d ≠ e) (hm : s.Mid d b e)
    (ht : s.d d x = s.d e x) : s.d b x < s.d d x := by
  rw [(F.mid ..).mp hm, F.strict, F.mean, ← dist_sq_lt, median, ← (F.tie ..).mp ht]
  nlinarith [sq_pos_of_pos (dist_pos.mpr (F.inj.ne de))]

end Realization

theorem extend_iff (a t b : V) : t = midpoint ℝ a b ↔ b = (2:ℝ) • t - a := by
  rw [midpoint_eq_smul_add, invOf_eq_inv]
  constructor <;> rintro rfl <;> module

theorem third_iff (a t b : V) :
    t = midpoint ℝ a (midpoint ℝ t b) ↔ t = (1/3:ℝ) • ((2:ℝ) • a + b) := by
  rw [midpoint_eq_smul_add, midpoint_eq_smul_add, invOf_eq_inv]
  constructor
  · intro h
    calc
      t = (4/3:ℝ) • t - (1/3:ℝ) • t := by module
      _ = _ := by nth_rw 1 [h]; module
  · rintro rfl; module

theorem opposite (x b v : V) :
    dist x (b-v) ^ 2 - dist x (b+v) ^ 2 = 4 * ⟪x-b,v⟫ := by
  rw [dist_eq_norm, dist_eq_norm, sub_sub_eq_add_sub, add_sub_right_comm,
    ← sub_sub, norm_add_sq_real, norm_sub_sq_real (x-b) v]
  ring

theorem neutral (x b v : V) : dist x (b-v) = dist x (b+v) ↔ ⟪x-b,v⟫ = 0 := by
  rw [← dist_sq_eq]
  constructor <;> intro h <;> linarith [opposite x b v]

theorem diagonal {c d : V} (hc : ‖c‖ = 1) (hd : ‖d‖ = 1)
    (tie : dist d (-c) = dist d c) : dist c d ^ 2 = 2 ∧ ‖c+d‖ ^ 2 = 2 := by
  have orth : ⟪d,c⟫ = 0 := by simpa using (neutral d 0 c).mp (by simpa)
  rw [dist_eq_norm, norm_sub_sq_real, norm_add_sq_real, real_inner_comm, orth, hc, hd]
  norm_num

theorem square (c d r : V) (equal : dist 0 c = dist 0 d) :
    (dist c r = dist 0 c ∧
     dist 0 (midpoint ℝ (-c) r) = dist d (midpoint ℝ (-c) r)) ↔ r = c+d := by
  have arm : dist 0 (midpoint ℝ (-c) r) = dist c r / 2 := by
    simpa [midpoint_eq_smul_add, invOf_eq_inv, add_comm] using mid_dist c r (-c)
  have shift : midpoint ℝ (-c) r = midpoint ℝ 0 d ↔ r = c+d := by
    rw [← (midpoint_eq_left_iff ℝ (x := r) (y := c+d))]
    simp only [midpoint_eq_smul_add, invOf_eq_inv]
    constructor
    · intro h
      calc
        _ = r + ((2:ℝ)⁻¹ • ((0:V)+d) - (2:ℝ)⁻¹ • (-c+r)) := by module
        _ = r := by rw [h, sub_self, add_zero]
    · intro h
      calc
        _ = (2:ℝ)⁻¹ • ((0:V)+d) + (r - (2:ℝ)⁻¹ • (r+(c+d))) := by module
        _ = _ := by rw [h, sub_self, add_zero]
  rw [← shift, ← midpoint_iff, dist_comm (midpoint ℝ (-c) r) d]
  constructor <;> rintro ⟨a,b⟩ <;> constructor <;> linarith

/-- The two spheres used in §11.3 touch at exactly the requested position. -/
theorem two_ties (x t u : V) :
    (‖x-t+u‖ = ‖u‖ ∧ ‖x-t-u‖ = ‖u‖) ↔ x = t := by
  constructor
  · rintro ⟨a,b⟩
    have h := norm_add_sq_real (x-t) u
    have k := norm_sub_sq_real (x-t) u
    rw [a] at h
    rw [b] at k
    apply sub_eq_zero.mp
    apply norm_eq_zero.mp
    nlinarith
  · rintro rfl; simp

end ReasonSpace
