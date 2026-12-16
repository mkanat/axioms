import Knowing.Columns

/-!
# An elementary second filter when the hidden scores have a margin

The sum of squares bound is independent of the number of coordinates.
In particular the coordinate set may consist of all strings occurring
in the queries just printed. No linear feasibility solver is required.
-/

noncomputable section
namespace Knowing.Batch
open Finset Matrix Cslib.Communication
open scoped Classical

variable {X Y I : Type} [Fintype X] [Fintype Y] [Fintype I] {W L : ℝ}

def corr (s : X → ℝ) (U : X → I → ℝ) (i : I) := ∑ x, s x * U x i

def pass (W : ℝ) (s : X → ℝ) (U : X → I → ℝ) :=
  (Fintype.card X : ℝ)^2 ≤ W * ∑ i, corr s U i ^ 2

/-- Use either sign convention provided the scores have matching signs. -/
theorem margin_pass (s : X → ℝ) (U : X → I → ℝ) (w : I → ℝ)
    (le : ∑ i, w i ^ 2 ≤ W) (fit : ∀ x, 1 ≤ s x * (w ⬝ᵥ U x)) :
    pass W s U := by
  have e : (Fintype.card X : ℝ) ≤ ∑ i, w i * corr s U i := by
    calc
      _ = ∑ _x : X, (1:ℝ) := by simp
      _ ≤ ∑ x, s x * (w ⬝ᵥ U x) := sum_le_sum fun x _ => fit x
      _ = _ := by
        simp only [corr,dotProduct,mul_sum]
        rw [sum_comm]
        exact sum_congr rfl fun _ _ => sum_congr rfl fun _ _ => by ring
  exact (pow_le_pow_left₀ (Nat.cast_nonneg _) e 2).trans
    ((sum_mul_sq_le_sq_mul_sq univ w (corr s U)).trans
      (mul_le_mul_of_nonneg_right le (sum_nonneg fun _ _ => sq_nonneg _)))

private theorem bessel (f : X → Y → Bool) (ortho : Orthogonal f) (v : X → ℝ) :
    ∑ y, (∑ x, signMatrix ℝ f x y * v x)^2 ≤ (Fintype.card X : ℝ) * ∑ x, v x ^ 2 := by
  let H := signMatrix ℝ f
  let q := fun y => ∑ x, H x y * v x
  have length : ∑ x, (H *ᵥ q) x ^ 2 = Fintype.card X * ∑ y, q y ^ 2 := by
    simp only [sq, ← dotProduct.eq_1]
    rw [dotProduct_mulVec, ← mulVec_transpose, mulVec_mulVec, gram f ortho, smul_mulVec,
      one_mulVec, smul_dotProduct, smul_eq_mul]
  have e : ∑ x, (H *ᵥ q) x * v x = ∑ y, q y ^ 2 := by
    simp only [mulVec,dotProduct,sum_mul]
    rw [sum_comm]
    apply sum_congr rfl
    intro y _
    rw [sq]
    change _ = q y * ∑ x, H x y * v x
    rw [mul_sum]
    exact sum_congr rfl fun _ _ => by ring
  have h := sum_mul_sq_le_sq_mul_sq univ (H *ᵥ q) v
  rw [length,e,sq (∑ y, q y ^ 2),mul_right_comm] at h
  change ∑ y, q y ^ 2 ≤ _
  rcases (sum_nonneg (s:=univ) (fun y _ => sq_nonneg (q y))).eq_or_lt with zero|pos
  · rw [← zero]
    exact mul_nonneg (Nat.cast_nonneg _) (sum_nonneg fun _ _ => sq_nonneg _)
  exact le_of_mul_le_mul_right h pos

theorem energy [Nonempty X] (f : X → Y → Bool) (ortho : Orthogonal f)
    (U : X → I → ℝ) (w : 0 ≤ W) (row : ∀ x, ∑ i, U x i ^ 2 ≤ L)
    (keep : ∀ y, pass W (fun x => signMatrix ℝ f x y) U) :
    (Fintype.card Y : ℝ) ≤ W*L := by
  have r : (0:ℝ) < Fintype.card X := by exact_mod_cast Fintype.card_pos
  apply le_of_mul_le_mul_right _ (pow_pos r 2)
  calc
    _ = ∑ _y : Y, (Fintype.card X : ℝ)^2 := by simp
    _ ≤ ∑ y, W * ∑ i, (∑ x, signMatrix ℝ f x y * U x i)^2 := sum_le_sum fun y _ => keep y
    _ = W * ∑ i, ∑ y, (∑ x, signMatrix ℝ f x y * U x i)^2 := by rw [← mul_sum,sum_comm]
    _ ≤ W * ∑ i, (Fintype.card X : ℝ) * ∑ x, U x i ^ 2 :=
      mul_le_mul_of_nonneg_left (sum_le_sum fun i _ => bessel f ortho (fun x => U x i)) w
    _ = W * ((Fintype.card X : ℝ) * ∑ x, ∑ i, U x i ^ 2) := by rw [← mul_sum,sum_comm]
    _ ≤ W * ((Fintype.card X : ℝ) * ∑ _x : X, L) := mul_le_mul_of_nonneg_left
      (mul_le_mul_of_nonneg_left (sum_le_sum fun x _ => row x) r.le) w
    _ = _ := by rw [sum_const,card_univ,nsmul_eq_mul]; ring

end Knowing.Batch
