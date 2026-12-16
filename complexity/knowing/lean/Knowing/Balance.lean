import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Fintype.Powerset
import Mathlib.Data.Nat.Choose.Sum
import Mathlib.Logic.Equiv.Fin.Basic
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Tactic.Ring

/-!
# Balanced partitions and Hamming balls

Concentrating a total of n objects in three bins with at most ⌈n/2⌉
in each maximizes the product of factorials at the two half sizes.
We also count the words at small distance from a given ternary word.
-/

namespace Knowing.Split
open Finset

private theorem shift (a b t : ℕ) (hab : a ≤ b) (ht : t ≤ a) :
    a.factorial * b.factorial ≤ (a-t).factorial * (b+t).factorial := by
  induction t with
  | zero => simp
  | succ t ih =>
    refine le_trans (ih (by omega)) ?_
    rw [show a-t = (a-(t+1))+1 by omega, Nat.factorial_succ,
      ← Nat.add_assoc, Nat.factorial_succ (b+t)]
    rw [mul_assoc, mul_left_comm (a-(t+1)).factorial]
    exact Nat.mul_le_mul_right _ (by omega)

private theorem concentrate (a b c m : ℕ) (hb : b ≤ a) (hc : c ≤ a)
    (ha : a ≤ m) (ht : m ≤ a + b + c) :
    a.factorial * b.factorial * c.factorial ≤
      m.factorial * (a+b+c-m).factorial := by
  by_cases h : m ≤ a + b
  · have h₁ := shift b a (m-a) hb (by omega)
    rw [show a + (m-a) = m by omega, mul_comm b.factorial, mul_comm _ m.factorial] at h₁
    refine le_trans (Nat.mul_le_mul_right c.factorial h₁) ?_
    rw [mul_assoc, show a+b+c-m = b-(m-a)+c by omega]
    exact Nat.mul_le_mul_left _ (Nat.le_of_dvd (Nat.factorial_pos _)
      (Nat.factorial_mul_factorial_dvd_factorial_add _ _))
  · have h₁ := Nat.le_of_dvd (Nat.factorial_pos _)
      (Nat.factorial_mul_factorial_dvd_factorial_add a b)
    refine le_trans (Nat.mul_le_mul_right c.factorial h₁) ?_
    have h₂ := shift c (a+b) (m-(a+b)) (by omega) (by omega)
    rw [show a+b+(m-(a+b)) = m by omega, show c-(m-(a+b)) = a+b+c-m by omega,
      mul_comm c.factorial, mul_comm _ m.factorial] at h₂
    exact h₂

private theorem three (a b c m : ℕ) (ha : a ≤ m) (hb : b ≤ m) (hc : c ≤ m)
    (ht : m ≤ a+b+c) :
    a.factorial * b.factorial * c.factorial ≤ m.factorial * (a+b+c-m).factorial := by
  by_cases h : b ≤ a ∧ c ≤ a
  · exact concentrate a b c m h.1 h.2 ha ht
  by_cases k : c ≤ b
  · rw [mul_comm a.factorial b.factorial, Nat.add_comm a b]
    exact concentrate b a c m (by omega) k hb (by omega)
  · rw [mul_comm _ c.factorial, ← mul_assoc, show a+b+c = c+a+b by omega]
    exact concentrate c a b m (by omega) (by omega) hc (by omega)

variable {V : Type} [Fintype V]

def count (c : V → Fin 3) (t : Fin 3) := Fintype.card {i // c i = t}

def Balanced (c : V → Fin 3) := ∀ t, count c t ≤ (Fintype.card V + 1) / 2

theorem balanced_cost (c : V → Fin 3) (hc : Balanced c) :
    (∏ t, (count c t).factorial) ≤
      ((Fintype.card V + 1) / 2).factorial * (Fintype.card V / 2).factorial := by
  have total : ∑ t, count c t = Fintype.card V := by
    simp only [count, Fintype.card_subtype, sum_card_fiberwise_eq_card_filter]
    simp
  simp only [Fin.sum_univ_three] at total
  simp only [Fin.prod_univ_three]
  have gap : count c 0 + count c 1 + count c 2 - (Fintype.card V + 1) / 2 =
      Fintype.card V / 2 := by omega
  rw [← gap]
  exact three _ _ _ _ (hc 0) (hc 1) (hc 2) (by omega)

variable [DecidableEq V]

def distance (a b : V → Fin 3) : ℕ := #{i | a i ≠ b i}

def ball (c : V → Fin 3) (d : ℕ) :=
  univ.filter (fun a => distance c a ≤ d)

def volume (n d : ℕ) := ∑ j ∈ range (d+1), n.choose j * 2^j

private def patch (c : V → Fin 3) (s : Finset V) (f : s → Fin 2) (i : V) : Fin 3 :=
  if h : i ∈ s then (finSuccAboveEquiv (c i) (f ⟨i,h⟩)).val else c i

theorem ball_card (c : V → Fin 3) (d : ℕ) :
    (ball c d).card ≤ volume (Fintype.card V) d := by
  let pieces (s : Finset V) := univ.image (patch c s)
  let shells (j : ℕ) := (powersetCard j univ).biUnion pieces
  have cover : ball c d ⊆ (range (d+1)).biUnion shells := by
    intro a ha
    let s := univ.filter (fun i => c i ≠ a i)
    have hs : s.card ≤ d := (mem_filter.mp ha).2
    have ne (i : s) : a i ≠ c i := Ne.symm (mem_filter.mp i.property).2
    let f (i : s) := (finSuccAboveEquiv (c i)).symm ⟨a i, ne i⟩
    refine mem_biUnion.mpr ⟨s.card, mem_range.mpr (by omega), mem_biUnion.mpr
      ⟨s, mem_powersetCard.mpr ⟨subset_univ _, rfl⟩, mem_image.mpr ⟨f, mem_univ _, ?_⟩⟩⟩
    funext i
    by_cases hi : i ∈ s
    · rw [patch, dite_eq_left hi]
      exact congrArg Subtype.val ((finSuccAboveEquiv (c i)).apply_symm_apply ⟨a i,ne ⟨i,hi⟩⟩)
    · rw [patch, dite_eq_right hi]
      by_contra h
      exact hi (mem_filter.mpr ⟨mem_univ _, h⟩)
  refine le_trans (card_le_card cover) (le_trans card_biUnion_le ?_)
  apply sum_le_sum
  intro j _
  refine le_trans card_biUnion_le ?_
  calc
    _ ≤ ∑ _s ∈ (powersetCard j (univ : Finset V)), 2^j := by
      apply sum_le_sum
      intro s hs
      refine le_trans card_image_le ?_
      simp [(mem_powersetCard.mp hs).2]
    _ = _ := by simp [card_powersetCard]

end Knowing.Split
