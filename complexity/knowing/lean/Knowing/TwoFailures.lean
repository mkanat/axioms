import Knowing.IndependentTests
import Knowing.RetainedLayer

/-! # Bad children are independent even when the discard decisions are shared -/

noncomputable section
namespace Knowing.RetainedClique
open Finset Knowing.CliqueBits Knowing.CircuitBanks
open scoped Classical

open Knowing.Advice
variable {J Ω : Type} [Fintype J] [Fintype Ω] [DecidableEq J]

theorem pair_draw {i j : J} (ne : i ≠ j) (P Q : Ω → Prop) :
    (Fintype.card Ω)^2 * count (fun r : J → Ω => P (r i) ∧ Q (r j)) =
      Fintype.card (J → Ω) * count P * count Q := by
  have split : Fintype.card Ω * count (fun r : J → Ω => P (r i) ∧ Q (r j)) =
      count (fun r : J → Ω => P (r i)) * count Q := by
    rw [← resample j]
    simp only [Function.update_self,Function.update_of_ne ne]
    rw [show count (fun r : J → Ω => P (r i)) = ∑ r : J → Ω, if P (r i) then 1 else 0 from rfl,
      sum_mul]
    refine sum_congr rfl (fun r _ => ?_)
    by_cases h : P (r i) <;> simp [h,count]
  rw [pow_two,mul_assoc,split,← mul_assoc,marginal]

def fails (bad : J → J → Ω → Prop) (i : J) (w : Ω) := ∃ t, i ≠ t ∧ bad i t w

def multiple (bad : J → J → Ω → Prop) (r : J → Ω) :=
  ∃ z : J × J, z.1 ≠ z.2 ∧ fails bad z.1 (r z.1) ∧ fails bad z.2 (r z.2)

theorem two_fail [Nonempty Ω] (bad : J → J → Ω → Prop) (k : ℕ)
    (limit : ∀ i t, i ≠ t → k*count (bad i t) ≤ Fintype.card Ω) :
    k^2 * count (multiple bad) ≤ Fintype.card J ^ 4 * Fintype.card (J → Ω) := by
  have each (i : J) : k * count (fails bad i) ≤ Fintype.card J * Fintype.card Ω := by
    refine (Nat.mul_le_mul_left k (count_union (fun w t => i ≠ t ∧ bad i t w))).trans ?_
    rw [mul_sum]
    refine le_trans (sum_le_sum (g:=fun _ => Fintype.card Ω) ?_) (by simp)
    intro t _
    by_cases ne : i ≠ t
    · simpa only [and_iff_right ne] using limit i t ne
    simp [ne,count]
  let event := fun r : J → Ω => fun z : J × J =>
    z.1 ≠ z.2 ∧ fails bad z.1 (r z.1) ∧ fails bad z.2 (r z.2)
  refine (Nat.mul_le_mul_left _ (count_union event)).trans ?_
  rw [mul_sum]
  refine le_trans (sum_le_sum (g:=fun _ => Fintype.card J^2 * Fintype.card (J → Ω)) ?_) ?_
  · rintro ⟨i,j⟩ _
    by_cases ne : i ≠ j
    · simp only [event,and_iff_right ne]
      apply Nat.le_of_mul_le_mul_left _ (pow_pos (Fintype.card_pos (α:=Ω)) 2)
      rw [mul_left_comm,pair_draw ne]
      have bound := Nat.mul_le_mul_left (Fintype.card (J → Ω)) (Nat.mul_le_mul (each i) (each j))
      convert bound using 1 <;> ring
    simp [event,ne,count]
  rw [sum_const,card_univ,Fintype.card_prod,Nat.nsmul_eq_mul]
  exact le_of_eq (by ring)

end Knowing.RetainedClique
