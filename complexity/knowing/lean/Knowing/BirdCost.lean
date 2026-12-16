import Knowing.BirdSize

/-!
# A polynomial-time tape algorithm for determinants

Store only the current table and the input. Each entry of a new table
is the sum of a diagonal contribution and an upper triangle contribution.
-/

noncomputable section
namespace Knowing.Fast
open Blocks BinaryMatrix BirdDet.Spec Finset

variable {I : Type} {e : I → Word} {n k : I → ℕ} {A F : ∀ i, Square (n i)}
  {a b : ∀ i, Fin (n i)}

theorem E.squareTable (h : E e A) : E e (fun i a b => A i a b) := h

theorem E.cell (h : E e A) (x : E e a) (y : E e b) :
    E e (fun i => A i (a i) (b i)) := (h.squareTable.apply x).apply y

theorem writeMatrix (h : E e n)
    (row : E (indexed (indexed e n) (fun x => n x.1))
      (fun y => A y.1.1 y.1.2 y.2)) : E e A :=
  functions (g:=fun i a b => A i a b) h (functions (g:=fun x b => A x.1 x.2 b) (h.ix n) row)

theorem E.above (h : E e n) (x : E e a) :
    E e (fun i => Ioi (a i)) := by
  let u := fun i => (univ : Finset (Fin (n i)))
  have z := h.finset.filter (p:=fun i j => a i < j)
    ((x.val.over u).lt (item e u).val)
  exact z.congr fun _ => by ext; simp

theorem E.birdEntry (h : E e n) (u : E e A) (v : E e F) (x : E e a) (y : E e b) :
    E e (fun i => stepEntry (A i) (F i) (a i) (b i)) := by
  let s := fun i => Ioi (a i)
  have g := h.above x
  have j := item e s
  have diag := g.zsum (f:=fun i j => F i j j) ((v.over s).cell j j)
  have arc := g.zsum (f:=fun i j => F i (a i) j * A i j (b i))
    (((v.over s).cell (x.over s) j).zmul ((u.over s).cell j (y.over s)))
  exact (diag.zneg.zmul (u.cell x y)).zadd arc

theorem E.birdStep (h : E e n) (u : E e A) (v : E e F) :
    E e (fun i => stepEntry (A i) (F i)) := by
  let t := fun x : Σ i, Fin (n i) => n x.1
  apply writeMatrix h
  exact ((h.ix n).ix t).birdEntry ((u.ix n).ix t) ((v.ix n).ix t)
    ((atIndex e n).ix t) (atIndex _ _)

theorem E.birdTable (h : E e n) (u : E e A) :
    E e (fun i => (stepEntry (A i))^[n i-1] (A i)) := by
  let steps := fun i => n i - 1
  let z := fun i j => (stepEntry (A i))^[j] (A i)
  let prev := fun x : Σ i, Fin (steps i) => z x.1 x.2.val
  have step := ((h.ix steps).more prev).birdStep ((u.ix steps).more prev) (state _ prev)
  have m := h.bound
  have a := u.length_bound
  have b := a.add (m.mul ((a.add m).add (constSized 1)))
  have r := (constSized 7).add ((constSized 3).mul (b.add (constSized 1)))
  have size := m.cells (m.duo (m.cells (m.duo r)))
  refine run z (h.sub (fixed 1)) u (step.congr (fun _ => ?_)) size (fun i j le => ?_)
  · exact (Function.iterate_succ_apply' ..).symm
  exact BinaryMatrix.length_bound (during _ (initial (A i)) (le.trans (Nat.sub_le ..)))

theorem sign_by_mod (n : ℕ) : (if n%2=0 then 1 else -1:ℤ) = (-1:ℤ)^n := by
  induction n with
  | zero => rfl
  | succ n ih => rw [pow_succ,← ih]; split <;> split <;> omega

theorem det_at_first {n : ℕ} (A : Square n) (h : 0 < n) :
    (-1:ℤ)^(n-1) * (stepEntry A)^[n-1] A ⟨0,h⟩ ⟨0,h⟩ = A.det := by
  rw [recurrence]
  cases n with
  | zero => contradiction
  | succ n => rfl

theorem zero_det {n : ℕ} (A : Square n) (h : ¬ 0 < n) : 1 = A.det := by
  have eq : n = 0 := by omega
  subst n
  rw [recurrence]; rfl

theorem E.det (h : E e n) (u : E e A) : E e (fun i => (A i).det) := by
  let p := fun i => 0 < n i
  apply ((fixed 0).lt h).cases
  · have zero : E (Fast.on e p) (fun i => (⟨0,i.property⟩ : Fin (n i.val))) :=
      (fixed (0:ℕ)).fin fun i => i.property
    have v := ((h.birdTable u).on p).cell zero zero
    have sign := ((((h.sub (fixed 1)).mod (fixed 2)).eq (fixed 0)).choose
      (fixed (1:ℤ)) (fixed (-1:ℤ))).congr fun i => sign_by_mod _
    exact ((sign.on p).zmul v).congr fun i => det_at_first _ i.property
  exact (fixed (1:ℤ)).congr fun i => zero_det _ i.property

end Knowing.Fast
