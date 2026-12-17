import Knowing.CodeEnergy

/-! # The probability of sending a long message -/

noncomputable section
namespace Knowing.RandomCode
open Finset
open scoped Classical

variable {D I W : Type} [Fintype D] [Fintype W]

def fiber (f : D → W) (w : W) := univ.filter fun x => f x = w

def mass (f : D → W) (s : Finset W) : ℝ :=
  ((univ.filter fun x => f x ∈ s).card : ℝ)

/-- The excess over chance, with the unconditional bias added for unequal errors. -/
def score (g : D → I → Bool) (f : D → W) (i : I) :=
  (∑ w, excess g (fiber f w) i) + excess g univ i

omit [Fintype W] in
theorem mass_eq (f : D → W) (s : Finset W) :
    ∑ w ∈ s, ((fiber f w).card : ℝ) = mass f s := by
  rw [← Nat.cast_sum]
  exact congrArg (Nat.cast (R:=ℝ)) (sum_card_fiberwise_eq_card_filter univ s f)

omit [Fintype W] in
theorem mass_le (f : D → W) (s : Finset W) : mass f s ≤ Fintype.card D :=
  Nat.cast_le.mpr (card_le_univ _)

variable [Fintype I] {g : D → I → Bool} {ε B : ℝ}

omit [Fintype W] in
theorem Spread.batch (h : Spread g ε B) (f : D → W) (s : Finset W) (a : ℝ) :
    2*a * (∑ i, ∑ w ∈ s, excess g (fiber f w) i) ≤
      (Fintype.card I : ℝ) * ((a^2+ε) * Fintype.card D + s.card * B) := by
  have t := sum_le_sum (s:=s) fun w _ => h.one (fiber f w) a
  rw [← mul_sum,← mul_sum,sum_add_distrib,← mul_sum,mass_eq,
    sum_const,nsmul_eq_mul] at t
  rw [sum_comm]
  exact t.trans (mul_le_mul_of_nonneg_left (add_le_add_left
    (mul_le_mul_of_nonneg_left (mass_le f s) (add_nonneg (sq_nonneg a) h.nonneg)) _)
    (Nat.cast_nonneg _))

omit [Fintype W] in
theorem unpriced (g : D → I → Bool) (f : D → W) (s : Finset W) :
    ∑ i, ∑ w ∈ s, excess g (fiber f w) i ≤ (Fintype.card I : ℝ) * mass f s := by
  rw [← mass_eq]
  exact (sum_le_sum (s:=univ) fun i _ =>
    sum_le_sum (s:=s) fun w _ => excess_le g (fiber f w) i).trans_eq
      (by rw [sum_const,card_univ,nsmul_eq_mul])

theorem Spread.total (h : Spread g ε B) (f : D → W) (s : Finset W) {a : ℝ}
    (p : 0 ≤ a) :
    2*a * (∑ i, score g f i) ≤
      (Fintype.card I : ℝ) * (2*a * mass f sᶜ +
        2*(a^2+ε) * Fintype.card D + (s.card+1) * B) := by
  have eq (i) : score g f i = (∑ w ∈ s, excess g (fiber f w) i) +
      (∑ w ∈ sᶜ, excess g (fiber f w) i) + excess g univ i := by
    rw [sum_add_sum_compl,score]
  simp_rw [eq]
  rw [sum_add_distrib,sum_add_distrib]
  have single := h.one univ a
  rw [card_univ] at single
  linarith only [single,h.batch f s a,
    mul_le_mul_of_nonneg_left (unpriced g f sᶜ) (show 0 ≤ 2*a by positivity)]

/-- If every label retains a given gap, a comparable fraction of the
source must pay for a message outside s. -/
theorem Spread.tail [Nonempty I] (h : Spread g ε B) (f : D → W) (s : Finset W)
    {a c : ℝ} (p : 0 < a) (e : ε ≤ a^2)
    (space : ((s.card:ℝ)+1) * B ≤ 2*a^2 * Fintype.card D)
    (all : ∀ i, c * Fintype.card D ≤ score g f i) :
    (c-3*a) * Fintype.card D ≤ mass f sᶜ := by
  have lo := sum_le_sum (s:=univ) fun i _ => all i
  rw [sum_const,card_univ,nsmul_eq_mul] at lo
  have t := (mul_le_mul_of_nonneg_left lo (by positivity : 0 ≤ 2*a)).trans
    (h.total f s p.le)
  rw [mul_left_comm] at t
  have u := le_of_mul_le_mul_left t
    (show (0:ℝ) < Fintype.card I from Nat.cast_pos.mpr Fintype.card_pos)
  apply le_of_mul_le_mul_left _ p
  linarith only [u,space,mul_le_mul_of_nonneg_right e (Nat.cast_nonneg (α:=ℝ) (Fintype.card D))]

end Knowing.RandomCode
