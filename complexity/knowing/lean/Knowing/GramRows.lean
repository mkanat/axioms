import Knowing.Masks
import Mathlib.LinearAlgebra.Matrix.SchurComplement
import Mathlib.LinearAlgebra.Matrix.PosDef

/-!
# Which directions are essential to a table of feature rows?

Work with the sum of outer products of the retained rows. All choices
will be made by comparing integer determinants. Real vectors are used
only to prove what the choices certify.
-/

noncomputable section
namespace Knowing.Table
open Matrix Finset
open scoped Classical

variable {I J : Type} [Fintype J] {R : Type} [CommRing R]

def moment (V : I → J → R) (s : Finset I) : Matrix J J R :=
  ∑ i ∈ s, vecMulVec (V i) (V i)

def combine (V : I → J → R) (s : Finset I) (h : I → R) (j : J) :=
  ∑ i ∈ s, h i * V i j

omit [Fintype J] in
theorem moment_apply (V : I → J → R) (s : Finset I) (a b : J) :
    moment V s a b = ∑ i ∈ s, V i a * V i b := by
  simp [moment,Matrix.sum_apply,vecMulVec_apply]

theorem moment_vec (V : I → J → R) (s : Finset I) (w : J → R) :
    moment V s *ᵥ w = combine V s (fun i => V i ⬝ᵥ w) := by
  ext a
  simp only [mulVec,dotProduct,moment_apply,combine,sum_mul]
  rw [sum_comm]
  exact sum_congr rfl fun _ _ => sum_congr rfl fun _ _ => by ring

theorem dot_combine (V : I → J → R) (s : Finset I) (h : I → R) (w : J → R) :
    combine V s h ⬝ᵥ w = ∑ i ∈ s, h i * (V i ⬝ᵥ w) := by
  simp only [dotProduct,combine,sum_mul,mul_sum]
  rw [sum_comm]
  exact sum_congr rfl fun _ _ => sum_congr rfl fun _ _ => by ring

omit [Fintype J] in
theorem erase_moment (V : I → J → R) {s : Finset I} {i : I} (hi : i ∈ s) :
    moment V (s.erase i) = moment V s + vecMulVec (V i) (-V i) := by
  ext a b
  rw [Matrix.add_apply,moment_apply,moment_apply]
  have h := add_sum_erase s (fun x => V x a * V x b) hi
  simp only [vecMulVec_apply,Pi.neg_apply,mul_neg]
  rw [← h]; ring

variable {V : I → J → ℝ} {s : Finset I}

theorem outer_det {M : Matrix J J ℝ} (h : M.det ≠ 0) (u v : J → ℝ) :
    (M + vecMulVec u v).det = M.det * (1 + v ⬝ᵥ (M⁻¹ *ᵥ u)) := by
  rw [vecMulVec_eq Unit,det_add_replicateCol_mul_replicateRow (isUnit_iff_ne_zero.mpr h)]
  rw [Matrix.mul_assoc,det_unique (n:=Unit)]
  simp [Matrix.mul_apply,mulVec,dotProduct]

omit [Fintype J] in
theorem moment_psd (V : I → J → ℝ) (s : Finset I) : (moment V s).PosSemidef := by
  apply posSemidef_sum
  intro i _
  simpa using posSemidef_vecMulVec_self_star (V i)

def solve (V : I → J → ℝ) (s : Finset I) (z : J → ℝ) := (moment V s)⁻¹ *ᵥ z

def form (V : I → J → ℝ) (s : Finset I) (a b : J → ℝ) := a ⬝ᵥ solve V s b

theorem drop_det (h : (moment V s).det ≠ 0) {i : I} (hi : i ∈ s) :
    (moment V (s.erase i)).det =
      (moment V s).det * (1 - form V s (V i) (V i)) := by
  rw [erase_moment V hi,outer_det h,neg_dotProduct,sub_eq_add_neg]
  rfl

theorem recover (h : (moment V s).det ≠ 0) (z : J → ℝ) :
    combine V s (fun i => form V s (V i) z) = z := by
  change combine V s (fun i => V i ⬝ᵥ solve V s z) = z
  rw [← moment_vec,solve,mulVec_mulVec,mul_nonsing_inv _ (isUnit_iff_ne_zero.mpr h),one_mulVec]

