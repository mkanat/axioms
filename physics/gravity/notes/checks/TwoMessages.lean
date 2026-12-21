import Mathlib.Analysis.Real.Sqrt
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds
import Mathlib.Tactic.FieldSimp
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

/-! If the output on two equally split paths is a finite mixture of products,
the mean of four conditional contrasts is limited by the mutual phase.
The translation to a single observed contrast needs the symmetry assumption
in the note. The last result compares two different flight windows. -/
set_option autoImplicit false
noncomputable section

namespace Gravity.TwoMessages
open Finset

structure Reading where
  x : ℝ
  y : ℝ
  z : ℝ
  ball : x^2 + y^2 + z^2 ≤ 1

def mixed (a b : Reading) : ℝ := a.y*b.z + a.z*b.y

/-- The two cross terms are bounded together. The free tangent point h
will be the mean in-phase component of the two local readings. -/
theorem local_bound (a b : Reading) (h : ℝ) :
    mixed a b ≤ 1+h^2-h*(a.x+b.x) := by
  unfold mixed
  nlinarith [a.ball, b.ball, sq_nonneg (a.x-h), sq_nonneg (b.x-h),
             sq_nonneg (a.y-b.z), sq_nonneg (a.z-b.y)]

/-- s and c are sine and cosine of half the mutual phase. The two
observational sums follow by centering the two local phase references.
No equal loss hypothesis is used for the mean. -/
theorem visibility {ι : Type*} (t : Finset ι) (p : ι → ℝ) (a b : ι → Reading)
    (wp : ∀ i ∈ t, 0 ≤ p i) (one : ∑ i ∈ t, p i = 1)
    (v s c : ℝ) (hv : 0 ≤ v) (hs : s ≤ 1) (circle : s^2 + c^2 = 1)
    (inphase : ∑ i ∈ t, p i * ((a i).x+(b i).x) = 2*v*c)
    (opposite : ∑ i ∈ t, p i * mixed (a i) (b i) = 2*v*s) :
    v*(1+s) ≤ 1 := by
  have bound : ∑ i ∈ t, p i * mixed (a i) (b i) ≤
      ∑ i ∈ t, (p i * (1+(v*c)^2) - (v*c)*(p i*((a i).x+(b i).x))) := by
    apply sum_le_sum
    intro i hi
    calc
      _ ≤ p i * (1+(v*c)^2-v*c*((a i).x+(b i).x)) :=
        mul_le_mul_of_nonneg_left (local_bound _ _ _) (wp i hi)
      _ = _ := by ring
  rw [opposite, sum_sub_distrib, ← sum_mul, one, ← mul_sum, inphase] at bound
  have factor : 0 ≤ (1-v*(1+s))*(1+v*(1-s)) := by
    linear_combination bound - v^2 * circle
  have pos : 0 < 1+v*(1-s) := by
    linarith [mul_nonneg hv (sub_nonneg.mpr hs)]
  by_contra! bad
  exact (not_lt.mpr factor) (mul_neg_of_neg_of_pos (by linarith) pos)

/-- The two independent sign messages attain the bound. The common
in-phase component is x, and each other component has magnitude r. -/
theorem attain (s c v x r : ℝ) (circle : s^2+c^2=1)
    (op : v*(1+s)=1) (hx : x=v*c) (hr : r^2=v*s) :
    x^2 + r^2 + r^2 = 1 ∧ x^2 + (r^2)^2 = v^2 := by
  rw [hx, hr]
  constructor
  · linear_combination v^2 * circle + (1+v*(1-s)) * op
  · linear_combination v^2 * circle

/-- A joint reading with each alternative equally likely has zero mean
product of the imbalances. This makes the last term disappear on averaging. -/
def deficit (a b : Reading) := (1-a.x)+(1-b.x)
def side (a b : Reading) := (1-a.x)*b.z+(1-b.x)*a.z

