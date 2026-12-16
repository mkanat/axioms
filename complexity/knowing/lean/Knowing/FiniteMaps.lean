import Knowing.SetLogic

/-!
# Explicit function tables

A table is the set of its input/output pairs. Constructing it
requires a polynomial enumeration of its domain. Reading a row
uses a key and the table alone.
-/

noncomputable section
open Computability
namespace Knowing.Fast
open Blocks Finset
open scoped Classical

variable {A B : Type} [Code A] [Code B] [Fintype A]

def graph (f : A → B) : Finset (A × B) :=
  univ.image (fun x => (x,f x))

omit [Code A] [Code B] in
@[simp] theorem mem_graph {a : A} {b : B} {f : A → B} :
    (a,b) ∈ graph f ↔ f a = b := by simp [graph]

omit [Code A] [Code B] in
theorem table_inj : Function.Injective (graph (A:=A) (B:=B)) := by
  intro f g eq
  funext a
  apply mem_graph.mp
  rw [eq]
  exact mem_graph.mpr rfl

instance : Code (A → B) where
  put f := put (graph f)
  inj := fun _ _ h => table_inj (Code.inj h)

theorem table_size {f : A → B} {m n : ℕ}
    (keys : ∀ a : A, (put a).length ≤ m) (values : ∀ a, (put (f a)).length ≤ n) :
    (put f).length ≤ Fintype.card A * (2*(6*m+3*n+1)+2) := by
  refine le_trans (set_length (s:=graph f) (m:=6*m+3*n+1) ?_)
    (Nat.mul_le_mul_right _ (show (graph f).card ≤ Fintype.card A from card_image_le.trans (card_le_univ _)))
  rintro ⟨a,b⟩ h
  obtain rfl := mem_graph.mp h
  rw [pair_length]
  have := keys a
  have := values a
  omega

variable {I : Type} {e : I → Word}
  {T U : I → Type} [∀ i, Code (T i)] [∀ i, Code (U i)]
  [∀ i, Fintype (T i)] {f : ∀ i, T i → U i} {a : ∀ i, T i}

def Small (e : I → Word) (T : I → Type) [∀ i, Code (T i)] [∀ i, Fintype (T i)] :=
  E e (fun i => (univ : Finset (T i)))

theorem E.graph (h : E e f) : E e (fun i => Fast.graph (f i)) := h

theorem E.apply (h : E e f) (x : E e a) : E e (fun i => f i (a i)) := by
  let s := fun i => Fast.graph (f i)
  have rows := h.graph.filter (p:=fun i z => z.1 = a i)
    ((item e s).fst.eq (x.over _))
  obtain ⟨u,hu,ok⟩ := rows.choose (fun i =>
    ⟨(a i,f i (a i)),mem_filter.mpr ⟨mem_graph.mpr rfl,rfl⟩⟩)
  exact hu.snd.congr fun i => by
    obtain ⟨good,k⟩ := mem_filter.mp (ok i)
    rw [← k]; exact (mem_graph.mp good).symm

theorem Small.tabulate (h : Small e T)
    (body : E (extra e T) (fun x => f x.1 x.2)) : E e f := by
  let s := fun i => (univ : Finset (T i))
  have b := item e s
  have v := body.pull (fun y : Σ i, ↥(s i) => ⟨y.1,y.2.val⟩)
    (((outer e _).pair b).write)
  have t : E e s := h
  exact t.image (f:=fun i x => (x,f i x)) (b.pair v)

theorem functions {n : I → ℕ} {g : ∀ i, Fin (n i) → U i} (h : E e n)
    (k : E (indexed e n) (fun x => g x.1 x.2)) : E e g :=
  Small.tabulate (T:=fun i => Fin (n i)) h.finset k

omit [∀ i, Fintype (T i)] in
theorem E.onSet {p : ∀ i, T i → Prop} (h : E e a) (m : ∀ i, p i (a i)) :
    E e (fun i => (⟨a i,m i⟩ : Subtype (p i))) := h

omit [∀ i, Fintype (T i)] in
theorem E.getVal {p : ∀ i, T i → Prop} {b : ∀ i, Subtype (p i)} (h : E e b) :
    E e (fun i => (b i).val) := h

theorem Small.sets (h : Small e T) : E e (fun i => (univ : Finset (T i))) := h

theorem Small.pair [∀ i, Fintype (U i)] (h : Small e T) (k : Small e U) :
    Small e (fun i => T i × U i) :=
  (h.sets.product k.sets).congr fun _ => by ext; simp

theorem Small.select (h : Small e T) {p : ∀ i, T i → Prop} [∀ i, DecidablePred (p i)]
    (k : Test (extra e T) (fun x => p x.1 x.2)) :
    E e (fun i => (univ : Finset (T i)).filter (p i)) := by
  let s := fun i => (univ : Finset (T i))
  exact h.sets.filter (k.pull (fun y : Σ i, ↥(s i) => ⟨y.1,y.2.val⟩)
    (((outer e _).pair (item e s)).write))

end Knowing.Fast
