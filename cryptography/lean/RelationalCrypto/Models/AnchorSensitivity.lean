import RelationalCrypto.Models.FixedDepth
import Mathlib.Data.List.Forall2

/-! Both directions of the §6.1 state and anchor bounds in normalized circle coordinates. -/
open RelationalSpace

namespace RelationalCrypto.AngularSwing
open Real Intersections
noncomputable section

def complexPolar (r t : ℝ) : ℂ := ⟨r*cos t,r*sin t⟩

theorem complexPolar_dist_sq (r t s u : ℝ) :
    dist (complexPolar r t) (complexPolar s u)^2 = r^2+s^2-2*r*s*cos (t-u) := by
  rw [dist_eq_norm,← Complex.normSq_eq_norm_sq,Complex.normSq_apply,cos_sub]
  simp only [Complex.sub_re,Complex.sub_im,complexPolar]
  linear_combination r^2 * sin_sq_add_cos_sq t + s^2 * sin_sq_add_cos_sq u

theorem polar_scale (o b : Pair ℝ) {v R : ℝ} (unit : 3*v^2=1) (nonneg : 0 ≤ R)
    (scale : distanceSq b o = R^2) (r t s u : ℝ) :
    dist (euclidean (polar o b v r t)) (euclidean (polar o b v s u)) =
      R * dist (complexPolar r t) (complexPolar s u) := by
  apply (sq_eq_sq₀ dist_nonneg (mul_nonneg nonneg dist_nonneg)).mp
  rw [euclidean_dist_sq,polar_dist o b unit,scale,mul_pow,complexPolar_dist_sq]

def modulus (h : ℝ) := 4*arccos (1-h/2)

theorem half_angle_modulus {a b h : ℝ} (ha : 0 ≤ a) (hab : a ≤ b) (hb : b ≤ π/2)
    (close : sin b-sin a ≤ h/2) : b-a ≤ arccos (1-h/2) := by
  have small : sin ((b-a)/2) ≤ cos ((b+a)/2) := by
    rw [← cos_pi_div_two_sub]
    apply cos_le_cos_of_nonneg_of_le_pi <;> linarith [pi_pos]
  have pos : 0 ≤ sin ((b-a)/2) := sin_nonneg_of_nonneg_of_le_pi (by linarith) (by linarith [pi_pos])
  rw [sin_sub_sin] at close
  have cosine : 1-h/2 ≤ cos (b-a) := by
    rw [show b-a=2*((b-a)/2) by ring,cos_two_mul]
    nlinarith only [sin_sq_add_cos_sq ((b-a)/2),mul_le_mul_of_nonneg_left small pos,close]
  have bound := arccos_le_arccos cosine
  rwa [arccos_cos (by linarith) (by linarith [pi_pos])] at bound

theorem opening_modulus {s t h : ℝ} (hs : s ∈ Set.Icc 0 2) (ht : t ∈ Set.Icc 0 2)
    (close : |s-t| ≤ h) : |4*arcsin (s/2)-4*arcsin (t/2)| ≤ modulus h := by
  have ordered (x y : ℝ) (hx : x ∈ Set.Icc 0 2) (hy : y ∈ Set.Icc 0 2) (le : x ≤ y) (gap : y-x ≤ h) :
      4*arcsin (y/2)-4*arcsin (x/2) ≤ modulus h := by
    have sine (z : ℝ) (hz : z ∈ Set.Icc 0 2) : sin (arcsin (z/2)) = z/2 :=
      sin_arcsin (by linarith [hz.1]) (by linarith [hz.2])
    have bound := half_angle_modulus (h := h) (arcsin_nonneg.mpr (by linarith [hx.1] : 0 ≤ x/2))
      (arcsin_le_arcsin (by linarith : x/2 ≤ y/2)) (arcsin_le_pi_div_two _)
      (by rw [sine x hx,sine y hy]; linarith)
    dsimp [modulus]; linarith
  have nonneg : 0 ≤ modulus h := mul_nonneg (by norm_num) (arccos_nonneg _)
  rw [abs_le] at close ⊢
  rcases le_total s t with le | le
  · have m := arcsin_le_arcsin (by linarith : s/2 ≤ t/2)
    have w := ordered s t hs ht le (by linarith)
    constructor <;> linarith
  · have m := arcsin_le_arcsin (by linarith : t/2 ≤ s/2)
    have w := ordered t s ht hs le (by linarith)
    constructor <;> linarith

structure DiskAnchor where
  radius : ℝ
  phase : ℝ
  nonneg : 0 ≤ radius
  interior : radius < 1

def DiskAnchor.point (k : DiskAnchor) : ℂ := complexPolar k.radius k.phase
def DiskAnchor.angle (k : DiskAnchor) := phaseShift k.radius k.phase