theorem support (a b : Reading) (k l : ℝ) (circle : k^2/2+l^2=1) :
    0 ≤ deficit a b + k * side a b + l * mixed a b + k^2/2 * (a.z*b.z) := by
  let f := 1-a.x+k*a.z/2
  let q := 2-a.x+k*a.z
  let u := 1+k*a.z
  let v := l*a.z
  let w := k*f+l*a.y
  have qpos : 0 < q := by
    have ax : a.x^2+a.z^2 ≤ 1 := by nlinarith [a.ball, sq_nonneg a.y]
    have z : (a.x-k*a.z)^2 ≤ 1+k^2 := by
      nlinarith [sq_nonneg (k*a.x+a.z), mul_le_mul_of_nonneg_left ax (sq_nonneg k)]
    dsimp [q]
    nlinarith [sq_nonneg l]
  have slack : u^2+v^2+w^2 ≤ q^2 := by
    have h : q^2 - (u^2+v^2+w^2) = 1-(a.x^2+a.y^2+a.z^2) + 2*(l*f-k*a.y/2)^2 := by
      dsimp [q, u, v, w, f]
      linear_combination -(a.z^2+2*(1-a.x+k*a.z/2)^2+a.y^2)*circle
    linarith [a.ball, sq_nonneg (l*f-k*a.y/2)]
  have scale : 0 ≤ q-u*b.x+v*b.y+w*b.z := by
    apply nonneg_of_mul_nonneg_right _ (show 0 < 2*q by linarith)
    nlinarith only [slack, mul_le_mul_of_nonneg_left b.ball (sq_nonneg q),
      sq_nonneg (q*b.x-u), sq_nonneg (q*b.y+v), sq_nonneg (q*b.z+w)]
  dsimp [q, u, v, w, f] at scale
  unfold deficit side mixed
  linarith only [scale]

/-- The weighted means D, P, Q lie in an elliptical cone. -/
theorem cone {ι : Type*} (t : Finset ι) (p : ι → ℝ) (a b : ι → Reading)
    (wp : ∀ i ∈ t, 0 ≤ p i)
    (zz : ∑ i ∈ t, p i*((a i).z*(b i).z) = 0)
    (D P Q : ℝ)
    (hd : ∑ i ∈ t, p i * deficit (a i) (b i) = D)
    (hp : ∑ i ∈ t, p i * side (a i) (b i) = P)
    (hq : ∑ i ∈ t, p i * mixed (a i) (b i) = Q) :
    2*P^2 + Q^2 ≤ D^2 := by
  by_contra! bad
  let m := Real.sqrt (2*P^2+Q^2)
  have hm : m^2 = 2*P^2+Q^2 := Real.sq_sqrt (by nlinarith)
  have pos : 0 < m := Real.sqrt_pos.mpr (by nlinarith)
  let k := -2*P/m
  let l := -Q/m
  have circle : k^2/2+l^2=1 := by
    dsimp [k,l]
    field_simp
    linarith
  have h : 0 ≤ ∑ i ∈ t, (p i * deficit (a i) (b i) + k*(p i * side (a i) (b i))
      + l*(p i * mixed (a i) (b i)) + k^2/2*(p i * ((a i).z*(b i).z))) := by
    apply sum_nonneg
    intro i hi
    convert mul_nonneg (wp i hi) (support (a i) (b i) k l circle) using 1
    ring
  simp only [sum_add_distrib, ← mul_sum, hd, hp, hq, zz, mul_zero, add_zero] at h
  have ke : k*m = -2*P := div_mul_cancel₀ _ pos.ne'
  have le : l*m = -Q := div_mul_cancel₀ _ pos.ne'
  have order : D < m := by nlinarith
  nlinarith only [mul_pos (sub_pos.mpr order) pos, mul_nonneg h pos.le,
    congrArg (fun x : ℝ => x*P) ke, congrArg (fun x : ℝ => x*Q) le, hm]

