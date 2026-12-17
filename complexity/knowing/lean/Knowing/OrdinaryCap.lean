import Knowing.CircuitBanks

/-! # The ordinary clique bound from the signed adjacency quadratic form -/

noncomputable section
namespace Knowing.CircuitBanks
open Finset Knowing.CliqueBits
open scoped Classical

variable {X : Type} {s : ℕ} {E : X → X → Prop} {D W : Finset X}

def sign (E : X → X → Prop) (i j : X) : ℤ := if E i j then 1 else -1

def centered (E : X → X → Prop) (i j : X) : ℤ :=
  if i = j then 0 else sign E i j

def quadratic (E : X → X → Prop) (D : Finset X) (s : ℕ) :=
  ∀ z : X → ℤ,
    4 * (∑ i ∈ D, z i * ∑ j ∈ D, z j * centered E i j) ≤
      9 * (s : ℤ) * (∑ i ∈ D, (z i)^2)

theorem ordinary_cap (check : quadratic E D s)
    (sub : W ⊆ D) (cl : compatible E W) :
    4*W.card ≤ 9*s+4 := by
  rcases Nat.eq_zero_or_pos W.card with eq|pos
  · omega
  let z := fun i => if i ∈ W then (1:ℤ) else 0
  have restrict (f : X → ℤ) : (∑ i ∈ D, z i * f i) = ∑ i ∈ W, f i := by
    simp only [z,ite_mul,one_mul,zero_mul,← sum_filter]
    rw [show D.filter (· ∈ W) = W by ext i; exact mem_filter.trans (and_iff_right_of_imp
      fun h => sub h)]
  have row (i) (hi : i ∈ W) : (∑ j ∈ W, centered E i j) = (W.card:ℤ)-1 := by
    have eq (j) (hj : j ∈ W) :
        centered E i j = (1:ℤ) - (if i = j then 1 else 0) := by
      by_cases h : i = j
      · simp [centered,h]
      simp [centered,h,sign,cl _ hi _ hj h]
    rw [sum_congr rfl eq,sum_sub_distrib]
    simp [hi]
  have q := check z
  have right : (∑ i ∈ D, (z i)^2) = (W.card:ℤ) := by
    simp_rw [pow_two]
    rw [restrict z,sum_congr (g:=fun _ => (1:ℤ)) rfl (by intro i hi; simp [z,hi])]
    simp
  rw [right,restrict] at q
  simp_rw [restrict] at q
  rw [sum_congr rfl row,sum_const,nsmul_eq_mul] at q
  have h : (4*(W.card:ℤ)) * W.card ≤ (9*s+4:ℤ) * W.card := by linarith
  exact_mod_cast le_of_mul_le_mul_right h (by positivity)

end Knowing.CircuitBanks
