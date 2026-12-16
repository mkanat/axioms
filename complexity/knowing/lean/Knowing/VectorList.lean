import Knowing.ParityCost

/-!
# Unique outputs and lists of possible truth vectors

An output is unique even when several certificates for it exist.
The hypothesis on the relation says that asking for any one parity of
an admissible output is an NP question. Single coordinates suffice for
the implication from a polynomial list of possible answer sheets.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Blocks Fast Finset Batch
open scoped Classical

def ListsProjections : Prop :=
  ∀ {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)] [∀ i, Fintype (T i)],
    Small e T → ∀ S : ∀ i, Finset (T i) → Prop,
    NPTest (extra e (fun i => T i → Bool)) (fun x => ∃ a, S x.1 a ∧ parity a x.2 = true) →
    ∃ L : ∀ i, Finset (Finset (T i)), E e L ∧
      ∀ i y, (∀ a, S i a ↔ a = y) → y ∈ L i

theorem ComparableSAT.lists (h : ComparableSAT) : ListsProjections := by
  intro I e T _ _ d S np
  exact d.list_unique h (S:=S) np

def ListsAnswers (D : Word → Bool) :=
  ∃ L : List Word → Finset Word, E encodeBitChunks L ∧ ∀ q, q.map D ∈ L q

theorem ListsAnswers.get {D : Word → Bool} (h : ListsAnswers D)
    {I : Type} {e : I → Word} {q : I → List Word} (hq : Rows e q) :
    ∃ L : I → Finset Word, E e L ∧ ∀ i, (q i).map D ∈ L i := by
  obtain ⟨L,time,ok⟩ := h
  have input : E e (fun i => encodeBitChunks (q i)) := by
    simpa only [Fast.pack,show (put : Word → Word) = id from rfl,List.map_id] using hq.write
  exact ⟨_,time.pull q input,fun i => ok _⟩

namespace Fast
variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)] [∀ i, Fintype (T i)]

theorem Small.atNumber (d : Small e T)
    {a : ∀ i, Fin (Fintype.card (T i))} (ha : E e a) :
    E e (fun i => orderAll (T i) (a i)) :=
  d.sets.number (fun _ => card_univ) ha

def unitMask {A : Type} (j a : A) : Bool := decide (a = j)

theorem unit_parity {A : Type} (j : A) (a : Finset A) :
    parity a (unitMask j) = true ↔ j ∈ a := by
  rw [parity_odd]
  by_cases h : j ∈ a
  · have eq : a.filter (fun b => unitMask j b = true) = {j} := by
      ext b
      by_cases u : b = j <;> simp [u,h,unitMask]
    simp [eq,h]
  have eq : a.filter (fun b => unitMask j b = true) = ∅ := by
    ext b
    by_cases u : b = j <;> simp [u,h,unitMask]
  simp [eq,h]

theorem Small.unitMask (d : Small e T) {a : ∀ i, T i} (ha : E e a) :
    E e (fun i => Fast.unitMask (a i)) :=
  d.tabulate ((inner _ _).eq (ha.up _)).decide

theorem read_answers {T : Type} [Code T] [Fintype T] (q : Fin (Fintype.card T) → Word)
    (y : Finset T) (ok : ∀ j, Book.counter (q j) = true ↔ orderAll T j ∈ y) :
    readSet T ((List.ofFn q).map Book.counter) = y := by
  ext b
  obtain ⟨j,rfl⟩ := (orderAll T).surjective b
  simp [readSet,(orderAll T).injective.eq_iff,List.getD_eq_getElem?_getD,ok]

end Fast

theorem ListsAnswers.projections (h : ListsAnswers Book.counter) : ListsProjections := by
  intro I e T inst fin d S np
  obtain ⟨query,cost,correct⟩ := np.compile
  let n := fun i => Fintype.card (T i)
  let J := Σ i, Fin (n i)
  let column := fun x : J => unitMask (orderAll (T x.1) x.2)
  let addr := fun x : J => (⟨x.1,column x⟩ : Σ i, T i → Bool)
  have ds : Small (indexed e n) (fun x => T x.1) := d.sets.ix n
  have c := ds.unitMask (ds.atNumber (atIndex e n))
  have words := cost.pull addr ((outer e _).pair c).write
  let q := fun i (j : Fin (n i)) => query (addr ⟨i,j⟩)
  obtain ⟨L,time,ok⟩ := h.get (tab (f:=q) d.card words)
  have domain : Small (inside e L) (fun x => T x.1) := d.sets.over L
  have out := time.image (f:=fun i => readSet (T i)) (domain.readSet (item _ _))
  refine ⟨_,out,fun i y unique => mem_image.mpr ⟨_,ok i,read_answers (q i) y ?_⟩⟩
  intro j
  exact (correct (addr ⟨i,j⟩)).trans (by simp [addr,unique,column,unit_parity])

end Knowing
