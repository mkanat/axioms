import Knowing.BandDeletion

/-! # Charging for binary row operations and the pullback to the original input -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Blocks Batch Hash Fast

variable {I : Type} {e : I → Word}
  {m b h k j t : I → ℕ} {v : ∀ i, Board (m i)} {r : ∀ i, Bits (m i)}
  {u : I → Finset Word} {l : I → Loads} {a : I → Word}

theorem select_time (hr : E e r) (ok : ∀ i, (u i).card < (r i).card)
    {f : ∀ i, Fin ((u i).card+1)} (hf : E e f) :
    E e (fun i => select (r i) (u i) (ok i) (f i)) :=
  hr.number (fun _ => rfl) (hf.val.fin (fun i => (f i).isLt.trans_le (ok i)))

theorem matrix_time (hv : E e v) (hr : E e r) (hu : E e u)
    (ok : ∀ i, (u i).card < (r i).card) :
    E e (fun i => matrix (v i) (r i) (u i) (ok i)) := by
  let n := fun i => (u i).card+1
  let d := fun x : Σ i, Fin (n i) => (u x.1).card
  have row := (hv.ix n).apply (select_time (u:=fun x => u x.1) (hr.ix n)
    (fun x => ok x.1) (atIndex e n))
  have col := ((hu.ix n).ix d).number (fun _ => rfl) (atIndex _ d)
  exact functions hu.card.succ (functions (hu.card.ix n) ((row.ix d).mem col).decide)

theorem remap_time (hr : E e r) (ok : ∀ i, (u i).card < (r i).card)
    {R : ∀ i, Bits ((u i).card+1)} (hR : E e R) :
    E e (fun i => (R i).image (select (r i) (u i) (ok i))) :=
  hR.image (U:=fun i => Fin (m i)) (f:=fun i => select (r i) (u i) (ok i))
    ((hr.over R).number (fun _ => rfl)
      ((item e R).val.fin (fun x => x.2.val.isLt.trans_le (ok x.1))))

theorem cancel_time (hv : E e v) (hr : E e r) (hu : E e u) :
    E e (fun i => cancel (v i) (r i) (u i)) := by
  let ok := fun i => (u i).card < (r i).card
  apply (hu.card.lt hr.card).cases
  · have rows := (hu.card.on ok).relation
      (matrix_time (hv.on ok) (hr.on ok) (hu.on ok) (fun i => i.property))
    have chosen := remap_time (u:=fun i => u i.val) (hr.on ok) (fun i => i.property) rows
    exact chosen.congr fun i => by rw [cancel,dite_eq_left i.property]
  exact (empty (T:=fun i : {i // ¬ok i} => Fin (m i.val))).congr fun i =>
    by rw [cancel,dite_eq_right i.property]

theorem check_time (hm : E e m) (hv : E e v) (hr : E e r) (hl : Point e l)
    (hb : E e b) (hh : E e h) (hs : E e (fun i => scale (b i) (h i))) :
    E e (fun i => check (v i) (r i) (l i) (b i) (h i)) := by
  let w := fun i => winners (v i) (r i) (l i) (b i) (h i)
  let ok := fun i => (w i).Nonempty
  have win := winners_time hm hv hr hl hb hh hs
  apply win.nonempty.cases
  · have pick := (win.on ok).first fun i => i.property
    have small := reduced_time (hm.on ok) (hv.on ok) (hr.on ok) (hl.on ok)
      (hb.on ok) (hh.on ok) pick (hs.on ok)
      (fun i => mem_range.mp (mem_filter.mp (picked _ i.property)).1)
    exact (cancel_time (hv.on ok) small.fst small.snd).congr fun i =>
      by dsimp only [check]; rw [dite_eq_left i.property,solve]
  exact (empty (T:=fun i : {i // ¬ok i} => Fin (m i.val))).congr fun i =>
    by dsimp only [check]; rw [dite_eq_right i.property]

end Knowing.SparseParity