/-- v is the mean of the two contrasts with the other participant
on path zero. The other two complex readings have mean x + i y. -/
theorem disk (v x y : ℝ)
    (h : 2*(x-v)^2+(-y)^2 ≤ (2-v-x)^2) :
    (x-(3*v-2))^2+y^2 ≤ 8*(1-v)^2 := by
  linear_combination h

/-- Project the disk onto a line perpendicular to the other phase.
For nonpositive real part project onto the real axis instead. -/
theorem distance (v x y s c : ℝ) (hv : v ≤ 1)
    (circle : s^2+c^2=1)
    (proj : x*s-y*c ≤ 0)
    (h : (x-(3*v-2))^2+y^2 ≤ 8*(1-v)^2) :
    s ≤ (2*Real.sqrt 2+3*s)*(1-v) := by
  let X := x-(3*v-2)
  have a : ((3*v-2)*s ≤ -X*s+y*c) := by dsimp [X]; linarith
  have b : (-X*s+y*c)^2 ≤ 8*(1-v)^2 := by
    have key : (-X*s+y*c)^2+(X*c+y*s)^2 = X^2+y^2 := by
      linear_combination (X^2+y^2)*circle
    change X^2+y^2 ≤ _ at h
    linarith [sq_nonneg (X*c+y*s)]
  have t : (2*Real.sqrt 2*(1-v))^2 = 8*(1-v)^2 := by
    rw [mul_pow, mul_pow, Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 2)]
    ring
  have u : 0 ≤ 2*Real.sqrt 2*(1-v) :=
    mul_nonneg (mul_nonneg (by norm_num) (Real.sqrt_nonneg 2)) (sub_nonneg.mpr hv)
  nlinarith
/-- The projection s can be chosen as the sine for acute angles,
and as one when the real part is nonpositive. In either case s
dominates the angle as a fraction of a half turn. -/
theorem cost (v s d : ℝ) (hv : v ≤ 1)
    (hs : s ≤ 1) (hd : d ≤ s)
    (h : s ≤ (2*Real.sqrt 2+3*s)*(1-v)) :
    (3-2*Real.sqrt 2)*d ≤ 1-v := by
  have sq : Real.sqrt 2 ^ 2 = 2 := Real.sq_sqrt (by norm_num)
  have k : 0 < 3-2*Real.sqrt 2 := by nlinarith
  have m : d ≤ (2*Real.sqrt 2+3)*(1-v) := by
    nlinarith [mul_nonneg (sub_nonneg.mpr hs) (sub_nonneg.mpr hv)]
  have inv : (3-2*Real.sqrt 2)*(2*Real.sqrt 2+3) = 1 := by linarith
  simpa only [← mul_assoc, inv, one_mul] using mul_le_mul_of_nonneg_left m k.le

/-- v averages the two contrasts next to the reference corner.
The two opposite readings have mean x + i y. -/
theorem corner {ι : Type*} (t : Finset ι) (p : ι → ℝ) (a b : ι → Reading)
    (wp : ∀ i ∈ t, 0 ≤ p i)
    (zz : ∑ i ∈ t, p i*((a i).z*(b i).z) = 0)
    (v x y s c d : ℝ) (hv : v ≤ 1)
    (hd : ∑ i ∈ t, p i * deficit (a i) (b i) = 2-v-x)
    (hp : ∑ i ∈ t, p i * side (a i) (b i) = x-v)
    (hq : ∑ i ∈ t, p i * mixed (a i) (b i) = -y)
    (circle : s^2+c^2=1) (hs : s ≤ 1)
    (proj : x*s-y*c ≤ 0) (scale : d ≤ s) :
    (3-2*Real.sqrt 2)*d ≤ 1-v :=
  cost v s d hv hs scale (distance v x y s c hv circle proj
    (disk _ _ _ (cone t p a b wp zz _ _ _ hd hp hq)))


