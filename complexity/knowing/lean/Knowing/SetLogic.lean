import Knowing.FiniteCode

/-! # Quantifiers and operations on polynomially enumerable sets -/

noncomputable section
open Computability
namespace Knowing.Fast
open Blocks Finset

variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)]
  {U : I → Type} [∀ i, Code (U i)] {s t : ∀ i, Finset (T i)}

abbrev inside (e : I → Word) {T : I → Type} [∀ i, Code (T i)] (s : ∀ i, Finset (T i)) :=
  extra e (fun i => ↥(s i))

theorem item (e : I → Word) {T : I → Type} [∀ i, Code (T i)] (s : ∀ i, Finset (T i)) :
    E (inside e s) (fun x => x.2.val) :=
  (inner e (fun i => ↥(s i))).transport (fun _ => rfl)

theorem E.over {a : ∀ i, U i} (h : E e a) (s : ∀ i, Finset (T i)) :
    E (inside e s) (fun x => a x.1) := h.up _

theorem Test.over {p : I → Prop} (h : Test e p) (s : ∀ i, Finset (T i)) :
    Test (inside e s) (fun x => p x.1) := h.up _

private def takeEntry (s : ∀ i, Finset (T i)) (x : Σ i, Fin (ordered (s i)).length) :
    (Σ i, ↥(s i)) :=
  ⟨x.1,⟨_,mem_ordered.mp (List.get_mem _ x.2)⟩⟩

private theorem address (h : E e s) :
    E (indexed e (fun i => (ordered (s i)).length)) (fun x => inside e s (takeEntry s x)) :=
  ((outer e _).pair h.ordered.entry).write

theorem E.exists_mem (h : E e s) {p : ∀ i, T i → Prop}
    (k : Test (inside e s) (fun x => p x.1 x.2.val)) :
    Test e (fun i => ∃ a ∈ s i, p i a) :=
  (h.ordered.exists_mem (P:=p) (k.pull _ (address h))).iff fun _ => by simp

theorem E.forall_mem (h : E e s) {p : ∀ i, T i → Prop}
    (k : Test (inside e s) (fun x => p x.1 x.2.val)) :
    Test e (fun i => ∀ a ∈ s i, p i a) :=
  (h.ordered.forall_mem (P:=p) (k.pull _ (address h))).iff fun _ => by simp

theorem E.subset (h : E e s) (k : E e t) : Test e (fun i => s i ⊆ t i) :=
  (h.forall_mem (p:=fun i a => a ∈ t i) ((k.over s).mem (item _ _))).iff fun _ => Iff.rfl

theorem E.image [∀ i, DecidableEq (U i)] (h : E e s) {f : ∀ i, T i → U i}
    (k : E (inside e s) (fun x => f x.1 x.2.val)) :
    E e (fun i => (s i).image (f i)) :=
  fromRows (h.ordered.map (f:=f) (k.pull _ (address h))) (by simp)

theorem E.biUnion [∀ i, DecidableEq (U i)] (h : E e s)
    {f : ∀ i, T i → Finset (U i)}
    (k : E (inside e s) (fun x => f x.1 x.2.val)) :
    E e (fun i => (s i).biUnion (f i)) :=
  fromRows (h.ordered.flatMap (f:=fun i a => Fast.ordered (f i a))
    (k.pull _ (address h)).ordered) (by simp)

theorem E.filter (h : E e s) {p : ∀ i, T i → Prop} [∀ i, DecidablePred (p i)]
    (k : Test (inside e s) (fun x => p x.1 x.2.val)) :
    E e (fun i => (s i).filter (p i)) := by
  have t := h.ordered.filter (P:=fun i a => decide (p i a))
    ((k.pull _ (address h)).iff fun _ => by simp [takeEntry])
  exact fromRows t (by simp)

theorem E.inter [∀ i, DecidableEq (T i)] (h : E e s) (k : E e t) :
    E e (fun i => s i ∩ t i) :=
  (h.filter (p:=fun i x => x ∈ t i) ((k.over s).mem (item _ _))).congr
    fun _ => filter_mem_eq_inter

theorem E.diff [∀ i, DecidableEq (T i)] (h : E e s) (k : E e t) :
    E e (fun i => s i \ t i) :=
  (h.filter (p:=fun i x => x ∉ t i) ((k.over s).mem (item _ _)).not).congr
    fun _ => by ext; simp

theorem E.product (h : E e s) {u : ∀ i, Finset (U i)} (k : E e u) :
    E e (fun i => s i ×ˢ u i) := by
  classical
  have t := h.biUnion (f:=fun i x => (u i).image (fun b => (x,b)))
    ((k.over s).image (f:=fun y b => (y.2.val,b))
      (((item e s).over _).pair (item _ _)))
  exact t.congr fun _ => by ext ⟨a,b⟩; simp

theorem E.offDiag (h : E e s) : E e (fun i => (s i).offDiag) := by
  classical
  have b := item e (fun i => s i ×ˢ s i)
  exact ((h.product h).filter (p:=fun _ v => v.1 ≠ v.2)
    (b.fst.eq b.snd).not).congr fun _ => by ext; simp [and_assoc]

theorem E.finset {n : I → ℕ} (h : E e n) :
    E e (fun i => (univ : Finset (Fin (n i)))) :=
  fromRows (tab (f:=fun _ j => j) h (atIndex _ _)) (by simp)

theorem E.range {n : I → ℕ} (h : E e n) : E e (fun i => Finset.range (n i)) :=
  fromRows (tab (f:=fun _ j => j.val) h (atIndex _ _).val) (by
    intro i j
    simp [List.mem_ofFn]
    exact ⟨by rintro ⟨v,rfl⟩; exact v.isLt,fun hj => ⟨⟨j,hj⟩,rfl⟩⟩)

end Knowing.Fast
