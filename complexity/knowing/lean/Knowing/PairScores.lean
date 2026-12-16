import Knowing.WalshComparable

/-!
# Guessing when two answers agree

The entire batch is visible before scores are printed. A positive
integer predicts agreement, a negative integer predicts disagreement
and zero abstains. Correct mass must strictly exceed incorrect mass
on distinct positions. No individual answer is requested.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Blocks Fast Batch Finset
open scoped Classical

namespace Pairs

def sign (b : Bool) : ℤ := if b then -1 else 1

abbrev Scores (X : Type) := X → X → ℤ

variable {X : Type} [Fintype X]

def diagonal (K : Scores X) := ∑ i, K i i

def total (K : Scores X) (f : X → Bool) :=
  ∑ i, ∑ j, sign (f i) * sign (f j) * K i j

theorem off_diagonal (K : Scores X) (f : X → Bool) :
    total K f = diagonal K +
      ∑ i, ∑ j ∈ univ.erase i, sign (f i) * sign (f j) * K i j := by
  rw [total,diagonal,← sum_add_distrib]
  apply sum_congr rfl
  intro i _
  rw [← add_sum_erase _ _ (mem_univ i)]
  have h : sign (f i) * sign (f i) = 1 := by unfold sign; split <;> norm_num
  rw [h,one_mul]

variable {r : ℕ}

theorem products (i j : Masks r) :
    ∑ y, sign (i ⬝ᵥ y) * sign (j ⬝ᵥ y) =
      if i = j then (Fintype.card (Masks r):ℤ) else 0 := by
  have e := congrArg (fun M : Matrix (Masks r) (Masks r) ℤ => M i j)
    (Cslib.Communication.signMatrix_dotProduct_mul_self ℤ (ι:=Fin r))
  simp only [Matrix.mul_apply,Matrix.smul_apply,Matrix.one_apply,smul_eq_mul,
    Cslib.Communication.signMatrix_apply] at e
  simp only [sign,dotProduct_comm j]
  simpa [Masks,mul_ite] using e

def column (y i : Masks r) := i ⬝ᵥ y

theorem average (K : Scores (Masks r)) :
    ∑ y, total K (column y) = Fintype.card (Masks r) * diagonal K := by
  unfold total diagonal column
  rw [sum_comm,mul_sum]
  apply sum_congr rfl
  intro i _
  rw [sum_comm]
  simp [← sum_mul,products,ite_mul]

theorem can_reject (K : Scores (Masks r)) :
    (univ.filter (fun y => total K (column y) ≤ diagonal K)).Nonempty := by
  by_contra no
  have high (y : Masks r) (_ : y ∈ (univ : Finset (Masks r))) :
      diagonal K < total K (column y) := lt_of_not_ge fun h =>
    no ⟨y,mem_filter.mpr ⟨mem_univ _,h⟩⟩
  have p := sum_lt_sum_of_nonempty univ_nonempty high
  rw [average,sum_const,card_univ,nsmul_eq_mul] at p
  exact (lt_irrefl _ p)

def reject (K : Scores (Masks r)) := Fast.first _ (can_reject K)

theorem excluded (K : Scores (Masks r)) (f : Masks r → Bool)
    (win : diagonal K < total K f) : ∃ z, f z ≠ z ⬝ᵥ reject K := by
  by_contra! all
  have h : total K (column (reject K)) ≤ diagonal K :=
    (mem_filter.mp (picked _ (can_reject K))).2
  have eq : f = column (reject K) := funext all
  exact win.not_ge (eq.symm ▸ h)

end Pairs

def PairScores (D : Word → Bool) :=
  ∃ r : ℕ → ℕ, E unary r ∧ Sized unary (fun n => 2^r n) ∧
    ∃ K : ∀ n, WalshBatch (r n) → Pairs.Scores (Masks (r n)), Point unary K ∧
      ∀ n q, (∀ z, (q z).length ≤ n) →
        Pairs.diagonal (K n q) < Pairs.total (K n q) (fun z => D (q z))

end Knowing
