import Knowing.DigitCost

/-! # Tagged variable names and polynomial iteration over disjoint sets -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Blocks Fast

scoped instance sumCode {A B : Type} [Code A] [Code B] : Code (A ⊕ B) where
  put := Sum.elim (fun a => true :: put a) (fun b => false :: put b)
  inj := by
    intro a b h
    cases a <;> cases b <;> simp at h ⊢
    · exact Code.inj h
    exact Code.inj h

variable {V : Type} {e : V → Word} {X Y : V → Type} [∀ i, Code (X i)] [∀ i, Code (Y i)]

theorem in_left (Y : V → Type) [∀ i, Code (Y i)] {a : ∀ i, X i} (x : E e a) :
    E e (fun i => (Sum.inl (a i) : X i ⊕ Y i)) :=
  (fixed [true]).concat x.write

theorem in_right (X : V → Type) [∀ i, Code (X i)] {a : ∀ i, Y i} (y : E e a) :
    E e (fun i => (Sum.inr (a i) : X i ⊕ Y i)) :=
  (fixed [false]).concat y.write

variable [∀ i, Fintype (X i)]

theorem map_all [∀ i, DecidableEq (Y i)] (d : Small e X)
    {f : ∀ i, X i → Y i} (g : E (extra e X) (fun x => f x.1 x.2)) :
    E e (fun i => univ.image (f i)) := by
  let s := fun i => (univ : Finset (X i))
  exact d.sets.image (g.pull (fun x : Σ i, ↥(s i) => ⟨x.1,x.2.val⟩)
    (((outer _ _).pair (item e s)).write))

theorem join_all [∀ i, DecidableEq (Y i)] (d : Small e X) {f : ∀ i, X i → Finset (Y i)}
    (g : E (extra e X) (fun x => f x.1 x.2)) :
    E e (fun i => univ.biUnion (f i)) := by
  let s := fun i => (univ : Finset (X i))
  exact d.sets.biUnion (g.pull (fun x : Σ i, ↥(s i) => ⟨x.1,x.2.val⟩)
    (((outer _ _).pair (item e s)).write))

theorem small_sum [∀ i, Fintype (Y i)] (d : Small e X) (s : Small e Y) :
    Small e (fun i => X i ⊕ Y i) := by
  have l := map_all (f:=fun i a => (Sum.inl a : X i ⊕ Y i)) d
    (in_left (fun z => Y z.1) (inner _ _))
  have r := map_all (f:=fun i a => (Sum.inr a : X i ⊕ Y i)) s
    (in_right (fun z => X z.1) (inner _ _))
  apply (l.union r).congr
  intro i
  ext a
  cases a <;> simp

end Knowing.SATBits
