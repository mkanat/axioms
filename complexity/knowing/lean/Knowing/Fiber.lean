import Knowing.Pivots
import Knowing.Numbering
import Mathlib.Logic.Equiv.Fin.Basic
import Mathlib.Data.Finset.Sum
import Mathlib.Data.Fintype.EquivFin

/-!
# One small map whose image is exactly a chosen fiber

Pivot bits are recovered from a table with one entry per label.
The other bits come from the input in a fixed order.
-/

noncomputable section
namespace Knowing.Hash
open Finset Batch
open scoped Classical

abbrev Bits (k : ℕ) := Finset (Fin k)

theorem twice {r : ℕ} (v : Masks r) : v+v=0 := by
  funext i
  exact BooleanRing.add_self _

theorem labels (r : ℕ) : Fintype.card (Masks r) = 2^r := by
  simp [Masks]

theorem strings (k : ℕ) : Fintype.card (Bits k) = 2^k := by
  simp [Bits]

structure Fiber (k r : ℕ) where
  matrix : Fin k → Masks r
  target : Masks r
  onto : span matrix univ = univ

instance {k r : ℕ} : Fast.Code (Fiber k r) where
  put b := Fast.put (b.matrix,b.target)
  inj := by
    rintro ⟨a,b,h⟩ ⟨c,d,g⟩ eq
    obtain ⟨rfl,rfl⟩ := Prod.mk.inj (Fast.Code.inj eq)
    rfl

namespace Fiber
variable {k r : ℕ} (b : Fiber k r)

def pivot := pivots b.matrix (Fast.ordered univ)
def free := univ \ b.pivot

theorem echelon : span b.matrix b.pivot = univ ∧
    (span b.matrix b.pivot).card = 2^b.pivot.card := by
  have h := eliminate twice b.matrix (Fast.ordered univ)
  refine ⟨h.1.trans (Eq.trans ?_ b.onto),h.2⟩
  apply congrArg (span b.matrix)
  ext
  simp

theorem rank : b.pivot.card = r := by
  apply Nat.pow_right_injective (a:=2) (by decide)
  change 2^b.pivot.card = 2^r
  rw [← b.echelon.2,b.echelon.1,card_univ,labels]

include b in
theorem room : r ≤ k := by
  simpa [b.rank] using (card_le_univ b.pivot)

theorem count : b.free.card = k-r := by
  rw [free,card_sdiff_of_subset (subset_univ _),card_univ,Fintype.card_fin,b.rank]

def atFree (j : Fin (k-r)) := (Fast.numbering b.free b.count j).val
def place (x : Bits (k-r)) := x.image b.atFree

theorem place_all {a : Bits k} (sub : a ⊆ b.free) : ∃ x, b.place x = a := by
  refine ⟨univ.filter (fun i => b.atFree i ∈ a),?_⟩
  ext i
  constructor
  · intro h
    obtain ⟨j,hj,rfl⟩ := mem_image.mp h
    exact (mem_filter.mp hj).2
  intro hi
  let e := (Fast.numbering b.free b.count).symm
  have eq : b.atFree (e ⟨i,sub hi⟩) = i := congrArg Subtype.val (e.symm_apply_apply _)
  exact mem_image.mpr ⟨_,mem_filter.mpr ⟨mem_univ _,by rw [eq]; exact hi⟩,eq⟩

theorem lookup (z : Masks r) : ∃ a ⊆ b.pivot, value b.matrix a = z := by
  rw [← member,b.echelon.1]
  exact mem_univ _

def table (z : Masks r) := Classical.choose (b.lookup z)

theorem row (z : Masks r) : b.table z ⊆ b.pivot ∧ value b.matrix (b.table z) = z :=
  Classical.choose_spec (b.lookup z)

theorem recover {a : Bits k} (ha : a ⊆ b.pivot) : b.table (value b.matrix a) = a := by
  exact independent _ _ b.echelon.2 (mem_powerset.mpr (b.row _).1)
    (mem_powerset.mpr ha) (b.row _).2

def output (x : Bits (k-r)) :=
  let a := b.place x
  a ∪ b.table (b.target - value b.matrix a)

theorem valid (x : Bits (k-r)) : value b.matrix (b.output x) = b.target := by
  let z := b.target - value b.matrix (b.place x)
  have d : Disjoint (b.place x) (b.table z) := by
    apply disjoint_left.mpr
    intro i hi hj
    obtain ⟨j,_,rfl⟩ := mem_image.mp hi
    have m : b.atFree j ∈ b.free := (Fast.numbering b.free b.count j).property
    exact (mem_sdiff.mp m).2 ((b.row _).1 hj)
  change (∑ i ∈ b.place x ∪ b.table z, b.matrix i) = _
  rw [sum_union d]
  change value b.matrix (b.place x) + value b.matrix (b.table z) = _
  rw [(b.row _).2]
  exact add_sub_cancel _ _

