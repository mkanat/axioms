import Knowing.MarkSlots

/-! # Naming each positive event by a point that reaches it -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {I U : Type} [Fintype I] [DecidableEq U]

def seen (f : I → Option U) := univ.biUnion fun i => (f i).toFinset

theorem seen_iff {f : I → Option U} {u : U} : u ∈ seen f ↔ ∃ i, f i = some u := by
  simp [seen]

abbrev Point (f : I → Option U) := ↥(seen f)

def owner (f : I → Option U) (v : Point f) : I :=
  Classical.choose (seen_iff.mp v.property)

theorem owns {f : I → Option U} (v : Point f) : f (owner f v) = some v.val :=
  Classical.choose_spec (seen_iff.mp v.property)

theorem faithful (f : I → Option U) : Function.Injective (owner f) := by
  intro u v e
  exact Subtype.ext (Option.some.inj ((owns u).symm.trans ((congrArg f e).trans (owns v))))

theorem positive_load {f : I → Option U} (v : Point f) : 0 < load f v.val :=
  card_pos.mpr ⟨owner f v,mem_filter.mpr ⟨mem_univ _,owns v⟩⟩

theorem load_bound (f : I → Option U) : ∑ v : Point f, load f v.val ≤ Fintype.card I := by
  let P := fun v : Point f => univ.filter fun i => f i = some v.val
  have disjoint : Set.PairwiseDisjoint ↑(univ : Finset (Point f)) P := by
    intro u _ v _ diff
    apply disjoint_left.mpr
    intro i l r
    exact diff (Subtype.ext (Option.some.inj ((mem_filter.mp l).2.symm.trans (mem_filter.mp r).2)))
  have bound := card_le_univ (univ.biUnion P)
  rwa [card_biUnion disjoint] at bound

variable {N c : ℕ}
abbrev Field (c N : ℕ) := Fin c × Fin N × Bool
abbrev Row (I : Type) [Fintype I] (c : ℕ) := I → Option (Field c (Fintype.card I))

def occupied (v : Option (Field c N)) := v.elim 0 fun _ => 1
def amount (v : Option (Field c N)) := v.elim 0 fun u => u.2.1.val+1

def Allowed (r : Row I c) (b : ℕ) :=
  (∑ i, occupied (r i)) ≤ b ∧ (∑ i, amount (r i)) ≤ Fintype.card I

variable {f : I → Option U} {d : Point f → Field c (Fintype.card I)}

def install {f : I → Option U} (d : Point f → Field c (Fintype.card I)) (i : I) :=
  if p : ∃ v, owner f v = i then some (d (Classical.choose p)) else none

theorem install_at (v : Point f) : install d (owner f v) = some (d v) := by
  have h : ∃ w, owner f w = owner f v := ⟨v,rfl⟩
  rw [install,dite_eq_left h,faithful f (Classical.choose_spec h)]

theorem installed {i : I} {u : Field c (Fintype.card I)} (h : install d i = some u) :
    ∃ v, owner f v = i ∧ d v = u := by
  unfold install at h
  split at h
  · next yes => exact ⟨_,Classical.choose_spec yes,Option.some.inj h⟩
  contradiction

theorem totals (d : Point f → Field c (Fintype.card I))
    (g : Option (Field c (Fintype.card I)) → ℕ) (z : g none = 0) :
    (∑ i, g (install d i)) = ∑ v : Point f, g (some (d v)) := by
  rw [← sum_subset (subset_univ (univ.image (owner f))) (fun i _ miss => by
    have h : ¬∃ v, owner f v = i := by simpa using miss
    rw [install,dite_eq_right h,z])]
  rw [sum_image (faithful f).injOn]
  exact sum_congr rfl fun i _ => by rw [install_at]

theorem fits {b : ℕ} (few : (seen f).card ≤ b)
    (weight : ∀ v, (d v).2.1.val+1 = load f v.val) : Allowed (install d) b := by
  constructor
  · rw [totals d occupied rfl]
    simpa [occupied] using few
  rw [totals d amount rfl]
  exact (sum_le_sum fun v _ => (weight v).le).trans (load_bound f)

end Knowing.Capacity
