import RelationalCrypto.Models.CircleCipher
import Mathlib.Analysis.SpecialFunctions.Trigonometric.InverseDeriv
import Mathlib.Analysis.SpecialFunctions.Complex.Arg
import Mathlib.Analysis.Calculus.MeanValue

/-! Angular coordinates in the external real plane of §§5.3 and 7.1.
The polar formula below represents the actual two constructed compass swings. -/

open RelationalSpace

namespace RelationalCrypto.AngularSwing
open Intersections ChordSwing Real
noncomputable section

/-- The polar radius is measured in units of the public circle radius.
The sign of v fixes the positive angular direction in the equilateral frame. -/
def polar (o b : Pair ℝ) (v r t : ℝ) :=
  applyTurn o b (r*cos t) (v*r*sin t)

theorem polar_dist (o b : Pair ℝ) {v : ℝ} (unit : 3*v^2=1) (r t s u : ℝ) :
    distanceSq (polar o b v r t) (polar o b v s u) =
      distanceSq b o * (r^2+s^2-2*r*s*cos (t-u)) := by
  have dist (a d e f : ℝ) : distanceSq (applyTurn o b a d) (applyTurn o b e f) =
      distanceSq b o * ((a-e)^2+3*(d-f)^2) := by dsimp [applyTurn,distanceSq,form,diff]; ring
  unfold polar
  rw [dist,cos_sub]
  congr 1
  linear_combination (r*sin t-s*sin u)^2*unit + r^2*sin_sq_add_cos_sq t + s^2*sin_sq_add_cos_sq u

theorem polar_radius (o b : Pair ℝ) {v : ℝ} (unit : 3*v^2=1) (r t : ℝ) :
    distanceSq (polar o b v r t) o = distanceSq b o * r^2 := by
  have zero : polar o b v 0 t = o := by simp [polar,applyTurn]
  have h := polar_dist o b unit r t 0 t
  rw [zero] at h
  simpa using h

/-- Every real position has such polar coordinates, including the center. -/
theorem exists_polar (o b p : Pair ℝ) (pos : 0 < distanceSq b o) {v : ℝ} (unit : 3*v^2=1) :
    ∃ r t : ℝ, 0 ≤ r ∧ polar o b v r t = p := by
  let frame := radiusBasis o b pos
  let z : ℂ := ⟨(frame.read p).1,(frame.read p).2/v⟩
  have vn : v ≠ 0 := by intro zero; simp [zero] at unit
  have re : ‖z‖ * cos z.arg = z.re := by
    by_cases zero : z = 0
    · simp [zero]
    · rw [Complex.cos_arg zero]; field_simp [norm_ne_zero_iff.mpr zero]
  have im : ‖z‖ * sin z.arg = z.im := by
    by_cases zero : z = 0
    · simp [zero]
    · rw [Complex.sin_arg]; field_simp [norm_ne_zero_iff.mpr zero]
  have ay : v*‖z‖*sin z.arg = (frame.read p).2 := by
    rw [mul_assoc,im]; dsimp [z]; field_simp
  refine ⟨‖z‖,z.arg,norm_nonneg _,?_⟩
  rw [polar,re,ay]
  exact (radiusBasis_place pos (frame.read p)).symm.trans (frame.place_read p)

/-- Cosine of the angle subtended by the opening from the driver to its anchor. -/
def openingCos (r phase x : ℝ) := (1-r^2)/2+r*cos (x-phase)
def shift (r phase x : ℝ) := 2*arccos (openingCos r phase x)

theorem openingCos_bounds {r : ℝ} (hr : 0 ≤ r) (interior : r < 1) (a x : ℝ) :
    -1 < openingCos r a x ∧ openingCos r a x < 1 := by
  dsimp [openingCos]
  have high := mul_le_mul_of_nonneg_left (cos_le_one (x-a)) hr
  have low := mul_le_mul_of_nonneg_left (neg_one_le_cos (x-a)) hr
  constructor
  · nlinarith only [low,mul_pos (sub_pos.mpr interior) (show 0 < 3+r by linarith)]
  · nlinarith only [high,sq_pos_of_pos (sub_pos.mpr interior)]

theorem shift_continuous (r a : ℝ) : Continuous (shift r a) := by unfold shift openingCos; fun_prop

theorem shift_periodic (r a : ℝ) : Function.Periodic (shift r a) (2*π) := by
  intro x
  simp [shift,openingCos,show x+2*π-a=x-a+2*π by ring]

theorem shift_bounds (r a x : ℝ) : 0 ≤ shift r a x ∧ shift r a x ≤ 2*π :=
  ⟨mul_nonneg (by norm_num) (arccos_nonneg _),mul_le_mul_of_nonneg_left (arccos_le_pi _) (by norm_num)⟩

