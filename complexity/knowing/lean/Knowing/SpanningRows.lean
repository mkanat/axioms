import Knowing.FreshProbes

/-! # At most as many guard vertices as old columns are required -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open GraphCode.Parity
variable {V I : Type} [Fintype I]

def controls (U : V → I → F) (S B : Finset V) : Prop :=
  ∀ c, (∀ v ∈ B, predict U c v = 0) → ∀ v ∈ S, predict U c v = 0

theorem essential {U : V → I → F} {S B : Finset V}
    (spans : controls U S B) (minimal : ∀ v ∈ B, ¬controls U S (B.erase v))
    (v : B) :
    ∃ c : I → F, ∀ w : B, predict U c w = if v = w then 1 else 0 := by
  have h := minimal v v.property
  unfold controls at h
  push Not at h
  obtain ⟨c,zero,x,mem,nz⟩ := h
  have one : predict U c v = 1 := by
    apply (show ∀ a : F, a ≠ 0 → a = 1 by decide)
    intro bad
    apply nz
    apply spans c _ x mem
    intro y hy
    by_cases eq : y=v.val
    · rw [eq,bad]
    exact zero _ (mem_erase.mpr ⟨eq,hy⟩)
  refine ⟨c,fun w => ?_⟩
  split
  next eq => rw [←eq,one]
  next different =>
    exact zero _ (mem_erase.mpr ⟨fun e => different (Subtype.ext e.symm),w.property⟩)

theorem small_control (U : V → I → F) (S : Finset V) :
    ∃ B ⊆ S, controls U S B ∧ B.card ≤ Fintype.card I := by
  let C := S.powerset.filter (controls U S)
  have mem : S ∈ C := mem_filter.mpr ⟨mem_powerset.mpr Subset.rfl,fun _ h => h⟩
  obtain ⟨B,inC,least⟩ := C.exists_min_image Finset.card ⟨_,mem⟩
  obtain ⟨sub,spans⟩ := mem_filter.mp inC
  have sub' := mem_powerset.mp sub
  have minimal (v : V) (hv : v ∈ B) : ¬controls U S (B.erase v) := by
    intro ok
    have t := least (B.erase v) (mem_filter.mpr
      ⟨mem_powerset.mpr ((erase_subset v B).trans sub'),ok⟩)
    exact (card_erase_lt_of_mem hv).not_ge t
  choose col unitVec using essential spans minimal
  let read : (I → F) → B → F := fun c w => predict U c w
  have onto : Function.Surjective read := by
    intro f
    refine ⟨fun i => ∑ v : B, f v * col v i,?_⟩
    ext w
    change (∑ i, (∑ v : B, f v * col v i) * U w i) = f w
    simp only [sum_mul]
    rw [sum_comm]
    simp only [mul_assoc,← mul_sum]
    change (∑ v : B, f v * predict U (col v) w) = f w
    simp [unitVec]
  refine ⟨B,sub',spans,(Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp ?_⟩
  simpa [F,ZMod.card] using Fintype.card_le_of_surjective read onto

end Knowing.Unnamed
