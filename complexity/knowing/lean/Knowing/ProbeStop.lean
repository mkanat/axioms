import Knowing.RankHistories

/-! # If no class indicator raises the rank, there are exactly as many classes as columns -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open GraphCode.Parity

variable {C I : Type} [Fintype C] [Fintype I]

def indicator (x : C) : C → F := fun y => if x=y then 1 else 0

theorem indicator_limit (R : C → I → F)
    (stop : ∀ x, ∃ c, predict R c = indicator x) :
    Fintype.card C ≤ Fintype.card I := by
  obtain ⟨B,_,h,small⟩ := small_control R univ
  have all : B = univ := by
    apply eq_univ_of_forall
    intro x
    by_contra absent
    obtain ⟨c,p⟩ := stop x
    have z : ∀ v ∈ B, predict R c v = 0 := by
      intro v hv
      have ne : x ≠ v := fun e => absent (e.symm ▸ hv)
      simp [p,indicator,ne]
    have bad := h c z x (mem_univ _)
    simp [p,indicator] at bad
  rwa [all,card_univ] at small

theorem terminal (R : C → I → F) (full : Function.Injective (predict R))
    (stop : ∀ x, ∃ c, predict R c = indicator x) :
    Fintype.card C = Fintype.card I := by
  apply le_antisymm (indicator_limit R stop)
  apply (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp
  simpa [F,ZMod.card] using Fintype.card_le_of_injective (predict R) full

theorem usable_indicator (R : C → I → F) (large : Fintype.card I < Fintype.card C) :
    ∃ x : C, ∀ c, predict R c ≠ indicator x := by
  by_contra! bad
  exact large.not_ge (indicator_limit R bad)

omit [Fintype C] in
theorem raises {R : C → I → F} (full : ∀ c, predict R c = 0 → c = 0)
    (x : C → F) (fresh : ∀ c, predict R c ≠ x) :
    ∀ c, predict (extend R x) c = 0 → c = 0 := by
  intro c z
  have zero : c none = 0 := by
    by_contra bad
    have one : c none = 1 :=
      (show ∀ a : F, a ≠ 0 → a = 1 by decide) _ bad
    apply fresh (fun i => c (some i))
    ext v
    have h := congrFun z v
    rw [predict_next,one,one_mul,Pi.zero_apply,neutral] at h
    exact h.symm
  have small : (fun i => c (some i)) = 0 := full _ (by
    funext v
    simpa only [predict_next,zero,zero_mul,zero_add] using congrFun z v)
  ext i
  cases i
  · exact zero
  exact congrFun small _

end Knowing.Unnamed
