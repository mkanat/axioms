import Knowing.BirdCost
import Knowing.WalshFilter
import Knowing.RequestsCost

/-! # A clock for the determinant-based deletion procedure -/

noncomputable section
namespace Knowing.Fast
open Blocks Finset Table
open scoped Classical

variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)] [∀ i, Fintype (T i)]
  {d : I → ℕ} {V : ∀ i, T i → Fin (d i) → ℤ} {s m : ∀ i, Finset (T i)}

theorem E.moment (h : E e d) (v : E e V) (k : E e s) :
    E e (fun i => Table.moment (V i) (s i)) := by
  apply writeMatrix h
  let n := fun x : Σ i, Fin (d i) => d x.1
  let t := fun x : Σ y, Fin (n y) => s x.1.1
  have hv := ((v.ix d).ix n).over t
  have row := hv.apply (item _ _)
  have a := ((atIndex e d).ix n).over t
  have b := (atIndex (indexed e d) n).over t
  have body := ((k.ix d).ix n).zsum (f:=fun x j => V x.1.1 j x.1.2 * V x.1.1 j x.2)
    ((row.apply a).zmul (row.apply b))
  exact body.congr fun _ => (moment_apply ..).symm

theorem E.volume (h : E e d) (v : E e V) (k : E e s) :
    E e (fun i => Table.volume (V i) (s i)) := by
  apply (h.det (h.moment v k)).congr
  intro i
  unfold Table.volume
  congr 1

theorem E.deletable (h : E e d) (v : E e V) (a : E e m) (k : E e s) :
    E e (fun i => Table.deletable (V i) (m i) (s i)) := by
  have here := item e s
  have after := (h.over s).volume (v.over s) ((k.over s).erase here)
  have before := (h.volume v k).over s
  have coeff := (fixed (2:ℤ)).zmul h.toInt
  have c := coeff.over s
  have high := (c.zmul after).zlt ((c.zsub (fixed (1:ℤ))).zmul before)
  refine k.filter (p:=fun i j => 0 < Table.volume (V i) ((s i).erase j) ∧
    (j ∈ m i ∨ Grabs (V i) (s i) j)) ?_
  exact ((fixed (0:ℤ)).zlt after).and (((a.over s).mem here).or (high.iff
    (fun _ => by rw [Grabs,Fintype.card_fin])))

theorem E.deleteStep (h : E e d) (v : E e V) (a : E e m) (k : E e s) :
    E e (fun i => trim (V i) (m i) (s i)) := by
  let p := fun i => (Table.deletable (V i) (m i) (s i)).Nonempty
  have set := h.deletable v a k
  apply set.nonempty.cases
  · apply ((k.on p).erase ((set.on p).first (fun i => i.property))).congr
    intro i
    rw [trim,dite_eq_left i.property]
  exact (k.on _).congr fun i => by rw [trim,dite_eq_right i.property]

theorem Small.rest (dom : Small e T) (h : E e d) (v : E e V) (a : E e m) :
    E e (fun i => Table.rest (V i) (m i)) := by
  let n := fun i => Fintype.card (T i)
  let z := fun i j => (trim (V i) (m i))^[j] univ
  let prev := fun x : Σ i, Fin (n i) => z x.1 x.2.val
  have step := ((h.ix n).more prev).deleteStep ((v.ix n).more prev)
    ((a.ix n).more prev) (state _ prev)
  have size := dom.card.bound.cells dom.sets.length_bound
  refine run z dom.card dom.sets (step.congr fun _ => (Function.iterate_succ_apply' ..).symm)
    size (fun i j _ => ?_)
  exact (set_length (fun x _ => key_le (mem_univ x))).trans
    (Nat.mul_le_mul_right _ (card_le_univ _))

end Knowing.Fast
