import Knowing.Pick

/-! # Access to segments and length bounds for nested tables -/

noncomputable section
namespace Knowing.Fast
open Blocks Finset
open scoped Classical

variable {I : Type} {e : I → Word} {T U : I → Type} [∀ i, Code (T i)] [∀ i, Code (U i)]
  {l : ∀ i, List (T i)} {m n b : I → ℕ}

theorem E.min (h : E e m) (k : E e n) : E e (fun i => Min.min (m i) (n i)) :=
  ((h.le k).choose h k).congr fun _ => (min_def ..).symm

theorem Rows.take (h : Rows e l) (j : E e n) : Rows e (fun i => (l i).take (n i)) := by
  refine of_entries (by simpa only [List.length_take] using j.min h.size) ?_
  apply ((h.pull _ (outer _ _)).get (atIndex _ _).val
    (fun x => x.2.isLt.trans_le (by simp))).congr
  intro x
  simp

theorem Rows.drop (h : Rows e l) (j : E e n) : Rows e (fun i => (l i).drop (n i)) := by
  refine of_entries (by simpa only [List.length_drop] using h.size.sub j) ?_
  let a := fun i => ((l i).drop (n i)).length
  apply ((h.pull _ (outer _ _)).get ((j.ix a).add (atIndex _ _).val) (fun x => by
    have := x.2.isLt
    dsimp [a] at *
    simp only [List.length_drop] at this
    omega)).congr
  intro x
  simp

theorem Rows.ix (h : Rows e l) (n : I → ℕ) :
    Rows (indexed e n) (fun x => l x.1) := h.pull _ (outer _ _)

theorem Rows.over (h : Rows e l) (s : ∀ i, Finset (U i)) :
    Rows (inside e s) (fun x => l x.1) := h.pull _ (outer _ _)

theorem Rows.more (h : Rows e l) (a : ∀ i, U i) :
    Rows (given e a) l := h.pull id (before e a)

theorem constSized (k : ℕ) : Sized e (fun _ => k) := (fixed k).bound

def cells (m n : ℕ) := m*(2*n+2)
def duo (m n : ℕ) := 6*m+3*n+1

theorem Sized.cells (h : Sized e m) (k : Sized e n) : Sized e (fun i => Fast.cells (m i) (n i)) :=
  h.mul (((constSized 2).mul k).add (constSized 2))

theorem Sized.duo (h : Sized e m) (k : Sized e n) : Sized e (fun i => Fast.duo (m i) (n i)) :=
  (((constSized 6).mul h).add ((constSized 3).mul k)).add (constSized 1)

theorem Small.card [∀ i, Fintype (T i)] (h : Small e T) :
    E e (fun i => Fintype.card (T i)) := h.sets.card

theorem Small.tableBound [∀ i, Fintype (T i)] [∀ i, Fintype (U i)]
    (d : Small e T) (v : Small e U) :
    ∃ b, Sized e b ∧ ∀ i (f : T i → U i), (put f).length ≤ b i :=
  ⟨_,d.card.bound.cells (d.sets.length_bound.duo v.sets.length_bound),
    fun _ _ => table_size (fun a => key_le (mem_univ a)) (fun _ => key_le (mem_univ _))⟩


/-- As in 'run', but move the tape index backwards. -/
theorem backward {A : I → ℕ → Type} [∀ i j, Code (A i j)] (z : ∀ i j, A i j)
    (steps : E e n) (init : E e (fun i => z i (n i)))
    (step : E (given (indexed e n) (fun x => z x.1 (x.2.val+1)))
      (fun x => z x.1 x.2.val))
    (bound : Sized e b)
    (size : ∀ i j, j ≤ n i → (put (z i j)).length ≤ b i) :
    E e (fun i => z i 0) := by
  let y := fun i j => z i (n i - j)
  have start : E e (fun i => y i 0) := init
  suffices one : E (given (indexed e n) (fun x => y x.1 x.2.val))
      (fun x => y x.1 (x.2.val+1)) by
    have h := run y steps start one bound (fun i _ _ => size i _ (Nat.sub_le _ _))
    apply h.transport
    intro i
    change put (z i (n i - n i)) = _
    rw [Nat.sub_self]
  let rev := fun x : Σ i, Fin (n i) =>
    (⟨x.1,⟨n x.1 - (x.2.val+1),by have := x.2.isLt; omega⟩⟩ : Σ i, Fin (n i))
  have idx : E (indexed e n) (fun x => indexed e n (rev x)) :=
    ((outer e _).pair ((steps.ix n).sub (atIndex _ _).val.succ)).write
  let v := fun x : Σ i, Fin (n i) => y x.1 x.2.val
  refine step.pull rev ?_
  change E _ (fun x => paired (indexed e n (rev x),put (z x.1 ((rev x).2.val+1))))
  apply ((idx.more v).pair (state (indexed e n) v)).write.congr
  intro x
  have k : (rev x).2.val+1 = n x.1 - x.2.val := by
    have := x.2.isLt
    simp only [rev]
    omega
  rw [k]
  rfl

end Knowing.Fast
