import Knowing.PrintFeedback

/-! # The clock for printing the entire list with multiplicities -/

noncomputable section
namespace Knowing.Fast
open Blocks Batch Feedback Finset
open scoped Classical

variable {I : Type} {e : I → Word} {k m n : I → ℕ} {p : ∀ i, Masks (k i)}
  {d : ∀ i, Fin (2^k i)}

theorem E.ordinaryPower {A : ∀ i, Square (k i)} (h : E e k) (a : E e A) (j : E e n) :
    E e (fun i => A i ^ n i) := by
  let t := fun i j => A i ^ j
  let prev := fun x : Σ i, Fin (n i) => t x.1 x.2.val
  have value := state (indexed e n) prev
  have sz := h.bound.cells (h.bound.duo h.bound.maskSize)
  refine run t j (h.bitIdentity.congr (fun _ => by simp [t])) ?_ sz (fun _ _ _ => Feedback.bound _)
  exact (((h.ix n).more prev).bitMatMul value ((a.ix n).more prev)).congr (fun x =>
    (pow_succ _ _).symm)

theorem E.binaryRow (h : E e k) (g : E e p) (j : E e n) :
    E e (fun i => Feedback.row (p i) (n i)) :=
  h.applyRow (h.ordinaryPower (h.bitShift g) j) h.bitInitial

theorem E.binaryOrbit (h : E e k) (g : E e p) (w : E e d) :
    E e (fun i => orbit (p i) (d i)) :=
  (w.val.eq (fixed 0)).choose h.zeroMask (h.binaryRow g (w.val.sub (fixed 1)))

theorem E.cycleTest (h : E e k) (size : E e (fun i => 2^k i)) (g : E e p) :
    Test e (fun i => Cycle (p i)) := by
  let V := fun i => (univ : Finset (Fin (2^k i)))
  have start := (h.binaryRow g (size.sub (fixed 1))).eq h.bitInitial
  have visited := size.finset.image (f:=fun i => orbit (p i))
    ((h.over V).binaryOrbit (g.over V) (item e V))
  exact start.and (visited.eq (h.masks size.bound).sets)

theorem Test.penalty {P : I → Prop} (p : Test e P) :
    E e (fun i => Feedback.indicator (P i)) :=
  p.choose (fixed 0) (fixed 1)

theorem E.cycleBase (h : E e k) (size : E e (fun i => 2^k i)) :
    E e (fun i => base (k i)) := by
  let V := fun i => (univ : Finset (Masks (k i)))
  exact (h.masks size.bound).sets.argmin (fun _ => univ_nonempty)
    (f:=fun _ p => Feedback.indicator (Cycle p))
    ((h.over V).cycleTest (size.over V) (item e V)).penalty

theorem E.cycleEntry (h : E e k) (g : E e p) (w : E e d) (j : E e n) :
    E e (fun i => Feedback.entry (p i) (d i) (n i)) :=
  ((w.val.eq (fixed 0)).and ((fixed 0).lt j)).choose h.zeroMask
    (h.binaryRow g ((w.val.sub (fixed 1)).mul j))

theorem E.cycleRows (h : E e k) (g : E e p) (w : E e d) :
    E e (fun i => Feedback.rows (p i) (d i)) :=
  h.byRow ((h.ix k).cycleEntry (g.ix k) (w.ix k) (atIndex _ _).val)

theorem E.selectFeedback (h : E e k) (size : E e (fun i => 2^k i)) (w : E e d) :
    E e (fun i => selected (d i)) := by
  let V := fun i => (univ : Finset (Masks (k i)))
  have start := h.cycleBase size
  have target := h.cycleEntry start w h
  have table := h.cycleRows start w
  have candidate := (h.over V).applyRow (table.over V) (item e V)
  exact (h.masks size.bound).sets.argmin (fun _ => univ_nonempty)
    (f:=fun i => Feedback.cost (base (k i)) (d i)) (candidate.eq (target.over V)).penalty

theorem E.sheet {s : ∀ i, Seeds (k i)} (u : E e m) (h : E e k)
    (size : E e (fun i => 2^k i)) (z : E e s) :
    E e (fun i => Feedback.sheet (m i) (s i)) := by
  have a := h.selectFeedback size z.fst
  apply functions u
  exact (h.ix m).dot ((h.ix m).binaryRow (a.ix m) (atIndex _ _).val) (z.snd.ix m)

theorem E.samples (u : E e m) (h : E e k) (size : E e (fun i => 2^k i)) :
    E e (fun i => Feedback.samples (m i) (k i)) := by
  have domain : Small e (fun i => Fin (2^k i)) := size.finset
  have seeds := domain.pair (h.masks size.bound)
  let t := fun i => Fintype.card (Seeds (k i))
  have index : E (indexed e t) (fun x => orderAll (Seeds (k x.1)) x.2) :=
    (seeds.sets.ix t).number (fun _ => card_univ) (atIndex _ _)
  exact functions seeds.card ((u.ix t).sheet (h.ix t) (size.ix t) index)

end Knowing.Fast
