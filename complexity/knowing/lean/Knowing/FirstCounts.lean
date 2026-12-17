import Knowing.SparseCodes

/-! # Counts determine the first successful query in each group -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {I U : Type} [Fintype I] [DecidableEq U]

def load (f : I → Option U) (u : U) := (univ.filter fun i => f i = some u).card

def value (r : U → ℕ) (z : Option U) := z.elim 0 r

theorem weighted (f : I → Option U) (r : U → ℕ)
    (T : Finset (Option U)) (h : ∀ i, f i ∈ T) :
    (∑ i, value r (f i)) = ∑ v ∈ T, v.elim 0 (fun u => load f u * r u) := by
  have ok : Set.MapsTo f ↑(univ : Finset I) ↑T := fun x _ => h x
  rw [← sum_fiberwise_of_maps_to ok]
  refine sum_congr rfl fun y _ => ?_
  calc
    _ = ∑ _i ∈ univ.filter (fun i => f i = y), value r y := by
      exact sum_congr rfl fun i hi => congrArg _ (mem_filter.mp hi).2
    _ = _ := by cases y <;> simp [value,load]

theorem from_counts {f g : I → Option U} {r : U → ℕ}
    (eq : ∀ u, load f u = load g u)
    (best : ∀ i, f i = g i ∨ value r (g i) < value r (f i)) : f = g := by
  let T := univ.image f ∪ univ.image g
  have left : ∀ i, f i ∈ T := fun i => mem_union_left _ (mem_image_of_mem _ (mem_univ i))
  have right : ∀ i, g i ∈ T := fun i => mem_union_right _ (mem_image_of_mem _ (mem_univ i))
  have same : (∑ i, value r (f i)) = ∑ i, value r (g i) := by
    rw [weighted _ _ _ left,weighted _ _ _ right]
    simp only [eq]
  funext i
  by_contra ne
  exact same.not_gt (sum_lt_sum (s:=univ) (fun j _ =>
    (best j).elim (fun e => by rw [e]) LT.lt.le)
    ⟨i,mem_univ i,(best i).resolve_left ne⟩)

end Knowing.Capacity
