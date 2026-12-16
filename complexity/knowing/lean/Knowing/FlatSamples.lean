import Knowing.IndependentLoss

/-! # The guarantee under independent uniform rotations -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {J N G : Type} [Fintype J] [Fintype N] [Fintype G]

private theorem many {A : Type} [Fintype A] {f : A → ℝ} {B : ℝ} (hb : 0 < B)
    (sm : 4 * ∑ a, (f a)^2 ≤ Fintype.card A * B^2) :
    3 * Fintype.card A ≤ 4 * (univ.filter fun a => f a ≤ B).card := by
  have h := sum_le_sum (s:=univ.filter fun a => ¬ f a ≤ B)
    (f := fun _ => B^2) (g := fun a => (f a)^2)
    (fun a ha => pow_le_pow_left₀ hb.le (le_of_not_ge (mem_filter.mp ha).2) 2)
  have u := h.trans (sum_le_sum_of_subset_of_nonneg (filter_subset _ _)
    (fun _ _ _ => sq_nonneg _))
  rw [sum_const,nsmul_eq_mul] at u
  have count := card_filter_add_card_filter_not (s:=univ) (fun a => f a ≤ B)
  rw [card_univ] at count
  have loss : 4 * (univ.filter fun a => ¬ f a ≤ B).card ≤ Fintype.card A := by
    have e : 4 * ((univ.filter fun a => ¬ f a ≤ B).card : ℝ) ≤ Fintype.card A :=
      le_of_mul_le_mul_right (by linarith) (by positivity : 0 < B^2)
    exact_mod_cast e
  omega

/-- The average at any one site is the average over all coordinates,
which can be different for different trials. -/
def rate (x y : N → Bool) : ℝ := (mismatch x y : ℝ) / Fintype.card N

variable [Nonempty N] [Nonempty J] [DecidableEq J]

def Spread (τ : G → Equiv.Perm N) (x y : J → N → Bool) (u : ℕ) (w : J → G) :=
  ∑ i, |(∑ j, miss (x j) (y j) (τ (w j) i)) - ∑ j, rate (x j) (y j)| ≤
    (Fintype.card J : ℝ) * u

theorem spread [Nonempty G] (τ : G → Equiv.Perm N)
    (fair : ∀ i, Function.Bijective (fun g => τ g i))
    (x y : J → N → Bool) {u : ℕ}
    (room : 4 * (Fintype.card N)^2 ≤ Fintype.card J * u^2) :
    3 * Fintype.card (J → G) ≤ 4 * (univ.filter (Spread τ x y u)).card := by
  have pn : 0 < (Fintype.card N : ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  have pj : 0 < (Fintype.card J : ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  have h : 4 * (Fintype.card N : ℝ)^2 ≤ Fintype.card J * (u:ℝ)^2 := by exact_mod_cast room
  have pu : 0 < u := by
    by_contra! e
    rw [Nat.eq_zero_of_le_zero e] at h
    simp at h
    nlinarith
  let f (j : J) (i : N) (g : G) := miss (x j) (y j) (τ g i) - rate (x j) (y j)
  have mean (j i) : ∑ g, f j i g = 0 := by
    let e := Equiv.ofBijective _ (fair i)
    have s : ∑ g, miss (x j) (y j) (τ g i) = (mismatch (x j) (y j) : ℝ) :=
      (e.sum_comp (miss _ _)).trans (sum_miss _ _)
    unfold f
    rw [sum_sub_distrib, s,sum_const,card_univ,nsmul_eq_mul,Fintype.card_congr e,rate,
      mul_div_cancel₀ _ pn.ne',sub_self]
  have small (j i g) : (f j i g)^2 ≤ 1 := by
    have lo : 0 ≤ rate (x j) (y j) := by unfold rate; positivity
    have hi : rate (x j) (y j) ≤ 1 := by
      rw [rate,div_le_iff₀ pn,one_mul]
      exact_mod_cast (card_filter_le _ _).trans (card_univ (α:=N)).le
    unfold f miss
    split <;> nlinarith
  have total := deviations f mean small
  unfold Spread
  apply many (by positivity)
  simp only [f,sum_sub_distrib] at total
  refine (mul_le_mul_of_nonneg_left total (by norm_num : (0:ℝ) ≤ 4)).trans ?_
  have scale := mul_le_mul_of_nonneg_right h
    (by positivity : 0 ≤ (Fintype.card J : ℝ) * Fintype.card (J → G))
  linarith

end Knowing.Routing
