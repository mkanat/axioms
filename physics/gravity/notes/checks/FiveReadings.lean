import Mathlib.Analysis.Convex.SpecificFunctions.Deriv
import Mathlib.Analysis.Convex.SpecificFunctions.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! Five ideal vertical readings above a plane. Each point of a finite
set contributes once. The apparatus has subtracted the background and
all readings have the same positive factor, suppressed here. -/
set_option autoImplicit false
noncomputable section
namespace FiveReadings
open Set

abbrev Point := ℝ × ℝ
def radiusSq (p : Point) := p.1^2 + p.2^2

/-- The argument is the squared distance. Multiply by the height for
the vertical component of the inverse-square contribution. -/
def f (x : ℝ) : ℝ := x⁻¹ ^ (3/2 : ℝ)

lemma convex : StrictConvexOn ℝ (Ioi 0) f := by
  have inv : StrictConvexOn ℝ (Ioi 0) (fun x : ℝ => x⁻¹) := by
    simpa using strictConvexOn_zpow (m := -1) (by decide) (by decide)
  have image : (fun x : ℝ => x⁻¹) '' (Ioi 0) = Ioi 0 := by
    ext y
    constructor
    · rintro ⟨x,hx,rfl⟩
      exact inv_pos.mpr (show 0 < x from hx)
    · intro hy
      exact ⟨y⁻¹, inv_pos.mpr (show 0 < y from hy), inv_inv y⟩
  have sub : (fun x : ℝ => x⁻¹) '' (Ioi 0) ⊆ Ici 0 := by
    rw [image]; exact Ioi_subset_Ici_self
  exact ((strictConvexOn_rpow (p := 3/2) (by norm_num)).subset sub (by rw [image]; exact inv.1)).comp inv
    ((Real.strictMonoOn_rpow_Ici_of_exponent_pos (by norm_num : (0:ℝ) < 3/2)).mono sub)
    (injOn_of_injective inv_injective)

/-- Normalized central contribution with t = 1/(1+h²). -/
def center (p : Point) (t : ℝ) := f (1 + (radiusSq p - 1)*t)

lemma normalization (p : Point) {h : ℝ} (hh : 0 < h) :
    center p (1/(1+h^2)) = h*f (h^2+radiusSq p) / (h*f (1+h^2)) := by
  have hs : 0 < h^2+radiusSq p := by unfold radiusSq; positivity
  unfold center
  rw [show 1 + (radiusSq p - 1)*(1/(1+h^2)) = (h^2+radiusSq p)/(1+h^2)
        by field_simp; ring]
  unfold f
  rw [inv_div, Real.div_rpow (by positivity) hs.le, Real.inv_rpow hs.le,
      Real.inv_rpow (by positivity)]
  field_simp

lemma inner_bound (p : Point) :
    2*center p (1/2) ≤ center p (1/5) + center p (4/5) ∧
    (2*center p (1/2) = center p (1/5) + center p (4/5) → radiusSq p = 1) := by
  by_cases r : radiusSq p = 1
  · simp [center, r, two_mul]
  have nonneg : 0 ≤ radiusSq p := by unfold radiusSq; positivity
  have pos (t : ℝ) (ht : 0 < t) (lt : t < 1) :
      1 + (radiusSq p - 1)*t ∈ Ioi (0:ℝ) := by
    rw [mem_Ioi]
    nlinarith
  have strict := convex.2 (pos (1/5) (by norm_num) (by norm_num))
    (pos (4/5) (by norm_num) (by norm_num)) (by intro h; apply r; linarith)
    (by norm_num : (0:ℝ)<1/2) (by norm_num : (0:ℝ)<1/2) (by norm_num)
  simp only [smul_eq_mul] at strict
  rw [show 1/2*(1+(radiusSq p-1)*(1/5)) + 1/2*(1+(radiusSq p-1)*(4/5)) =
    1+(radiusSq p-1)*(1/2) by ring] at strict
  unfold center
  constructor
  · linarith
  · intro h; linarith

def axial (S : Finset Point) (t : ℝ) := ∑ p ∈ S, center p t

theorem one_ring {S : Finset Point}
    (h : 2*axial S (1/2) = axial S (1/5) + axial S (4/5)) :
    ∀ p ∈ S, radiusSq p = 1 := by
  unfold axial at h
  rw [Finset.mul_sum, ← Finset.sum_add_distrib] at h
  intro p hp
  exact (inner_bound p).2 ((Finset.sum_eq_sum_iff_of_le
    (s := S) (fun q _ => (inner_bound q).1)).mp h p hp)

/-- Move the probe one unit to the right or left at height one. -/
def side (p : Point) (a : ℝ) := f (1+(p.1-a)^2+p.2^2)

lemma chord {x : ℝ} (lo : -1 < x) (hi : x < 1) :
    f (3-2*x) < (1+x)/2 * f 1 + (1-x)/2 * f 5 := by
  have e := convex.2 (by norm_num : (1:ℝ) ∈ Ioi 0)
    (by norm_num : (5:ℝ) ∈ Ioi 0) (by norm_num)
    (by linarith : 0 < (1+x)/2) (by linarith : 0 < (1-x)/2) (by ring)
  simp only [smul_eq_mul] at e
  rwa [show (1+x)/2*1 + (1-x)/2*5 = 3-2*x by ring] at e

