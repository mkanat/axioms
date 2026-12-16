import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Fintype.Powerset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Data.Fintype.BigOperators

/-! # Counting the incidences of selected bundles -/

namespace Knowing.Lift
open Finset
variable {V E : Type} [DecidableEq V] [Fintype V]
    (h : E → Finset V)

/-- Every vertex belongs to exactly one chosen bundle. -/
def Exact (S : Finset E) : Prop := ∀ v, (S.filter (v ∈ h ·)).card = 1

instance (S : Finset E) : Decidable (Exact h S) := by unfold Exact; infer_instance

theorem occurrences (S : Finset E) :
    ∑ v : V, (S.filter (v ∈ h ·)).card = ∑ e ∈ S, (h e).card := by
  have a (v : V) : (S.filter (v ∈ h ·)).card =
      ∑ e ∈ S, if v ∈ h e then 1 else 0 := by rw [← sum_filter]; simp
  simp_rw [a]
  rw [sum_comm]
  apply sum_congr rfl
  intro e _
  rw [← sum_filter]
  simp

theorem exact_iff (S : Finset E) :
    Exact h S ↔ (S.biUnion h).card = Fintype.card V ∧
      ∑ e ∈ S, (h e).card = Fintype.card V := by
  rw [card_eq_iff_eq_univ, ← occurrences]
  have pos (v : V) : v ∈ S.biUnion h ↔ 1 ≤ (S.filter (v ∈ h ·)).card := by
    simp [Finset.Nonempty]
  constructor
  · intro hex
    constructor
    · exact eq_univ_iff_forall.mpr fun v => (pos v).mpr (hex v).ge
    · simp [show ∀ v, (S.filter (v ∈ h ·)).card = 1 from hex]
  · rintro ⟨hall, hs⟩
    have he : ∑ _v : V, (1 : ℕ) = ∑ v : V, (S.filter (v ∈ h ·)).card := by
      rw [hs]; simp
    exact fun v => ((sum_eq_sum_iff_of_le (fun i _ => (pos i).mp (hall ▸ mem_univ i))).mp
      he v (mem_univ _)).symm

variable [DecidableEq E]

/-- The two full degrees force all selected bundles to contribute. -/
theorem full_degrees (hne : ∀ e, (h e).Nonempty) (S T : Finset E) (ht : T ⊆ S) :
    (T.biUnion h).card = Fintype.card V ∧ (∑ e ∈ S, (h e).card) = Fintype.card V ↔
      T = S ∧ Exact h S := by
  rw [exact_iff]
  constructor
  · rintro ⟨hT, hS⟩
    have he : T = S := by
      apply Subset.antisymm ht
      intro e he
      by_contra hmiss
      have ep := single_le_sum (f := fun e => (h e).card) (fun _ _ => Nat.zero_le _)
        (mem_sdiff.mpr ⟨he,hmiss⟩)
      have sum := sum_sdiff (f := fun e => (h e).card) ht
      have lb : (T.biUnion h).card ≤ ∑ i ∈ T, (h i).card := card_biUnion_le
      have ea := card_pos.mpr (hne e)
      omega
    exact ⟨he, he ▸ hT, hS⟩
  · rintro ⟨rfl, hs⟩
    exact hs

end Knowing.Lift
