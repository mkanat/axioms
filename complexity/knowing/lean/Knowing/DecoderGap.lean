import Knowing.MessageTail

/-! # Which labels an arbitrary decoder rules out -/

noncomputable section
namespace Knowing.RandomCode
open Finset
open scoped Classical

variable {D I W : Type} [Fintype D] [Fintype W]
variable (g : D → I → Bool) (f : D → W)

private theorem scaled (x z : ℝ) (hz : |z| ≤ 1) : x * z ≤ |x| := by
  refine (le_abs_self _).trans ?_
  rw [abs_mul]
  exact mul_le_of_le_one_right (abs_nonneg _) hz

theorem predict (b : W → Bool) (i : I) :
    ∑ x, sign (g x i) * sign (b (f x)) ≤ ∑ w, excess g (fiber f w) i := by
  rw [← sum_fiberwise univ f]
  refine sum_le_sum fun w _ => ?_
  calc
    _ = (∑ x ∈ fiber f w, sign (g x i)) * sign (b w) := by
      rw [sum_mul]
      exact sum_congr rfl fun x hx => by rw [(mem_filter.mp hx).2]
    _ ≤ _ := scaled _ _ (sign_abs _).le

theorem centered (b : W → Bool) (i : I) (z : ℝ) (hz : |z| ≤ 1) :
    ∑ x, sign (g x i) * (sign (b (f x)) - z) ≤ score g f i := by
  simp_rw [mul_sub]
  rw [sum_sub_distrib,← sum_mul,sub_eq_add_neg,← mul_neg]
  exact add_le_add (predict g f b i) (scaled _ _ (by rwa [abs_neg]))

def accepts (d : D → Bool) : ℝ := ((univ.filter fun x => d x).card : ℝ)

theorem signs (d : D → Bool) :
    ∑ x, sign (d x) = 2 * accepts d - Fintype.card D := by
  have per (x) : sign (d x) = 2 * (if d x then (1:ℝ) else 0) - 1 := by
    cases d x <;> norm_num [sign]
  simp_rw [per]
  rw [sum_sub_distrib,← mul_sum,← sum_filter,sum_const,sum_const,card_univ]
  simp [accepts]

variable {X R : Type} [Fintype X] [Fintype R]

/-- The sampling of X can be biased. R is the independent tape used
in the actual compression, drawn afresh after X is fixed. -/
theorem decoder_gap (v : X → I → Bool) (w : X × R → W) (b : W → Bool) (i : I)
    {q p : ℝ} (qp : 0 ≤ q) (ph : p ≤ 1) (order : q ≤ p)
    (no : ∀ x, v x i = false → accepts (fun r => b (w (x,r))) ≤ q * Fintype.card R)
    (yes : ∀ x, v x i = true → p * Fintype.card R ≤ accepts (fun r => b (w (x,r)))) :
    (p-q) * Fintype.card (X × R) ≤ score (fun x => v x.1) w i := by
  have hz : |p+q-1| ≤ 1 := abs_le.mpr (by constructor <;> linarith)
  apply le_trans _ (centered _ w b i _ hz)
  rw [Fintype.sum_prod_type]
  have step (x : X) :
      (p-q) * Fintype.card R ≤
        ∑ r, sign (v x i) * (sign (b (w (x,r))) - (p+q-1)) := by
    rw [← mul_sum,sum_sub_distrib,sum_const,card_univ,nsmul_eq_mul,
      signs (fun r => b (w (x,r)))]
    cases h : v x i
    · rw [show sign false = -1 by rfl]
      linarith only [no x h]
    · rw [show sign true = 1 by rfl]
      linarith only [yes x h]
  refine le_trans ?_ (sum_le_sum fun x _ => step x)
  rw [sum_const,card_univ,nsmul_eq_mul,Fintype.card_prod,Nat.cast_mul]
  exact le_of_eq (by ring)

end Knowing.RandomCode