theorem DiskAnchor.opening (k : DiskAnchor) (x : ℝ) :
    let s := dist (complexPolar 1 x) k.point
    s ∈ Set.Icc 0 2 ∧ k.angle (x : Angle) = 4*arcsin (s/2) := by
  intro s
  have sq : s^2 = 1+k.radius^2-2*k.radius*cos (x-k.phase) := by
    simpa [s,DiskAnchor.point] using complexPolar_dist_sq 1 x k.radius k.phase
  have range := openingCos_bounds k.nonneg k.interior k.phase x
  have side : s ≤ 2 := by
    dsimp [openingCos] at range
    nlinarith only [sq,range.1,sq_nonneg (s-2)]
  have sn : 0 ≤ s := dist_nonneg
  have sn' : sin (arcsin (s/2)) = s/2 := sin_arcsin (by linarith) (by linarith)
  have cs : openingCos k.radius k.phase x = cos (2*arcsin (s/2)) := by
    rw [cos_two_mul]; dsimp [openingCos]
    nlinarith only [sq,sin_sq_add_cos_sq (arcsin (s/2)),congrArg (fun z : ℝ => z^2) sn']
  refine ⟨⟨sn,side⟩,?_⟩
  rw [DiskAnchor.angle,phaseShift_coe,shift,cs,arccos_cos
    (by linarith [arcsin_nonneg.mpr (show 0 ≤ s/2 by linarith)]) (by linarith [arcsin_le_pi_div_two (s/2)])]
  ring

theorem DiskAnchor.angle_near {k l : DiskAnchor} {h : ℝ} (near : dist k.point l.point ≤ h) (x : Angle) :
    |k.angle x-l.angle x| ≤ modulus h := by
  obtain ⟨a,ha⟩ := k.opening x.toReal
  obtain ⟨b,hb⟩ := l.opening x.toReal
  rw [Angle.coe_toReal] at ha hb
  rw [ha,hb]
  apply opening_modulus a b
  rw [dist_comm (complexPolar 1 x.toReal) k.point,dist_comm (complexPolar 1 x.toReal) l.point]
  exact (abs_dist_sub_le k.point l.point _).trans near

def forward (ks : List DiskAnchor) := steps (ks.map DiskAnchor.angle)
def backward (ks : List DiskAnchor) (p : Torus) :=
  (steps (ks.reverse.map (fun k x => -k.angle x)) p.swap).swap

theorem backward_forward (ks : List DiskAnchor) (p : Torus) : backward ks (forward ks p) = p := by
  simpa [backward,forward,List.map_reverse,List.map_map,Function.comp_def] using steps_inverse (ks.map DiskAnchor.angle) p

private theorem swap_dist (p q : Torus) : dist p.swap q.swap = dist p q := by simp [Prod.dist_eq,max_comm]

theorem joint_sensitivity {ks ls : List DiskAnchor} {h : ℝ}
    (near : List.Forall₂ (fun k l : DiskAnchor => dist k.point l.point ≤ h) ks ls) (p q : Torus) :
    dist (forward ks p) (forward ls q) ≤ errorBound (factors ks.length).1 (dist p q) (modulus h) ∧
    dist (backward ks p) (backward ls q) ≤ errorBound (factors ks.length).1 (dist p q) (modulus h) := by
  have plus {us vs : List DiskAnchor} (pair : List.Forall₂ (fun k l : DiskAnchor => dist k.point l.point ≤ h) us vs) :
      List.Forall₂ (fun f g => LipschitzWith 2 f ∧ ∀ x, |f x-g x| ≤ modulus h) (us.map DiskAnchor.angle) (vs.map DiskAnchor.angle) := by
    induction pair with
    | nil => exact .nil
    | @cons k l _ _ d _ ih => exact .cons ⟨angular_lipschitz k.nonneg k.interior _,DiskAnchor.angle_near d⟩ ih
  have neg {us vs : List DiskAnchor} (pair : List.Forall₂ (fun k l : DiskAnchor => dist k.point l.point ≤ h) us vs) :
      List.Forall₂ (fun f g => LipschitzWith 2 f ∧ ∀ x, |f x-g x| ≤ modulus h)
        (us.map (fun k x => -k.angle x)) (vs.map (fun k x => -k.angle x)) := by
    induction pair with
    | nil => exact .nil
    | @cons k l _ _ d _ ih =>
      exact .cons ⟨(angular_lipschitz k.nonneg k.interior _).neg,fun x => by
        simpa only [neg_sub_neg,abs_sub_comm] using k.angle_near d x⟩ ih
  have pos : 0 ≤ modulus h := mul_nonneg (by norm_num) (arccos_nonneg _)
  constructor
  · simpa [forward] using joint_bound pos (plus near) p q
  · simpa only [backward,swap_dist,List.length_map,List.length_reverse] using
      joint_bound pos (neg (List.forall₂_reverse_iff.mpr near)) p.swap q.swap

theorem state_sensitivity (ks : List DiskAnchor) (p q : Torus) {R : ℝ} (radius : 0 ≤ R) :
    let L := ((factors ks.length).1 : ℝ)
    dist (forward ks p) (forward ks q) ≤ L*dist p q ∧
    dist (backward ks p) (backward ks q) ≤ L*dist p q ∧
    chord R (forward ks p) (forward ks q) ≤ L*chord R p q ∧
    chord R (backward ks p) (backward ks q) ≤ L*chord R p q := by
  intro L
  have same : List.Forall₂ (fun k l : DiskAnchor => dist k.point l.point ≤ 0) ks ks := by
    induction ks with
    | nil => exact .nil
    | cons k ks ih => exact .cons (by simp) ih
  have both (x y : Torus) := joint_sensitivity same x y
  simp only [modulus,zero_div,sub_zero,arccos_one,mul_zero,errorBound,add_zero] at both
  have one : 1 ≤ ((factors ks.length).1 : NNReal) := by
    exact_mod_cast (show 1 ≤ (factors ks.length).1 by have h := factors_pos ks.length; omega)
  exact ⟨(both p q).1,(both p q).2,chord_bound one (LipschitzWith.of_dist_le_mul fun x y => (both x y).1) radius p q,
    chord_bound one (LipschitzWith.of_dist_le_mul fun x y => (both x y).2) radius p q⟩

end
end RelationalCrypto.AngularSwing
