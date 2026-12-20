import Mathlib.Topology.Instances.RealVectorSpace
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Module

/-! The ten starting velocities of the falling probes.
These are statements about functions of a step in a drawing. Continuity
and the hypothesis about second differences are explicit assumptions. -/

set_option autoImplicit false
noncomputable section
namespace TenVelocities

variable {V : Type*} [AddCommGroup V]

/-- Move two trials equally far from their middle step. The change
of the sum of their readings is independent of the middle step. -/
def SameLoss (f : V → ℝ) : Prop :=
  ∀ x d : V, f (x+d) + f (x-d) - 2*f x = f d + f (-d) - 2*f 0

/-- The part of the reading involving both steps. -/
def mix (f : V → ℝ) (y x : V) : ℝ :=
  f (x+y) - f x - f y + f 0

theorem mix_symm (f : V → ℝ) (x y : V) : mix f x y = mix f y x := by
  unfold mix
  rw [add_comm y x]
  ring

variable [Module ℝ V]

private lemma additive {g : V → ℝ} (hg : g 0 = 0)
    (hc : ∀ x d : V, g (x+d) + g (x-d) = 2*g x) :
    ∀ x y : V, g (x+y) = g x + g y := by
  intro x y
  let m := (1/2 : ℝ) • (x+y)
  let d := (1/2 : ℝ) • (x-y)
  have h := hc m d
  have k := hc m m
  rw [show m+d = x by unfold m d; module,
      show m-d = y by unfold m d; module] at h
  rw [show m+m = x+y by unfold m; module, sub_self, hg, add_zero] at k
  exact k.trans h.symm

theorem mix_add {f : V → ℝ} (h : SameLoss f) (y : V) :
    ∀ x z : V, mix f y (x+z) = mix f y x + mix f y z := by
  apply additive
  · simp [mix]
  intro x d
  have hd := h (x+y) d
  rw [show x+y+d = x+d+y by module, show x+y-d = x-d+y by module] at hd
  unfold mix
  linarith only [hd, h x d]

variable [TopologicalSpace V] [IsTopologicalAddGroup V] [ContinuousSMul ℝ V]

/-- Thus the mixed part is linear in one argument, and by symmetry in both. -/
theorem mix_scale {f : V → ℝ} (h : SameLoss f) (c : Continuous f)
    (y : V) (a : ℝ) (x : V) : mix f y (a • x) = a * mix f y x := by
  let m : V →+ ℝ := ⟨⟨mix f y, by simp [mix]⟩, mix_add h y⟩
  have cm : Continuous m := by
    change Continuous (fun z => f (z+y) - f z - f y + f 0)
    fun_prop
  exact map_real_smul m cm a x

/-- The three reference steps need only span the velocities of interest. -/
def Covers (i j k : V) : Prop :=
  ∀ x : V, ∃ a b c : ℝ, x = a • i + b • j + c • k

omit [IsTopologicalAddGroup V] in
private lemma vanish {i j k : V} (sp : Covers i j k)
    {g : V → ℝ} (cg : Continuous g) (add : ∀ x y, g (x+y) = g x + g y)
    (hi : g i = 0) (hj : g j = 0) (hk : g k = 0) (x : V) : g x = 0 := by
  have gz : g 0 = 0 := by
    have h := add 0 0
    rw [zero_add] at h
    linarith
  let m : V →+ ℝ := ⟨⟨g, gz⟩, add⟩
  have scale (a : ℝ) (y : V) : g (a • y) = a * g y :=
    map_real_smul m cg a y
  obtain ⟨a,b,c,rfl⟩ := sp x
  rw [add, add, scale, scale, scale, hi, hj, hk]
  ring

/-- Apply this to the difference of two proposed readings. The ten
values are at zero, both signs of each step and the three pair sums. -/
theorem ten {f : V → ℝ} (h : SameLoss f) (cf : Continuous f)
    {i j k : V} (sp : Covers i j k) (h0 : f 0 = 0)
    (hi : f i = 0) (hj : f j = 0) (hk : f k = 0)
    (ni : f (-i) = 0) (nj : f (-j) = 0) (nk : f (-k) = 0)
    (ij : f (i+j) = 0) (ik : f (i+k) = 0) (jk : f (j+k) = 0) :
    ∀ x, f x = 0 := by
  have cm (y : V) : Continuous (mix f y) := by
    unfold mix
    fun_prop
  have diag (x : V) (hx : f x = 0) (nx : f (-x) = 0) : mix f x x = 0 := by
    have hh := h x x
    rw [sub_self] at hh
    unfold mix
    linarith
  have a : mix f i j = 0 := by rw [mix_symm]; simp [mix, ij, hi, hj, h0]
  have b : mix f i k = 0 := by rw [mix_symm]; simp [mix, ik, hi, hk, h0]
  have c : mix f j k = 0 := by rw [mix_symm]; simp [mix, jk, hj, hk, h0]
  have u := vanish sp (cm i) (mix_add h i) (diag i hi ni) a b
  have v := vanish sp (cm j) (mix_add h j) (by rw [mix_symm, a]) (diag j hj nj) c
  have w := vanish sp (cm k) (mix_add h k)
    (by rw [mix_symm, b]) (by rw [mix_symm, c]) (diag k hk nk)
  have all (x : V) := vanish sp (cm x) (mix_add h x)
    (by rw [mix_symm, u]) (by rw [mix_symm, v]) (by rw [mix_symm, w])
  apply vanish sp cf _ hi hj hk
  intro x y
  have hz := all y x
  unfold mix at hz
  linarith

/-- Algebra after contracting the field equation and taking a divergence.
The second assumption means at least one derivative of the trace is nonzero. -/
theorem pressure {a d : ℝ} (consistent : -a*d = (1-3*a)*d/2) (hd : d ≠ 0) :
    a = 1 := by
  have hz : (a-1)*d = 0 := by linarith
  exact sub_eq_zero.mp ((mul_eq_zero.mp hz).resolve_right hd)

end TenVelocities
