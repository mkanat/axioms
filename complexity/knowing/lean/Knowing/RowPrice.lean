import Knowing.PricedLists

/-! # Charging all the lanes of a block transposition -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

open Real
abbrev Grid (q b : ℕ) := Fin q × Fin q × Fin b

def transpose (q b : ℕ) : Equiv.Perm (Grid q b) where
  toFun i := (i.2.1,i.1,i.2.2)
  invFun i := (i.2.1,i.1,i.2.2)
  left_inv _ := rfl
  right_inv _ := rfl

variable {q b B L d m G F : ℕ} {A : Type} [Fintype A]
  {D W : ℝ} {dist : Fin q → Fin q → ℝ}

def rowCost (b : ℕ) (dist : Fin q → Fin q → ℝ) (i : Grid q b) := dist i.1 i.2.1

theorem few_short (b : ℕ) (balls : SmallBalls dist D B) :
    (close (rowCost b dist) D univ).card ≤ q*B*b := by
  have bound := sum_le_sum (s:=univ) fun x _ => Nat.mul_le_mul_right b (balls x)
  rw [close,card_filter,Fintype.sum_prod_type]
  simp only [card_filter,Fintype.card_fin,smul_eq_mul,card_univ,sum_const,sum_mul] at bound
  simp only [Fintype.sum_prod_type,rowCost]
  rw [Nat.mul_assoc]
  refine le_trans (le_of_eq ?_) bound
  apply sum_congr rfl
  intro i _
  apply sum_congr rfl
  intro j _
  by_cases e : dist i j < D <;> simp [e]

def RowSupply (C : Finset (Grid q b → Bool))
    (P : (Grid q b → Bool) → A → Finset (Grid q b → Bool))
    (D W : ℝ) (B : ℕ) :=
  ∃ dist : Fin q → Fin q → ℝ, SmallBalls dist D B ∧
    ∀ a p r U, PartialMatch
      (pinned C (matchedList P (transpose q b) a) (transpose q b) p r) (transpose q b) U →
      ∃ H : Price (rowCost b dist), H.value U ≤ W

/-- Each row is near at most B column terminals. Every endpoint
is responsible for b separate shared bits at each such pair. -/
theorem row_bound [NeZero q] [NeZero b] [Nonempty A]
    {C : Finset (Grid q b → Bool)} {P : (Grid q b → Bool) → A → Finset (Grid q b → Bool)}
    (perf : Performance P (move (transpose q b)) G F)
    (stable : Preserves C (transpose q b))
    (apart : ∀ x ∈ C, ∀ y ∈ C, x ≠ y → d ≤ mismatch x y)
    (enough : list_room (q*(q*b)) d m L (Fintype.card A) C.card G F)
    (hl : 0 < L) (hp : 0 < D) (supply : RowSupply C P D W B) :
    D * (log L - (q*B*b : ℕ) * log 2) ≤ W := by
  have room : list_room (Fintype.card (Grid q b)) d m L (Fintype.card A) C.card G F := by
    simpa only [Grid,Fintype.card_prod,Fintype.card_fin] using enough
  obtain ⟨a,p,r,U,hU,matchU⟩ := clean_matching perf stable apart room
  obtain ⟨metric,balls,cover⟩ := supply
  obtain ⟨price,budget⟩ := cover a p r U matchU
  have cost := price_log price hp (card_pos.mp (hl.trans_le hU))
  exact le_trans (mul_le_mul_of_nonneg_left (sub_le_sub
    (log_le_log (Nat.cast_pos.mpr hl) (Nat.cast_le.mpr hU))
    (mul_le_mul_of_nonneg_right (Nat.cast_le.mpr (few_short b balls)) (log_nonneg (by norm_num))))
    hp.le) (cost.trans budget)

end Knowing.Routing
