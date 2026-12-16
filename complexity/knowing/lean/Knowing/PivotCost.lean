import Knowing.GreedyCost
import Knowing.Fiber

/-!
# A polynomial clock for the pivot calculation

Only subsets of already independent positions are tried. At every
step their number is the cardinality of a subset of the label space.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Hash Batch Finset
open scoped Classical

variable {I : Type} {e : I → Word} {k r : I → ℕ} {c : ∀ i, Fin (k i) → Masks (r i)}
  {l : ∀ i, List (Fin (k i))} {b : ∀ i, Fiber (k i) (r i)}

theorem E.maskSpace (h : E e (fun i => 2^r i)) :
    E e (fun i => Fintype.card (Masks (r i))) := h.congr fun _ => (Hash.labels _).symm

theorem E.span {s : ∀ i, Bits (k i)} (hr : E e r) (hc : E e c) (hs : E e s)
    (size : Sized e (fun i => 2^(s i).card)) :
    E e (fun i => Hash.span (c i) (s i)) := by
  have a := hs.powerset size
  have v := a.image (f:=fun i => value (c i)) ((hr.over _).label (hc.over _) (item _ _))
  exact v.congr fun _ => by ext; simp [Hash.span]

theorem E.pivots (hk : E e k) (hr : E e r)
    (hB : E e (fun i => 2^r i)) (hc : E e c) (hl : Rows e l) :
    E e (fun i => Hash.pivots (c i) (l i)) := by
  let n := fun i => (l i).length
  let z := fun i j => Hash.pivots (c i) ((l i).drop j)
  let prev := fun x : Σ i, Fin (n i) => z x.1 (x.2.val+1)
  let d := given (indexed e n) prev
  have start : E e (fun i => z i (n i)) := by
    have init : E e (fun i => (∅ : Bits (k i))) := empty
    exact init.congr fun _ => by simp [z,n,Hash.pivots]
  have size : Sized d (fun x => 2^(prev x).card) := by
    apply ((hB.maskSpace.ix n).more prev).bound.le
    intro x
    exact (eliminate twice (c x.1) ((l x.1).drop (x.2.val+1))).2.symm.le.trans (card_le_univ _)
  have p := state (indexed e n) prev
  have j := hl.entry.more prev
  have mx := (hc.ix n).more prev
  have span := ((hr.ix n).more prev).span mx p size
  have step : E d (fun x => z x.1 x.2.val) := by
    apply ((span.mem (mx.apply j)).choose p (p.insert j)).congr
    intro x
    dsimp only [prev,z]
    rw [List.drop_eq_getElem_cons x.2.isLt,Hash.pivots]
    simp only [List.get_eq_getElem]
    split <;> first | rfl | (ext; simp)
  have dom : Small e (fun i => Fin (k i)) := hk.finset
  obtain ⟨_,bound,le⟩ := dom.subsetSize
  exact (backward z hl.size start step bound (fun _ _ _ => le _ _)).congr
    fun _ => by simp [z]

theorem E.fiber (h : E e b) : E e (fun i => ((b i).matrix,(b i).target)) := h

theorem E.matrix (h : E e b) : E e (fun i => (b i).matrix) := h.fiber.fst

theorem E.target (h : E e b) : E e (fun i => (b i).target) := h.fiber.snd

theorem E.pivot (hb : E e b) (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i)) :
    E e (fun i => (b i).pivot) :=
  hk.pivots hr hB hb.matrix hk.finset.ordered

theorem E.recover {g : ∀ i, Masks (r i)} (hb : E e b) (hr : E e r)
    (hB : E e (fun i => 2^r i)) (hp : E e (fun i => (b i).pivot)) (hg : E e g) :
    E e (fun i => (b i).table (g i)) := by
  have size : Sized e (fun i => 2^(b i).pivot.card) := by simpa [Fiber.rank] using hB.bound
  let u := fun i => (b i).pivot.powerset
  apply (hp.powerset size).unique (p:=fun i x => value (b i).matrix x = g i)
    (((hr.over u).label (hb.matrix.over u) (item _ _)).eq (hg.over u))
    (fun i => mem_powerset.mpr ((b i).row _).1)
  intro i x hx
  constructor
  · intro m
    rw [← m,(b i).recover (mem_powerset.mp hx)]
  rintro rfl
  exact ((b i).row _).2


theorem E.place {x : ∀ i, Bits (k i-r i)}
    (hx : E e x) (hk : E e k) (hp : E e (fun i => (b i).pivot)) :
    E e (fun i => (b i).place (x i)) := by
  have free := hk.finset.diff hp
  exact hx.image (f:=fun i => (b i).atFree)
    ((free.over x).number (fun y => (b y.1).count) (item _ _))

theorem E.output {x : ∀ i, Bits (k i-r i)} (hb : E e b)
    (hx : E e x) (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i)) :
    E e (fun i => (b i).output (x i)) := by
  have pivot := hb.pivot hk hr hB
  have placed := hx.place (b:=b) hk pivot
  have delta := hr.maskSub hb.target (hr.label hb.matrix placed)
  exact placed.union (hb.recover hr hB pivot delta)

end Knowing.Fast
