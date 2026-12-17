import Knowing.ParitySheet
import Knowing.BandElimination

/-! # The cost of the full parity check schedule -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Blocks Batch Hash Fast

variable {I : Type} {e : I → Word}
  {m b h k j t : I → ℕ} {v : ∀ i, Board (m i)} {r : ∀ i, Bits (m i)}
  {u : I → Finset Word} {l : I → Loads} {a : I → Word}
  {x : ∀ i, Tests (m i) (t i)} {y : ∀ i, Masks (m i)}

theorem failures_time (ht : E e t) (hx : E e x) (hy : E e y) :
    E e (fun i => failures (x i) (y i)) := by
  let s := fun i => (univ : Finset (Fin (t i)))
  let p := fun a : Σ i, ↥(s i) => x a.1 a.2.val
  have bit := ((hx.over s).apply (item e s)).parity (f:=fun a => y a.1)
    (((hy.over s).over p).apply (item _ _))
  exact (ht.finset.filter (p:=fun i j => parity (x i j) (y i) = true) bit.test).card

theorem frequency_time (hm : E e m) (ht : E e t) (hv : E e v) (hx : E e x) :
    Point e (fun i => frequency (v i) (x i)) := by
  let A := fun _ : I => Word
  let n := fun x : Sigma A => m x.1
  have entryTime := functions (g:=fun x : Sigma A => entry (v x.1) x.2) (hm.up A)
    ((((hv.up A).ix n).apply (atIndex _ _)).mem ((inner e A).ix n)).decide
  exact failures_time (ht.up A) (hx.up A) entryTime

theorem prepend_aux (hr : E e r) (hx : E e x) {f : ∀ i, Fin (t i+1)} (hf : E e f) :
    E e (fun i => (Fin.cons (r i) (x i) : Tests (m i) (t i+1)) (f i)) := by
  let ok := fun i => (f i).val = 0
  apply (hf.val.eq (fixed 0)).cases
  · exact (hr.on ok).congr fun i => by
      rw [show f i.val = 0 from Fin.ext i.property,Fin.cons_zero]
  have pred := ((hf.val.on (fun i => ¬ok i)).sub (fixed 1)).fin (n:=fun i => t i.val)
    (fun i => by have h : (f i.val).val ≠ 0 := i.property; omega)
  refine ((hx.on _).apply pred).congr fun i => ?_
  let j : Fin (t i.val) := ⟨(f i.val).val-1,by
    have h : (f i.val).val ≠ 0 := i.property
    omega⟩
  have eq : f i.val = j.succ := Fin.ext (by
    have h : (f i.val).val ≠ 0 := i.property
    simp only [j,Fin.val_succ]
    omega)
  exact (congrArg (fun k => (Fin.cons (r i.val) (x i.val) : Tests (m i.val) (t i.val+1)) k)
    eq).trans (Fin.cons_succ ..) |>.symm

theorem prepend_time (ht : E e t) (hr : E e r) (hx : E e x) :
    E e (fun i => (Fin.cons (r i) (x i) : Tests (m i) (t i+1))) :=
  functions ht.succ (prepend_aux (hr.ix _) (hx.ix _) (atIndex _ _))

theorem schedule_time (hm : E e m) (hv : E e v) (hr : E e r)
    (hb : E e b) (hh : E e h) (hs : E e (fun i => scale (b i) (h i))) (ht : E e t) :
    E e (fun i => schedule (v i) (r i) (b i) (h i) (t i)) := by
  let z := fun i j => schedule (v i) (r i) (b i) (h i) j
  let prev := fun x : Σ i, Fin (t i) => z x.1 x.2.val
  have base : E e (fun i => z i 0) :=
    functions (fixed 0) ((empty (T:=fun x : Σ i, Fin 0 => Fin (m x.1))).congr
      fun x => Fin.elim0 x.2)
  have j := (atIndex e t).val.more prev
  have orig := (hv.ix t).more prev
  have old := state (indexed e t) prev
  have len := (hm.ix t).more prev
  have loads := frequency_time len j orig old
  have row := check_time len orig ((hr.ix t).more prev) loads
    ((hb.ix t).more prev) ((hh.ix t).more prev) ((hs.ix t).more prev)
  refine run z ht base (prepend_time j row old)
    (ht.bound.cells (ht.bound.duo hm.bound.bitsSize)) ?_
  intro i j le
  have p := table_size (f:=z i j) (m:=t i) (n:=bitsSize (m i))
    (fun a => by rw [length_fin]; exact a.isLt.le.trans le) (fun _ => bits_le _ le_rfl)
  rw [Fintype.card_fin] at p
  exact p.trans (Nat.mul_le_mul_right _ le)

theorem accepts_time (hm : E e m) (hv : E e v) (hr : E e r)
    (hb : E e b) (hh : E e h) (hs : E e (fun i => scale (b i) (h i)))
    (hk : E e k) (hy : E e y) :
    E e (fun i => accepts (v i) (r i) (b i) (h i) (k i) (y i)) := by
  have ht : E e (fun i => rounds (v i) (k i)) :=
    ((fixed 32).mul hk.succ).mul (((sites_time hm hv).card.add (fixed 2)).clog)
  have run := schedule_time hm hv hr hb hh hs ht
  exact (((fixed 8).mul (failures_time ht run hy)).le ht).decide

end Knowing.SparseParity
