import Knowing.GapTest

/-! # Checking how often different outputs miss each coordinate -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {J N : Type} [Fintype J] [Fintype N]

def miss (x y : N → Bool) (i : N) : ℝ := if x i = y i then 0 else 1

theorem sum_miss (x y : N → Bool) : ∑ i, miss x y i = mismatch x y := by
  rw [mismatch,card_filter,Nat.cast_sum]
  simp [miss,ite_not]

def losses (w : J → N → Bool) (v : N → Bool) (i : N) : ℝ := ∑ j, miss (w j) v i

def Flat (w : J → N → Bool) (v : N → Bool) (u : ℕ) : Prop :=
  ∃ a : ℝ, 0 ≤ a ∧ 2*a ≤ Fintype.card J ∧
    ∑ i, |losses w v i - a| ≤ (Fintype.card J : ℝ) * u

omit [Fintype N] in
theorem same_or_opposite (w : J → N → Bool) (x y : N → Bool) (i : N)
    (a : ℝ) :
    a + miss x y i * (Fintype.card J - 2*a) ≤
      losses w x i + |losses w y i - a| := by
  by_cases h : x i = y i
  · have eq : losses w x i = losses w y i := by simp [losses,miss,h]
    rw [show miss x y i = 0 from ite_eq_left h,eq,zero_mul,add_zero]
    linarith [neg_le_abs (losses w y i - a)]
  · have inv : losses w x i + losses w y i = (Fintype.card J : ℝ) := by
      unfold losses
      rw [← sum_add_distrib]
      have per (j) : miss (w j) x i + miss (w j) y i = 1 := by
        unfold miss
        cases ax : x i <;> cases ay : y i <;> cases w j i <;> simp_all only [not_true_eq_false,
          Bool.false_eq_true,Bool.true_eq_false,not_false_eq_true,↓reduceIte,add_zero,zero_add]
      simp [per]
    rw [show miss x y i = 1 from ite_eq_right h,one_mul]
    linarith [le_abs_self (losses w y i - a)]

/-- Different nondeterministic choices may be made in all the runs. -/
theorem flat_sound [Nonempty J] {k u : ℕ} {w : J → N → Bool} {x y : N → Bool}
    (half : 2*(k+u) < Fintype.card N)
    (near : ∀ j, mismatch x (w j) ≤ k) (flat : Flat w y u) :
    mismatch x y ≤ k + u := by
  obtain ⟨a,ha,ha',ok⟩ := flat
  have bound : ∑ i, losses w x i ≤ (Fintype.card J : ℝ) * k := by
    unfold losses
    rw [sum_comm]
    calc
      _ ≤ ∑ _ : J, (k : ℝ) := by
        apply sum_le_sum
        intro j _
        rw [sum_miss,show mismatch (w j) x = mismatch x (w j) by
          simp only [mismatch,show ∀ i, w j i ≠ x i ↔ x i ≠ w j i from fun _ => ne_comm]]
        exact_mod_cast near j
      _ = _ := by simp
  have t := sum_le_sum (s:=univ) fun i _ => same_or_opposite w x y i a
  rw [sum_add_distrib,sum_add_distrib,sum_const,card_univ,nsmul_eq_mul,
    ← sum_mul,sum_miss] at t
  have h' : (2:ℝ)*(k+u) < Fintype.card N := by exact_mod_cast half
  by_contra! far
  have f : (k:ℝ) + u < mismatch x y := by exact_mod_cast far
  have p : 0 < (Fintype.card J : ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  rcases lt_or_eq_of_le ha with pos | zero
  · nlinarith [mul_lt_mul_of_pos_right h' pos,
      mul_le_mul_of_nonneg_right f.le (sub_nonneg.mpr ha')]
  · subst a
    nlinarith [mul_lt_mul_of_pos_left f p]

end Knowing.Routing
