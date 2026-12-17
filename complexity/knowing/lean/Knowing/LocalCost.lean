import Knowing.WireCost

/-! # Printing the guards and copies of the candidate questions -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Blocks Fast Computability

variable {V : Type} {e : V → Word} {n d : V → ℕ}
    {a : ∀ i, Addr (d i)} {q : V → Word}

theorem lock_cost (ha : E e a) {j : ∀ i, Fin (n i+1)} (hj : E e j) :
    E e (fun i => lock (a i) (j i)) :=
  ((sel_cost n ha).pair (fixed false)).pair
    (((atom_cost ha (hj.pair (fixed false))).pair (fixed false)).pair
      ((atom_cost ha (hj.pair (fixed true))).pair (fixed false)))

theorem positive_cost (hn : E e n) (ha : E e a) {k : V → ℕ}
    {b : ∀ i, ThreeSATLiteral (k i)} (hb : E e b) :
    E e (fun i => positive (n i) (a i) (b i)) := by
  have pos : E e (fun i => cap (n i) (b i).1.val) := hb.fst.val.min hn
  exact (atom_cost ha (pos.pair hb.snd)).pair (fixed true)

theorem copy_cost (hn : E e n) (ha : E e a) {k : V → ℕ}
    {b : ∀ i, ThreeSATClause (k i)} (hb : E e b) :
    E e (fun i => copy (n i) (a i) (b i)) :=
  (positive_cost hn ha hb.fst).pair
    ((positive_cost hn ha hb.snd.fst).pair (positive_cost hn ha hb.snd.snd))

theorem guard_cost (n : V → ℕ) (ha : E e a) (hq : E e q) :
    E e (fun i => guard (n i) (a i) (q i)) :=
  (hq.raw.map Tape.formula.validP).test.choose empty (one_lit (sel_cost n ha) false).one

theorem local_cost (hn : E e n) (ha : E e a) (hq : E e q) :
    E e (fun i => localRows (n i) (a i) (q i)) := by
  let J := fun i => Fin (n i+1)
  have locked := map_all (f:=fun i => lock (n:=n i) (a i)) (fin_small hn.succ)
    (lock_cost (ha.up J) (inner e J))
  let length := fun i => (read (q i)).clauses.length
  have readRows := read_cost hq
  have copies := readRows.map (f:=fun i => copy (n i) (a i))
    (copy_cost (hn.ix length) (ha.ix length) readRows.entry)
  exact ((guard_cost n ha hq).union locked).union copies.set

end Knowing.SATBits
