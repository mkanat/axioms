import Knowing.RequestsCost
import Knowing.Segments

/-!
# Computing the greedy hash on a binary machine

At stage j the suffix is complete. Recompute the set of requests that
agree on the first j positions, then process position j. The loop stores
one column per position, including the still zero columns.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Finset Batch
open scoped Classical

section
variable {L T : Type}

def pending (R : Finset (Request L T)) (l : List T) :=
  R.filter fun z => ∀ a ∈ l, Hash.same (fun p => p.2.1) (fun p => p.2.2) a z

def partialHash (r : ℕ) (R : Finset (Request L T)) (l : List T) (j : ℕ) : T → Masks r :=
  Hash.greedy (fun p => p.2.1) (fun p => p.2.2) (l.drop j) (pending R (l.take j))

theorem partialHash_next (r : ℕ) (R : Finset (Request L T)) (l : List T) (j : Fin l.length) :
    let a := l.get j
    let c := partialHash r R l (j.val+1)
    let active := pending R (l.take j.val)
    partialHash r R l j.val =
      Function.update c a (Hash.choose
        (active.filter (fun z => ¬Hash.same (fun p => p.2.1) (fun p => p.2.2) a z))
        (Hash.bad c (fun p => p.2.1) (fun p => p.2.2) a)) := by
  have eq : pending R (l.take (j.val+1)) =
      (pending R (l.take j.val)).filter
        (Hash.same (fun p => p.2.1) (fun p => p.2.2) (l.get j)) := by
    rw [List.take_succ_eq_append_getElem j.isLt]
    ext
    simp only [pending,mem_filter,List.forall_mem_append,List.forall_mem_singleton,and_assoc,List.get_eq_getElem]
  dsimp only [partialHash]
  rw [List.drop_eq_getElem_cons j.isLt,Hash.greedy,eq]
  rfl

end

variable {I : Type} {e : I → Word} {T L : I → Type} [∀ i, Code (T i)] [∀ i, Code (L i)]
  {R : ∀ i, Finset (Request (L i) (T i))} {l : ∀ i, List (T i)} {r : I → ℕ}

theorem E.pending (req : E e R) (h : Rows e l) :
    E e (fun i => Fast.pending (R i) (l i)) := by
  apply req.filter (p:=fun i z => ∀ a ∈ l i,
    Hash.same (fun p => p.2.1) (fun p => p.2.2) a z)
  have v := h.over R
  exact v.forall_mem (P:=fun x a => Hash.same (fun p => p.2.1) (fun p => p.2.2) a x.2.val)
    (v.entry.same ((item _ _).ix _))

variable [∀ i, Fintype (T i)]

theorem Small.greedy (d : Small e T) (h : E e r) (hr : Small e (fun i => Masks (r i)))
    (req : E e R) (rows : Rows e l) :
    E e (fun i => Hash.greedy (G:=Masks (r i)) (fun p => p.2.1) (fun p => p.2.2)
      (l i) (R i)) := by
  let z := fun i => partialHash (r i) (R i) (l i)
  let n := fun i => (l i).length
  have start : E e (fun i => z i (n i)) := by
    have zero := d.tabulate (f:=fun i _ => (0 : Masks (r i))) (h.zeroMask.up T)
    exact zero.congr fun i => by simp [z,n,partialHash,Hash.greedy]
  let v := fun x : Σ i, Fin (n i) => z x.1 (x.2.val + 1)
  let b := given (indexed e n) v
  have dx : Small b (fun x => T x.1) := (d.sets.ix n).more v
  have hx : Small b (fun x => Masks (r x.1)) := (hr.sets.ix n).more v
  have active := (req.ix n).pending ((rows.ix n).take (atIndex _ _).val)
  have one := dx.oneColumn ((h.ix n).more v) hx (state _ v) (rows.entry.more v) (active.more v)
  have step : E b (fun x => z x.1 x.2.val) :=
    one.congr fun x => (partialHash_next _ _ _ x.2).symm
  obtain ⟨_,size,le⟩ := d.tableBound hr
  have t := backward z rows.size start step size (fun i _ _ => le i _)
  exact t.congr fun i => by
    have eq : pending (R i) [] = R i := by ext; simp [pending]
    simp [z,partialHash,eq]

theorem Small.hashCode (d : Small e T) (h : E e r) (hr : Small e (fun i => Masks (r i)))
    {Q : ∀ i, Finset (L i)} {A : ∀ i, L i → Finset (Finset (T i))}
    (q : E e Q) (f : E (inside e Q) (fun x => A x.1 x.2.val)) :
    E e (fun i => Hash.code (G:=Masks (r i)) (A i) (Q i)) :=
  d.greedy h hr (q.sigma (f:=fun i a => (A i a).offDiag) f.offDiag) d.sets.ordered

theorem Small.singleHash (d : Small e T) (h : E e r) (hr : Small e (fun i => Masks (r i)))
    {C : ∀ i, Finset (Finset (T i))} (c : E e C) :
    E e (fun i => Hash.single (G:=Masks (r i)) (C i)) :=
  d.hashCode h hr (A:=fun i (_ : Unit) => C i) (fixed {()}) (c.over _)

end Knowing.Fast
