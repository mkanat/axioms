import Knowing.Ceiling

/-! # Make selections deterministic and computable -/

noncomputable section
namespace Knowing.Fast
open Blocks Finset
open scoped Classical

variable {A : Type} [Code A]

def first (s : Finset A) (h : s.Nonempty) :=
  (ordered s)[0]'(by simpa using card_pos.mpr h)

theorem picked (s : Finset A) (h : s.Nonempty) : first s h ∈ s :=
  mem_ordered.mp (List.getElem_mem _)

def minima (s : Finset A) (f : A → ℕ) :=
  s.filter (fun x => ∀ y ∈ s, f x ≤ f y)

omit [Code A] in
theorem has_minima {s : Finset A} (h : s.Nonempty) (f : A → ℕ) :
    (minima s f).Nonempty := by
  obtain ⟨x,hx,r⟩ := s.exists_min_image f h
  exact ⟨_,mem_filter.mpr ⟨hx,r⟩⟩

def argmin (s : Finset A) (h : s.Nonempty) (f : A → ℕ) := first _ (has_minima h f)

theorem least (s : Finset A) (h : s.Nonempty) (f : A → ℕ) :
    ∀ y ∈ s, f (argmin s h f) ≤ f y :=
  (mem_filter.mp (picked _ (has_minima h f))).2

variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)]
  {s : ∀ i, Finset (T i)} {a : ∀ i, T i}

theorem E.first (h : E e s) (pos : ∀ i, (s i).Nonempty) :
    E e (fun i => Fast.first (s i) (pos i)) :=
  h.ordered.get (fixed 0) (fun i => by simpa using card_pos.mpr (pos i))

theorem E.unique (h : E e s) {p : ∀ i, T i → Prop}
    (test : Test (inside e s) (fun x => p x.1 x.2.val))
    (mem : ∀ i, a i ∈ s i) (eq : ∀ i x, x ∈ s i → (p i x ↔ x = a i)) :
    E e a := by
  have good := h.filter (p:=p) test
  have ne (i : I) : ((s i).filter (p i)).Nonempty :=
    ⟨_,mem_filter.mpr ⟨mem i,(eq i _ (mem i)).mpr rfl⟩⟩
  exact (good.first ne).congr fun i => by
    obtain ⟨m,u⟩ := mem_filter.mp (picked _ (ne i))
    exact (eq i _ m).mp u

theorem E.argmin (h : E e s) (pos : ∀ i, (s i).Nonempty) {f : ∀ i, T i → ℕ}
    (value : E (inside e s) (fun x => f x.1 x.2.val)) :
    E e (fun i => Fast.argmin (s i) (pos i) (f i)) := by
  let d := inside e s
  let u := fun x : Σ i, ↥(s i) => s x.1
  have next := h.over s
  have f₂ := value.pull (fun y : Σ x, ↥(u x) => ⟨y.1.1,y.2⟩)
    (((outer e (fun i => ↥(s i))).over u).pair (item d u)).write
  have all := next.forall_mem (p:=fun x y => f x.1 x.2.val ≤ f x.1 y)
    ((value.over u).le f₂)
  have mins : E e (fun i => minima (s i) (f i)) :=
    h.filter (p:=fun i x => ∀ y ∈ s i, f i x ≤ f i y) all
  exact mins.first (fun i => has_minima (pos i) (f i))

end Knowing.Fast
