import Knowing.MenuChain
import Knowing.RestrictionCost

/-! # Reading, extending and evaluating a chain of affine restrictions -/

noncomputable section
namespace Knowing.Fast
open Blocks Hash Finset
open scoped Classical

variable {I : Type} {e : I → Word} {k r n : I → ℕ} {u : ∀ i, Chain (k i) (r i) (n i)}
  {v : I → Word → Bool}

theorem E.tapes (h : E e u) : Rows e (fun i => (u i).tapes) := h

theorem E.entry {j : ∀ i, Fin (n i)} (h : E e u) (b : E e j) :
    E e (fun i => (u i).entry (j i)) := by
  apply (h.tapes.get b.val (fun _ => by simp [Chain.tapes])).transport
  intro i
  change (u i).tapes[(j i).val]'_ = _
  simp [Chain.tapes]

theorem E.push {t : ∀ i, Chain (k i+1) (r i) (n i)} {m : ∀ i, Menu (k i) (r i)}
    (h : E e t) (b : E e m) : E e (fun i => (t i).push (m i)) := by
  have v := b.write.singleton.append h.tapes
  exact (v.congr (u:=fun i => ((t i).push (m i)).tapes)
    fun _ => by simp [Chain.tape_push]).write

theorem E.expand {x : ∀ i, Bits (k i)} (h : E e u) (a : E e x)
    (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i)) (hn : E e n) :
    E e (fun i => (u i).expand (x i)) := by
  let z := fun i => (u i).follow (x i)
  let prev := fun y : Σ i, Fin (n i) => z y.1 y.2.val
  have j := atIndex e n
  have m := ((h.ix n).entry j).more prev
  have step := m.generate (state _ prev) (((hk.ix n).add j.val).more prev)
    ((hr.ix n).more prev) ((hB.ix n).more prev)
  have final := run z hn a (step.congr (fun y => (Chain.advance _ _ _ y.2.isLt).symm))
    (hk.add hn).bound.bitsSize (fun _ _ le => bits_le _ (Nat.add_le_add_left le _))
  exact final.write

def along {k r n : ℕ} (f : Word → Bool) (t : Chain k r n) (x : Bits k) :=
  f (t.expand x)

def possible {k r n : ℕ} (f : Word → Bool) (t : Chain k r n) :=
  feasible (along f t)

theorem Point.along (ev : Point e v) (h : E e u) (hk : E e k)
    (hr : E e r) (hB : E e (fun i => 2^r i)) (hn : E e n) :
    Point e (fun i => Fast.along (v i) (u i)) := by
  let D := fun i => Bits (k i)
  exact (ev.up D).eval ((h.up D).expand (inner e D) (hk.up D) (hr.up D) (hB.up D) (hn.up D))

theorem Point.binary {T : I → Type} [∀ i, Code (T i)] {f : ∀ i, T i → Bool}
    (h : Point e f) :
    ∃ v : I → Word → Bool, Point e v ∧ ∀ i a, v i (put a) = f i a := by
  obtain ⟨g,time,correct⟩ := E.bool h
  refine ⟨fun i w => g (paired (e i,w)),?_,fun i a => correct ⟨i,a⟩⟩
  exact Reg.bit ⟨g,time,fun _ => rfl⟩

end Knowing.Fast
