import Knowing.GuardMultiplicity
import Mathlib.Order.Preorder.Finite

/-! # Sorting the ordinary tags makes the profiles injective -/

noncomputable section
namespace Knowing.GuardProfile
open Finset
open scoped Classical

namespace View
variable {X B I Z : Type} [Fintype X] [LinearOrder X] [Fintype I]
    {k d : ℕ} {A : Z → PairView X B I} {S : Finset Z}

/-- Only the first of the two guard orders needs to be sorted. -/
theorem Family.injective (good : Family A S k d) (rank : Finset I → ℕ)
    (sorted : ∀ z ∈ S, StrictMono (fun x => rank ((A z false).tag (.inl x))))
    {u v : Z} (hu : u ∈ S) (hv : v ∈ S)
    (equal : ∀ m L, (A u m).profile k L ↔ (A v m).profile k L) : u = v := by
  obtain ⟨π,hπ⟩ := both (good.rigidD _ hu) (good.common _ hu) (good.common _ hv)
    (good.read _ hu) (good.read _ hv) (good.fix _ hu _ hv) (good.inj _ hv) equal
  have strict : StrictMono π := by
    intro x y lt
    have h := sorted u hu lt
    dsimp only at h
    rw [(hπ false).1 (.inl x),(hπ false).1 (.inl y)] at h
    exact (sorted v hv).lt_iff_lt.mp h
  have eq : π = Equiv.refl X := Equiv.ext fun _ => strict.apply_eq
  rw [eq] at hπ
  apply good.distinct hu hv
  funext m
  have self : renamed (A v m) (A v m) (Equiv.refl X) := by
    have same (z : X ⊕ B) : Sum.map (Equiv.refl X) id z = z := by cases z <;> rfl
    exact ⟨by simp only [same,implies_true],by simp only [same,iff_self,implies_true]⟩
  exact same_left (good.read _ hu m) (good.read _ hv m) (hπ m) self

end View

end Knowing.GuardProfile
