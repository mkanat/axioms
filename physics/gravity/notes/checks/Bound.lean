import Mathlib.Analysis.Real.Sqrt
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.GroupWithZero.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

/-!
The projected second moment of a finite collection.
Displacement d points from the current vertex to an adjacent vertex.
For a previous vertex it is the negative of the incoming step.
-/

set_option autoImplicit false
open Finset
noncomputable section
namespace BoundCollection

variable {ι α β : Type*}

/-- The projected size needs only pair distances and weights. Divide by
twice the total weight. Both orders are present in the double sum. -/
theorem size (s : Finset ι) (e x : ι → ℝ)
    (center : ∑ i ∈ s, e i*x i = 0) :
    (∑ i ∈ s, ∑ j ∈ s, e i*e j*(x i - x j)^2) =
      2 * (∑ i ∈ s, e i) * ∑ j ∈ s, e j*(x j)^2 := by
  have row (i : ι) :
      (∑ j ∈ s, e i*e j*(x i - x j)^2) =
        (∑ j ∈ s, e j) * (e i*(x i)^2) +
        (∑ j ∈ s, e j*(x j)^2) * e i -
        2 * e i * x i * ∑ j ∈ s, e j*x j := by
    rw [sum_mul, sum_mul, mul_sum, ← sum_add_distrib, ← sum_sub_distrib]
    apply sum_congr rfl
    intro j _
    ring
  simp_rw [row, center, mul_zero, sub_zero]
  rw [sum_add_distrib, ← mul_sum, ← mul_sum]
  ring

theorem branch (s : Finset α) (e d : α → ℝ) (x : ℝ) :
    ∑ i ∈ s, e i * (x + d i)^2 =
      (∑ i ∈ s, e i) * x^2 + 2*x*(∑ i ∈ s, e i*d i) + ∑ i ∈ s, e i*(d i)^2 := by
  rw [sum_mul, mul_sum, ← sum_add_distrib, ← sum_add_distrib]
  apply sum_congr rfl
  intros
  ring

/-- We allow the incoming and outgoing lists to have different sizes. -/
theorem vertex (a : Finset α) (b : Finset β) (e u : α → ℝ) (w v : β → ℝ)
    (x m f : ℝ) (hin : ∑ i ∈ a, e i = m) (hout : ∑ i ∈ b, w i = m)
    (impulse : (∑ i ∈ a, e i*u i) + ∑ i ∈ b, w i*v i = f) :
    (∑ i ∈ a, e i * (x + u i)^2) + (∑ i ∈ b, w i * (x + v i)^2) - 2*m*x^2 =
      (∑ i ∈ a, e i * (u i)^2) + (∑ i ∈ b, w i * (v i)^2) + 2*x*f := by
  rw [branch, branch, hin, hout, ← impulse]
  ring

/-- The sum over ordered pairs includes both orders of each link. -/
theorem pairs (s : Finset ι) (x : ι → ℝ) (f : ι → ι → ℝ)
    (opp : ∀ i ∈ s, ∀ j ∈ s, f i j = -f j i) :
    (∑ i ∈ s, ∑ j ∈ s, (x i - x j) * f i j) =
      ∑ i ∈ s, 2 * x i * ∑ j ∈ s, f i j := by
  have flip : (∑ i ∈ s, ∑ j ∈ s, x j * f i j) =
      -(∑ i ∈ s, ∑ j ∈ s, x i * f i j) := by
    rw [sum_comm, ← sum_neg_distrib]
    apply sum_congr rfl
    intro i hi
    rw [← sum_neg_distrib]
    apply sum_congr rfl
    intro j hj
    rw [opp j hj i hi, mul_neg]
  simp only [sub_mul, sum_sub_distrib]
  rw [flip, sub_neg_eq_add, ← sum_add_distrib]
  apply sum_congr rfl
  intro i _
  rw [← mul_sum]
  ring

/-- The vertex contributions for a complete layer. L and R are the adjacent
second moments expressed as sums over the incident tracks. -/
theorem layer (s : Finset ι) (L R C K x : ι → ℝ) (f : ι → ι → ℝ)
    (opp : ∀ i ∈ s, ∀ j ∈ s, f i j = -f j i)
    (join : ∀ i ∈ s, L i + R i - 2*C i = K i + 2*x i * ∑ j ∈ s, f i j) :
    (∑ i ∈ s, L i) + (∑ i ∈ s, R i) - 2*(∑ i ∈ s, C i) =
      (∑ i ∈ s, K i) + ∑ i ∈ s, ∑ j ∈ s, (x i-x j)*f i j := by
  rw [pairs s x f opp, mul_sum, ← sum_add_distrib, ← sum_sub_distrib, ← sum_add_distrib]
  exact sum_congr rfl join

