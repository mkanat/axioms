import Knowing.Forbidden

/-! # Listing complete answer sheets for a bounded-approximable language -/

noncomputable section
open Computability
namespace Knowing
open Blocks Hash Fast Finset Patterns
open scoped Classical

namespace Fast

variable {I : Type} {e : I → Word} {n : I → ℕ} {s : ∀ i, Bits (n i)}
  {l : I → List Word}

theorem E.scatter {w : I → Word} (h : E e s) (hw : E e w) :
    E e (fun i => Patterns.scatter (s i) (w i)) := by
  let a := fun i => (univ : Bits (s i).card)
  have idx := h.card.finset.filter (p:=fun i j => (w i).getD j.val false = true)
    ((hw.over a).bit (item e a).val).test
  exact idx.image (f:=fun i => atPos (s i)) ((h.over _).number (fun _ => rfl) (item _ _))

theorem Rows.byIndex (h : Rows e l) {j : ∀ i, Fin (l i).length} (hj : E e j) :
    E e (fun i => (l i).get (j i)) :=
  h.get hj.val (fun i => (j i).isLt)

theorem Rows.project {a : ∀ i, Bits (l i).length} (h : Rows e l) (ha : E e a) :
    Rows e (fun i => Patterns.project (l i) (a i)) := by
  let m := fun i => (a i).card
  have pos := (ha.ix m).number (fun _ => rfl) (atIndex e m)
  exact tab (f:=fun i j => (l i).get (atPos (a i) j)) ha.card ((h.ix m).byIndex pos)

theorem Rows.forbidden {f : List Word → Word} (h : Rows e l) (hf : E encodeBitChunks f) (k : ℕ) :
    E e (fun i => Patterns.forbidden f (l i) k) := by
  let sets := fun i => small (univ : Bits (l i).length) k
  have all := (h.size.finset.small k).filter (p:=fun _ a => a.card = k)
    ((item e sets).card.eq (fixed k))
  let D := fun i => subsets (l i) k
  have a := item e D
  have input := (h.over D).project a
  have output := hf.pull _ input.chunks
  exact all.image (f:=fun i s => (s,scatter s (f (Patterns.project (l i) s))))
    (a.pair (a.scatter output))

end Fast

theorem BoundedApprox.lists {D : Word → Bool} (ha : BoundedApprox D) : ListsAnswers D := by
  obtain ⟨h,_,f,time,ok⟩ := ha
  have rules := rowsInput.forbidden time h
  have dom : Small encodeBitChunks (fun l => Fin l.length) := rowsInput.size.finset
  have sheets := dom.sheets rules (fun l => complete f l h)
  have words := sheets.image (f:=fun _ => assignment)
    ((rowsInput.size.over _).assignment (item _ _))
  exact ⟨_,words,fun l => mem_image.mpr ⟨_,safe ok l,truth_word _⟩⟩

end Knowing
