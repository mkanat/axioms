import Knowing.Normalize

/-! # Sets with a single binary representation -/

noncomputable section
open Computability
namespace Knowing.Fast
open Blocks Finset

variable {A : Type} [Code A]

instance {p : A → Prop} : Code (Subtype p) :=
  ⟨fun a => put a.val,fun _ _ h => Subtype.ext (Code.inj h)⟩

def ordered (s : Finset A) :=
  letI := LinearOrder.lift' (put : A → Word) Code.inj
  s.sort

@[simp] theorem length_ordered (s : Finset A) : (ordered s).length = s.card := by
  unfold ordered
  exact length_sort _

@[simp] theorem mem_ordered {s : Finset A} {a : A} : a ∈ ordered s ↔ a ∈ s := by
  unfold ordered
  exact mem_sort _

theorem ordered_nodup (s : Finset A) : (ordered s).Nodup := by
  unfold ordered
  exact sort_nodup _ _

theorem sorted_codes (s : Finset A) : ((ordered s).map put).SortedLT := by
  let := LinearOrder.lift' (put : A → Word) Code.inj
  rw [List.sortedLT_iff_pairwise,List.pairwise_map]
  exact s.sortedLT_sort.pairwise

instance : Code (Finset A) where
  put s := pack (ordered s)
  inj := by
    intro x y h
    have eq : ordered x = ordered y := packed_inj h
    ext a
    rw [← mem_ordered,← mem_ordered,eq]

theorem set_length {s : Finset A} {m : ℕ} (h : ∀ a ∈ s, (put a).length ≤ m) :
    (put s).length ≤ s.card*(2*m+2) := by
  rw [← length_ordered]
  exact pack_le _ _ fun a ha => h a (mem_ordered.mp ha)

theorem key_le {s : Finset A} {a : A} (h : a ∈ s) : (put a).length ≤ (put s).length :=
  cell_le (ordered s) (mem_ordered.mpr h)

theorem pair_length {B : Type} [Code B] (a : A) (b : B) :
    (put (a,b)).length = 6*(put a).length + 3*(put b).length + 1 := by
  exact BitstringEncoding.length_bitEncode_prod_bitstring _ _

theorem code_sort (s : Finset A) (l : List A) (same : ∀ a, a ∈ l ↔ a ∈ s) :
    pack ((l.map put).toFinset.sort) = put s := by
  have eq : (l.map put).toFinset = ((ordered s).map put).toFinset := by
    ext
    simp [same]
  rw [eq]
  have sorted := sorted_codes s
  rw [(List.toFinset_sort _ sorted.nodup).mpr sorted.sortedLE.pairwise]
  change encodeBitChunks (((ordered s).map put).map id) = encodeBitChunks ((ordered s).map put)
  rw [List.map_id]

variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)]
  {s u : ∀ i, Finset (T i)} {a : ∀ i, T i}

theorem E.ordered (h : E e s) : Rows e (fun i => Fast.ordered (s i)) := h

theorem E.card (h : E e s) : E e (fun i => (s i).card) :=
  h.ordered.size.congr fun _ => length_ordered _

theorem E.mem (h : E e s) (ha : E e a) : Test e (fun i => a i ∈ s i) :=
  (h.ordered.mem ha).iff fun _ => mem_ordered

theorem fromRows {l : ∀ i, List (T i)} (h : Rows e l)
    (same : ∀ i a, a ∈ l i ↔ a ∈ s i) : E e s := by
  have a := normalize (h.map (f:=fun _ => put) h.entry.write)
  exact a.write.transport fun i => code_sort _ _ (same i)

theorem Rows.set [∀ i, DecidableEq (T i)] {l : ∀ i, List (T i)} (h : Rows e l) :
    E e (fun i => (l i).toFinset) :=
  fromRows h fun _ _ => List.mem_toFinset.symm

theorem empty : E e (fun i => (∅ : Finset (T i))) :=
  fromRows nil (by simp)

theorem E.one (h : E e a) : E e (fun i => ({a i} : Finset (T i))) :=
  fromRows h.singleton (by simp)

theorem E.union [∀ i, DecidableEq (T i)] (h : E e s) (g : E e u) :
    E e (fun i => s i ∪ u i) :=
  fromRows (h.ordered.append g.ordered) (by simp)

theorem E.insert [∀ i, DecidableEq (T i)] (h : E e s) (ha : E e a) :
    E e (fun i => Insert.insert (a i) (s i)) :=
  fromRows (ha.singleton.append h.ordered) (by simp)

theorem E.nonempty (h : E e s) : Test e (fun i => (s i).Nonempty) :=
  ((fixed 0).lt h.card).iff (fun _ => card_pos)

theorem E.choose (h : E e s) (pos : ∀ i, (s i).Nonempty) :
    ∃ a, E e a ∧ ∀ i, a i ∈ s i := by
  obtain ⟨x,hx,a⟩ := h.ordered.selected (fun i => by
    obtain ⟨y,hy⟩ := pos i
    exact List.ne_nil_of_mem (mem_ordered.mpr hy))
  exact ⟨x,hx,fun i => mem_ordered.mp (a i)⟩

end Knowing.Fast
