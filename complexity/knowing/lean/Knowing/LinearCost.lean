import Knowing.LinearRows

/-! # The tape clock for a dependence over the binary field -/

noncomputable section
namespace Knowing.Fast
open Blocks Batch XorRows Hash Finset
open scoped Classical symmDiff

variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)]
  {d : I → ℕ} {s : ∀ i, Work (d i)} {v : ∀ i, Data (d i)}
  {j : ∀ i, Fin (d i)} {p : ∀ i, Fin (d i+1)}

theorem E.symmDiff [∀ i, DecidableEq (T i)] {a b : ∀ i, Finset (T i)}
    (x : E e a) (y : E e b) : E e (fun i => a i ∆ b i) :=
  ((x.union y).diff (x.inter y)).congr fun _ => by
    ext
    simp only [mem_symmDiff,mem_sdiff,mem_union,mem_inter]
    tauto

theorem E.pivotRows (h : E e d) (a : E e v) (u : E e s) (b : E e j) :
    E e (fun i => XorRows.pivots (v i) (s i) (j i)) := by
  let k := fun i => (s i).1
  have q := (u.snd.over k).apply (item _ _)
  have hit := ((h.over k).label (a.over k) q).apply (b.over k)
  exact u.fst.filter (p:=fun i l => value (v i) ((s i).2 l) (j i) = true) hit.test

theorem E.rowRemove (h : E e d) (a : E e v) (u : E e s) (b : E e j) (l : E e p) :
    E e (fun i => XorRows.remove (v i) (s i) (j i) (p i)) := by
  let n := fun i => d i+1
  have q := (u.snd.ix n).apply (atIndex _ _)
  have hit := ((h.ix n).label (a.ix n) q).apply (b.ix n)
  have add := q.symmDiff ((u.snd.apply l).ix n)
  exact (u.fst.erase l).pair (functions h.succ (hit.test.choose add q))

theorem E.rowStep (h : E e d) (a : E e v) (u : E e s) (b : E e j) :
    E e (fun i => XorRows.step (v i) (s i) (j i)) := by
  let z := fun i => XorRows.pivots (v i) (s i) (j i)
  let ok := fun i => (z i).Nonempty
  have pick := h.pivotRows a u b
  apply pick.nonempty.cases
  · have l := (pick.on ok).first fun i => i.property
    exact ((h.on ok).rowRemove (a.on ok) (u.on ok) (b.on ok) l).congr fun i =>
      by rw [XorRows.step,dite_eq_left i.property]
  exact (u.on _).congr fun i => by rw [XorRows.step,dite_eq_right i.property]

theorem work_size {d : ℕ} (s : Work d) :
    (put s).length ≤ duo (bitsSize (d+1)) (cells (d+1) (duo (d+1) (bitsSize (d+1)))) := by
  have b := table_size (f:=s.2) (m:=d+1) (n:=bitsSize (d+1))
    (fun i => by rw [length_fin]; exact i.isLt.le) (fun _ => bits_le _ le_rfl)
  rw [Fintype.card_fin] at b
  have c := bits_le s.1 le_rfl
  rw [← Prod.mk.eta (p:=s),pair_length]
  unfold duo cells
  omega

theorem E.rowWork (h : E e d) (a : E e v) :
    E e (fun i => work (v i) (d i)) := by
  let z := fun i j => work (v i) j
  let prev := fun x : Σ i, Fin (d i) => z x.1 x.2.val
  have start : E e (fun i => z i 0) :=
    h.succ.finset.pair (functions h.succ (atIndex _ _).one)
  have tick := ((h.ix d).more prev).rowStep ((a.ix d).more prev)
    (state (indexed e d) prev) ((atIndex _ _).more prev)
  have m := h.succ.bound
  exact run z h start (tick.congr fun x => by
    dsimp only [z,prev]; rw [work,dite_eq_left x.2.isLt])
    (m.bitsSize.duo (m.cells (m.duo m.bitsSize))) (fun _ _ _ => work_size _)

theorem E.relation (h : E e d) (a : E e v) :
    E e (fun i => XorRows.relation (v i)) := by
  have b := h.rowWork a
  exact b.snd.apply (b.fst.first (fun i => XorRows.remains _))

end Knowing.Fast
