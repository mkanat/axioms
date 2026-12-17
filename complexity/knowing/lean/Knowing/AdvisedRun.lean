import Knowing.AdvisedPrediction

/-! # The list theorem for reflected quantum query paths and advice -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Look

open SparseQueries Matrix Advice

/-- The reflected circuit for one input. The variables w describe changes
of one address and of the initial advice. All empty paths are linear in
the advice with norm-one images of the basis states. -/
structure Run {W I : Type} [Fintype W] [Fintype I] (J : Type) [Fintype J]
    (P : Matrix W I ℝ) (q : ℕ) where
  g : ℕ → Gate J
  x : W → ℕ → J → Bool
  f : ℕ → J → Bool
  u : W → ℕ → J → ℝ
  v : W → ℕ → J → ℝ
  a : W → ℕ → J → ℝ
  h : W → ℕ → J → ℝ
  actual : W → ℝ
  ideal : W → ℝ
  forward : ∀ w, Forward (2*q) g (x w) f (u w) (v w)
  backward : ∀ w, Backward (2*q) g f (a w) (h w)
  disjoint : ∀ t < 2*q, separate (fun w => x w t) (f t)
  left : ∀ t < 2*q, common P (fun w => v w t)
  right : ∀ t < 2*q, common P (fun w => h w t)
  folded : ∀ w, change a u v w (2*q) = -2 * (actual w - ideal w)

variable {W I J X : Type} [Fintype W] [Fintype I] [Fintype J] [Fintype X]
    {P : Matrix W I ℝ} {q : ℕ}

theorem Run.changes (r : Run J P q) (unit : ∀ w, ∑ i, (P w i)^2 = 1) :
    ∑ w, |r.actual w - r.ideal w| ≤ 4*(q:ℝ)^2*Fintype.card I :=
  probability r.forward r.backward
    (fun t ht => paid unit (r.disjoint t ht) (r.left t ht))
    (fun t ht => paid unit (r.disjoint t ht) (r.right t ht))
    (by positivity) r.folded

/-- A list consists of words admitting some advice with average success
at least 1/2 + e. Equivalently its sign correlation is at least 2e. -/
theorem bound [Nonempty X] {f : W → X → ℝ} {ρ e : ℝ}
    (d : Spread f ρ) (unit : ∀ w, ∑ i, (P w i)^2 = 1)
    (A : X → Matrix I I ℝ) (sym : ∀ x, (A x)ᵀ = A x)
    (ok : ∀ x, shrink (A x)) (pos : 0 < e) (small : ρ < e^2)
    (r : X → Run J P q) (empty : ∀ w x, 1 - 2 * (r x).ideal w = readout P (A x) w)
    (wins : ∀ w, 2*e * Fintype.card X ≤ ∑ x, f w x * (1 - 2 * (r x).actual w)) :
    (Fintype.card W:ℝ) ≤ Fintype.card I / (e^2 - ρ) +
      8*(q:ℝ)^2*Fintype.card I/e := by
  apply le_trans _ (le_of_eq (show (Fintype.card I:ℝ) / (e^2 - ρ) +
    2*(4*(q:ℝ)^2*Fintype.card I)/e = _ by ring))
  apply predicted d P unit A sym ok pos small (fun w x => (r x).actual w - (r x).ideal w)
    (fun x => (r x).changes unit)
  intro w
  rw [mul_sum,←sum_add_distrib]
  apply (wins w).trans
  apply sum_le_sum
  intro x _
  rw [←empty]
  have size : |f w x| ≤ 1 := by
    rw [abs_le]
    constructor <;> nlinarith only [d.unit w x]
  have h := neg_le_abs (f w x * ((r x).actual w - (r x).ideal w))
  rw [abs_mul] at h
  linarith only [h,mul_le_mul_of_nonneg_right size
    (abs_nonneg ((r x).actual w - (r x).ideal w))]

end Look

end Knowing.MarkedOracle
