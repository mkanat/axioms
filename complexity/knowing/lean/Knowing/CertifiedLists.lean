import Knowing.CertificatePrune
import Knowing.Outputs

/-! # Growing a list of possible outputs using checked deletions -/

noncomputable section
namespace Knowing.Fast
open Blocks Hash Batch Finset
open scoped Classical

theorem keep_child {T : Type} {l : List T} (j : Fin l.length) {C : Finset (Finset T)}
    {y : Finset T} (h : y ∩ (l.take j.val).toFinset ∈ C) :
    y ∩ (l.take (j.val+1)).toFinset ∈ children (l.get j) C := by
  let t := (l.take j.val).toFinset
  let a := l.get j
  have eq : (l.take (j.val+1)).toFinset = insert a t := by
    rw [List.take_succ_eq_append_getElem j.isLt,List.toFinset_append]
    ext
    simp [a,t,or_comm]
  rw [eq]
  by_cases yes : a ∈ y
  · have e : y ∩ insert a t = insert a (y ∩ t) := by
      ext b
      by_cases u : b = a <;> simp [u,yes]
    rw [e]
    exact mem_union.mpr (.inr (mem_image_of_mem _ h))
  have e : y ∩ insert a t = y ∩ t := by
    ext b
    by_cases u : b = a <;> simp [u,yes]
  rw [e]
  exact mem_union.mpr (.inl h)

variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)] [∀ i, Fintype (T i)]
  {r : I → ℕ} {cert : Bool} {p : I → Prop} {U : ∀ i, Finset (T i) → Prop}

theorem Excludes.list (h : Excludes cert e p U r)
    (d : Small e T) (m : E e r) (g : Small e (fun i => Masks (r i))) :
    Can cert e p (A:=fun i => Finset (Finset (T i))) (fun i L => ∀ y, U i y → y ∈ L) := by
  let l := fun i => ordered (univ : Finset (T i))
  let n := fun i => (l i).length
  let B := fun i => slots (r i)
  let A := fun i (_ : ℕ) => Pool (T i) (B i)
  let z : ∀ i, A i 0 := fun i => ⟨{∅},by
    rw [card_singleton]
    exact Nat.succ_le_of_lt (by
      have := Fintype.card_pos (α:=Masks (r i))
      unfold B slots
      positivity)⟩
  have rows : Rows e l := d.sets.ordered
  have start : E e z := (empty (e:=e) (T:=T)).one
  let P := fun i j (_ : A i j) => p i
  let R := fun i j (a : A i j) => ∀ y, U i y → y ∩ ((l i).take j).toFinset ∈ a.val
  obtain ⟨b,size,bound⟩ := d.listSize g.card.sq.bound
  have reach : Can cert e p (A:=fun i => A i (n i)) (fun i => R i (n i)) := by
    refine Can.loop (T:=A) rows.size start size (fun i _ _ a => bound i a.val a.property) P R
      (fun i _ _ => by simp [z]) ?_
    let D := nowAt n A
    let base := extra (indexed e n) D
    let addr := (outer e (fun i => Fin (n i))).up D
    let a := fun x : Sigma D => x.1.1
    let C := fun x : Sigma D => x.2.val
    have old := (inner (indexed e n) D).getVal
    have bit := rows.entry.up D
    have more := old.union (old.image (f:=fun x u => insert ((l x.1.1).get x.1.2) u)
      ((item base C).insert (bit.over C)))
    have t := ((rows.ix n).take (atIndex _ _).val.succ).set.up D
    have step := (h.pull a addr).prune (d.sets.pull a addr) (m.pull a addr)
      (g.sets.pull a addr) t more
    exact step.weaken (fun _ hp => hp) (fun x _ ok =>
      ⟨fun hp => hp,fun prev y hy => ok y hy (keep_child x.1.2 (prev y hy))⟩)
  refine reach.map (g:=fun _ x => x.val) (inner _ _).getVal ?_
  intro i x ok y hy
  have full : (l i).toFinset = univ := by ext; simp [l]
  simpa [n,full] using ok y hy

end Knowing.Fast

namespace Knowing
open Blocks Fast Finset
open scoped Classical

/-- When there is no accepted witness the procedure must succeed.
Whenever it succeeds it must preserve every unique accepted output. -/
def CertifiedLists (cert : Bool) : Prop :=
  ∀ {I : Type} {e : I → Word} {T U : I → Type}
    [∀ i, Code (T i)] [∀ i, Fintype (T i)] [∀ i, Code (U i)] [∀ i, Fintype (U i)],
    Small e T → Small e U →
    ∀ (v : ∀ i, Finset (U i) → Bool) (f : ∀ i, Finset (U i) → Finset (T i)),
    Point e v → Point e f →
    Can cert e (fun i => ¬∃ a, v i a = true) (A:=fun i => Finset (Finset (T i)))
      (fun i L => ∀ y, (∀ a, (∃ w, v i w = true ∧ f i w = a) ↔ a = y) → y ∈ L)

end Knowing
