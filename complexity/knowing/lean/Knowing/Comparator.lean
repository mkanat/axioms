import Knowing.Queries
import Knowing.ListCost

/-!
# Logarithmic membership comparability on canonical row tapes

The input is a list of binary tapes, encoded by the same length-delimited
chunks used by PaperLib. One fixed exponent controls the arity. On a
sufficiently long list at least one output bit must be incorrect. All
computations have total polynomial clocks, including off the promise.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Blocks

def Comparator (c : ℕ) (f : Word → Word) :=
  ∀ q : List Word, (∀ w ∈ q, (w.length + 2)^c ≤ 2^q.length) → q ≠ [] →
    (f (encodeBitChunks q)).length = q.length ∧
    f (encodeBitChunks q) ≠ q.map Book.counter

def ComparableSAT : Prop :=
  ∃ c : ℕ, 0 < c ∧ ∃ f, ComputableInPolyTime raw raw f ∧ Comparator c f

namespace Fast
open Finset Batch
open scoped Classical

private theorem flip_all {answer : Word → Bool} (yes : ComputableInPolyTime raw encodeBool answer) :
    ∃ f, ComputableInPolyTime raw raw f ∧ ∀ l : List Word, l ≠ [] →
      (f (encodeBitChunks l)).length = l.length ∧ f (encodeBitChunks l) ≠ l.map answer := by
  let e := encodeBitChunks
  have q : Rows e (fun x => x) := by
    simpa only [Rows,pack,show (put : Word → Word) = id from rfl,List.map_id] using input e
  have a := bits (f:=fun l j => !(answer (l.get j))) q.size
    ((q.entry.raw.map yes).bit.neg)
  obtain ⟨f,time,spec⟩ := a
  refine ⟨f,time,fun l ne => ?_⟩
  have eq : f (encodeBitChunks l) = List.ofFn (fun j => !(answer (l.get j))) := spec l
  rw [eq]
  refine ⟨List.length_ofFn,?_⟩
  intro wrong
  have idx : 0 < l.length := List.length_pos_iff.mpr ne
  have w := congrArg (fun y : Word => y.getD 0 false) wrong
  simp [List.getD_eq_getElem?_getD,idx] at w

theorem comparable_of_equal (h : P = NP) : ComparableSAT := by
  obtain ⟨f,time,ok⟩ := flip_all ((decide_iff Book.counter).mp (Book.search_iff.mp h))
  exact ⟨1,by decide,f,time,fun l _ => ok l⟩

variable {I : Type} {e : I → Word} {m : I → ℕ}
  {q : ∀ i, Fin (m i) → Word}

theorem comparator_batch {c : ℕ} {f : Word → Word}
    (time : ComputableInPolyTime raw raw f) (ok : Comparator c f)
    (hm : E e m) (hq : E (indexed e m) (fun x => q x.1 x.2))
    (pos : ∀ i, 0 < m i)
    (long : ∀ i j, ((q i j).length + 2)^c ≤ 2^m i) :
    ∃ a : ∀ i, Masks (m i), E e a ∧ ∀ i, a i ≠ fun j => Book.counter (q i j) := by
  have questions : E e (fun i => encodeBitChunks (List.ofFn (q i))) := chunks hm hq
  let w := fun i => f (encodeBitChunks (List.ofFn (q i)))
  have tape : E e w := (questions.raw.map time).word
  let a := fun i (j : Fin (m i)) => (w i).getD j.val false
  refine ⟨a,functions hm ((tape.ix m).bit (atIndex _ _).val),fun i eq => ?_⟩
  obtain ⟨len,ne⟩ := ok (List.ofFn (q i)) (by
    intro x hx
    obtain ⟨j,rfl⟩ := List.mem_ofFn.mp hx
    simpa using long i j) (by simp [Nat.ne_of_gt (pos i)])
  apply ne
  change w i = _
  rw [List.map_ofFn]
  have n : (w i).length = m i := len.trans List.length_ofFn
  apply List.ext_getElem
  · simp [n]
  intro j hj _
  have u := congrFun eq ⟨j,hj.trans_eq n⟩
  simpa [a,List.getD_eq_getElem?_getD,hj] using u

end Fast
end Knowing
