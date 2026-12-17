import Knowing.SwapEdges

/-! # The first positive correction to the number of graph shapes -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open Equiv MulAction
namespace SwapCode

variable {V : Type} [Fintype V]

theorem representative (e : Pair V) :
    ∃ p : Perm V, moved p = e.val ∧ Fintype.card (fixedBy (Graph V) p) =
    2^((Fintype.card V).choose 2 - (Fintype.card V - 2)) := by
  obtain ⟨x,y,ne,h⟩ := card_eq_two.mp e.property
  refine ⟨swap x y,?_,fixed_count ne⟩
  rw [h]
  ext v
  simp only [moved,mem_filter,mem_univ,true_and,mem_insert,mem_singleton]
  refine ⟨eq_or_eq_of_swap_apply_ne_self,?_⟩
  rintro (rfl|rfl)
  · simpa using ne.symm
  · simpa using ne

theorem first_correction (V : Type) [Fintype V] :
    2^((Fintype.card V).choose 2) + (Fintype.card V).choose 2 *
       2^((Fintype.card V).choose 2 - (Fintype.card V - 2)) ≤
    Fintype.card (Shape V) * (Fintype.card V).factorial := by
  let f := fun e : Pair V => (representative e).choose
  have hf (e : Pair V) := (representative e).choose_spec
  have inj : Function.Injective f := by
    intro e d eq
    apply Subtype.ext
    exact (hf e).1.symm.trans ((congrArg moved eq).trans (hf d).1)
  have notin : 1 ∉ (univ.image f) := by
    intro h
    obtain ⟨e,_,he⟩ := mem_image.mp h
    have hc := congrArg Finset.card (show moved (f e) = e.val from (hf e).1)
    simp [he,moved,e.property] at hc
  let c := fun p : Perm V => Fintype.card (fixedBy (Graph V) p)
  have id : Fintype.card (Graph V) ≤ c 1 := by
    let g : Graph V → fixedBy (Graph V) (1 : Perm V) := fun x =>
      ⟨x,mem_fixedBy.mpr (one_smul _ _)⟩
    exact Fintype.card_le_of_injective g (fun _ _ h => congrArg Subtype.val h)
  have contribution (e : Pair V) : c (f e) =
      2^((Fintype.card V).choose 2 - (Fintype.card V - 2)) := (hf e).2
  have burnside := sum_card_fixedBy_eq_card_orbits_mul_card_group (Perm V) (Graph V)
  rw [Fintype.card_perm] at burnside
  rw [← burnside]
  refine le_trans ?_ (sum_le_sum_of_subset (f:=c) (subset_univ (insert 1 (univ.image f))))
  rw [sum_insert notin,sum_image inj.injOn]
  simp only [contribution,sum_const,nsmul_eq_mul,card_univ,Fintype.card_finset_len]
  rw [total] at id
  exact Nat.add_le_add_right id _

end SwapCode

end Knowing.Unnamed
