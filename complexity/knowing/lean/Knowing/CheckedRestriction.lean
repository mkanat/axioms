import Knowing.RequestedLevels
import Knowing.SearchStep

/-!
# One certified restriction

The verifier checks all the lists actually used to construct the
restrictions. If a list fails to justify a deletion it rejects the
whole run. It never needs a test for uniqueness of a projection.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Hash Finset Knowing.Shrink
open scoped Classical

variable {I : Type} {e : I → Word} {k r d n : I → ℕ} {cert : Bool}

abbrev QueryTable (k r : ℕ) := ↥(consulted k r) → Groups k

def GoodTable {k r : ℕ} (F : Bits k → Bool) (f : QueryTable k r) :=
  ∀ j : ↥(consulted k r), (active (solutions F) j.val.1).card = j.val.2 → active (solutions F) j.val.1 ∈ f j

theorem Point.getTable {v : ∀ i, Bits (k i) → Bool}
    (ev : Point e v) (comp : CertifiedLists cert)
    (hk : E e k) (hB : E e (fun i => 2^r i)) :
    Can cert e (fun i => ¬feasible (v i)) (A:=fun i => QueryTable (k i) (r i))
      (fun i => GoodTable (v i)) := by
  let T := fun i => ↥(consulted (k i) (r i))
  have ask := (inner e T).getVal
  have all := (ev.up T).propose comp ask.snd (hk.up T) ask.fst
  exact Can.collect (A:=fun i => Groups (k i)) (T:=T) (p:=fun i => ¬feasible (v i))
    (R:=fun i (j : T i) (L : Groups (k i)) =>
      (active (solutions (v i)) j.val.1).card = j.val.2 →
        active (solutions (v i)) j.val.1 ∈ L)
    (hk.consulted hB).members all

theorem Point.solveTable {v : ∀ i, Bits (k i+1) → Bool}
    (ev : Point e v)
    (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i)) (hd : E e d)
    (many : ∀ i, k i+1 ≤ d i) (room : ∀ i, (k i+1)*d i ≤ 2^r i) :
    Point e (fun i (f : QueryTable (k i+1) (r i)) =>
      reduceOnce (v i) (answerTable f) (room i)) := by
  let A := fun i => QueryTable (k i+1) (r i)
  let L := fun x : Sigma A => answerTable (k:=k x.1+1) (r:=r x.1) x.2
  have table : Point (extra e A) (fun x => lookup (L x)) :=
    tableCost (k:=fun x => k x.1 + 1) (r:=fun x => r x.1) (e:=extra e A)
      (f:=fun x => x.2) (hk.succ.up A) (hB.up A) (inner e A)
  exact reduceCost (e:=extra e A) (k:=fun x => k x.1) (r:=fun x => r x.1)
    (d:=fun x => d x.1) (v:=fun x => v x.1) (L:=L)
    (ev.up A) table (hk.up A) (hr.up A) (hB.up A) (hd.up A)
    (fun x => many x.1) (fun x => room x.1)

theorem Point.checkedRestriction {v : ∀ i, Bits (k i+1) → Bool}
    (ev : Point e v) (comp : CertifiedLists cert)
    (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i)) (hd : E e d)
    (many : ∀ i, k i+1 ≤ d i) (room : ∀ i, (k i+1)*d i ≤ 2^r i) :
    Can cert e (fun i => ¬feasible (v i)) (A:=fun i => Stage (Menu (k i) (r i)))
      (fun i s => s.holds (afterMenu (v i)) ↔ feasible (v i)) := by
  refine (ev.getTable comp hk.succ hB).map (ev.solveTable hk hr hB hd many room) ?_
  intro i f good
  apply checkedDecision (v i) (L:=answerTable f) (room i)
  rintro ⟨t,a⟩ yes count
  change active (solutions (v i)) t ∈ answerTable f t a
  rw [answerTable,dite_eq_left yes]
  exact good ⟨(t,a),yes⟩ count

variable {v : I → Word → Bool}

theorem Point.checkedShrink (ev : Point e v) (comp : CertifiedLists cert)
    {u : ∀ i, Chain (k i+1) (r i) (n i)} (h : E e u)
    (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i)) (hn : E e n) (hd : E e d)
    (many : ∀ i, k i+1 ≤ d i) (room : ∀ i, (k i+1)*d i ≤ 2^r i) :
    Can cert e (fun i => ¬possible (v i) (u i))
      (A:=fun i => Status (k i) (r i) (n i+1))
      (fun i c => solvable (v i) c ↔ possible (v i) (u i)) := by
  have f := ev.along h hk.succ hr hB hn
  have reduce := f.checkedRestriction comp hk hr hB hd many room
  let D := fun i => Menu (k i) (r i)
  let A := fun i => Stage (D i)
  let attach := fun i (m : D i) => Stage.next ((u i).push m)
  have a : Point e attach := ((h.up D).push (inner e D)).next
  have cost : Point e (fun i (s : A i) => s.bind (attach i)) :=
    (inner e A).bind (a.up A)
  refine reduce.map cost ?_
  intro i s ok
  exact Iff.trans (Stage.bind_ok (f:=attach i) (p:=afterMenu (Fast.along (v i) (u i))) (q:=possible (v i))
    s (fun m => push_correct (v i) (u i) m)) ok

end Knowing.Fast
