import RelationalCrypto.Models.AngularSwing
import Mathlib.Analysis.Normed.Group.AddCircle
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Angle
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds

/-! Fixed-depth bounds in the shortest-arc and chord metrics of §6.1.
After each round the updated coordinate is written first so it drives the
following round. Swapping the coordinates preserves both maximum metrics. -/
open RelationalSpace

namespace RelationalCrypto.AngularSwing
open Real
open scoped NNReal
noncomputable section

abbrev Torus := Angle × Angle

theorem angle_norm (a : Angle) : ‖a‖ = |a.toReal| := by
  have bound : |a.toReal| ≤ |2*π|/2 := by simpa [abs_of_pos two_pi_pos] using a.abs_toReal_le_pi
  calc
    ‖a‖ = ‖(a.toReal : Angle)‖ := congrArg norm a.coe_toReal.symm
    _ = _ := (AddCircle.norm_coe_eq_abs_iff (2*π) two_pi_pos.ne').mpr bound

theorem angle_dist_le (a b : Angle) : dist a b ≤ π := by
  rw [dist_eq_norm,angle_norm]; exact Angle.abs_toReal_le_pi _

theorem coe_dist_le (a b : ℝ) : dist (a : Angle) (b : Angle) ≤ |a-b| := by
  rw [dist_eq_norm,← Angle.coe_sub]
  exact QuotientAddGroup.norm_mk_le_norm

def phaseShift (r a : ℝ) (p : Angle) : ℝ := 2*arccos ((1-r^2)/2+r*Angle.cos (p-↑a))

theorem phaseShift_coe (r a x : ℝ) : phaseShift r a x = shift r a x := by
  rw [phaseShift,← Angle.coe_sub,Angle.cos_coe]; rfl

theorem angular_lipschitz {r : ℝ} (hr : 0 ≤ r) (inside : r < 1) (a : ℝ) :
    LipschitzWith 2 (phaseShift r a) := by
  apply LipschitzWith.of_dist_le_mul
  intro x y
  let dx := (x-y).toReal
  let u := y.toReal
  have rep : ((u+dx : ℝ) : Angle)=x := by simp [u,dx,Angle.coe_add]
  have d := (shift_lipschitz hr inside a).dist_le_mul (u+dx) u
  rw [← phaseShift_coe,← phaseShift_coe,rep,Angle.coe_toReal] at d
  simpa only [Real.dist_eq,add_sub_cancel_left,dist_eq_norm,angle_norm,Real.norm_eq_abs,dx] using d

/-- Read the two sensitivity factors in driver, target order. The first is
the paper's L_n and the second is the preceding factor (both start at one). -/
def factors : ℕ → ℕ × ℕ
  | 0 => (1,1)
  | n+1 => let p := factors n; (2*p.1+p.2,p.1)

theorem factors_pos (n : ℕ) : 0 < (factors n).2 ∧ (factors n).2 ≤ (factors n).1 := by
  induction n with
  | zero => decide
  | succ n ih => simp only [factors]; omega

theorem factors_recurrence (n : ℕ) :
    (factors (n+2)).1 = 2*(factors (n+1)).1+(factors n).1 := rfl

def displacement (f : Angle → ℝ) (p : Torus) : Torus := (p.2+(f p.1 : Angle),p.1)

def steps (fs : List (Angle → ℝ)) (p : Torus) := fs.foldl (fun x f => displacement f x) p

theorem steps_inverse (fs : List (Angle → ℝ)) (p : Torus) :
    (steps (fs.reverse.map (fun f x => -f x)) (steps fs p).swap).swap = p := by
  induction fs generalizing p with
  | nil => rfl
  | cons f fs ih =>
    simp only [steps,List.foldl_cons,List.reverse_cons,List.map_append,List.map_cons,List.map_nil,
      List.foldl_append,List.foldl_nil]
    have eq := congrArg Prod.swap (ih (displacement f p))
    simp only [Prod.swap_swap] at eq
    dsimp only [steps] at eq
    rw [eq]
    simp [displacement,Angle.coe_neg]

/-- The two quantities track the growth from state error and anchor error. -/
def errorBound (l : ℕ) (e w : ℝ) := l*e+(l-1:ℝ)/2*w

theorem step_errors (f g : Angle → ℝ) (L : LipschitzWith 2 f) (w : ℝ) (near : ∀ x, |f x-g x| ≤ w) (p q : Torus) :
    dist (displacement f p).1 (displacement g q).1 ≤ dist p.2 q.2 + 2*dist p.1 q.1+w := by
  have d := L.dist_le_mul p.1 q.1
  change |f p.1-f q.1| ≤ 2*dist p.1 q.1 at d
  have drift := abs_sub_le (f p.1) (f q.1) (g q.1)
  have tri := dist_add_add_le p.2 (f p.1 : Angle) q.2 (g q.1 : Angle)
  change dist (p.2+_) (q.2+_) ≤ _
  exact tri.trans (by linarith only [coe_dist_le (f p.1) (g q.1),near q.1,d,drift])

theorem component_bounds {fs gs : List (Angle → ℝ)} {e w : ℝ}
    (paired : List.Forall₂ (fun f g => LipschitzWith 2 f ∧ ∀ x, |f x-g x| ≤ w) fs gs)
    (p q : Torus) (initial : dist p q ≤ e) :
    dist (steps fs p).1 (steps gs q).1 ≤ errorBound (factors fs.length).1 e w ∧
    dist (steps fs p).2 (steps gs q).2 ≤ errorBound (factors fs.length).2 e w := by
  have go (j : ℕ) (us vs : List (Angle → ℝ))
      (paired : List.Forall₂ (fun f g => LipschitzWith 2 f ∧ ∀ x, |f x-g x| ≤ w) us vs)
      (x y : Torus) (h₁ : dist x.1 y.1 ≤ errorBound (factors j).1 e w)
      (h₂ : dist x.2 y.2 ≤ errorBound (factors j).2 e w) :
      dist (steps us x).1 (steps vs y).1 ≤ errorBound (factors (j+us.length)).1 e w ∧
      dist (steps us x).2 (steps vs y).2 ≤ errorBound (factors (j+us.length)).2 e w := by
    induction paired generalizing j x y with
    | nil => simpa [steps] using And.intro h₁ h₂
    | @cons f g us vs good rest ih =>
      have h := step_errors f g good.1 w good.2 x y
      have next : dist (displacement f x).1 (displacement g y).1 ≤ errorBound (factors (j+1)).1 e w := by
        simp only [factors,errorBound,Nat.cast_add,Nat.cast_mul,Nat.cast_ofNat] at h₁ h₂ ⊢
        linarith only [h,h₁,h₂]
      simpa only [steps,List.foldl_cons,List.length_cons,show j+(us.length+1)=j+1+us.length by omega] using
        ih (j+1) _ _ next h₁
  rw [Prod.dist_eq,max_le_iff] at initial
  simpa only [Nat.zero_add] using go 0 fs gs paired p q (by simpa [factors,errorBound] using initial.1)
    (by simpa [factors,errorBound] using initial.2)

theorem joint_bound {fs gs : List (Angle → ℝ)} {w : ℝ} (hw : 0 ≤ w)
    (paired : List.Forall₂ (fun f g => LipschitzWith 2 f ∧ ∀ x, |f x-g x| ≤ w) fs gs) (p q : Torus) :
    dist (steps fs p) (steps gs q) ≤ errorBound (factors fs.length).1 (dist p q) w := by
  obtain ⟨first,second⟩ := component_bounds paired p q le_rfl
  rw [Prod.dist_eq,max_le_iff]
  have order : ((factors fs.length).2 : ℝ) ≤ (factors fs.length).1 := by exact_mod_cast (factors_pos fs.length).2
  refine ⟨first,second.trans ?_⟩
  unfold errorBound
  nlinarith only [mul_nonneg (sub_nonneg.mpr order) (dist_nonneg (x := p) (y := q)),
    mul_nonneg (sub_nonneg.mpr order) hw]

theorem chain_lipschitz (fs : List (Angle → ℝ)) (valid : ∀ f ∈ fs, LipschitzWith 2 f) :
    LipschitzWith (factors fs.length).1 (steps fs) := by
  have paired : List.Forall₂ (fun f g => LipschitzWith 2 f ∧ ∀ x, |f x-g x| ≤ 0) fs fs := by
    induction fs with
    | nil => exact .nil
    | cons f fs ih => exact .cons ⟨valid f List.mem_cons_self,by simp⟩ (ih (fun g hg => valid g (List.mem_cons_of_mem _ hg)))
  exact LipschitzWith.of_dist_le_mul fun p q => by simpa [errorBound] using joint_bound le_rfl paired p q

def chord (R : ℝ) (p q : Torus) := 2*R*sin (dist p q / 2)

theorem chord_bound {f : Torus → Torus} {L : ℝ≥0} (one : 1 ≤ L) (bound : LipschitzWith L f)
    {R : ℝ} (radius : 0 ≤ R) (p q : Torus) : chord R (f p) (f q) ≤ L*chord R p q := by
  let a := dist p q / 2
  let b := dist (f p) (f q) / 2
  have interval (x y : Torus) : dist x y ≤ π := by rw [Prod.dist_eq]; exact max_le (angle_dist_le ..) (angle_dist_le ..)
  have ha : 0 ≤ a := div_nonneg dist_nonneg (by norm_num)
  have hb : 0 ≤ b := div_nonneg dist_nonneg (by norm_num)
  have ba : b ≤ L*a := by have h := bound.dist_le_mul p q; dsimp [a,b]; linarith
  have lo : (1:ℝ) ≤ L := by exact_mod_cast one
  have pos : (0:ℝ) < L := by linarith
  have hπ : b ≤ π/2 := by dsimp [b]; linarith [interval (f p) (f q)]
  have bsmall : b/L ≤ a := (div_le_iff₀ pos).mpr (by linarith [ba])
  have mono : sin (b/L) ≤ sin a := sin_le_sin_of_le_of_le_pi_div_two
    (by nlinarith [div_nonneg hb pos.le,pi_pos]) (by dsimp [a]; linarith [interval p q]) bsmall
  have inv0 : 0 ≤ (L : ℝ)⁻¹ := inv_nonneg.mpr pos.le
  have inv1 : (L : ℝ)⁻¹ ≤ 1 := (inv_le_one₀ pos).mpr lo
  have conc := strictConcaveOn_sin_Icc.concaveOn.2 (x := (0:ℝ)) (y := b)
    ⟨le_rfl,pi_pos.le⟩ ⟨hb,by linarith [pi_pos]⟩ (sub_nonneg.mpr inv1) inv0 (sub_add_cancel _ _)
  have low : sin b / L ≤ sin (b/L) := by simpa [smul_eq_mul,div_eq_inv_mul] using conc
  have bound' := (div_le_iff₀ pos).mp (low.trans mono)
  change 2*R*sin b ≤ L*(2*R*sin a)
  nlinarith only [mul_nonneg radius (sub_nonneg.mpr bound')]

open Intersections in
theorem polar_chord (o b : Pair ℝ) {v R : ℝ} (unit : 3*v^2=1) (radius : 0 ≤ R)
    (scale : distanceSq b o = R^2) (u t : ℝ) :
    dist (euclidean (polar o b v 1 u)) (euclidean (polar o b v 1 t)) =
      2*R*sin (dist (u : Angle) (t : Angle)/2) := by
  let d := dist (u : Angle) (t : Angle)
  have eq : cos d = cos (u-t) := by
    dsimp [d]; rw [dist_eq_norm,angle_norm,cos_abs,Angle.cos_toReal,← Angle.coe_sub,Angle.cos_coe]
  have positive : 0 ≤ sin (d/2) := sin_nonneg_of_nonneg_of_le_pi
    (div_nonneg dist_nonneg (by norm_num)) (by dsimp [d]; linarith [angle_dist_le (u : Angle) (t : Angle),pi_pos])
  apply (sq_eq_sq₀ dist_nonneg (mul_nonneg (by linarith) positive)).mp
  rw [euclidean_dist_sq,polar_dist o b unit,scale,← eq,show d=2*(d/2) by ring,cos_two_mul]
  rw [show 2*(d/2)/2=d/2 by ring]
  linear_combination -4*R^2*(sin_sq_add_cos_sq (d/2))

theorem chord_eq_max {R : ℝ} (radius : 0 ≤ R) (p q : Torus) :
    chord R p q = max (2*R*sin (dist p.1 q.1/2)) (2*R*sin (dist p.2 q.2/2)) := by
  have mono (a b c d : Angle) (h : dist a b ≤ dist c d) :
      2*R*sin (dist a b/2) ≤ 2*R*sin (dist c d/2) := by
    apply mul_le_mul_of_nonneg_left _ (by linarith)
    exact sin_le_sin_of_le_of_le_pi_div_two (by linarith [dist_nonneg (x := a) (y := b),pi_pos])
      (by linarith [angle_dist_le c d]) (by linarith)
  unfold chord
  rw [Prod.dist_eq]
  rcases le_total (dist p.1 q.1) (dist p.2 q.2) with h | h
  · rw [max_eq_right h,max_eq_right (mono _ _ _ _ h)]
  · rw [max_eq_left h,max_eq_left (mono _ _ _ _ h)]

theorem factors_closed (n : ℕ) :
    ((factors n).1 : ℝ) = ((1+sqrt 2)^(n+1)+(1-sqrt 2)^(n+1))/2 := by
  induction n using Nat.twoStepInduction with
  | zero => simp [factors]
  | one => norm_num [factors]; nlinarith [sq_sqrt (by norm_num : (0:ℝ) ≤ 2)]
  | more n ih jh =>
    rw [factors_recurrence,Nat.cast_add,Nat.cast_mul,Nat.cast_ofNat,jh,ih]
    have root := sq_sqrt (by norm_num : (0:ℝ) ≤ 2)
    rw [show n+2+1=(n+1)+1+1 by omega]
    simp only [pow_succ (1+sqrt 2) (n+1),pow_succ (1-sqrt 2) (n+1),
      pow_succ (1+sqrt 2) (n+1+1),pow_succ (1-sqrt 2) (n+1+1)]
    linear_combination -(((1+sqrt 2)^(n+1)+(1-sqrt 2)^(n+1))/2)*root

end
end RelationalCrypto.AngularSwing
