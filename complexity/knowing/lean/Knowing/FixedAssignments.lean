import Knowing.UnorderedPairs
import Mathlib.Data.Finset.Max

/-! # Two opposite orders bound the number of invariant graphs -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open Equiv MulAction

variable {V : Type} [Fintype V]

def retained (p : Perm V) (f : Pair V → ℤ) :=
  univ.filter fun e => f e ≤ f (onPairs p e)

def changed (p : Perm V) :=
  univ.filter fun e => onPairs p e ≠ e

/-- If the tested values agree, any first disagreement would have
a still smaller disagreement at its image. -/
theorem through (p : Perm V) (f : Pair V → ℤ)
    {x y : fixedBy (Graph V) p}
    (h : ∀ e ∈ retained p f, x.val.edge e = y.val.edge e) : x=y := by
  apply Subtype.ext
  apply Graph.ext
  intro e
  by_contra bad
  let s := univ.filter fun t => x.val.edge t ≠ y.val.edge t
  obtain ⟨t,ht,least⟩ := s.exists_min_image f ⟨e,mem_filter.mpr ⟨mem_univ _,bad⟩⟩
  have miss := (mem_filter.mp ht).2
  have next : onPairs p t ∈ s := by
    apply mem_filter.mpr
    exact ⟨mem_univ _,by rwa [invariant,invariant]⟩
  exact miss (h _ (mem_filter.mpr ⟨mem_univ _,least _ next⟩))

theorem at_most (p : Perm V) (f : Pair V → ℤ) :
    Fintype.card (fixedBy (Graph V) p) ≤ 2^(retained p f).card := by
  let enc : fixedBy (Graph V) p → (↥(retained p f) → Bool) := fun x t => x.val.edge t.val
  have inj : Function.Injective enc := fun _ _ eq =>
    through p f fun e he => congrFun eq ⟨e,he⟩
  simpa [Fintype.card_fun] using Fintype.card_le_of_injective enc inj

theorem opposite (p : Perm V) {f : Pair V → ℤ} (inj : Function.Injective f) :
    (retained p f).card + (retained p (-f)).card + (changed p).card =
      2 * Fintype.card (Pair V) := by
  have both : retained p f ∪ retained p (-f) = univ := by
    ext e
    simp [retained,le_total]
  have eq : retained p f ∩ retained p (-f) =
      univ.filter (fun e => ¬ onPairs p e ≠ e) := by
    ext e
    simp [retained,← le_antisymm_iff,inj.eq_iff,eq_comm]
  rw [← card_union_add_card_inter,both,eq,card_univ,add_assoc,add_comm
    (univ.filter (fun e => ¬ onPairs p e ≠ e)).card]
  unfold changed
  rw [card_filter_add_card_filter_not,card_univ,two_mul]

theorem saves (p : Perm V) {r : ℕ} (many : 2*r ≤ (changed p).card) :
    Fintype.card (fixedBy (Graph V) p) * 2^r ≤ 2^(Fintype.card (Pair V)) := by
  let f : Pair V → ℤ := fun e => (Fintype.equivFin (Pair V) e).val
  have inj : Function.Injective f := by
    intro a b h
    exact (Fintype.equivFin _).injective (Fin.ext (Int.ofNat_inj.mp h))
  have e := opposite p inj
  obtain ⟨g,hg⟩ : ∃ g : Pair V → ℤ, (retained p g).card + r ≤ Fintype.card (Pair V) := by
    by_cases h : (retained p f).card + r ≤ Fintype.card (Pair V)
    · exact ⟨f,h⟩
    exact ⟨-f, by omega⟩
  refine (Nat.mul_le_mul_right (2^r) (at_most p g)).trans ?_
  rw [← pow_add]
  exact Nat.pow_le_pow_right (by decide) hg

end Knowing.Unnamed
