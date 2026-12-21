import Mathlib.Basic.Real.Basic
import Mathlib.Algebra.Order.Floor.Ring
import Mathlib.Algebra.Order.Archimedean.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! The recurrence test in counting_ions.md. The physical premise is
a signal with a common recurrence time, up to a positive amplitude factor
and a quadratic background. -/

set_option autoImplicit false

namespace Gravity.Repeat

noncomputable def third (f : ℝ → ℝ) (t h : ℝ) : ℝ :=
  f (t + 3*h) - 3*f (t + 2*h) + 3*f (t + h) - f t

/-- The baseline can be different in each reading window. Only four
equations are needed. -/
theorem background (f : ℝ → ℝ) (t h delay level slope bend scale : ℝ)
    (model : ∀ s ∈ ({t,t+h,t+2*h,t+3*h} : Set ℝ),
      f (s+delay) = scale*f s + level + slope*s + bend*s^2) :
    third f (t+delay) h = scale * third f t h := by
  unfold third
  rw [show t+delay+3*h = t+3*h+delay by ring,
    show t+delay+2*h = t+2*h+delay by ring,
    show t+delay+h = t+h+delay by ring,
    model (t+3*h) (by simp), model (t+2*h) (by simp),
    model (t+h) (by simp), model t (by simp)]
  ring

/-- An error of at most e in any of four readings allows at most 8e
in the third difference. This direction applies to the early readings,
and swapping f,g applies it to the late ones. -/
theorem allowance (f g : ℝ → ℝ) (t h e : ℝ)
    (near : ∀ s, |f s - g s| ≤ e) :
    third f t h ≤ third g t h + 8*e := by
  unfold third
  linarith only [(abs_le.mp (near t)).1, (abs_le.mp (near (t+h))).2,
    (abs_le.mp (near (t+2*h))).1,(abs_le.mp (near (t+3*h))).2]

/-- Ruling out repeats throughout [a,2a] rules out all shorter
positive periods, even when a signal contains many harmonics. -/
theorem delays (a T : ℝ) (ha : 0 < a) (ht : 0 < T) (small : T ≤ 2*a) :
    ∃ n : ℕ, 0 < n ∧ a ≤ n*T ∧ n*T ≤ 2*a := by
  by_cases h : a ≤ T
  · exact ⟨1, by decide, by simpa, by simpa⟩
  have q := div_pos ha ht
  have hu := (div_le_iff₀ ht).mp (Nat.le_ceil (a/T))
  have hv := Nat.ceil_lt_add_one q.le
  have hv' := mul_lt_mul_of_pos_right hv ht
  rw [add_mul, div_mul_cancel₀ a ht.ne', one_mul] at hv'
  exact ⟨⌈a/T⌉₊, Nat.ceil_pos.mpr q, hu, by linarith⟩

end Gravity.Repeat
