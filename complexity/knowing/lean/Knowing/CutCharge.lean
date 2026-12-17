import Knowing.CutProgram

/-! # Number of successive restrictions of a simulated transcript -/

noncomputable section
namespace Knowing.Comparison
open Finset
open scoped Classical

namespace Program

variable {A : Type} {U K Y : Finset A} {r s n : ℕ} {tail : Finset A → Program A}
  {ps : List ℕ} {P : Program A}

theorem charge (future : ∀ V K Y, (tail V).steps r K Y)
    (now : (tail (U ∩ Y)).steps s K Y) (bound : (U \ K).card*(r+1)+s ≤ n) :
    (ask U tail).steps n K Y := by
  induction n generalizing K Y s with
  | zero =>
    have z : s = 0 := by omega
    subst s
    have zc : (U \ K).card = 0 := by
      have : (U \ K).card ≤ (U \ K).card*(r+1) := Nat.le_mul_of_pos_right _ (by omega)
      omega
    rw [steps,path]
    exact union_subset (sdiff_eq_empty_iff_subset.mp (card_eq_zero.mp zc)) now
  | succ n ih =>
    intro a ha b
    rw [path] at ha
    obtain ⟨h,hK⟩ := mem_sdiff.mp ha
    have erase : U \ insert a K = (U \ K).erase a := by
      ext i
      simp
      tauto
    by_cases mem : a ∈ U
    · apply ih (future ..)
      have yes := mem_sdiff.mpr ⟨mem,hK⟩
      have count : (U \ K).card = ((U \ K).erase a).card + 1 := by
        symm
        exact card_erase_add_one yes
      rw [count,Nat.add_mul,one_mul] at bound
      rw [erase]
      omega
    have tmem := (mem_union.mp h).resolve_left mem
    have eq : U ∩ put a b Y = U ∩ Y := by
      ext i
      by_cases e : i = a
      · simp [e,mem]
      cases b <;> simp [put,e]
    cases s with
    | zero => exact False.elim (hK (now tmem))
    | succ s =>
      apply ih (s:=s)
      · rw [eq]
        exact now a (mem_sdiff.mpr ⟨tmem,hK⟩) b
      rw [erase,erase_eq_of_notMem (fun h => mem (mem_sdiff.mp h).1)]
      omega

theorem fits.steps_bound (ok : P.fits ps) (K Y : Finset A) : P.steps (score ps) K Y := by
  induction P generalizing ps K Y with
  | stop b =>
    cases ps with
    | nil => exact empty_subset _
    | cons => contradiction
  | ask U tail ih =>
    cases ps with
    | nil => contradiction
    | cons p ps =>
      have all (V K Y) := ih V (ok.2 V) K Y
      apply charge all (all ..)
      rw [score]
      exact Nat.add_le_add_right (Nat.mul_le_mul_right _
        ((card_le_card sdiff_subset).trans ok.1)) _

end Program

end Knowing.Comparison