theorem all {a : Bits k} (ha : value b.matrix a = b.target) : ∃ x, b.output x = a := by
  obtain ⟨x,hx⟩ := b.place_all (a:=a \ b.pivot)
    (fun _ h => mem_sdiff.mpr ⟨mem_univ _,(mem_sdiff.mp h).2⟩)
  have e : a \ b.pivot ∪ a ∩ b.pivot = a := by ext; simp
  have d : Disjoint (a \ b.pivot) (a ∩ b.pivot) :=
    disjoint_left.mpr fun _ h m => (mem_sdiff.mp h).2 (mem_inter.mp m).2
  have l : b.target - value b.matrix (a \ b.pivot) = value b.matrix (a ∩ b.pivot) := by
    apply sub_eq_iff_eq_add.mpr
    rw [add_comm]
    unfold value
    rw [← sum_union d,e]
    exact ha.symm
  refine ⟨x,?_⟩
  simp only [output,hx,l,b.recover inter_subset_right,e]

end Fiber

variable {k r : ℕ}

/-- Only the positions and the table of at most 2^r selectors are reordered. -/
def split (h : r ≤ k) : Bits k ≃ Bits r × Bits (k+1-(r+1)) :=
  ((finSumFinEquiv.trans (finCongr (show r + (k+1-(r+1)) = k by omega))).symm).finsetCongr.trans
    Finset.sumEquiv.toEquiv

theorem split_left (h : r ≤ k) (x : Bits k) (j : Fin r) :
    j ∈ (split h x).1 ↔ (⟨j.val,lt_of_lt_of_le j.isLt h⟩ : Fin k) ∈ x := by
  let e := finSumFinEquiv.trans (finCongr (show r + (k+1-(r+1)) = k by omega))
  change j ∈ (x.map e.symm.toEmbedding).toLeft ↔ _
  rw [mem_toLeft,mem_map_equiv]
  rfl

theorem split_right (h : r ≤ k) (x : Bits k) (j : Fin (k+1-(r+1))) :
    j ∈ (split h x).2 ↔ (⟨r+j.val,by have := j.isLt; omega⟩ : Fin k) ∈ x := by
  let e := finSumFinEquiv.trans (finCongr (show r + (k+1-(r+1)) = k by omega))
  change j ∈ (x.map e.symm.toEmbedding).toRight ↔ _
  rw [mem_toRight,mem_map_equiv]
  rfl

structure Menu (k r : ℕ) where
  choices : Finset (Fiber (k+1) (r+1))
  some : choices.Nonempty
  few : choices.card ≤ 2^r

instance : Fast.Code (Menu k r) where
  put m := Fast.put m.choices
  inj := by
    rintro ⟨a,_,_⟩ ⟨b,_,_⟩ eq
    have : a = b := Fast.Code.inj eq
    subst b
    rfl

namespace Menu

variable (m : Menu k r)

include m in
theorem room : r ≤ k := by
  obtain ⟨b,_⟩ := m.some
  exact Nat.le_of_succ_le_succ b.room

def index (b : m.choices) : Bits r :=
  let j := (Fast.numbering m.choices rfl).symm b
  Fast.orderAll (Bits r) ⟨j.val,by rw [strings]; exact j.isLt.trans_le m.few⟩

def read (s : Bits r) : m.choices :=
  let j := (Fast.orderAll (Bits r)).symm s
  if h : j.val < m.choices.card then Fast.numbering m.choices rfl ⟨j.val,h⟩
  else ⟨_,Fast.picked _ m.some⟩

theorem reads (b : m.choices) : m.read (m.index b) = b := by
  simp [index,read]

def generate (x : Bits k) : Bits (k+1) :=
  let y := split m.room x
  (m.read y.1).val.output y.2

theorem image (a : Bits (k+1)) :
    (∃ x, m.generate x = a) ↔ ∃ b ∈ m.choices, value b.matrix a = b.target := by
  constructor
  · rintro ⟨x,rfl⟩
    let b := m.read (split m.room x).1
    exact ⟨b,b.property,b.val.valid _⟩
  rintro ⟨b,hb,ha⟩
  obtain ⟨x,hx⟩ := b.all ha
  refine ⟨(split m.room).symm (m.index ⟨b,hb⟩,x),?_⟩
  simp only [generate,Equiv.apply_symm_apply,reads]
  exact hx

end Menu

end Knowing.Hash
