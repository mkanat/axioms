import Knowing.HybridDistance

/-! # Accumulation of probability differences over an oracle algorithm -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Hybrid

variable {J W X I : Type} [Fintype J]

/-- The ideal and actual query gates are permutations. Composing one
with the inverse of the other gives p; the subsequent common gates
preserve distance. Each set S t is measured in the ideal run. -/
theorem telescope (q : ℕ) (v w : ℕ → J → ℝ) (p : ℕ → Equiv.Perm J) (S : ℕ → Finset J)
    (measure : Finset J)
    (one : mass (v q) univ = 1) (two : mass (w q) univ = 1)
    (initial : v 0 = w 0) (fixed : ∀ t < q, ∀ i ∉ S t, p t i = i)
    (gates : ∀ t < q, gap (v (t+1)) (w (t+1)) = gap (v t ∘ p t) (w t)) :
    (mass (v q) measure - mass (w q) measure)^2 ≤
      16*q*∑ t ∈ range q, mass (v t) (S t) := by
  let dx t := gap (v t) (v t ∘ p t)
  have steps (k : ℕ) (le : k ≤ q) : gap (v k) (w k) ≤ ∑ t ∈ range k, dx t := by
    induction k with
    | zero => simp [initial,gap]
    | succ k ih =>
      have sym : gap (v k ∘ p k) (v k) = dx k := by
        simp only [gap,dx,Function.comp_apply,sub_sq_comm]
      rw [gates k le,sum_range_succ]
      have h := triangle (v k ∘ p k) (v k) (w k)
      rw [sym] at h
      linarith only [h,ih (Nat.le_of_succ_le le)]
  have cs : (∑ t ∈ range q, dx t)^2 ≤ q * ∑ t ∈ range q, (dx t)^2 := by
    simpa using sum_mul_sq_le_sq_mul_sq (range q) (fun _ => (1:ℝ)) dx
  have lim : ∑ t ∈ range q, (dx t)^2 ≤ 4 * ∑ t ∈ range q, mass (v t) (S t) := by
    rw [mul_sum]
    exact sum_le_sum fun t h => swap _ _ _ (fixed _ (mem_range.mp h))
  have total := (pow_le_pow_left₀ (nonneg _ _) (steps q le_rfl) 2).trans
    (cs.trans (mul_le_mul_of_nonneg_left lim (Nat.cast_nonneg _)))
  linarith only [observe _ _ measure one two,total]

variable [Fintype W] [Fintype I] [Fintype X]

/-- Suppose E is the change in success and p the sum of query masses.
An arbitrary advice selector picks a different message for each word. -/
theorem menu (q : I → ℕ) (E p : I → X → W → ℝ)
    (charged : ∀ i x w, (E i x w)^2 ≤ 16*q i*p i x w)
    (cost : ∀ i x, ∑ w, p i x w ≤ q i)
    (advice : W → I) :
    (∑ w, ∑ x, E (advice w) x w)^2 ≤
      16 * Fintype.card W * (Fintype.card X:ℝ)^2 * ∑ i, (q i:ℝ)^2 := by
  have limit (i : I) (x : X) : ∑ w, (E i x w)^2 ≤ 16 * (q i:ℝ)^2 := by
    have step := sum_le_sum (s:=univ) fun w _ => charged i x w
    rw [← mul_sum] at step
    exact step.trans ((mul_le_mul_of_nonneg_left (cost i x) (by positivity)).trans_eq (by ring))
  have cap : ∑ w, ∑ x, (E (advice w) x w)^2 ≤
      16 * Fintype.card X * ∑ i, (q i:ℝ)^2 := by
    calc
      _ ≤ ∑ w, ∑ i, ∑ x, (E i x w)^2 := by
        apply sum_le_sum
        exact fun w _ => single_le_sum (f:=fun i => ∑ x, (E i x w)^2)
          (fun _ _ => sum_nonneg fun _ _ => sq_nonneg _) (mem_univ _)
      _ = ∑ i, ∑ x, ∑ w, (E i x w)^2 := by
        rw [sum_comm]
        exact sum_congr rfl fun _ _ => sum_comm
      _ ≤ ∑ i, ∑ _x : X, 16 * (q i:ℝ)^2 :=
        sum_le_sum fun i _ => sum_le_sum fun x _ => limit i x
      _ = _ := by simp only [sum_const,card_univ,nsmul_eq_mul,← mul_sum]; ring
  let g (z : W × X) := E (advice z.1) z.2 z.1
  have cs := sum_mul_sq_le_sq_mul_sq univ (fun _ => (1:ℝ)) g
  simp only [g,Fintype.sum_prod_type,sum_const,one_pow,one_mul,
    card_univ,mul_one,nsmul_eq_mul,Fintype.card_prod,Nat.cast_mul] at cs
  exact cs.trans ((mul_le_mul_of_nonneg_left cap (by positivity)).trans_eq (by ring))

end Hybrid

end Knowing.MarkedOracle