lemma outer_bound {p : Point} (r : radiusSq p = 1) :
    side p 1 + side p (-1) ≤ (f 1 + f 5) * center p (1/2) ∧
    (side p 1 + side p (-1) = (f 1 + f 5) * center p (1/2) →
      p = (1,0) ∨ p = (-1,0)) := by
  have h : center p (1/2) = 1 := by simp [center, r, f]
  rw [h, mul_one]
  rcases p with ⟨x,y⟩
  simp only [radiusSq] at r
  have lo : -1 ≤ x := by nlinarith [sq_nonneg y, sq_nonneg (x+1)]
  have hi : x ≤ 1 := by nlinarith [sq_nonneg y, sq_nonneg (x-1)]
  rcases lo.eq_or_lt with hx|hx
  · have hy : y = 0 := by nlinarith
    rw [← hx, hy]
    norm_num [side, add_comm]
  rcases hi.eq_or_lt with hx'|hx'
  · have hy : y = 0 := by nlinarith
    rw [hx', hy]
    norm_num [side]
  have a := chord hx hx'
  have b := chord (x := -x) (by linarith) (by linarith)
  simp only [side]
  rw [show 1+(x-1)^2+y^2 = 3-2*x by linarith,
      show 1+(x- -1)^2+y^2 = 3-2*(-x) by linarith]
  constructor
  · linarith
  · intro; exfalso; linarith

def displaced (S : Finset Point) (a : ℝ) := ∑ p ∈ S, side p a

theorem endpoints {S : Finset Point}
    (ring : ∀ p ∈ S, radiusSq p = 1)
    (total : displaced S 1 + displaced S (-1) = (f 1 + f 5) * axial S (1/2)) :
    ∀ p ∈ S, p = (1,0) ∨ p = (-1,0) := by
  unfold displaced axial at total
  rw [← Finset.sum_add_distrib, Finset.mul_sum] at total
  intro p hp
  exact (outer_bound (ring p hp)).2 ((Finset.sum_eq_sum_iff_of_le
    (s := S) (fun q hq => (outer_bound (ring q hq)).1)).mp total p hp)

lemma distinguish : f 5 < f 1 :=
  Real.rpow_lt_rpow (by norm_num) (by norm_num) (by norm_num)

/-- The three axial readings use heights 1/2, 1, 2. The two side
readings are at height 1. A finite set enforces Non-Coincidence. -/
theorem five {S : Finset Point} (present : S.Nonempty) :
    (2 * axial S (1/2) = axial S (1/5) + axial S (4/5) ∧
     displaced S 1 + displaced S (-1) = (f 1 + f 5) * axial S (1/2) ∧
     displaced S 1 = displaced S (-1)) ↔ S = {(1,0),(-1,0)} := by
  constructor
  · rintro ⟨h,t,b⟩
    have ends := endpoints (one_ring h) t
    obtain ⟨p,hp⟩ := present
    have right : (1,0) ∈ S := by
      by_contra missing
      have only (q) (hq : q ∈ S) : q = (-1,0) :=
        (ends q hq).resolve_left (fun e => missing (e ▸ hq))
      have singleton := Finset.eq_singleton_iff_unique_mem.mpr
        (show (-1,0) ∈ S ∧ ∀ q ∈ S, q = (-1,0) from ⟨only p hp ▸ hp,only⟩)
      rw [singleton] at b
      norm_num [displaced, side] at b
      exact distinguish.ne b
    have left : (-1,0) ∈ S := by
      by_contra missing
      have only (q) (hq : q ∈ S) : q = (1,0) :=
        (ends q hq).resolve_right (fun e => missing (e ▸ hq))
      rw [Finset.eq_singleton_iff_unique_mem.mpr ⟨right,only⟩] at b
      norm_num [displaced, side] at b
      exact distinguish.ne b.symm
    ext q
    simp only [Finset.mem_insert, Finset.mem_singleton]
    exact ⟨ends q, by rintro (rfl|rfl) <;> assumption⟩
  · rintro rfl
    have unit : f 1 = 1 := by simp [f]
    norm_num [displaced, side, axial, center, radiusSq, unit]
    constructor <;> ring

/-- Splitting a source among eight distinct sites at equal transverse
radius and height leaves this vertical component unchanged if the ruler
unit is halved. The common geometry is arbitrary. -/
theorem split (U m g : ℝ) : 8 * ((U/2)^3 * m^2 * g) = U^3 * m^2 * g := by ring

/-- Choosing the midpoint response for each of two independent source
platforms makes the combined reading a midpoint for any two counts,
any common gain and any unchanged background. -/
theorem platforms (a b c d n k gain bg : ℝ) :
    2*(bg+gain*(n*((a+b)/2)+k*((c+d)/2))) =
      (bg+gain*(n*a+k*c)) + (bg+gain*(n*b+k*d)) := by ring

/-- If a push leaves the joint center's motion unchanged, the two
separately measured phase changes times recoil speeds are proportional
to the two geometric responses. Use cross products to avoid division. -/
theorem recoil {n k v w : ℝ} (balance : n*v = k*w) (gain a b : ℝ) :
    (gain*n*a)*v*b = (gain*k*b)*w*a := by
  calc
    _ = gain*(n*v)*a*b := by ring
    _ = gain*(k*w)*a*b := by rw [balance]
    _ = _ := by ring

end FiveReadings
