import Knowing.AlignViews
import Mathlib.Data.Fintype.Perm

/-! # A common profile has at most one table per permutation -/

noncomputable section
namespace Knowing.GuardProfile
open Finset
open scoped Classical

namespace View
variable {X B I Z : Type} [Fintype I] {k d : ℕ}
abbrev PairView (X B I : Type) := Bool → View (X ⊕ B) I

theorem edges_of_iff {a b : View X I} (l : a.Clean k d) (r : b.Clean k d)
    (both' : ∀ x y, a.adjacent x y ↔ b.adjacent x y) : a.edges = b.edges := by
  ext e
  constructor
  · intro he
    obtain ⟨x,y,ne,rfl⟩ := card_eq_two.mp (l.pairs _ he)
    exact ((both' x y).mp ⟨ne,he⟩).2
  intro he
  obtain ⟨x,y,ne,rfl⟩ := card_eq_two.mp (r.pairs _ he)
  exact ((both' x y).mpr ⟨ne,he⟩).2

theorem same_left {a b c : View (X ⊕ B) I} {π : Equiv.Perm X}
    (l : a.Clean k d) (r : b.Clean k d) (ua : renamed a c π) (ub : renamed b c π) :
    a = b := by
  have tags : a.tag = b.tag := funext fun x => (ua.1 x).trans (ub.1 x).symm
  have both' (x y) : a.adjacent x y ↔ b.adjacent x y :=
    (ua.2 x y).trans (ub.2 x y).symm
  have edges := edges_of_iff l r both'
  cases a
  cases b
  simp only at tags edges
  congr

structure Family (A : Z → PairView X B I) (S : Finset Z) (k d : ℕ) : Prop where
  distinct : Set.InjOn A ↑S
  rigidD : ∀ w ∈ S, (A w false).rigid
  common : ∀ w ∈ S, agreesOnLeft (A w false) (A w true)
  read : ∀ w ∈ S, ∀ m, (A w m).Clean k d
  fix : ∀ w ∈ S, ∀ v ∈ S, ∀ m t, (A w m).tag (.inr t) = (A v m).tag (.inr t)
  inj : ∀ w ∈ S, ∀ m, Function.Injective (A w m).tag

variable [Fintype X] {A : Z → PairView X B I} {S : Finset Z}

theorem Family.multiplicity (good : Family A S k d) (W : Finset Z) (sub : W ⊆ S)
    (equal : ∀ u ∈ W, ∀ v ∈ W, ∀ m L, (A u m).profile k L ↔ (A v m).profile k L) :
    W.card ≤ (Fintype.card X).factorial := by
  rcases W.eq_empty_or_nonempty with rfl|live
  · simp
  obtain ⟨v,hv⟩ := live
  have base := sub hv
  have ex (u) (hu : u ∈ W) : ∃ π : Equiv.Perm X, ∀ m, renamed (A u m) (A v m) π :=
    both (good.rigidD _ (sub hu)) (good.common _ (sub hu)) (good.common _ base)
      (good.read _ (sub hu)) (good.read _ base) (good.fix _ (sub hu) _ base)
      (good.inj _ base) (equal _ hu _ hv)
  choose! f hf using ex
  rw [← Fintype.card_perm]
  refine le_trans (card_le_card_of_injOn f (fun _ _ => mem_univ _) ?_) card_univ.le
  intro i hi j hj eq
  apply good.distinct (sub hi) (sub hj)
  funext m
  exact same_left (good.read _ (sub hi) m) (good.read _ (sub hj) m) (hf _ hi m)
    (eq.symm ▸ hf j hj m)

theorem Family.count {Y : Type} [DecidableEq Y] (good : Family A S k d) (f : Z → Y)
    (equal : ∀ u ∈ S, ∀ v ∈ S, f u = f v →
      ∀ m L, (A u m).profile k L ↔ (A v m).profile k L) :
    S.card ≤ (S.image f).card * (Fintype.card X).factorial := by
  have bound : ∀ y ∈ S.image f, (S.filter (fun z => f z = y)).card ≤ (Fintype.card X).factorial := by
    intro y _
    apply good.multiplicity _ (filter_subset _ _)
    exact fun _ hu _ hv => equal _ (mem_filter.mp hu).1 _ (mem_filter.mp hv).1
      ((mem_filter.mp hu).2.trans (mem_filter.mp hv).2.symm)
  rw [card_eq_sum_card_fiberwise (f:=f) (t:=S.image f) (fun _ h => mem_image_of_mem f h)]
  exact (sum_le_sum bound).trans (by simp)

end View

end Knowing.GuardProfile
