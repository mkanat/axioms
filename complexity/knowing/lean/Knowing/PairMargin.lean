import Knowing.PairCost

/-!
# A sufficient margin for predicting agreement

Only the dot products of the rows need be available to the machine.
The number of features may exceed every polynomial. They and the
weights may even be chosen after the batch is known.
-/

noncomputable section
namespace Knowing.Pairs
open Finset
open scoped Classical

variable {X J : Type} [Fintype X] {K : Scores X} {f : X → Bool}
  {s : Finset J} {U : X → J → ℝ} {W L : ℕ}

theorem squares (gram : ∀ i j, (K i j : ℝ) = ∑ a ∈ s, U i a * U j a) :
    (total K f : ℝ) = ∑ a ∈ s, (∑ i, (sign (f i) : ℝ) * U i a)^2 := by
  unfold total
  push_cast
  simp only [gram,sq,mul_sum,sum_mul]
  rw [sum_comm (s:=s)]
  apply sum_congr rfl
  intro i _
  rw [sum_comm]
  exact sum_congr rfl fun _ _ => sum_congr rfl fun _ _ => by ring

theorem enough (gram : ∀ i j, (K i j : ℝ) = ∑ a ∈ s, U i a * U j a)
    (w : J → ℝ) (fit : ∀ i, 1 ≤ (sign (f i) : ℝ) * ∑ a ∈ s, w a * U i a)
    (short : ∑ a ∈ s, w a ^ 2 ≤ (W:ℝ)) :
    (Fintype.card X : ℝ) ^ 2 ≤ W * (total K f : ℝ) := by
  let c := fun a => ∑ i, (sign (f i) : ℝ) * U i a
  have bound : (Fintype.card X : ℝ) ≤ ∑ a ∈ s, w a * c a := by
    calc
      _ = ∑ _i : X, (1:ℝ) := by simp
      _ ≤ ∑ i, (sign (f i) : ℝ) * ∑ a ∈ s, w a * U i a := sum_le_sum fun i _ => fit i
      _ = _ := by
        simp only [c,mul_sum]
        rw [sum_comm]
        exact sum_congr rfl fun _ _ => sum_congr rfl fun _ _ => by ring
  rw [squares gram]
  exact (pow_le_pow_left₀ (Nat.cast_nonneg _) bound 2).trans
    ((sum_mul_sq_le_sq_mul_sq s w c).trans
      (mul_le_mul_of_nonneg_right short (sum_nonneg fun _ _ => sq_nonneg _)))

theorem win (gram : ∀ i j, (K i j : ℝ) = ∑ a ∈ s, U i a * U j a)
    (w : J → ℝ) (fit : ∀ i, 1 ≤ (sign (f i) : ℝ) * ∑ a ∈ s, w a * U i a)
    (short : ∑ a ∈ s, w a ^ 2 ≤ (W:ℝ)) (small : ∀ i, K i i ≤ (L:ℤ))
    (many : W*L < Fintype.card X) : diagonal K < total K f := by
  have h : (Fintype.card X : ℤ)^2 ≤ W * total K f := by
    exact_mod_cast enough gram w fit short
  have diag : diagonal K ≤ (Fintype.card X : ℤ)*L := by
    simpa [diagonal] using sum_le_sum (s:=univ) (fun i _ => small i)
  have pos : (0:ℤ) < Fintype.card X := by exact_mod_cast (Nat.zero_le _).trans_lt many
  have key : (W:ℤ)*L < Fintype.card X := by exact_mod_cast many
  by_contra! bad
  have contra := mul_le_mul_of_nonneg_left (bad.trans diag) (Int.natCast_nonneg W)
  nlinarith [mul_lt_mul_of_pos_right key pos]

end Knowing.Pairs
