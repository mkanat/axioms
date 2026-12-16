import Knowing.OracleClasses

/-!
# Transporting a polynomial list through a truth-table reduction

Concatenate all the nonadaptive questions, including repeats. On a
candidate answer sheet treat a question as true if any occurrence was
marked true. Repeated entries agree on the correct sheet. The other
sheets can yield arbitrary outputs.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Blocks Fast
open scoped Classical

def TruthTable (D A : Word → Bool) :=
  ∃ q : Word → List Word, Rows raw q ∧ ∃ post : Word → Word → Bool, Point raw post ∧
    ∀ x, D x = post x ((q x).map A)

namespace Fast
variable {I : Type} {e : I → Word} {l : I → List Word} {y w : I → Word}

def guessed (l : List Word) (y w : Word) :=
  decide (∃ j : Fin l.length, l.get j = w ∧ y.getD j.val false = true)

theorem guessed_eq (l : List Word) (A : Word → Bool) (x : Word) (h : x ∈ l) :
    guessed l (l.map A) x = A x := by
  apply Bool.eq_iff_iff.mpr
  rw [guessed,decide_eq_true_eq]
  constructor
  · rintro ⟨j,rfl,b⟩
    simpa [List.getD_eq_getElem?_getD] using b
  intro yes
  obtain ⟨j,rfl⟩ := List.mem_iff_get.mp h
  exact ⟨j,rfl,by simpa [List.getD_eq_getElem?_getD]⟩

theorem Rows.guessed (hl : Rows e l) (hy : E e y) (hw : E e w) :
    E e (fun i => Fast.guessed (l i) (y i) (w i)) := by
  let n := fun i => (l i).length
  exact (exists_ix hl.size (P:=fun i j => (l i).get j = w i ∧ (y i).getD j.val false = true)
    ((hl.entry.eq (hw.ix n)).and ((hy.ix n).bit (atIndex e n).val).test)).decide

theorem Rows.bitMap {f : I → Word → Bool} (h : Rows e l)
    (body : E (indexed e (fun i => (l i).length)) (fun x => f x.1 ((l x.1).get x.2))) :
    E e (fun i => (l i).map (f i)) := by
  have m := bits (f:=fun i j => f i ((l i).get j)) h.size body
  exact m.congr fun _ => by rw [← Function.comp_def,← List.map_ofFn,List.ofFn_get]

theorem Rows.rawCall {q : Word → List Word} (h : Rows raw q) (a : E e w) :
    Rows e (fun i => q (w i)) :=
  h.pull w a

theorem Point.rawCall {post : Word → Word → Bool} (p : Point raw post)
    (a : E e w) (b : E e y) : E e (fun i => post (w i) (y i)) :=
  (p.pull w a).eval b

def simulate (q : Word → List Word) (post : Word → Word → Bool) (l : List Word)
    (y w : Word) := post w ((q w).map (guessed l y))

theorem simulateCost {q : Word → List Word} {post : Word → Word → Bool}
    (hq : Rows raw q) (hp : Point raw post) (hl : Rows e l) (hy : E e y) (hw : E e w) :
    E e (fun i => simulate q post (l i) (y i) (w i)) := by
  have row := hq.rawCall hw
  let n := fun i => (q (w i)).length
  exact hp.rawCall hw (row.bitMap (f:=fun i => guessed (l i) (y i))
    ((hl.ix n).guessed (hy.ix n) row.entry))

theorem simulate_batch {q : Word → List Word} {post : Word → Word → Bool}
    (hq : Rows raw q) (hp : Point raw post) (hl : Rows e l) (hy : E e y) :
    E e (fun i => (l i).map (simulate q post ((l i).flatMap q) (y i))) := by
  let n := fun i => (l i).length
  have all := hl.flatMap (f:=fun _ => q) (hq.rawCall hl.entry)
  exact hl.bitMap (f:=fun i => simulate q post ((l i).flatMap q) (y i))
    (simulateCost hq hp (all.ix n) (hy.ix n) hl.entry)

end Fast

variable {D A : Word → Bool}

theorem TruthTable.transport (h : TruthTable D A) (a : ListsAnswers A) : ListsAnswers D := by
  obtain ⟨q,hq,post,hp,eq⟩ := h
  have full := rowsInput.flatMap (f:=fun _ => q) (hq.rawCall rowsInput.entry)
  obtain ⟨L,time,ok⟩ := a.get full
  have out := time.image (f:=fun l y => l.map (simulate q post (l.flatMap q) y))
    (simulate_batch hq hp (rowsInput.over L) (item _ _))
  refine ⟨_,out,fun l => Finset.mem_image.mpr ⟨_,ok l,?_⟩⟩
  apply List.map_congr_left
  intro x hx
  rw [eq x,simulate]
  exact congrArg (post x) (List.map_congr_left fun w hw =>
    guessed_eq _ _ _ (List.mem_flatMap.mpr ⟨x,hx,hw⟩))

theorem truthTable_of_inP (h : D ∈ P) (A : Word → Bool) : TruthTable D A :=
  ⟨fun _ => [],nil,fun x _ => D x,((input raw).runBool h).up _,fun _ => rfl⟩

end Knowing
