import Knowing.PowerAddress

/-! # Polynomial tape algorithms for binary matrices -/

noncomputable section
namespace Knowing.Feedback
open Fast Batch Matrix

instance {k : ℕ} : Code (Square k) where
  put A := put (fun i j => A i j)
  inj := by
    intro A B eq
    have h : (fun i j => A i j) = (fun i j => B i j) := Code.inj eq
    exact Matrix.ext fun i j => congrFun (congrFun h i) j

theorem bound {k : ℕ} (A : Square k) :
    (put A).length ≤ cells k (duo k (maskSize k)) := by
  have m := table_size (f:=fun i j => A i j) (m:=k) (n:=maskSize k)
    (fun i => by rw [length_fin]; exact i.isLt.le) (fun i => mask_le _)
  rw [Fintype.card_fin] at m
  exact m

end Knowing.Feedback

namespace Knowing.Fast
open Blocks Batch Feedback Matrix
open scoped Classical

variable {I : Type} {e : I → Word} {k : I → ℕ} {M N : ∀ i, Square (k i)}
  {p : ∀ i, Masks (k i)} {j : ∀ i, Fin (k i)}

theorem E.bitTable (h : E e M) : E e (fun i a b => M i a b) := h

theorem E.bitColumn (h : E e k) (m : E e M) (l : E e j) :
    E e (fun i a => M i a (j i)) :=
  functions h (((m.bitTable.ix k).apply (atIndex _ _)).apply (l.ix k))

theorem E.byRow (h : E e k)
    (g : E (indexed e k) (fun x j => M x.1 x.2 j)) : E e M :=
  functions (g:=fun i a b => M i a b) h g

theorem E.applyRow (h : E e k) (m : E e M) (a : E e p) :
    E e (fun i => p i ᵥ* M i) :=
  functions h ((h.ix k).dot (a.ix k) ((h.ix k).bitColumn (m.ix k) (atIndex _ _)))

theorem E.bitMatMul (h : E e k) (a : E e M) (b : E e N) :
    E e (fun i => M i * N i) :=
  h.byRow ((h.ix k).applyRow (b.ix k) ((a.bitTable.ix k).apply (atIndex _ _)))

theorem E.bitIdentity (h : E e k) : E e (fun i => (1 : Square (k i))) := by
  apply h.byRow
  let t := fun x : Σ i, Fin (k i) => k x.1
  have a := (atIndex e k).ix t
  have b := atIndex (indexed e k) t
  apply functions (h.ix k)
  exact ((a.eq b).choose (fixed true) (fixed false)).congr (fun _ => by rw [Matrix.one_apply]; rfl)

theorem E.bitShift (h : E e k) (a : E e p) : E e (fun i => Feedback.shift (p i)) := by
  apply h.byRow
  let t := fun x : Σ i, Fin (k i) => k x.1
  have j := (atIndex e k).val.succ
  have b := atIndex (indexed e k) t
  apply functions (h.ix k)
  exact (((j.ix t).lt ((h.ix k).ix t)).choose (b.val.eq (j.ix t)).decide
    (((a.ix k).ix t).apply b))

theorem E.bitInitial (h : E e k) : E e (fun i => Feedback.initial (k i)) :=
  functions h ((atIndex _ _).val.eq (fixed _)).decide

end Knowing.Fast
