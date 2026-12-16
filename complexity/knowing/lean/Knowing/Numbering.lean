import Knowing.Pointwise

/-! # Reading and writing subsets in the order of their elements' codes -/

noncomputable section
namespace Knowing.Fast
open Blocks Finset
open scoped Classical

section
variable {A : Type} [Code A] {n : ℕ}

def numbering (s : Finset A) (h : s.card = n) : Fin n ≃ ↥s :=
  letI := LinearOrder.lift' (put : A → Word) Code.inj
  (s.orderIsoOfFin h).toEquiv

theorem number_get (s : Finset A) (h : s.card = n) (j : Fin n) :
    (numbering s h j).val = (ordered s)[j.val]'(by simp [h]) := rfl

variable [Fintype A]

def orderAll (A : Type) [Code A] [Fintype A] : Fin (Fintype.card A) ≃ A :=
  (numbering univ card_univ).trans (Equiv.subtypeUnivEquiv (fun _ => mem_univ _))

def readSet (A : Type) [Code A] [Fintype A] (w : Word) :=
  (univ.filter (fun j : Fin (Fintype.card A) => w.getD j.val false)).image (orderAll A)

theorem readSet_onto (s : Finset A) :
    ∃ w : Word, w.length = Fintype.card A ∧ readSet A w = s := by
  let w := List.ofFn (fun j => decide (orderAll A j ∈ s))
  refine ⟨w,List.length_ofFn,?_⟩
  ext a
  obtain ⟨i,rfl⟩ := (orderAll A).surjective a
  simp [readSet,w,(orderAll A).injective.eq_iff,List.getD_eq_getElem?_getD]

end

variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)]
  {s : ∀ i, Finset (T i)} {n : I → ℕ} {j : ∀ i, Fin (n i)}

theorem E.number (d : E e s) (h : ∀ i, (s i).card = n i) (k : E e j) :
    E e (fun i => (numbering (s i) (h i) (j i)).val) :=
  (d.ordered.get k.val (fun i => by simp [h])).congr fun _ => (number_get ..).symm

theorem E.rank (d : E e s) (h : ∀ i, (s i).card = n i)
    {a : ∀ i, ↥(s i)} (k : E e a) :
    E e (fun i => (numbering (s i) (h i)).symm (a i)) := by
  have hn : E e n := d.card.congr h
  let u := fun i => (univ : Finset (Fin (n i)))
  refine hn.finset.unique (p:=fun i b => (numbering (s i) (h i) b).val = (a i).val)
    (((d.over u).number (fun _ => h _) (item _ _)).eq (k.getVal.over u))
    (fun _ => mem_univ _) (fun i b _ => ?_)
  rw [Subtype.val_inj,Equiv.eq_symm_apply]

theorem Small.readSet [∀ i, Fintype (T i)] (d : Small e T) {w : I → Word} (h : E e w) :
    E e (fun i => Fast.readSet (T i) (w i)) := by
  let u := fun i => (univ : Finset (Fin (Fintype.card (T i))))
  have b := d.card.finset.filter (p:=fun i j => (w i).getD j.val false = true)
    ((h.over u).bit (item e u).val).test
  exact b.image (f:=fun i => orderAll (T i))
    ((d.sets.over _).number (fun _ => card_univ) (item _ _))

end Knowing.Fast
