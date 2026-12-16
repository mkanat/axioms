import Knowing.PruneCost

/-! # Polynomially many candidate strings for any answer procedure -/

noncomputable section
namespace Knowing.Fast
open Blocks Batch Hash Finset
open scoped Classical

variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)] [∀ i, Fintype (T i)]
  {r : I → ℕ} {R : ∀ i, Reply (T i) (Masks (r i))} {l : ∀ i, List (T i)}

theorem Point.extend (p : Point e R) (d : Small e T) (h : E e r)
    (hr : Small e (fun i => Masks (r i))) (rows : Rows e l) :
    E e (fun i => Hash.extend (R i) (l i)) := by
  let z := fun i j => Hash.extend (R i) ((l i).drop j)
  let n := fun i => (l i).length
  have start : E e (fun i => z i (n i)) := by
    have init : E e (fun i => (∅ : Finset (T i))) := empty
    exact init.one.congr fun i => by simp [z,n,Hash.extend]
  let v := fun x : Σ i, Fin (n i) => z x.1 (x.2.val + 1)
  let b := given (indexed e n) v
  have old := state (indexed e n) v
  have a := rows.entry.more v
  have kids := old.union (old.image (f:=fun x u => insert ((l x.1).get x.2) u)
    ((item b v).insert (a.over v)))
  have t := ((rows.ix n).drop (atIndex _ _).val.succ).set
  have step : E b (fun x => z x.1 x.2.val) := by
    have it := ((p.ix n).more v).prune ((d.sets.ix n).more v)
      ((h.ix n).more v) ((hr.sets.ix n).more v) ((t.more v).insert a) kids kids.card
    apply it.congr
    intro x
    dsimp only [z,v]
    rw [List.drop_eq_getElem_cons x.2.isLt,Hash.extend]
    rfl
  obtain ⟨_,size,le⟩ := d.listSize hr.card.sq.bound
  have done := backward z rows.size start step size (fun i _ _ => le i _ (Hash.width _ _))
  exact done.congr (fun i => by simp [z])

theorem Point.shortlist (p : Point e R) (d : Small e T) (h : E e r)
    (hr : Small e (fun i => Masks (r i))) :
    E e (fun i => Hash.outputs (R i)) :=
  p.extend d h hr d.sets.ordered

end Knowing.Fast
