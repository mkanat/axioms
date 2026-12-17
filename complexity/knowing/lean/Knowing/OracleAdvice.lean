import Knowing.OracleVisits

/-! # Combining advice and probes for exact finite samples -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Visit

variable {K I W X : Type} [Fintype X] [Fintype I]

def polarity (b : Bool) : ℝ := if b then -1 else 1

def gain (y b : Bool) : ℝ := if y = b then 1 else -1

theorem equal_sign (y b : Bool) : gain y b = polarity y * polarity b := by
  cases y <;> cases b <;> norm_num [gain,polarity]

/-- The comparison oracle can have no mark in this row. The number
of all useful hits under any one choice of advice is bounded by
the load of the hidden entry across all choices of advice. -/
theorem against_empty (guess : I → X → Visit K) (o a : K → Bool) (i : I)
    (y : X → Bool) (mark : W → K) (w : W) (changed : ∀ k, o k ≠ a k → k = mark w) :
    ∑ x, gain (y x) ((guess i x).run a) ≤
      dot (fun x => polarity (y x)) (fun x => polarity ((guess i x).run o)) +
      2 * mass guess o mark w := by
  have bound :
      (∑ x, if mark w ∈ (guess i x).path o then 1 else (0:ℕ)) ≤ mass guess o mark w :=
    single_le_sum (f:=fun j => ∑ x, if mark w ∈ (guess j x).path o then 1 else (0:ℕ))
      (fun _ _ => Nat.zero_le _) (mem_univ i)
  refine le_trans ?_ (add_le_add le_rfl
    (mul_le_mul_of_nonneg_left (Nat.cast_le.mpr bound) (by norm_num : (0:ℝ) ≤ 2)))
  unfold dot
  rw [Nat.cast_sum,mul_sum,← sum_add_distrib]
  apply sum_le_sum
  intro x _
  rw [← equal_sign]
  by_cases hit : mark w ∈ (guess i x).path o
  · simp only [hit, ↓reduceIte,Nat.cast_one,gain]
    split_ifs <;> norm_num
  have eq := (guess i x).constant (o:=o) (a:=a) (fun k hk =>
    Classical.byContradiction fun ne => hit ((changed k ne) ▸ hk))
  simp [hit,eq]

variable [Fintype W]

/-- Each sample may include both the external input and the random coins.
An advice string may depend arbitrarily on w, but not on the sample. -/
theorem trade (guess : I → X → Visit K) (o : K → Bool) (a : W → K → Bool)
    (y : W → X → Bool) {ρ : ℝ} (d : Spread (fun w x => polarity (y w x)) ρ)
    {mark : W → K} (inj : Function.Injective mark)
    (changed : ∀ w k, o k ≠ a w k → k = mark w)
    (q : I → ℕ) (ok : ∀ i x, (guess i x).within (q i))
    (pick : W → I) (b : ℝ) (pos : 0 ≤ b) :
    2*b*(∑ w, ∑ x, gain (y w x) ((guess (pick w) x).run (a w))) ≤
      (Fintype.card X : ℝ) * (Fintype.card I + (ρ+b^2)*Fintype.card W + 4*b*∑ i, (q i : ℝ)) := by
  let g (i : I) (x : X) := polarity ((guess i x).run o)
  have unit (i : I) (x : X) : (g i x)^2 ≤ 1 := by
    simp only [g,polarity]
    split <;> norm_num
  have data := d.advice pick g unit b
  have paid := sum_le_sum (s := univ) (fun w _ =>
    against_empty guess o (a w) (pick w) (y w) mark w (changed w))
  rw [sum_add_distrib,← mul_sum] at paid
  have cap : (∑ w, (mass guess o mark w : ℝ)) ≤
      Fintype.card X * ∑ i, (q i : ℝ) := by exact_mod_cast budget guess o inj q ok
  refine (mul_le_mul_of_nonneg_left paid (by positivity : 0 ≤ 2*b)).trans ?_
  unfold g at data
  linarith only [data,mul_le_mul_of_nonneg_left cap pos]

end Visit

end Knowing.MarkedOracle
