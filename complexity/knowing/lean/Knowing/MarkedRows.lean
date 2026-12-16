import Knowing.IndependentTests

/-! # Rows marked simultaneously in independent columns -/

noncomputable section
namespace Knowing.Advice
open Finset
open scoped Classical

variable {J B H : Type} [Fintype J] [Fintype B] [Fintype H] [DecidableEq J] [DecidableEq H]

abbrev Masks (H J : Type) := H → J → Bool

def Across (F : (J → Bool) → J × B → Prop) (t : Masks H J × (J × B)) :=
  ∀ i, F (t.1 i) t.2

def Dense (F : (J → Bool) → J × B → Prop) :=
  ∀ u, count (fun j => u j = true) * Fintype.card B ≤ 8 * count (F u)

theorem mean (F : (J → Bool) → J × B → Prop) (h : Dense F) :
    Fintype.card (J × B) * Fintype.card (J → Bool) ≤
      16 * ∑ p, count (fun u => F u p) := by
  have eq (j : J) : 2*count (fun u : J → Bool => u j = true) =
      Fintype.card (J → Bool) := by
    have e := marginal j (fun v : Bool => v = true)
    simpa [count] using e
  have t := Nat.mul_le_mul_left 2 (sum_le_sum (s:=univ) fun u _ => h u)
  rw [← sum_mul,← mul_sum,count_swap,← mul_assoc,mul_sum] at t
  simp_rw [eq] at t
  rw [sum_const,card_univ,smul_eq_mul,count_swap F,← mul_assoc 2 8] at t
  rw [Fintype.card_prod,mul_right_comm]
  exact t

def lossFactor (h : ℕ) := 32^(h+1)

/-- A 1/32 fraction of row and word pairs each have probability
at least 1/32 of being marked. The columns are independent. -/
theorem common (F : (J → Bool) → J × B → Prop) (h : Dense F) :
    Fintype.card (Masks H J × (J × B)) ≤
      lossFactor (Fintype.card H) * count (Across (H:=H) F) := by
  let w := fun p => count fun u => F u p
  let Q := fun p => Fintype.card (J → Bool) ≤ 32*w p
  have mass : Fintype.card (J × B) ≤ 32*count Q :=
    plentiful w Fintype.card_pos (fun _ => count_cap _) (by
      have u := mean F h
      unfold w
      omega)
  let G := univ.filter Q
  have each (p : J × B) (hp : p ∈ G) :
      Fintype.card (Masks H J) ≤ 32^Fintype.card H *
        count (fun t : Masks H J => Across F (t,p)) := by
    have z := Nat.pow_le_pow_left (mem_filter.mp hp).2 (Fintype.card H)
    unfold Across Masks
    rw [Fintype.card_fun,count_pi (fun (_ : H) u => F u p),prod_const,card_univ]
    rwa [mul_pow] at z
  have t := sum_le_sum each
  rw [sum_const,smul_eq_mul,← mul_sum] at t
  have u := t.trans (Nat.mul_le_mul_left _ (sum_le_univ_sum_of_nonneg
    (fun _ => Nat.zero_le _)))
  rw [count_card] at mass
  rw [count_prod,count_swap,Fintype.card_prod,lossFactor,pow_succ']
  refine (Nat.mul_le_mul_left _ mass).trans ?_
  rw [mul_left_comm,mul_comm _ (univ.filter Q).card,mul_assoc]
  exact Nat.mul_le_mul_left _ u

end Knowing.Advice
