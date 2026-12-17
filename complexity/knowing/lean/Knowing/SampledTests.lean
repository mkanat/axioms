import Knowing.MissCount
import Knowing.ScoreOverlap

/-! # From hitting changed blocks to a label with high overlap -/

noncomputable section
namespace Knowing.RandomCode
open Finset
open scoped Classical

open scoped BigOperators
variable {D U L : Type} [Fintype U] [Fintype L] [Nonempty U] [Nonempty L]

theorem corr_le (v w : L → Bool) : (𝔼 l, sign (v l) * sign (w l)) ≤ 1 := by
  refine expect_le univ_nonempty fun l _ => ?_
  cases v l <;> cases w l <;> norm_num [sign]

/-- First sample a group of blocks, then a parity test. Invalid samples
can have any behavior, as can samples on which the block readings agree. -/
theorem sample_corr (g : D → U × L → Bool) (valid : U → Prop)
    (hit : U → Prop) (x y : D) {b e r : ℝ} (pos : 0 ≤ b)
    (small : (𝔼 u, if valid u then (0:ℝ) else 1) ≤ e)
    (miss : (𝔼 u, if hit u then (0:ℝ) else 1) ≤ r)
    (low : ∀ u, valid u → hit u → (𝔼 l, sign (g x (u,l)) * sign (g y (u,l))) ≤ b) :
    ∑ i, sign (g x i) * sign (g y i) ≤ (Fintype.card (U × L) : ℝ) * (b+e+r) := by
  rw [← Fintype.card_mul_expect,pair_avg]
  apply mul_le_mul_of_nonneg_left _ (Nat.cast_nonneg _)
  have pt (u) : (𝔼 l, sign (g x (u,l)) * sign (g y (u,l))) ≤
      b + (if valid u then 0 else 1) + (if hit u then 0 else 1) := by
    have t := corr_le (fun l => g x (u,l)) (fun l => g y (u,l))
    by_cases a : valid u
    · by_cases p : hit u
      · simpa only [a,p,↓reduceIte,add_zero] using low u a p
      · simp only [a,p,↓reduceIte,add_zero]
        linarith
    · rw [ite_eq_right a]
      split <;> linarith
  refine (expect_le_expect (s:=univ) fun u _ => pt u).trans ?_
  rw [expect_add_distrib,expect_add_distrib,Fintype.expect_const]
  linarith only [small,miss]

variable [Fintype D]

/-- The neighborhood may ignore the coins of the source and compressor. -/
def sampled_spread (g : D → U × L → Bool) (valid : U → Prop) (hit : D → D → U → Prop)
    (close : D → D → Prop) {b e r B : ℝ} (pos : 0 ≤ b) (ep : 0 ≤ e) (rp : 0 ≤ r)
    (bp : 0 ≤ B) (few : ∀ x, ((univ.filter (close x)).card:ℝ) ≤ B)
    (small : (𝔼 u, if valid u then (0:ℝ) else 1) ≤ e)
    (miss : ∀ x y, ¬close x y → (𝔼 u, if hit x y u then (0:ℝ) else 1) ≤ r)
    (low : ∀ x y u, valid u → hit x y u →
      (𝔼 l, sign (g x (u,l)) * sign (g y (u,l))) ≤ b) :
    Spread g (b+e+r) B where
  close := close
  few := few
  small x y far := sample_corr g valid (hit x y) x y pos small (miss x y far) (low x y)
  nonneg := by positivity
  bound := bp

variable {W : Type} [Fintype W]

theorem failed_gap (g : D → U × L → Bool) (f : D → W) (s : Finset W)
    (valid : U → Prop) (hit : D → D → U → Prop)
    (close : D → D → Prop) {b e r B a c : ℝ} (pos : 0 ≤ b) (ep : 0 ≤ e) (rp : 0 ≤ r)
    (bp : 0 ≤ B) (few : ∀ x, ((univ.filter (close x)).card:ℝ) ≤ B)
    (small : (𝔼 u, if valid u then (0:ℝ) else 1) ≤ e)
    (miss : ∀ x y, ¬close x y → (𝔼 u, if hit x y u then (0:ℝ) else 1) ≤ r)
    (low : ∀ x y u, valid u → hit x y u →
      (𝔼 l, sign (g x (u,l)) * sign (g y (u,l))) ≤ b)
    (pa : 0 < a) (bound : b+e+r ≤ a^2)
    (space : ((s.card:ℝ)+1) * B ≤ 2*a^2 * Fintype.card D)
    (cheap : mass f sᶜ < (c-3*a) * Fintype.card D) :
    ∃ i, (2-c)*Fintype.card D < 2 * (levels g f i:ℝ) :=
  many_levels (sampled_spread g valid hit close pos ep rp bp few small miss low)
    f s pa bound space cheap

end Knowing.RandomCode
