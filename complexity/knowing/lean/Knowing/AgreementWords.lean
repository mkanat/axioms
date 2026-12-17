import Knowing.RareDraws
import Knowing.BankQuery

/-! # A code with many coordinates separating each triple -/

noncomputable section
namespace Knowing.CircuitBanks
open Finset Knowing.CliqueBits
open scoped Classical

open Knowing.PublicFilter Knowing.Advice

variable {X I S : Type} [Fintype I] {u : ℕ}

def agree (c : X → I → S) (x y : X) := univ.filter (fun i => c x i = c y i)

def far (c : X → I → S) (n : ℕ) := ∀ x y, x ≠ y → (agree c x y).card < n

theorem far_separates {c : X → I → S} (len : Fintype.card I = 64*u)
    (ok : far c (16*u)) : separating c (4*u) := by
  intro x y z xy xz yz
  let A := agree c x y ∪ agree c x z ∪ agree c y z
  let B := univ.filter (fun i => distinct (c x i) (c y i) (c z i))
  have all : A ∪ B = univ := by
    ext i
    simp only [A,B,agree,mem_union,mem_filter,mem_univ,true_and,iff_true]
    unfold distinct
    tauto
  have width : A.card ≤ (agree c x y).card + (agree c x z).card + (agree c y z).card :=
    (card_union_le _ _).trans (Nat.add_le_add_right (card_union_le _ _) _)
  have size : Fintype.card I ≤ A.card+B.card := by
    simpa [all] using card_union_le A B
  have a := ok x y xy
  have b := ok x z xz
  have d := ok y z yz
  change _ < B.card
  omega

variable {Ω : Type} [Fintype Ω]
    (code : Ω → X → S) (low : ∀ x y, x ≠ y →
      32*count (fun w => code w x = code w y) ≤ Fintype.card Ω)

include low in
theorem unlikely {x y : X} (ne : x ≠ y) (u : ℕ) :
    2^(16*u) * (atLeast (fun w => code w x = code w y) (Fin (64*u)) (16*u)).card ≤
      Fintype.card (Fin (64*u) → Ω) := by
  have h := rare _ (low _ _ ne) (16*u) (Fin (64*u))
  rw [Fintype.card_fin] at h
  have e : (32:ℕ)^(16*u) = 2^(64*u)*2^(16*u) := by
    rw [← pow_add,show 64*u+16*u = 5*(16*u) by omega,pow_mul 2 5]
    rfl
  rw [e,mul_assoc] at h
  apply Nat.le_of_mul_le_mul_left _ (by positivity : 0 < 2^(64*u))
  exact h

include low in
theorem exists_far [Fintype X] [Nonempty Ω] (size : Fintype.card X ≤ 2^u)
    (pos : 0 < u) :
    ∃ w : Fin (64*u) → Ω, far (fun x i => code (w i) x) (16*u) := by
  let bad := fun p : X × X => atLeast (fun w => code w p.1 = code w p.2)
    (Fin (64*u)) (16*u)
  let D := (univ : Finset X).offDiag
  have card : D.card < 2^(16*u) := by
    have sub : D ⊆ (univ : Finset (X × X)) := subset_univ _
    have b := card_le_card sub
    rw [card_univ,Fintype.card_prod] at b
    refine lt_of_le_of_lt (b.trans (Nat.mul_le_mul size size)) ?_
    rw [← pow_add]
    exact Nat.pow_lt_pow_right (by decide) (by omega)
  have lt : 2^(16*u) * (D.biUnion bad).card <
      2^(16*u) * Fintype.card (Fin (64*u) → Ω) := by
    refine lt_of_le_of_lt (Nat.mul_le_mul_left _ card_biUnion_le) ?_
    rw [mul_sum]
    refine lt_of_le_of_lt (sum_le_sum (fun p hp => unlikely code low
      (mem_offDiag.mp hp).2.2 u)) ?_
    rw [sum_const,Nat.nsmul_eq_mul]
    exact Nat.mul_lt_mul_of_pos_right card Fintype.card_pos
  have diff : (D.biUnion bad) ≠ univ := fun e => by rw [e,card_univ] at lt; omega
  have missed : ∃ w, w ∉ D.biUnion bad := by
    by_contra! full
    exact diff (eq_univ_iff_forall.mpr full)
  obtain ⟨w,hw⟩ := missed
  refine ⟨w,fun x y ne => ?_⟩
  by_contra! h
  exact hw (mem_biUnion.mpr ⟨(x,y),mem_offDiag.mpr ⟨mem_univ _,mem_univ _,ne⟩,
    mem_filter.mpr ⟨mem_univ _,h⟩⟩)


theorem match_rate {G : Type} [AddCommGroup G] [Fintype G] {J : Type}
    [Fintype J] [DecidableEq J] {x y : Finset J} (ne : x ≠ y) :
    Fintype.card G * count (fun w : Draw J G => affine x w = affine y w) =
      Fintype.card (Draw J G) := by
  let sub := fun w : Draw J G => affine x w - affine y w
  have onto : Function.Surjective sub := by
    intro t
    obtain ⟨w,eq⟩ := onto_pair ne (t,(0:G))
    exact ⟨w,show affine x w-affine y w = t by
      rw [show affine x w = t from congrArg Prod.fst eq,
        show affine y w = 0 from congrArg Prod.snd eq, sub_zero]⟩
  have add : ∀ a b, sub (a+b)=sub a+sub b := by
    intro a b
    dsimp [sub]
    rw [affine_add,affine_add]
    abel
  rw [← uniform sub onto add]
  congr 1
  rw [count_card]
  apply congrArg Finset.card
  ext w
  simp [sub,sub_eq_zero]

theorem affine_code (u : ℕ) (pos : 0 < u) :
    ∃ w : Fin (64*u) → Draw (Fin u) Symbol,
      separating (fun x i => affine (x : Finset (Fin u)) (w i)) (4*u) := by
  have low (x y : Finset (Fin u)) (ne : x ≠ y) :
      32 * count (fun w : Draw (Fin u) Symbol => affine x w = affine y w)
        ≤ Fintype.card (Draw (Fin u) Symbol) := by
    have e : Fintype.card Symbol = 32 := by simp [Symbol]
    rw [← e]
    exact (match_rate ne).le
  obtain ⟨w,hw⟩ := exists_far (fun w x => affine x w) low
    (show Fintype.card (Finset (Fin u)) ≤ 2^u by simp) pos
  exact ⟨w,far_separates (Fintype.card_fin _) hw⟩

end Knowing.CircuitBanks
