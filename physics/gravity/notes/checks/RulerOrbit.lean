import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! The two bodies are opposite each other at radius one. The proposed
inverse-square Rule at separation two adds a quarter of a unit inward
to each step. -/
set_option autoImplicit false
noncomputable section
namespace RulerOrbit
open scoped RealInnerProductSpace
variable {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

def circular (x y : V) : Prop := ‖x‖^2 = 1 ∧ ‖y‖^2 = 1 ∧ ‖y-x‖^2 = 1/4

/-- Persistence, then one eighth of the present separation toward -y. -/
def move (x y : V) := y + (y-x) + (1/8:ℝ) • (-y-y)

lemma opposite (x y : V) : move (-x) (-y) = -move x y := by
  unfold move
  module

theorem step {x y : V} (h : circular x y) : circular y (move x y) := by
  obtain ⟨hx, hy, hc⟩ := h
  rw [norm_sub_sq_real] at hc
  have e : move x y = (7/4:ℝ) • y - x := by unfold move; module
  have s : move x y - y = (3/4:ℝ) • y - x := by rw [e]; module
  refine ⟨hy, ?_, ?_⟩
  · rw [e, norm_sub_sq_real, real_inner_smul_left, norm_smul,
        mul_pow, Real.norm_eq_abs, sq_abs, hy]
    linarith
  · rw [s, norm_sub_sq_real, real_inner_smul_left, norm_smul,
        mul_pow, Real.norm_eq_abs, sq_abs, hy]
    linarith

def orbit (x y : V) : ℕ → V
  | 0 => x
  | 1 => y
  | k+2 => move (orbit x y k) (orbit x y (k+1))

theorem all_steps {x y : V} (h : circular x y) (k : ℕ) :
    circular (orbit x y k) (orbit x y (k+1)) := by
  induction k with
  | zero => exact h
  | succ k ih => exact step ih

end RulerOrbit
