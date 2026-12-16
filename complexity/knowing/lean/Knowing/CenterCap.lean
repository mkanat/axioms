import Knowing.FlatMatch

/-! # Bounding the number of possible answers even if individual trials can lie -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {J N : Type} [Fintype J] [Fintype N] {σ : Equiv.Perm N}
    {a : J → Equiv.Perm N} {V : Test N} {k u : ℕ} {γ : ℝ}

def Centered (w : J → N → Bool) (y : N → Bool) (γ : ℝ) (u : ℕ) :=
  ∃ c : ℝ, c ≤ γ * Fintype.card J ∧
    ∑ i, |losses w y i - c| ≤ (Fintype.card J : ℝ) * u

omit [Fintype N] in
private theorem coordinate (w : J → N → Bool) (x y : N → Bool) (i : N)
    {a b : ℝ} (ha : a ≤ γ * Fintype.card J) (hb : b ≤ γ * Fintype.card J) :
    miss x y i * (1-2*γ) * Fintype.card J ≤
      |losses w x i - a| + |losses w y i - b| := by
  by_cases e : x i = y i
  · rw [show miss x y i = 0 from ite_eq_left e,zero_mul,zero_mul]
    positivity
  have inv := same_or_opposite w x y i b
  rw [show miss x y i = 1 from ite_eq_right e] at inv ⊢
  linarith [le_abs_self (losses w x i - a)]

/-- No assumption on the number of honest runs or on their errors. -/
theorem centers_close [Nonempty J] {w : J → N → Bool} {x y : N → Bool}
    (hx : Centered w x γ u) (hy : Centered w y γ u) :
    (mismatch x y : ℝ) * (1-2*γ) ≤ 2*u := by
  obtain ⟨a,ha,sa⟩ := hx
  obtain ⟨b,hb,sb⟩ := hy
  have h := sum_le_sum (s:=univ) fun i _ => coordinate w x y i ha hb
  rw [← sum_mul,← sum_mul,sum_miss,sum_add_distrib] at h
  exact le_of_mul_le_mul_right (by linarith)
    (Nat.cast_pos.mpr Fintype.card_pos : 0 < (Fintype.card J : ℝ))

def capped (V : Test N) (σ : Equiv.Perm N) (a : J → Equiv.Perm N)
    (b : J → N → Bool) (γ : ℝ) (u : ℕ) : Test N :=
  fun x y => ∃ w : J → N → Bool, Centered w y γ u ∧
    ∀ j, V (run (a j) (b j) x) (run (a j) (move σ (b j)) (w j))

theorem centered_yes [Nonempty N] (X Y : J → N → Bool) (z : N → Bool)
    (c : Compatible σ a) (ok : ∀ j, V (X j) (Y j))
    (close : ∀ j, rate (move σ (X j)) (Y j) ≤ γ)
    (balance : ∑ i, |(∑ j, miss (move σ (X j)) (Y j) (a j i)) -
      ∑ j, rate (move σ (X j)) (Y j)| ≤ (Fintype.card J : ℝ) * u) :
    capped V σ a (setting a X z) γ u z (move σ z) := by
  let b j := move σ (setting a X z j)
  let w j := setting a Y (b j) j
  have back j : run (a j) (b j) (w j) = Y j := by
    unfold w run setting
    funext i
    simp [move,toggle]
    cases b j ((a j).symm i) <;> cases Y j i <;> rfl
  refine ⟨w,⟨∑ j, rate (move σ (X j)) (Y j),?_,?_⟩,?_⟩
  · simpa [mul_comm] using sum_le_sum (s:=univ) (fun j _ => close j)
  · simpa only [losses,w,b,trial_loss X Y z c] using balance
  · intro j
    rw [recover]
    change V (X j) (run (a j) (b j) (w j))
    rw [back]
    exact ok j

end Knowing.Routing
