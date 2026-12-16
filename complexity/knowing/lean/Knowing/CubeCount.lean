import Knowing.CubeEdges
import Mathlib.Algebra.BigOperators.Fin

/-! # A constant fraction of all pairs belongs to the induced matchings -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

open Fintype Module

variable {t : ℕ}

theorem colors (t : ℕ) : card (Color t) = 2^t := by simp [Color,ZMod.card]

theorem points (t : ℕ) : card (Point t) = (2^t)^t := by
  unfold Point
  rw [card_fun,colors,Fintype.card_fin]

theorem count_directions (t : ℕ) :
    card (Directions t) = ∏ i ∈ range t, (2^t - 2^i : ℕ) := by
  have rank : finrank (ZMod 2) (Color t) = t := by
    unfold Color
    rw [finrank_fintype_fun_eq_card,Fintype.card_fin]
  rw [← Nat.card_eq_fintype_card,card_linearIndependent (K:=ZMod 2) (V:=Color t) rank.ge,
    rank,ZMod.card]
  exact Fin.prod_univ_eq_prod_range (fun i => 2^t - 2^i : ℕ → ℕ) _

private theorem many (p j : ℕ) (le : 2^j ≤ p) :
    p * p^j ≤ p*(∏ i ∈ range j, (p - 2^i)) + 2^j*p^j := by
  induction j with
  | zero => simp
  | succ j ih =>
    have u := (Nat.pow_le_pow_right (by decide : 0 < 2) (Nat.le_succ j)).trans le
    have cap : ∏ i ∈ range j, (p - 2^i) ≤ p^j := by
      simpa using prod_le_prod (s:=range j) (g:=fun _ => p)
        (fun i _ => Nat.sub_le p (2^i))
    have a := Nat.mul_le_mul_right p (ih u)
    have b := Nat.mul_le_mul_left (p*2^j) cap
    have f := congrArg (fun x => p * (∏ i ∈ range j, (p - 2^i)) * x) (Nat.sub_add_cancel u)
    rw [prod_range_succ,pow_succ,pow_succ]
    linarith only [a,b,f]

theorem dense (t : ℕ) : card (Point t) ≤ 4 * card (Directions t) := by
  rw [points,count_directions]
  cases t with
  | zero => norm_num
  | succ j =>
    have eq : 2^(j+1) = 2^j + 2^j := by rw [pow_succ,mul_two]
    let p : ℕ := 2^(j+1)
    have half : p = 2^j + 2^j := eq
    have p2 : p - 2^j = 2^j := by rw [half, Nat.add_sub_cancel]
    have m := many p j (by rw [half]; exact Nat.le_add_right ..)
    change p^(j+1) ≤ 4 * ∏ i ∈ range (j+1), (p - 2^i)
    rw [prod_range_succ,p2,pow_succ]
    rw [half] at m ⊢
    linarith

theorem roots (t : ℕ) : card (Point t) ≤ card (Roots t) * 2^t := by
  let d : Directions t := ⟨_,(Pi.basisFun (ZMod 2) (Fin t)).linearIndependent⟩
  let f (x : Point t) : Roots t × Color t :=
    (⟨x - part d (tone x),by
      rw [show tone (x - part d (tone x)) = tone x - tone (part d (tone x)) by
        simp [tone,sum_sub_distrib],tone_part,sub_self]⟩,tone x)
  have inj : Function.Injective f := by
    intro a b h
    have eq : tone a = tone b := congrArg Prod.snd h
    have cut : a - part d (tone a) = b - part d (tone b) :=
      congrArg (fun x => x.1.val) h
    rw [eq] at cut
    exact sub_left_inj.mp cut
  simpa [card_prod,colors] using card_le_of_injective f inj

theorem density (t : ℕ) :
    card (Point t) ^ 2 ≤ 4 * card (Tile t) * 2^t := by
  have h := Nat.mul_le_mul (dense t) (roots t)
  unfold Tile
  rw [card_prod,sq]
  exact h.trans_eq (by ring)

theorem tile_limit (t : ℕ) : card (Tile t) ≤ card (Point t)^2 := by
  unfold Tile
  rw [card_prod,sq]
  exact Nat.mul_le_mul (Fintype.card_subtype_le _) (Fintype.card_subtype_le _)

end Knowing.Packing
