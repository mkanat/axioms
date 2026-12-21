import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.LinearCombination

/-! Joint phases and interference before a reply. The four vectors are
the records left over on the four paths. The hypothesis on the two
inner products holds for arbitrary probe settings before a reply can
reach the source. The physical assumptions are in the research notes. -/
noncomputable section
set_option autoImplicit false
namespace PairRecord

theorem four (a0 a1 b0 b1 : ℝ) :
    (∃ u v w z : ℝ, w-u=a0 ∧ z-v=a1 ∧ v-u=b0 ∧ z-w=b1) ↔
    a1-a0=b1-b0 := by
  constructor
  · rintro ⟨u,v,w,z,h0,h1,h2,h3⟩
    linarith
  · intro h
    exact ⟨0,b0,a0,b0+a1,sub_zero _,by ring,sub_zero _,by linarith⟩

theorem shared (m n a b H : ℝ) (ha : a ≠ 0) (hb : b ≠ 0) (hh : H ≠ 0)
    (h : a*n*H=b*m*H) : m/a=n/b := by
  rw [div_eq_div_iff ha hb]
  linear_combination -(mul_right_cancel₀ hh h)

open scoped InnerProductSpace ComplexConjugate
variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℂ E]
local notation "ip" => inner ℂ

def rest (e x : E) : E := x - ip e x • e

theorem projected (e x y : E) (he : ‖e‖=1) :
    ip (rest e x) (rest e y) = ip x y - ip x e * ip e y := by
  simp only [rest, inner_sub_left, inner_sub_right, inner_smul_left, inner_smul_right,
    inner_conj_symm, inner_self_eq_norm_sq_to_K, he, RCLike.ofReal_one]
  ring

theorem length (e x : E) (he : ‖e‖=1) (hx : ‖x‖=1) :
    ‖rest e x‖ = √(1-‖ip x e‖^2) := by
  have sq : ‖rest e x‖^2 = 1-‖ip x e‖^2 := by
    apply Complex.ofReal_inj.mp
    rw [Complex.ofReal_pow]
    have h : ip (rest e x) (rest e x) = (‖rest e x‖:ℂ)^2 := inner_self_eq_norm_sq_to_K _
    rw [← h, projected e x x he,
      inner_self_eq_norm_sq_to_K, hx, RCLike.ofReal_one, Complex.ofReal_sub, Complex.ofReal_one,
      one_pow, ← inner_conj_symm e x, Complex.mul_conj, Complex.sq_norm]
  rw [← sq, Real.sqrt_sq (norm_nonneg _)]

def lost (z : ℂ) := √(1-‖z‖^2)

theorem disk (e x y : E) (he : ‖e‖=1) (hx : ‖x‖=1) (hy : ‖y‖=1) :
    ‖ip x y - ip x e * ip e y‖ ≤ lost (ip x e) * lost (ip e y) := by
  rw [← projected e x y he]
  apply (norm_inner_le_norm _ _).trans
  unfold lost
  rw [length e x he hx, length e y he hy, norm_inner_symm y e]

theorem bound (x y z w : E)
    (hx : ‖x‖=1) (hy : ‖y‖=1) (hz : ‖z‖=1) (hw : ‖w‖=1)
    (h : ip x y = ip z w) :
    ‖ip x z - ip y w‖ * ‖ip x y‖ ≤ (lost (ip x z)+lost (ip y w))*lost (ip x y) := by
  have p := disk z x w hz hx hw
  have q := disk y x w hy hx hw
  rw [← h, norm_sub_rev] at p
  rw [← norm_mul, sub_mul, mul_comm (ip y w), add_mul, mul_comm (lost (ip y w))]
  exact (norm_sub_le_norm_sub_add_norm_sub _ (ip x w) _).trans (add_le_add p q)

/-- With endpoint weights a² and b² a chord loses D²a²b² in
squared radius. Here t is the real part of the endpoint overlap. -/
theorem chord (a b t : ℝ) (h : a^2+b^2=1) :
    1 - (a^4 + 2*t*a^2*b^2 + b^4) = (2-2*t)*a^2*b^2 := by
  linear_combination -(a^2+b^2+1)*h

theorem attained (a b c d : ℝ) (h : a^2+b^2=1) (k : c^2+d^2=1) :
    1-(a*c+b*d)^2=(a*d-b*c)^2 ∧
    (a^2-c^2)*(a*c+b*d) = (a*b+c*d)*(a*d-b*c) := by
  constructor
  · linear_combination -(c^2+d^2)*h-k
  · linear_combination a*c*(h-k)

theorem perfect (a b t : ℂ) (ha : ‖a‖=1) (hb : ‖b‖=1) (hne : a ≠ b)
    (h : ‖a-b‖*‖t‖ ≤ (lost a + lost b)*lost t) : t=0 := by
  simp [lost, ha, hb] at h
  by_contra hne'
  exact (not_lt_of_ge h) (mul_pos (norm_pos_iff.mpr (sub_ne_zero.mpr hne))
    (norm_pos_iff.mpr hne'))

end PairRecord