theorem single_angle {o b : Pair ℝ} {D r a x t : ℝ} (pos : 0 < D)
    (hr : 0 ≤ r) (interior : r < 1) (left : Bool) :
    let v := if left then sqrt (1/3) else -sqrt (1/3)
    let s := D*(1+r^2-2*r*cos (x-a))
    result o (polar o b v 1 t) D s left = polar o b v 1 (t + arccos (openingCos r a x)) := by
  intro v s
  have range := openingCos_bounds hr interior a x
  let z := openingCos r a x
  let θ := arccos z
  have angle_cos : cos θ=z := cos_arccos range.1.le range.2.le
  have sin_pos : 0 < sin θ := sin_pos_of_pos_of_lt_pi (arccos_pos.mpr range.2) (arccos_lt_pi.mpr range.1)
  have unit : 3*v^2=1 := by cases left <;> norm_num [v,Real.sq_sqrt]
  have c : cosine D s=z := by dsimp [s,cosine,z,openingCos]; field_simp [pos.ne']; ring
  have trans : transverse D s= sqrt (1/3)*sin θ := by
    rw [transverse,c]
    apply (sq_eq_sq₀ (sqrt_nonneg _) (mul_nonneg (sqrt_nonneg _) sin_pos.le)).mp
    have side : 0 ≤ (1-z^2)/3 := by nlinarith [sin_sq_add_cos_sq θ,angle_cos,sq_nonneg (sin θ)]
    rw [sq_sqrt side,mul_pow,sq_sqrt (by norm_num : (0:ℝ) ≤ 1/3)]
    rw [← angle_cos]; linarith only [sin_sq_add_cos_sq θ]
  have signed : (if left then transverse D s else -transverse D s) = v*sin θ := by
    cases left <;> simp [v,trans]
  rw [result,c,signed]
  change applyTurn o (polar o b v 1 t) z (v*sin θ) = polar o b v 1 (t+θ)
  simp only [polar,compose,one_mul,mul_one,cos_add,sin_add]
  congr 1
  · rw [← angle_cos]; linear_combination -(sin t*sin θ)*unit
  · rw [← angle_cos]; ring

theorem double_angle {o b : Pair ℝ} {D r a x t : ℝ} (pos : 0 < D)
    (hr : 0 ≤ r) (interior : r < 1) (left : Bool) :
    let v := if left then sqrt (1/3) else -sqrt (1/3)
    let s := D*(1+r^2-2*r*cos (x-a))
    let y := polar o b v 1 t
    result o (result o y D s left) D s left = polar o b v 1 (t+shift r a x) := by
  dsimp only
  rw [single_angle pos hr interior left,single_angle pos hr interior left]
  congr 1
  unfold shift; ring

/-- The derivative estimate stays uniform as the interior anchor approaches
the boundary. Both the radicand and the region of differentiability are proved. -/
theorem shift_derivative {r : ℝ} (hr : 0 ≤ r) (interior : r < 1) (a x : ℝ) :
    ∃ d : ℝ, HasDerivAt (shift r a) d x ∧ |d| ≤ 2 := by
  let z := openingCos r a x
  let s := sin (x-a)
  let den := sqrt (1-z^2)
  have range := openingCos_bounds hr interior a x
  have rad : 0 < 1-z^2 := by
    exact (by nlinarith only [mul_pos (show 0 < 1+z by linarith [range.1]) (show 0 < 1-z by linarith [range.2])])
  have dp : 0 < den := sqrt_pos.mpr rad
  have dz : HasDerivAt (openingCos r a) (-r*s) x := by
    have h := (((Real.hasDerivAt_cos (x-a)).comp x ((hasDerivAt_id x).sub_const a)).const_mul r).const_add ((1-r^2)/2)
    change HasDerivAt (fun u : ℝ => (1-r^2)/2+r*cos (u-a)) (-r*s) x
    simpa only [s,Function.comp_def,id_eq,mul_one,mul_neg,neg_mul] using h
  have df := ((hasDerivAt_arccos (ne_of_gt range.1) (ne_of_lt range.2)).comp x dz).const_mul 2
  refine ⟨2*r*s/den,?_,?_⟩
  · change HasDerivAt (shift r a) (2 * (-(1 / den) * (-r*s))) x at df
    convert df using 1; ring
  · have ds : den^2=1-z^2 := sq_sqrt rad.le
    have one : 0 ≤ 1-r^2 := by nlinarith only [mul_nonneg (sub_nonneg.mpr interior.le) (show 0 ≤ 1+r by linarith)]
    have tail : 0 ≤ 3+r^2-4*r*cos (x-a) := by
      nlinarith only [mul_le_mul_of_nonneg_left (cos_le_one (x-a)) hr,sq_nonneg (1-r),interior]
    have diff : 4*(den^2-(r*s)^2) = (1-r^2)*(3+r^2-4*r*cos (x-a)) := by
      rw [ds]; dsimp [z,openingCos,s]
      linear_combination -4*r^2*(sin_sq_add_cos_sq (x-a))
    have small : |r*s| ≤ den := by
      apply (sq_le_sq₀ (abs_nonneg _) dp.le).mp
      rw [sq_abs]; nlinarith only [diff,mul_nonneg one tail]
    rw [abs_div,abs_of_pos dp,div_le_iff₀ dp,show 2*r*s=2*(r*s) by ring,abs_mul,abs_of_pos (by norm_num : (0:ℝ)<2)]
    linarith

theorem shift_lipschitz {r : ℝ} (hr : 0 ≤ r) (interior : r < 1) (a : ℝ) :
    LipschitzWith 2 (shift r a) := by
  apply lipschitzWith_of_nnNorm_deriv_le
  · exact fun x => (shift_derivative hr interior a x).choose_spec.1.differentiableAt
  · intro x
    obtain ⟨d,h,le⟩ := shift_derivative hr interior a x
    rw [h.deriv]
    exact_mod_cast le

/-- These coefficients apply to arbitrary public orientations and private
interior points on the actual generated plane. -/
def handed (left : Bool) : ℝ := if left then sqrt (1/3) else -sqrt (1/3)

theorem handed_unit (left : Bool) : 3*(handed left)^2=1 := by
  cases left <;> norm_num [handed,Real.sq_sqrt]

open CircleCipher in
theorem represent_anchor {S : Set (Pair ℝ)} (c : Circle S) (k : c.Interior) :
    ∃ r a : ℝ, 0 ≤ r ∧ r < 1 ∧ polar c.center c.base (handed c.left) r a = k.val := by
  have D : 0 < distanceSq c.base c.center := dir_pos (Subtype.val_injective.ne c.distinct)
  obtain ⟨r,a,hr,rep⟩ := exists_polar c.center c.base k.val D (handed_unit c.left)
  refine ⟨r,a,hr,?_,rep⟩
  have bound := k.property
  change distanceSq k.val c.center < distanceSq c.center c.base at bound
  rw [← rep,polar_radius _ _ (handed_unit _)] at bound
  have swap : distanceSq c.center c.base = distanceSq c.base c.center := by dsimp [distanceSq,diff,form]; ring
  rw [swap] at bound
  by_contra! high
  nlinarith only [bound,mul_nonneg D.le (mul_nonneg (sub_nonneg.mpr high) (show 0 ≤ r+1 by linarith))]

open CircleCipher in
theorem represent_boundary {S : Set (Pair ℝ)} (c : Circle S) (p : c.Boundary) :
    ∃ t, polar c.center c.base (handed c.left) 1 t = p.val := by
  have D : 0 < distanceSq c.base c.center := dir_pos (Subtype.val_injective.ne c.distinct)
  obtain ⟨r,a,hr,rep⟩ := exists_polar c.center c.base p.val D (handed_unit c.left)
  have on := p.property
  change distanceSq p.val c.center = distanceSq c.center c.base at on
  have swap : distanceSq c.center c.base = distanceSq c.base c.center := by dsimp [distanceSq,diff,form]; ring
  rw [← rep,polar_radius _ _ (handed_unit _),swap] at on
  have sq : r^2=1 := mul_left_cancel₀ D.ne' (on.trans (mul_one _).symm)
  have one : r=1 := by nlinarith only [sq,hr,sq_nonneg (r-1)]
  exact ⟨a,one ▸ rep⟩

open CircleCipher in
theorem driven_angle {S : Set (Pair ℝ)} (closed : Closed S) (c target : Circle S)
    (eq : c.radiusSq = target.radiusSq) (k : c.Interior) (x : c.Boundary) (y : target.Boundary)
    {r a u t : ℝ} (hr : 0 ≤ r) (interior : r < 1)
    (key : polar c.center c.base (handed c.left) r a = k.val)
    (input : polar c.center c.base (handed c.left) 1 u = x.val)
    (moving : polar target.center target.base (handed target.left) 1 t = y.val) :
    ((Circle.driven closed c target eq k x) y).val.val =
      polar target.center target.base (handed target.left) 1 (t+shift r a u) := by
  have radius : distanceSq c.base c.center = target.radiusSq := by
    rw [← eq]; dsimp [Circle.radiusSq,distanceSq,form,diff]; ring
  have len := polar_dist c.center c.base (handed_unit c.left) 1 u r a
  rw [input,key,radius] at len
  change result _ (result _ y.val _ _ _) _ _ _ = _
  rw [← moving,len]
  simpa only [handed,one_pow,mul_one] using
    double_angle (o := target.center.val) (b := target.base.val) (t := t)
      (show 0 < target.radiusSq from radius ▸ dir_pos (Subtype.val_injective.ne c.distinct))
      (a := a) (x := u) hr interior target.left

end
end RelationalCrypto.AngularSwing
