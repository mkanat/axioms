import Knowing.GramRows

/-!
# A Walsh column that cannot be the answer

Reserve some rows for auxiliary vectors. When each of those rows is
essential, the residual in the orthogonal complement vanishes there.
Only the genuine rows enter the contradiction.
-/

noncomputable section
namespace Knowing.Table
open Matrix Finset Batch
open scoped Classical

variable {r : ℕ} {I J : Type} [Fintype J]

def walsh (y x : Masks r) : ℝ := if x ⬝ᵥ y then -1 else 1

theorem walsh_product (a b : Masks r) :
    ∑ y, walsh y a * walsh y b =
      if a = b then (Fintype.card (Masks r) : ℝ) else 0 := by
  have e := congrArg (fun A : Matrix (Masks r) (Masks r) ℝ => A a b)
    (Cslib.Communication.signMatrix_dotProduct_mul_self ℝ (ι:=Fin r))
  simp only [Matrix.mul_apply,Matrix.smul_apply,Matrix.one_apply,smul_eq_mul,
    Cslib.Communication.signMatrix_apply] at e
  have size : Fintype.card (Masks r) = 2^r := by simp [Masks]
  simp only [walsh,dotProduct_comm b,size]
  simpa [mul_ite] using e

variable {V : Masks r → J → ℝ} {s : Finset (Masks r)}

theorem low_energy (h : (moment V s).det ≠ 0) :
    ∃ y, form V s (combine V s (walsh y)) (combine V s (walsh y)) ≤
      (Fintype.card J : ℝ) := by
  by_contra! high
  have e := sum_lt_sum_of_nonempty (univ_nonempty (α:=Masks r)) (fun y _ => high y)
  rw [energy_sum h,sum_const,card_univ,nsmul_eq_mul,← leverages h,mul_sum] at e
  refine (not_le_of_gt e) (sum_le_sum fun i hi => le_of_eq ?_)
  simp [walsh_product,hi]

variable {U : I → J → ℝ} {t markers : Finset I}

def Balanced (U : I → J → ℝ) (t markers : Finset I) :=
  ∀ i ∈ t, form U t (U i) (U i) = 1 ∨
    (i ∉ markers ∧ 2 * (Fintype.card J : ℝ) * form U t (U i) (U i) ≤ 1)

theorem short_projection {a : I → ℝ} (h : (moment U t).det ≠ 0)
    (low : form U t (combine U t a) (combine U t a) ≤ (Fintype.card J : ℝ))
    {i : I} (small : 2 * (Fintype.card J : ℝ) * form U t (U i) (U i) ≤ 1) :
    form U t (U i) (combine U t a) ^ 2 < 1 := by
  have nonneg : 0 ≤ form U t (U i) (U i) := by
    rw [energy h]
    exact sum_nonneg (fun _ _ => sq_nonneg _)
  apply (correlation h _ _).trans_lt
  exact (mul_le_mul_of_nonneg_left low nonneg).trans_lt (by linarith)

theorem impossible {a : I → ℝ} (h : (moment U t).det ≠ 0)
    (large : Fintype.card J < t.card)
    (bal : Balanced U t markers) (bits : ∀ i, a i = -1 ∨ a i = 1)
    (low : form U t (combine U t a) (combine U t a) ≤ (Fintype.card J : ℝ))
    (w : J → ℝ) (fit : ∀ i ∈ t, i ∉ markers → 0 < a i * (U i ⬝ᵥ w)) : False := by
  let p := fun i => form U t (U i) (combine U t a)
  have more : (Fintype.card J : ℝ) < ∑ i ∈ t, (1:ℝ) := by simpa using large
  have gap : ∃ i ∈ t, p i ^ 2 < 1 := by
    by_contra! all
    rw [energy h] at low
    exact (not_le_of_gt more) ((sum_le_sum all).trans low)
  have diff (i : I) (hi : i ∈ t) : (a i - p i) * (U i ⬝ᵥ w) = 0 ∧ p i = a i ∨
      0 < (a i - p i) * (U i ⬝ᵥ w) := by
    rcases bal i hi with eq|⟨real,small⟩
    · have d : p i = a i := essential h hi eq a
      left; simp [d]
    have bound : p i ^ 2 < 1 := short_projection h low small
    have sign := fit i hi real
    right
    rcases bits i with b|b <;> rw [b] at sign ⊢
    · exact mul_pos_of_neg_of_neg (by nlinarith [sq_nonneg (p i+1)]) (by linarith)
    exact mul_pos (by nlinarith [sq_nonneg (p i-1)]) (by linarith)
  obtain ⟨i,hi,lt⟩ := gap
  have pos : 0 < ∑ i ∈ t, (a i - p i) * (U i ⬝ᵥ w) := by
    apply sum_pos'
    · exact fun j hj => (diff j hj).elim (fun e => e.1.ge) (fun l => l.le)
    refine ⟨i,hi,(diff i hi).resolve_left fun e => ?_⟩
    rcases bits i with b|b <;> rw [e.2,b] at lt <;> norm_num at lt
  exact pos.ne' (annihilates h _ _)

end Knowing.Table
