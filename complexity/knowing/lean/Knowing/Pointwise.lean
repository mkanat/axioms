import Knowing.Segments

/-!
# Computing one value of a possibly enormous function

A pointwise procedure takes the base tape and one argument. The
domain does not need a polynomial enumeration.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Finset
open scoped Classical

variable {I J : Type} {e : I → Word} {d : J → Word}
  {T U V : I → Type} [∀ i, Code (T i)] [∀ i, Code (U i)] [∀ i, Code (V i)]
  {f : ∀ i, T i → U i}

def Point (e : I → Word) {T U : I → Type} [∀ i, Code (T i)] [∀ i, Code (U i)]
    (f : ∀ i, T i → U i) :=
  E (extra e T) (fun x => f x.1 x.2)

theorem Point.eval (h : Point e f) {a : ∀ i, T i} (k : E e a) :
    E e (fun i => f i (a i)) :=
  E.pull h (fun i => ⟨i,a i⟩) ((input e).pair k).write

theorem Point.pull (h : Point e f) (g : J → I) (k : E d (fun x => e (g x))) :
    Point d (fun j => f (g j)) :=
  E.pull h (fun x : Σ j, T (g j) => ⟨g x.1,x.2⟩) (((k.up _).pair (inner _ _)).write)

theorem Point.up (h : Point e f) (V : I → Type) [∀ i, Code (V i)] :
    Point (extra e V) (fun x => f x.1) := h.pull _ (outer _ _)

theorem Point.over (h : Point e f) (s : ∀ i, Finset (V i)) :
    Point (inside e s) (fun x => f x.1) := h.up _

theorem Point.ix (h : Point e f) (n : I → ℕ) :
    Point (indexed e n) (fun x => f x.1) := h.up _

theorem Point.more (h : Point e f) (a : ∀ i, V i) :
    Point (given e a) f := h.pull id (before e a)

theorem Point.on (h : Point e f) (p : I → Prop) :
    Point (Fast.on e p) (fun x => f x.val) := h.pull Subtype.val (input _)

theorem E.point [∀ i, Fintype (T i)] (h : E e f) : Point e f :=
  (h.up T).apply (inner _ _)

theorem fixed_step {f : ∀ i, T i → T i} {a : ∀ i, T i} {n b : I → ℕ}
    (steps : E e n) (start : E e a) (machine : Point e f) (bound : Sized e b)
    (size : ∀ i j, j ≤ n i → (put ((f i)^[j] (a i))).length ≤ b i) :
    E e (fun i => (f i)^[n i] (a i)) := by
  let z := fun i j => (f i)^[j] (a i)
  let v := fun x : Σ i, Fin (n i) => z x.1 x.2.val
  exact run z steps start
    ((((machine.ix n).more v).eval (state _ v)).congr
      (fun _ => (Function.iterate_succ_apply' ..).symm)) bound size

theorem Small.subsetSize [∀ i, Fintype (T i)] (d : Small e T) :
    ∃ b, Sized e b ∧ ∀ i (s : Finset (T i)), (put s).length ≤ b i :=
  ⟨_,d.card.bound.cells d.sets.length_bound,fun _ s =>
    le_trans (set_length (fun a _ => key_le (mem_univ a)))
      (Nat.mul_le_mul_right _ (card_le_univ s))⟩

theorem Small.listSize [∀ i, Fintype (T i)] (d : Small e T)
    {n : I → ℕ} (h : Sized e n) :
    ∃ b, Sized e b ∧ ∀ i (s : Finset (Finset (T i))), s.card ≤ n i → (put s).length ≤ b i := by
  obtain ⟨_,size,le⟩ := d.subsetSize
  exact ⟨_,h.cells size,fun i _ card =>
    le_trans (set_length (fun a _ => le i a)) (Nat.mul_le_mul_right _ card)⟩

end Knowing.Fast
