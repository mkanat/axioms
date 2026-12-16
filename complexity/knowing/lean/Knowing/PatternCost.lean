import Knowing.SmallPatterns

/-!
# Checking only the printed patterns

The implementation never constructs the set of all answer sheets.
At each position it extends the current candidates both ways and tests
every constraint that can already be read.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Finset Patterns
open scoped Classical

variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)]
  {s a : ∀ i, Finset (T i)} {R : ∀ i, Rules (T i)} {C : ∀ i, Finset (Finset (T i))}

theorem E.small (hs : E e s) (h : ℕ) : E e (fun i => Patterns.small (s i) h) := by
  induction h with
  | zero =>
    have a : E e (fun i => (∅ : Finset (T i))) := empty
    exact a.one
  | succ h ih =>
    let t := fun i => Patterns.small (s i) h
    have more := ih.biUnion (f:=fun i z => (s i).image (fun j => Insert.insert j z))
      ((hs.over t).image (f:=fun x j => Insert.insert j x.2.val)
        (((item e t).over _).insert (item _ _)))
    exact ih.union more

theorem E.allowed (hr : E e R) (hs : E e s) (ha : E e a) :
    Test e (fun i => Allowed (R i) (s i) (a i)) := by
  have p := item e R
  exact hr.forall_mem (p:=fun i p => p.1 ⊆ s i → p.1 ∩ a i ≠ p.2)
    ((p.fst.subset (hs.over R)).imp ((p.fst.inter (ha.over R)).eq p.snd).not)

theorem E.enforce (hr : E e R) (hs : E e s) (hc : E e C) :
    E e (fun i => (C i).filter (Allowed (R i) (s i))) :=
  hc.filter (p:=fun i => Allowed (R i) (s i))
    ((hr.over C).allowed (hs.over C) (item _ _))

theorem E.grow {a : ∀ i, T i} (hc : E e C) (ha : E e a) :
    E e (fun i => Patterns.grow (a i) (C i)) :=
  hc.union (hc.image (f:=fun i => Insert.insert (a i)) ((item e C).insert (ha.over _)))

variable [∀ i, Fintype (T i)] {h : ℕ}

theorem Small.answersAlong (dom : Small e T) (hr : E e R) (ok : ∀ i, Covers (R i) h)
    {l : ∀ i, List (T i)} (hl : Rows e l) :
    E e (fun i => answers (R i) (l i).toFinset) := by
  let n := fun i => (l i).length
  let z := fun i j => answers (R i) ((l i).drop j).toFinset
  let prev := fun x : Σ i, Fin (n i) => z x.1 (x.2.val+1)
  have emp : E e (fun i => (∅ : Finset (T i))) := empty
  have start : E e (fun i => z i (n i)) :=
    (hr.enforce emp emp.one).congr (fun _ => by simp [z,n,empty_answers])
  have step : E (given (indexed e n) prev) (fun x => z x.1 x.2.val) := by
    have j := hl.entry.more prev
    have t := ((hl.ix n).drop (atIndex e n).val.succ).set
    have candidates := (state _ prev).grow j
    apply ((hr.ix n).more prev).enforce ((t.more prev).insert j) candidates |>.congr
    intro x
    dsimp only [z,prev]
    rw [List.drop_eq_getElem_cons x.2.isLt,List.toFinset_cons,new_answers]
    rfl
  obtain ⟨_,size,le⟩ := dom.listSize (dom.sets.small h).card.bound
  exact backward z hl.size start step size (fun i _ _ => le i _ (width (ok i) _))

theorem Small.sheets (dom : Small e T) (hr : E e R) (ok : ∀ i, Covers (R i) h) :
    E e (fun i => answers (R i) univ) :=
  (dom.answersAlong hr ok dom.sets.ordered).congr fun _ => by
    apply congrArg (answers _)
    ext
    simp

end Knowing.Fast
