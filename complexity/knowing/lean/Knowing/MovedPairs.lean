import Knowing.FixedAssignments
import Mathlib.Algebra.Order.BigOperators.Group.Finset

/-! # At least n minus two changed pairs incident with each moved vertex -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open Equiv MulAction

variable {V : Type} [Fintype V]

def moved (p : Perm V) := univ.filter fun x => p x ≠ x
def star (p : Perm V) (x : V) := (changed p).filter fun e => x ∈ e.val

theorem incident (p : Perm V) (x : V) (hx : x ∈ moved p) :
    Fintype.card V - 2 ≤ (star p x).card := by
  have ne := (mem_filter.mp hx).2
  let S := ((univ : Finset V).erase x).erase (p x)
  have size : S.card = Fintype.card V - 2 := by
    simp [S,card_erase_of_mem,ne,Nat.sub_sub]
  have diff (y : ↥S) : y.val ≠ p x ∧ y.val ≠ x := by
    simpa only [S,mem_erase,mem_univ,and_true] using y.property
  let e : ↥S → Pair V := fun y => ⟨{x,y.val},by simp [(diff y).2.symm]⟩
  have hit (y : ↥S) : e y ∈ star p x := by
    refine mem_filter.mpr ⟨mem_filter.mpr ⟨mem_univ _,?_⟩, by simp [e]⟩
    intro h
    have v : p x ∈ (onPairs p (e y)).val := mem_map.mpr ⟨x,by simp [e],rfl⟩
    rw [h] at v
    simp [e,ne,(diff y).1.symm] at v
  let f : ↥S → ↥(star p x) := fun y => ⟨e y,hit y⟩
  have inj : Function.Injective f := by
    intro y z h
    have eq : e y = e z := congrArg Subtype.val h
    have v : y.val ∈ (e y).val := by simp [e]
    rw [eq] at v
    exact Subtype.ext (by simpa [e,(diff y).2] using v)
  rw [← size]
  simpa using Fintype.card_le_of_injective f inj

theorem double_count (p : Perm V) : ∑ x, (star p x).card = (changed p).card*2 := by
  unfold star
  simp only [card_filter]
  rw [sum_comm]
  simp [show ∀ e : Pair V, e.val.card = 2 from fun e => e.property]

theorem changed_count (p : Perm V) :
    (moved p).card * (Fintype.card V - 2) ≤ 2*(changed p).card := by
  have h := sum_le_sum (s := moved p) fun x hx => incident p x hx
  rw [sum_const,Nat.nsmul_eq_mul] at h
  rw [mul_comm 2,←double_count]
  exact h.trans (sum_le_sum_of_subset (subset_univ _))

theorem fewer (p : Perm V) {b : ℕ} (room : 4*b+2 ≤ Fintype.card V) :
    Fintype.card (fixedBy (Graph V) p) * 2^(b*(moved p).card) ≤ Fintype.card (Graph V) := by
  rw [total, ← Fintype.card_finset_len]
  refine saves p ?_
  have h := Nat.mul_le_mul_left (moved p).card (show 4*b ≤ Fintype.card V - 2 by omega)
  linarith only [h,changed_count p]

end Knowing.Unnamed
