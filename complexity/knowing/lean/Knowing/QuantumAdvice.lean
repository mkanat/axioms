import Knowing.AdviceEnergy

/-! # The dimension bound for an arbitrary quantum encoding of the hidden word -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Advice

variable {W X I : Type} [Fintype W] [Fintype X] [Fintype I]
    {ρ : ℝ} {f : W → X → ℝ}

theorem square (d : Spread f ρ) (a : Frame W I) {A : X → I → I → ℝ}
    (h : ∀ x, bounded (A x)) :
    (∑ w, ∑ x, f w x * a.response (A x) w)^2 ≤
      (Fintype.card X : ℝ)^2 * Fintype.card W *
        (Fintype.card I + ρ*Fintype.card W) := by
  let G (p : X × I × I) := a.observe (A p.1) p.2
  have eq : ∑ w, ∑ x, f w x * a.response (A x) w =
      ∑ p, signal f a.feature p * G p := by
    simp only [signal,sum_mul]
    rw [sum_comm (s:=univ) (t:=univ) (f:=fun p w => f w p.1 * a.feature w p.2 * G p)]
    apply sum_congr rfl
    intro w _
    rw [Fintype.sum_prod_type]
    apply sum_congr rfl
    intro x _
    rw [←a.factor]
    simp only [dot,mul_sum,G,mul_assoc]
  have cost : ∑ p, (G p)^2 ≤ (Fintype.card X : ℝ) * Fintype.card W := by
    rw [Fintype.sum_prod_type]
    apply (sum_le_sum (s:=univ) fun x _ => a.cost (h x)).trans_eq
    simp
  rw [eq]
  apply (sum_mul_sq_le_sq_mul_sq ..).trans
  apply (mul_le_mul (energy d a) cost (sum_nonneg fun _ _ => sq_nonneg _)
    ((sum_nonneg fun _ _ => sq_nonneg _).trans (energy d a))).trans_eq
  ring

/-- Apply to the subensemble of words on which there exists advice giving
correlation at least e. One may choose a different pure state at every word. -/
theorem list [Nonempty X] (d : Spread f ρ) (a : Frame W I) {A : X → I → I → ℝ}
    (h : ∀ x, bounded (A x)) {e : ℝ} (pos : 0 ≤ e)
    (wins : ∀ w, e * Fintype.card X ≤ ∑ x, f w x * a.response (A x) w) :
    (e^2 - ρ) * Fintype.card W ≤ (Fintype.card I : ℝ) := by
  cases isEmpty_or_nonempty W with
  | inl emp => simp
  | inr ne =>
    have less : (Fintype.card W:ℝ) * (e * Fintype.card X) ≤
        ∑ w, ∑ x, f w x * a.response (A x) w := by
      simpa only [sum_const,card_univ,nsmul_eq_mul] using sum_le_sum (s:=univ) fun w _ => wins w
    have bound := (pow_le_pow_left₀ (by positivity) less 2).trans (square d a h)
    have x : 0 < (Fintype.card X:ℝ) := Nat.cast_pos.mpr Fintype.card_pos
    have w : 0 < (Fintype.card W:ℝ) := Nat.cast_pos.mpr Fintype.card_pos
    apply le_of_mul_le_mul_left _ (show 0 < (Fintype.card X:ℝ)^2 * Fintype.card W by positivity)
    linarith only [bound]

end Advice

end Knowing.MarkedOracle