theorem form_inner (h : (moment V s).det ≠ 0) (a b : J → ℝ) :
    form V s a b = ∑ i ∈ s, form V s (V i) a * form V s (V i) b := by
  exact (congrArg (· ⬝ᵥ solve V s b) (recover h a).symm).trans (dot_combine ..)

theorem form_symm (h : (moment V s).det ≠ 0) (a b : J → ℝ) :
    form V s a b = form V s b a := by
  rw [form_inner h a b,form_inner h b a]
  exact sum_congr rfl fun _ _ => mul_comm _ _

theorem energy (h : (moment V s).det ≠ 0) (z : J → ℝ) :
    form V s z z = ∑ i ∈ s, form V s (V i) z ^ 2 := by
  simp only [sq]
  exact form_inner h _ _

theorem correlation (h : (moment V s).det ≠ 0) (a b : J → ℝ) :
    form V s a b ^ 2 ≤ form V s a a * form V s b b := by
  rw [form_inner h a b,energy h a,energy h b]
  exact sum_mul_sq_le_sq_mul_sq ..

theorem expand (V : I → J → ℝ) (s : Finset I) (a : I → ℝ) (z : J → ℝ) :
    form V s (combine V s a) z = ∑ i ∈ s, a i * form V s (V i) z :=
  dot_combine ..


theorem leverages (h : (moment V s).det ≠ 0) :
    ∑ i ∈ s, form V s (V i) (V i) = (Fintype.card J : ℝ) := by
  have e : (moment V s)⁻¹ * (moment V s) = 1 :=
    nonsing_inv_mul _ (isUnit_iff_ne_zero.mpr h)
  calc
    _ = ∑ j, ((moment V s)⁻¹ * (moment V s)) j j := by
      simp only [form,solve,dotProduct,Matrix.mul_apply,mulVec,moment_apply,mul_sum]
      rw [sum_comm]
      apply sum_congr rfl
      intro j _
      rw [sum_comm]
      exact sum_congr rfl fun _ _ => sum_congr rfl fun _ _ => by ring
    _ = _ := by simp [e]

theorem essential (h : (moment V s).det ≠ 0) {i : I} (hi : i ∈ s)
    (eq : form V s (V i) (V i) = 1) (a : I → ℝ) :
    form V s (V i) (combine V s a) = a i := by
  have zero : ∑ j ∈ s.erase i, form V s (V j) (V i) ^ 2 = 0 := by
    have p := energy h (V i)
    rw [← add_sum_erase _ _ hi,eq] at p
    linarith
  have rest := (sum_eq_zero_iff_of_nonneg
    (s:=s.erase i) (f:=fun j => form V s (V j) (V i) ^ 2)
    (fun _ _ => sq_nonneg _)).mp zero
  rw [form_symm h,expand,← add_sum_erase _ _ hi,eq]
  rw [sum_eq_zero (fun j hj => mul_eq_zero_of_right _ (sq_eq_zero_iff.mp (rest j hj)))]
  ring

theorem energy_sum {Y : Type} [Fintype Y] (h : (moment V s).det ≠ 0)
    (sign : Y → I → ℝ) :
    ∑ y, form V s (combine V s (sign y)) (combine V s (sign y)) =
      ∑ i ∈ s, ∑ j ∈ s, (∑ y, sign y i * sign y j) * form V s (V j) (V i) := by
  calc
    _ = ∑ y, ∑ i ∈ s, ∑ j ∈ s, sign y i * sign y j * form V s (V j) (V i) := by
      apply sum_congr rfl
      intro y _
      rw [expand]
      apply sum_congr rfl
      intro i _
      rw [form_symm h,expand,mul_sum]
      exact sum_congr rfl fun _ _ => by ring
    _ = _ := by
      rw [sum_comm]
      apply sum_congr rfl
      intro i _
      rw [sum_comm]
      simp only [sum_mul]

theorem annihilates (h : (moment V s).det ≠ 0) (a : I → ℝ) (w : J → ℝ) :
    ∑ i ∈ s, (a i - form V s (V i) (combine V s a)) * (V i ⬝ᵥ w) = 0 := by
  simp only [sub_mul,sum_sub_distrib,← dot_combine,recover h,sub_self]

end Knowing.Table
