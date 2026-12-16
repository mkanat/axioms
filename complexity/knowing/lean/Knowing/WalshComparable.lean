import Knowing.PatternBase

/-!
# Ruling out a linear answer vector on a polynomial batch

The inputs are indexed by all r-bit strings z. The only obligation is
to return a label y such that some reply differs from z · y. Thus one
of the linear functions on the positions is excluded, even if the true
reply vector is completely nonlinear.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Fast Blocks Batch Finset
open scoped Classical

def WalshComparable (D : Word → Bool) :=
  PatternComparable D (fun _ p => p.1 ⬝ᵥ p.2)

namespace Fast

variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)] [∀ i, Fintype (T i)]
  {r : I → ℕ}

def combination {T : Type} {r : ℕ} (c : T → Masks r) (z : Masks r) :=
  fun t => z ⬝ᵥ c t

theorem parity_combination {T : Type} {r : ℕ} (y : Finset T) (c : T → Masks r) (z : Masks r) :
    parity y (combination c z) = z ⬝ᵥ Hash.value c y := by
  rw [Hash.value,dotProduct_sum]
  rfl

theorem Small.combineMask (dom : Small e T) (h : E e d)
    {c : ∀ i, T i → Masks (d i)} (a : E e c) {z : ∀ i, Masks (d i)} (b : E e z) :
    E e (fun i => combination (c i) (z i)) :=
  dom.tabulate ((h.up T).dot (b.up T) ((a.up T).apply (inner _ _)))

theorem Small.combinations (dom : Small e T) (h : E e r) (m : Small e (fun i => Masks (r i)))
    {q : (Σ i, T i → Bool) → Word} (u : E (extra e (fun i => T i → Bool)) q) :
    Point e (fun i (c : T i → Masks (r i)) (z : Masks (r i)) =>
      q ⟨i,combination c z⟩) := by
  let B := fun i => T i → Masks (r i)
  let G := fun x : Sigma B => Masks (r x.1)
  have small : Small (extra (extra e B) G) (fun x => T x.1.1) := (dom.sets.up B).up G
  have arg := small.combineMask ((h.up B).up G) ((inner e B).up G) (inner _ _)
  exact Small.tabulate (T:=G) (m.sets.up B)
    (u.pull (fun x : Sigma G => ⟨x.1.1,combination x.1.2 x.2⟩) (((outer e B).up G).pair arg).write)

theorem Small.from_exclusion (dom : Small e T) (h : E e r) (m : Small e (fun i => Masks (r i)))
    {D : Word → Bool} {R : ∀ i, WalshBatch (r i) → Masks (r i)} (fast : Point e R)
    {q : (Σ i, T i → Bool) → Word} (u : E (extra e (fun i => T i → Bool)) q)
    (ok : ∀ i c, let b := fun z => q ⟨i,combination (r:=r i) c z⟩
      ∃ z, D (b z) ≠ z ⬝ᵥ R i b) :
    ∃ L : ∀ i, Finset (Finset (T i)), E e L ∧
      ∀ i y, (∀ p, D (q ⟨i,p⟩) = parity y p) → y ∈ L i := by
  let B := fun i => T i → Masks (r i)
  let b := fun i (c : B i) z => q ⟨i,combination c z⟩
  let response := fun i (c : B i) => R i (b i c)
  have time : Point e response := (fast.up B).eval (dom.combinations h m u)
  refine ⟨_,time.shortlist dom h m,fun i y eq => (Hash.shortlist _).2 y ?_⟩
  intro c trueLabel
  obtain ⟨z,no⟩ := ok i c
  apply no
  change D (q ⟨i,combination c z⟩) = z ⬝ᵥ response i c
  rw [eq,trueLabel,parity_combination]

end Fast

theorem WalshComparable.parities {D : Word → Bool} (service : WalshComparable D)
    {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)] [∀ i, Fintype (T i)]
    (dom : Small e T) {q : (Σ i, T i → Bool) → Word}
    (cost : E (extra e (fun i => T i → Bool)) q) :
    ∃ L : ∀ i, Finset (Finset (T i)), E e L ∧
      ∀ i y, (∀ p, D (q ⟨i,p⟩) = parity y p) → y ∈ L i := by
  obtain ⟨_,size,le⟩ := dom.maskBound
  obtain ⟨n,hn,all⟩ := cost.length_bound.uniform size le
  obtain ⟨r,h,b,R,time,ok⟩ := service
  have m : Small e (fun i => Masks (r (n i))) := (h.masks b).sets.pull n hn.write
  exact dom.from_exclusion (h.pull n hn.write) m (time.pull n hn.write) cost
    (fun i c => ok (n i) _ (fun z => all i (combination c z)))

theorem WalshComparable.lists (h : WalshComparable Book.counter) : ListsProjections := by
  intro I e T _ _ dom S np
  obtain ⟨q,cost,truth⟩ := np.compile
  obtain ⟨L,time,cover⟩ := h.parities dom cost
  refine ⟨L,time,fun i y unique => cover i y (fun p => ?_)⟩
  exact Bool.eq_iff_iff.mpr ((truth ⟨i,p⟩).trans (by simp [unique]))

theorem walsh_of_p {D : Word → Bool} (h : D ∈ P) : WalshComparable D := by
  let v : Masks 1 := fun _ => true
  let R := fun (_ : ℕ) (q : WalshBatch 1) (_ : Fin 1) => !(D (q v))
  refine ⟨fun _ => 1,fixed 1,constSized _,R,?_,?_⟩
  · have x := (inner unary (fun _ => WalshBatch 1)).apply (fixed v)
    exact functions (fixed 1) ((x.runBool h).neg.ix _)
  intro _ q _
  refine ⟨v,?_⟩
  simp [R,v,dotProduct,Bool.mul_eq_and]

theorem walsh_iff : WalshComparable Book.counter ↔ P = NP :=
  ⟨fun h => equal_of_lists h.lists,fun h => walsh_of_p (Book.search_iff.mp h)⟩


theorem WalshComparable.pull {D A : Word → Bool} (w : WalshComparable D)
    (red : PolyTimeManyOneReducible raw raw (language A) (language D)) : WalshComparable A := by
  exact PatternComparable.pull w red

theorem equal_of_walsh_hard {D : Word → Bool} (test : WalshComparable D)
    (hard : PolyTimeManyOneReducible raw raw (language Book.counter) (language D)) :
    P = NP := walsh_iff.mp (test.pull hard)

end Knowing
