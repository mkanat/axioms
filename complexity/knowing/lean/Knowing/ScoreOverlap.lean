import Knowing.DecoderGap

/-! # Writing the score using only lower bounds on counts -/

noncomputable section
namespace Knowing.RandomCode
open Finset
open scoped Classical

variable {D I W : Type} [Fintype D] [Fintype W]

/-- Count levels witnessed on both sides of a fiber. -/
def overlap (g : D → I → Bool) (s : Finset D) (i : I) : ℕ :=
  min (s.filter fun x => g x i = true).card (s.filter fun x => g x i ≠ true).card

def levels (g : D → I → Bool) (f : D → W) (i : I) : ℕ :=
  (∑ w, overlap g (fiber f w) i) + overlap g univ i

omit [Fintype D] in
theorem overlap_eq (g : D → I → Bool) (s : Finset D) (i : I) :
    excess g s i + 2 * overlap g s i = (s.card : ℝ) := by
  let p (x) := g x i = true
  have part : ((s.filter p).card:ℝ) + (s.filter fun x => ¬p x).card = s.card :=
    by exact_mod_cast (card_filter_add_card_filter_not (s:=s) p)
  have eq (x) : sign (g x i) =
      (if p x then (1:ℝ) else 0) - (if ¬ p x then (1:ℝ) else 0) := by
    unfold p
    cases g x i <;> norm_num [sign]
  unfold excess
  simp_rw [eq]
  rw [sum_sub_distrib,← sum_filter,← sum_filter,sum_const,sum_const,
    nsmul_eq_mul,nsmul_eq_mul,mul_one,mul_one,overlap,Nat.cast_min]
  change _ + 2 * min ((s.filter p).card:ℝ) ((s.filter fun x => ¬p x).card:ℝ) = _
  rcases le_total ((s.filter p).card:ℝ) ((s.filter fun x => ¬p x).card:ℝ) with le|le
  · rw [min_eq_left le,abs_of_nonpos (sub_nonpos.mpr le)]
    linarith only [part]
  · rw [min_eq_right le,abs_of_nonneg (sub_nonneg.mpr le)]
    linarith only [part]

theorem score_levels (g : D → I → Bool) (f : D → W) (i : I) :
    score g f i + 2 * levels g f i = 2 * (Fintype.card D : ℝ) := by
  have u := overlap_eq g univ i
  rw [card_univ] at u
  have h := sum_congr (s₁:=univ) rfl (fun w _ => overlap_eq g (fiber f w) i)
  rw [sum_add_distrib,← mul_sum,mass_eq,← Nat.cast_sum] at h
  have eq : mass f univ = Fintype.card D := by simp [mass]
  rw [eq] at h
  rw [score,levels,Nat.cast_add]
  linarith only [h,u]

/-- A proof of many common levels excludes a forbidden label. -/
theorem exclude (g : D → I → Bool) (f : D → W) (i : I)
    {a : ℝ} (large : (2-a)*Fintype.card D < 2 * (levels g f i:ℝ)) :
    score g f i < a * Fintype.card D := by
  linarith only [large,score_levels g f i]

theorem many_levels [Fintype I] [Nonempty I] {g : D → I → Bool}
    {ε B : ℝ} (h : Spread g ε B) (f : D → W) (s : Finset W)
    {a c : ℝ} (p : 0 < a) (e : ε ≤ a^2)
    (space : ((s.card:ℝ)+1) * B ≤ 2*a^2 * Fintype.card D)
    (cheap : mass f sᶜ < (c-3*a) * Fintype.card D) :
    ∃ i, (2-c)*Fintype.card D < 2 * (levels g f i:ℝ) := by
  by_contra! none
  apply (not_le_of_gt cheap) (h.tail f s p e space _)
  intro i
  linarith only [none i,score_levels g f i]

end Knowing.RandomCode