def step (I : ℕ → ℝ) (j : ℕ) := I (j+1) - I j

theorem window (I S : ℕ → ℝ) (n : ℕ)
    (balance : ∀ j ∈ range n, I j + I (j+2) - 2*I (j+1) = 2*S j) :
    2*(∑ j ∈ range n, S j) = step I n - step I 0 := by
  rw [mul_sum, ← sum_range_sub (step I) n]
  apply sum_congr rfl
  intro j hj
  unfold step
  linear_combination -(balance j hj)

theorem return_zero (I S : ℕ → ℝ) (n : ℕ)
    (balance : ∀ j ∈ range n, I j + I (j+2) - 2*I (j+1) = 2*S j)
    (closes : step I n = step I 0) : ∑ j ∈ range n, S j = 0 := by
  linarith [window I S n balance]

theorem no_return_with_motion (I S : ℕ → ℝ) (n : ℕ)
    (balance : ∀ j ∈ range n, I j + I (j+2) - 2*I (j+1) = 2*S j)
    (free : ∀ j ∈ range n, 0 ≤ S j)
    (moves : ∃ j ∈ range n, 0 < S j) : step I n ≠ step I 0 := by
  intro closes
  exact (sum_pos' free moves).ne' (return_zero I S n balance closes)

/-- A triangular sum, with no periodicity assumption. The first and last
positions of this window are 2n steps apart. -/
theorem across (I : ℕ → ℝ) (n : ℕ) :
    (∑ i ∈ range n, ∑ j ∈ range n,
      (step I (i+j+1) - step I (i+j))) = I (n+n) + I 0 - 2*I n := by
  have row (i : ℕ) : (∑ j ∈ range n, (step I (i+j+1) - step I (i+j))) =
      step I (i+n) - step I i := by
    simpa only [Nat.add_assoc, Nat.add_zero] using sum_range_sub (fun j => step I (i+j)) n
  have col : (∑ i ∈ range n, step I (i+n)) = I (n+n) - I n := by
    simp_rw [Nat.add_comm _ n]
    simpa only [step, Nat.add_assoc, Nat.add_zero] using sum_range_sub (fun i => I (n+i)) n
  simp_rw [row]
  rw [sum_sub_distrib, col]
  unfold step
  rw [sum_range_sub]
  ring

/-- Persistent positive stress with no compensating impulses cannot fit
within an arbitrarily long interval of confinement. -/
theorem duration (I : ℕ → ℝ) (n : ℕ) (U K : ℝ)
    (first : I 0 ≤ U) (last : I (n+n) ≤ U) (middle : 0 ≤ I n)
    (moving : ∀ j, j+1 < n+n → 2*K ≤ I j + I (j+2) - 2*I (j+1)) :
    (n:ℝ)^2 * K ≤ U := by
  have lo : (∑ _i ∈ range n, ∑ _j ∈ range n, 2*K) ≤
      ∑ i ∈ range n, ∑ j ∈ range n, (step I (i+j+1) - step I (i+j)) := by
    apply sum_le_sum
    intro i hi
    apply sum_le_sum
    intro j hj
    have bound : i+j+1 < n+n := by
      rw [mem_range] at hi hj
      omega
    unfold step
    linarith [moving (i+j) bound]
  rw [across] at lo
  simp only [sum_const, card_range, nsmul_eq_mul] at lo
  linarith

/-- A finite difference in the stress response affects only the ends
when the same multiplier is applied to all the stress. -/
theorem source (I S : ℕ → ℝ) (n : ℕ) (E c : ℝ)
    (h : ∀ j ∈ range n, I j + I (j+2) - 2*I (j+1) = 2*S j) :
    (∑ j ∈ range n, (E + c*S j)) =
      n*E + c*(step I n - step I 0)/2 := by
  rw [sum_add_distrib, ← mul_sum, sum_const, card_range, nsmul_eq_mul, ← window I S n h]
  ring

end BoundCollection
