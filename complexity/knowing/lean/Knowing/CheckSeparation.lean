import Knowing.GuessTables

/-! # Only the addresses in the printed leaves need to be examined -/

noncomputable section
namespace Knowing.RoundProof
open Blocks Fast Batch
open Finset
open scoped Classical

def moving {X Y : Type} (f : X → Y) (s : Finset X) :=
  (s.image f).filter fun v => ∃ y ∈ s, f y ≠ v

theorem mem_moving {X Y : Type} {f : X → Y} {s : Finset X} {v : Y} :
    v ∈ moving f s ↔ changes f s v := by simp only [moving,mem_filter,mem_image,changes]

theorem separated_iff {X Y J : Type} [Fintype J] {f : X → Y} {s : J → Finset X} :
    separated f univ s ↔ ∀ p : J × J,
      p.1=p.2 ∨ moving f (s p.1) ∩ moving f (s p.2) = ∅ := by
  constructor
  · intro h p
    apply or_iff_not_imp_left.mpr
    intro ne
    exact eq_empty_iff_forall_notMem.mpr fun v m => ne (h p.1 (mem_univ _) p.2
      (mem_univ _) v (mem_moving.mp (mem_inter.mp m).1) (mem_moving.mp (mem_inter.mp m).2))
  intro h i _ j _ v a b
  rcases h (i,j) with same|emp
  · exact same
  exact (notMem_empty _ (emp ▸
    show v ∈ moving f (s i) ∩ moving f (s j) from
      mem_inter.mpr ⟨mem_moving.mpr a,mem_moving.mpr b⟩)).elim

variable {V : Type} {e : V → Word} {X Y J Z : V → Type}
    [∀ i, Code (X i)] [∀ i, Code (Y i)] [∀ i, Code (J i)] [∀ i, Code (Z i)]
    [∀ i, Fintype (J i)] [∀ i, Fintype (Z i)]

theorem moving_cost {s : ∀ i, Finset (X i)} {f : ∀ i, X i → Y i} (pool : E e s)
    (query : Point e f) : E e (fun i => moving (f i) (s i)) := by
  let U := fun i => (s i).image (f i)
  let R := fun x : Σ i, ↥(U i) => s x.1
  have words : E e U := pool.image (f:=f) ((query.over s).eval (item _ _))
  have test := ((query.over U).over R).eval (item _ _)
  exact words.filter (p:=fun i v => ∃ y ∈ s i, f i y ≠ v)
    ((pool.over U).exists_mem (p:=fun x y => f x.1 y ≠ x.2.val)
      (test.eq ((item _ U).over R)).not)

theorem sep_cost {s : ∀ i, J i → Finset (X i)} {f : ∀ i, X i → Y i}
    (dom : Small e J) (groups : Point e s) (query : Point e f) :
    Test e (fun i => separated (f i) univ (s i)) := by
  let B := fun i => J i × J i
  have p := inner e B
  have mv := groups.up B
  have q := query.up B
  have left := moving_cost (mv.eval p.fst) q
  have right := moving_cost (mv.eval p.snd) q
  have a := (p.fst.eq p.snd).or ((left.inter right).eq (empty (T:=fun x : Sigma B => Y x.1)))
  exact ((dom.pair dom).forallAll (q:=fun i p => p.1=p.2 ∨
    moving (f i) (s i p.1) ∩ moving (f i) (s i p.2) = ∅) a).iff fun _ => separated_iff.symm

theorem rows_cost {d : ℕ} (js : Small e J) (zs : Small e Z)
    {T : ∀ i, Tree (J i) (Z i) (X i) d} (read : E e T) :
    E e (fun i => rows (T i)) := by
  induction d generalizing V with
  | zero => exact read.one
  | succ n ih =>
    let B := fun i => (univ : Finset (J i × Z i))
    have get := (read.over B).apply (item _ _)
    exact (js.pair zs).sets.biUnion (f:=fun i v => rows (T i v))
      (ih (js.sets.over B) (zs.sets.over B) get)

theorem group_cost {d : ℕ} (js : Small e J) (zs : Small e Z)
    {T : ∀ i, Tree (J i) (Z i) (X i) (d+1)} (read : E e T) :
    Point e (fun i => group (T i)) := by
  let B := fun x : Sigma J => (univ : Finset (Z x.1))
  have slot := ((inner e J).over B).pair (item _ _)
  have get := ((read.up J).over B).apply slot
  exact (zs.sets.up J).biUnion (f:=fun x z => rows (T x.1 (x.2,z)))
    (rows_cost ((js.sets.up J).over B) ((zs.sets.up J).over B) get)

end Knowing.RoundProof
