import Knowing.SparsePhase

/-! # Accumulated distances along the simulated path -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle MarkedOracle.Hybrid

variable {J : Type} [Fintype J] {n : ℕ} {g : ℕ → Gate J}
    {x f b : ℕ → J → Bool} {v u w h : ℕ → J → ℝ}

def lengthCost (n : ℕ) (x f : ℕ → J → Bool) (v : ℕ → J → ℝ) :=
  ∑ t ∈ range n, gap (phase (x t) (v t)) (phase (f t) (v t))

def lost (n : ℕ) (x f : ℕ → J → Bool) (v : ℕ → J → ℝ) :=
  ∑ t ∈ range n, missed (x t) (f t) (v t)

theorem length_sq (n : ℕ) (x f : ℕ → J → Bool) (v : ℕ → J → ℝ) :
    lengthCost n x f v ^ 2 ≤ 4*n*lost n x f v := by
  have cs := sum_mul_sq_le_sq_mul_sq (range n) (fun _ => (1:ℝ))
    (fun t => gap (phase (x t) (v t)) (phase (f t) (v t)))
  simp only [one_mul,one_pow,sum_const,card_range,nsmul_eq_mul,mul_one,phase_loss,
    ← mul_sum] at cs
  unfold lengthCost lost
  exact cs.trans_eq (by ring)

/-- The true and the simulated forward sweeps use the same free gates. -/
structure Forward (n : ℕ) (g : ℕ → Gate J) (x f : ℕ → J → Bool)
    (u v : ℕ → J → ℝ) : Prop where
  start : u 0 = v 0
  actual : ∀ t < n, u (t+1) = (g t).run (phase (x t) (u t))
  approx : ∀ t < n, v (t+1) = (g t).run (phase (f t) (v t))

/-- h is the incoming state just before the backward phase call. -/
structure Backward (n : ℕ) (g : ℕ → Gate J) (b : ℕ → J → Bool)
    (w h : ℕ → J → ℝ) : Prop where
  gate : ∀ t < n, h t = (g t).back (w (t+1))
  approx : ∀ t < n, w t = phase (b t) (h t)

theorem Forward.close (p : Forward n g x f u v) (k : ℕ) (le : k ≤ n) :
    gap (u k) (v k) ≤ lengthCost n x f v := by
  have aux (m : ℕ) (hm : m ≤ n) : gap (u m) (v m) ≤ lengthCost m x f v := by
    induction m with
    | zero => simp [p.start,gap,lengthCost]
    | succ m ih =>
      rw [p.actual m hm,p.approx m hm,Gate.iso]
      unfold lengthCost
      rw [sum_range_succ]
      apply (triangle _ (phase (x m) (v m)) _).trans
      rw [phase_iso]
      exact add_le_add (ih (Nat.le_of_succ_le hm)) le_rfl
  refine (aux k le).trans ?_
  exact sum_le_sum_of_subset_of_nonneg (range_mono le) fun _ _ _ => nonneg _ _

theorem Forward.state_bound (p : Forward n g x f u v) :
    gap (u n) (v n) ^ 2 ≤ 4*n*lost n x f v :=
  (pow_le_pow_left₀ (nonneg _ _) (p.close n le_rfl) 2).trans (length_sq ..)

/-- Summing the product of the backward defect with the forward
error. No independence between the sweeps is assumed. -/
theorem mixed_bound (p : Forward n g x f u v) (b : ℕ → J → Bool) (h : ℕ → J → ℝ) :
    (∑ t ∈ range n, gap (phase (x t) (h t)) (phase (b t) (h t)) * gap (u t) (v t)) ≤
    2*n*(lost n x f v + lost n x b h) := by
  calc
    _ ≤ lengthCost n x b h * lengthCost n x f v := by
      rw [lengthCost,sum_mul]
      exact sum_le_sum fun t ht => mul_le_mul_of_nonneg_left
        (p.close t (mem_range.mp ht).le) (nonneg _ _)
    _ ≤ _ := by
      linarith only [sq_nonneg (lengthCost n x b h - lengthCost n x f v),
        length_sq n x f v, length_sq n x b h]

end Knowing.SparseQueries
