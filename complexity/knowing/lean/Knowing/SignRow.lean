import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # One comparison and its reverse cannot choose three positions

After taking positive rescalings, affine images of a convex set are closed
under positive linear combinations. Only strict signs are tested.
-/

noncomputable section
namespace Knowing.Signs

variable {V : Type}

def Mix (P : Set (V → ℝ)) :=
  ∀ x ∈ P, ∀ y ∈ P, ∀ r s : ℝ, 0 < r → 0 < s → (fun i => r * x i + s * y i) ∈ P

def Safe (P : Set (V → ℝ)) :=
  ∀ x ∈ P, (∃ i, 0 ≤ x i) ∧ ∀ i j, 0 < x i → 0 < x j → i = j

def Picks (x : V → ℝ) (i : V) := 0 < x i ∧ ∀ j, j ≠ i → x j < 0

theorem no_third {P : Set (V → ℝ)} (mix : Mix P) (safe : Safe P)
    {x y z : V → ℝ} (hx : x ∈ P) (hy : y ∈ P) (hz : z ∈ P)
    {a b c : V} (xa : Picks x a) (yb : Picks y b) (zc : Picks z c)
    (hab : a ≠ b) : c = a ∨ c = b := by
  by_contra! bad
  have x₀ := xa.1
  have y₀ := yb.2 a hab
  let u := fun i => -y a * x i + x a * y i
  have hu : u ∈ P := mix x hx y hy _ _ (neg_pos.mpr y₀) x₀
  have a₀ : u a = 0 := by dsimp [u]; ring
  have neg (i) (ha : i ≠ a) (hb : i ≠ b) : u i < 0 :=
    add_neg (mul_neg_of_pos_of_neg (neg_pos.mpr y₀) (xa.2 i ha))
      (mul_neg_of_pos_of_neg x₀ (yb.2 i hb))
  have b₀ : u b ≤ 0 := by
    by_contra! pos
    have xb := xa.2 b hab.symm
    apply hab
    apply (safe _ (mix _ hu _ hx (1-x b) (u b) (by linarith) pos)).2
    · simpa [a₀] using mul_pos pos x₀
    · linarith
  have c₀ := neg c bad.1 bad.2
  have pos := zc.1
  obtain ⟨i,hi⟩ := (safe _ (mix _ hu _ hz (1+z c) (-u c) (by linarith)
    (neg_pos.mpr c₀))).1
  by_cases he : i = c
  · subst i
    linarith
  have lo : u i ≤ 0 := by
    by_cases ha : i = a
    · exact ha ▸ a₀.le
    by_cases hb : i = b
    · exact hb ▸ b₀
    exact (neg i ha hb).le
  exact (not_lt.mpr hi) (add_neg_of_nonpos_of_neg
    (mul_nonpos_of_nonneg_of_nonpos (by linarith) lo)
    (mul_neg_of_pos_of_neg (neg_pos.mpr c₀) (zc.2 _ he)))

end Knowing.Signs
