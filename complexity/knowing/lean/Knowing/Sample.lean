import Knowing.Sparse

/-! # The joint probability of retaining enough rows and no forbidden pair -/

noncomputable section
open scoped Classical
namespace Knowing.Split
open Finset
variable {V : Type} [Fintype V] [DecidableEq V]

def chosen (G : V → Bool) := univ.filter (fun i => G i = true)

private theorem moment (p : ℝ) :
    (∑ G : V → Bool, mass p G * (1/2:ℝ)^(chosen G).card) = (1-p/2)^Fintype.card V := by
  let f (_ : V) (b : Bool) := coin p b * (if b then (1/2:ℝ) else 1)
  calc
    _ = ∑ G : V → Bool, ∏ i, f i (G i) := by
      apply sum_congr rfl
      intro G _
      unfold f
      rw [prod_mul_distrib,← prod_filter,prod_const]
      rfl
    _ = ∏ i : V, ∑ b, f i b := (Fintype.prod_sum f).symm
    _ = _ := by
      have h (i : V) : ∑ b, f i b = 1-p/2 := by simp [f,coin]; ring
      simp only [h,prod_const,card_univ]

theorem tail {p : ℝ} (hp : 0 ≤ p) (hp' : p ≤ 1) (k : ℕ) :
    prob p (fun G : V → Bool => (chosen G).card < k) ≤ 2^k * (1-p/2)^Fintype.card V := by
  rw [← moment,mul_sum]
  apply sum_le_sum
  intro G _
  have h := mass_nonneg hp hp' G
  split
  next hk =>
    have b := pow_le_pow_of_le_one (by norm_num : (0:ℝ) ≤ 1/2) (by norm_num) hk.le
    refine le_trans ?_ (mul_le_mul_of_nonneg_left
      (mul_le_mul_of_nonneg_left b h) (by positivity))
    rw [one_div, inv_pow]
    field_simp
    exact le_rfl
  next => positivity

def hitRate (n k w : ℕ) (p : ℝ) := (1-p^2)^w - 2^k * (1-p/2)^n

theorem sampling {p : ℝ} (hp : 0 ≤ p) (hp' : p ≤ 1) (k : ℕ)
    (σ : Equiv.Perm V) (Z : Finset (V × V)) (legal : ∀ i, (i,σ i) ∉ Z)
    {w : ℕ} (hw : Z.card ≤ w) :
    hitRate (Fintype.card V) k w p ≤
      prob p (fun G => k ≤ (chosen G).card ∧ clean σ Z G) := by
  let large (G : V → Bool) := k ≤ (chosen G).card
  have upper : prob p (fun G => clean σ Z G ∧ ¬ large G) ≤ 2^k * (1-p/2)^Fintype.card V :=
    le_trans (prob_mono hp hp' (fun G h => lt_of_not_ge h.2)) (tail hp hp' k)
  have lower := le_trans (pow_le_pow_of_le_one (by nlinarith : 0 ≤ 1-p^2)
    (by nlinarith) hw) (clean_bound hp hp' σ Z legal)
  rw [prob_split p _ large] at lower
  have eq : (fun G => k ≤ (chosen G).card ∧ clean σ Z G) =
      fun G => clean σ Z G ∧ large G := funext (fun _ => propext and_comm)
  rw [eq,hitRate]
  linarith

end Knowing.Split
