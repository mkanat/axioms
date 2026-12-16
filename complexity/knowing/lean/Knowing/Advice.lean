import Knowing.Tilt

/-! # Advantage after advice and adaptive queries to dependent cells -/

noncomputable section
namespace Knowing.Layers
open Finset Real
open scoped Classical

variable {A I X : Type} [Fintype A] [Fintype I]
  {S : I → Type} [∀ i, Fintype (S i)] {T : Table (A → Bool) I X S}
  {q : ℕ} {δ ε : ℝ}

def Bad (ε : ℝ) (f : World (A → Bool) S → A → Bool) :=
  successes (near ε) f univ

theorem bad_count {f : World (A → Bool) S → A → Bool}
    (run : Computes T (1+δ) q f)
    (d : 0 ≤ δ) (a : 0 ≤ ε) (b : ε ≤ 1) :
    ((Bad ε f).card : ℝ) ≤ Fintype.card (World (A → Bool) S) *
      exp (q*δ-ε^2*Fintype.card A/2) := by
  have bound := run.total (by linarith) (near ε) (by positivity) (near_size a b)
  have p : (1+δ)^q ≤ exp (q*δ) := by
    rw [Split.exp_times]
    exact pow_le_pow_left₀ (by positivity) (by rw [add_comm]; exact add_one_le_exp _) _
  refine bound.trans ?_
  have same : Fintype.card (World (A → Bool) S) =
      Fintype.card (A → Bool) * Fintype.card (∀ i, S i) := Fintype.card_prod _ _
  rw [same,Nat.cast_mul,exp_sub,exp_neg,div_eq_mul_inv]
  refine (mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left p (by positivity))
    (by positivity)).trans ?_
  exact le_of_eq (by ring)

theorem advice {J : Type} [Fintype J]
    (plans : J → World (A → Bool) S → A → Bool)
    (cost : ∀ j, Computes T (1+δ) q (plans j))
    (d : 0 ≤ δ) (a : 0 ≤ ε) (b : ε ≤ 1) :
    ((univ.biUnion fun j => Bad ε (plans j)).card:ℝ) ≤
      Fintype.card J * (Fintype.card (World (A → Bool) S) *
      exp (q*δ-ε^2*Fintype.card A/2)) := by
  rw [← card_univ (α:=J)]
  exact combine _ _ (fun j _ => bad_count (cost j) d a b)

theorem escapes {J : Type} [Fintype J] [∀ i, Nonempty (S i)]
    (plans : J → World (A → Bool) S → A → Bool)
    (cost : ∀ j, Computes T (1+δ) q (plans j))
    (d : 0 ≤ δ) (a : 0 ≤ ε) (b : ε ≤ 1)
    (few : (Fintype.card J:ℝ) * exp (q*δ-ε^2*Fintype.card A/2) < 1) :
    ∃ w, ∀ j, ((univ.filter fun i => plans j w i = w.1 i).card:ℝ) <
      (1/2+ε) * Fintype.card A := by
  by_contra! no
  have covers : (univ : Finset (World (A → Bool) S)) ⊆
      univ.biUnion (fun j => Bad ε (plans j)) := by
    intro w _
    obtain ⟨j,good⟩ := no w
    exact mem_biUnion.mpr ⟨j,mem_univ _,(mem_successes ..).mpr ⟨mem_univ _,(near_iff ..).mpr good⟩⟩
  have h := (Nat.cast_le.mpr (card_le_card covers)).trans (advice plans cost d a b)
  rw [card_univ,mul_left_comm] at h
  have t := mul_lt_mul_of_pos_left few
    (by exact_mod_cast Fintype.card_pos : (0:ℝ) < Fintype.card (World (A → Bool) S))
  rw [mul_one] at t
  exact (not_lt_of_ge h) t

end Knowing.Layers