/-- Measured in radians, choose the smaller angle between the two
readings. A zero amplitude can be assigned either phase. -/
theorem angle (d u : ℝ) (hd : 0 ≤ d) (hp : d ≤ Real.pi) (hu : 0 ≤ u) :
    ∃ s c : ℝ, s^2+c^2 = 1 ∧ s ≤ 1 ∧
      u*Real.cos d*s - u*Real.sin d*c ≤ 0 ∧ d/Real.pi ≤ s := by
  rcases le_total d (Real.pi/2) with lo | hi
  · refine ⟨Real.sin d, Real.cos d, Real.sin_sq_add_cos_sq d,
            Real.sin_le_one _, by ring_nf; exact le_rfl, ?_⟩
    apply le_trans _ (Real.mul_le_sin hd lo)
    rw [div_mul_eq_mul_div]
    exact div_le_div_of_nonneg_right (by linarith) Real.pi_pos.le
  · refine ⟨1, 0, by norm_num, le_rfl, ?_, (div_le_one Real.pi_pos).mpr hp⟩
    have hc := Real.cos_nonpos_of_pi_div_two_le_of_le hi (by linarith [Real.pi_pos])
    simpa using mul_nonpos_of_nonneg_of_nonpos hu hc

/-- Same-envelope two-port readout. The port gain ratio and the two
horizontal amounts of material cancel from the cross product test. -/
theorem port_bound (A B P Q a b v : ℝ)
    (hA : 0 ≤ A) (hB : 0 ≤ B) (hP : 0 ≤ P) (hQ : 0 ≤ Q)
    (hv1 : v ≤ 1) (ha : -v ≤ a ∧ a ≤ v) (hb : -v ≤ b ∧ b ≤ v) :
    (A*P*(1+a))*(B*Q*(1-b))*(1-v)^2 ≤
      (B*P*(1-a))*(A*Q*(1+b))*(1+v)^2 := by
  have h : 0 ≤ (1-a)*(1+b)*(1+v)^2 - (1+a)*(1-b)*(1-v)^2 := by
    have hn : (1+a)*(1-b) ≤ (1+v)^2 := by
      rw [sq]
      exact mul_le_mul (by linarith) (by linarith) (by linarith) (by linarith)
    have hm : (1-v)^2 ≤ (1-a)*(1+b) := by
      rw [sq]
      exact mul_le_mul (by linarith) (by linarith) (by linarith) (by linarith)
    rw [sub_nonneg, mul_comm ((1+a)*(1-b))]
    exact mul_le_mul hm hn (mul_nonneg (by linarith) (by linarith))
      (mul_nonneg (by linarith) (by linarith))
  have h' := mul_nonneg (mul_nonneg (mul_nonneg hA hB) (mul_nonneg hP hQ)) h
  linear_combination h'

/-- The long separation squared covers four times the extra half-duration
times the shorter triangle. No assumption on the sign of the gradient. -/
theorem windows {ι : Type*} (t : Finset ι) (f g a : ι → ℝ)
    (d : ℝ) (hd : 0 ≤ d) (ff : ∀ i ∈ t, 0 ≤ f i)
    (cover : ∀ i ∈ t, 0 < f i → f i+d ≤ g i) :
    4*d*|∑ i ∈ t, f i*a i| ≤ ∑ i ∈ t, (g i)^2*|a i| := by
  calc
    _ ≤ 4*d*∑ i ∈ t, |f i*a i| :=
      mul_le_mul_of_nonneg_left (abs_sum_le_sum_abs _ _) (by linarith)
    _ ≤ _ := by
      rw [mul_sum]
      apply sum_le_sum
      intro i hi
      rw [abs_mul, abs_of_nonneg (ff i hi), ← mul_assoc]
      apply mul_le_mul_of_nonneg_right _ (abs_nonneg _)
      rcases (ff i hi).eq_or_lt with h | h
      · rw [← h, mul_zero]
        exact sq_nonneg _
      have key := mul_nonneg (sub_nonneg.mpr (cover i hi h))
        (show 0 ≤ g i + (f i+d) by linarith [cover i hi h])
      nlinarith [sq_nonneg (f i-d)]

end Gravity.TwoMessages
