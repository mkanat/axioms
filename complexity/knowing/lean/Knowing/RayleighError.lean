import Knowing.ShiftCosts

/-! # Control the loss in the Rayleigh quotient without an eigengap -/

noncomputable section
namespace Knowing.SpectralCode
open Finset
open scoped Classical

variable {V : Type*} [Fintype V]

def deficit (A : V → V → ℝ) (L : ℝ) (x : V → ℝ) := L*square x - form A x

def scaled (b : ℝ) (x : V → ℝ) : V → ℝ := fun i => b * x i

private theorem split (A : V → V → ℝ) (L b : ℝ) (w x : V → ℝ) :
    128 * deficit A L w + deficit A L (scaled (129*b) x - w) =
    16512*b^2*deficit A L x + 129*deficit A L (w - scaled b x) := by
  have h : 128 * square w + square (scaled (129*b) x - w) =
      16512*b^2*square x + 129*square (w - scaled b x) := by
    simp only [square,mul_sum,← sum_add_distrib,Pi.sub_apply,scaled]
    exact sum_congr rfl fun _ _ => by ring
  have p : 128 * form A w + form A (scaled (129*b) x - w) =
      16512*b^2*form A x + 129*form A (w - scaled b x) := by
    simp only [form,mul_sum,← sum_add_distrib,Pi.sub_apply,scaled]
    exact sum_congr rfl fun _ _ => sum_congr rfl fun _ _ => by ring
  unfold deficit
  linarith [congrArg (L * ·) h]

theorem project (w x : V → ℝ) {b : ℝ}
    (proj : b * square x = ∑ i, w i * x i) :
    square (w - scaled b x) = square w - b^2*square x ∧
    square (w - scaled b x) * square x ≤ square (w-x) * square w := by
  have q (d : ℝ) : square (w - scaled d x) =
      square w - 2*d*(∑ i, w i * x i) + d^2*square x := by
    simp only [square,mul_sum,← sum_sub_distrib,← sum_add_distrib,Pi.sub_apply,scaled]
    exact sum_congr rfl fun _ _ => by ring
  have e := q 1
  rw [show scaled 1 x = x by ext i; simp [scaled],← proj] at e
  rw [q b,← proj,e]
  constructor
  · ring
  · linarith [sq_nonneg (square w - b*square x)]


theorem square_nonneg (x : V → ℝ) : 0 ≤ square x :=
  sum_nonneg fun _ _ => sq_nonneg _

/-- L may be the next integer above the operator norm.
Only an additive one approximation to the extremal quotient is used. -/
theorem rayleigh {A : V → V → ℝ} {L : ℝ} (nonneg : 0 ≤ L)
    (bound : ∀ z, 0 ≤ deficit A L z ∧ deficit A L z ≤ 2*L*square z)
    {x w : V → ℝ} (pos : 0 < square x) (pw : 0 < square w)
    (near : deficit A L x ≤ square x) :
    L - 129 - 129*L/(64*square x)*square (w-x) ≤ form A w / square w := by
  let b := (∑ i, w i * x i) / square x
  have hp : b * square x = ∑ i, w i * x i := div_mul_cancel₀ _ pos.ne'
  obtain ⟨value,err⟩ := project w x hp
  have raw : 128 * deficit A L w ≤ 16512 * square w + 258 * L * square (w - scaled b x) := by
    have a := mul_le_mul_of_nonneg_left near (sq_nonneg b)
    have c := square_nonneg (w - scaled b x)
    linarith only [a,c,split A L b w x,value,(bound (scaled (129*b) x - w)).1,
      (bound (w - scaled b x)).2]
  rw [le_div_iff₀ pw]
  unfold deficit at raw
  field_simp
  linarith only [mul_le_mul_of_nonneg_right raw pos.le,mul_le_mul_of_nonneg_left err nonneg]

end Knowing.SpectralCode
