import Knowing.SamplingRate

/-!
# How many permutations have even one narrow accepting trace?

Assume the indicated monotone matching size lower bound on the
smaller sides. Then a size-s circuit sound for matching on side n
has at most 2 (n²+2) (s+1) exp(-ct) n! permutation inputs admitting
a trace with at most w distinct negative leaves. Repeated positives
and repeated negatives are unrestricted.
-/

noncomputable section
namespace Knowing.Split
open Finset Real Window
variable {V : Type} [Fintype V] [DecidableEq V]

theorem negative_width {a : Form V} (ok : Certified a)
    {t w : ℕ} (ht : 8 ≤ t) (hn : 4*t^2 ≤ Fintype.card V)
    {c : ℝ} (hc : c ≤ 1) (budget : 8*w*(t:ℝ)^3 ≤ c*(Fintype.card V)^2)
    (hard : ∀ H : V → Bool, t^2 ≤ (chosen H).card → MinimumSize (Rows H) (exp (2*c*t))) :
    let n := Fintype.card V
    (narrowSet a w).card * exp (c*t) ≤
      2*((n:ℝ)^2 + 2) * (a.nodes.card+1:ℝ) * n.factorial := by
  intro n
  let δ := overheadRatio n a.nodes.card (exp (2*c*t))
  obtain ⟨hp,hp'⟩ := frequency_ok ht hn
  have hd : 0 ≤ δ := by unfold δ overheadRatio; positivity
  have h := density_transfer ok w (t^2) hp.le (le_trans hp' (by norm_num)) hd
    (fun H hH => sparse_monotone
      (show Fintype.card (Rows H) ≤ n by rw [rows_size]; exact card_le_univ _)
      (exp_pos _) (hard H hH) _)
  have le := le_trans (mul_le_mul_of_nonneg_left (useful_sample ht hn hc budget)
    (Nat.cast_nonneg _)) h
  rw [Fintype.card_perm] at le
  let N := ((narrowSet a w).card : ℝ)
  have pos : 0 < 2 * exp (2*c*t) := by positivity
  calc
    _ = (N * (exp (-c*t)/2)) * (2 * exp (2*c*t)) := by
      rw [show (2*c*t) = c*t+c*t by ring,neg_mul, exp_neg,exp_add]
      unfold N
      field_simp
    _ ≤ _ := by
      refine le_trans (mul_le_mul_of_nonneg_right le pos.le) ?_
      unfold δ overheadRatio n
      exact le_of_eq (by field_simp)

end Knowing.Split
