import Mathlib.Algebra.Order.Archimedean.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! These are conditional statements about grouping free increments.
The physical assumptions about which increments exist are separate. -/

set_option autoImplicit false
noncomputable section
namespace GroupedSteps

theorem copies (F : ℚ → ℚ) (add : ∀ x y, F (x+y) = F x + F y)
    (n : ℕ) (x : ℚ) : F (n*x) = n*F x := by
  induction n with
  | zero =>
    have h := add 0 0
    simp at h
    simpa using h
  | succ n ih =>
    push_cast
    rw [add_mul, one_mul, add, ih]
    ring

theorem rationalScale (F : ℚ → ℚ) (add : ∀ x y, F (x+y) = F x + F y)
    (m n : ℕ) (hn : 0 < n) :
    F ((m:ℚ)/n) = ((m:ℚ)/n)*F 1 := by
  have nz : (n:ℚ) ≠ 0 := by exact_mod_cast hn.ne'
  apply mul_left_cancel₀ nz
  rw [← copies F add, mul_div_cancel₀ _ nz, mul_left_comm]
  have h := copies F add m 1
  rw [mul_one] at h
  rw [h]
  field_simp

/-- Only nonnegative arguments are used in the doubling test. -/
theorem doubleCopies (F : ℝ → ℝ) (twice : ∀ x > 0, F (2*x) = 2*F x)
    (n : ℕ) (x : ℝ) (pos : 0 < x) :
    F (2^n*x) = 2^n*F x := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [pow_succ', mul_assoc, twice _ (mul_pos (by positivity) pos), ih, mul_assoc]

theorem noBound (F : ℝ → ℝ) (twice : ∀ x > 0, F (2*x) = 2*F x)
    (x : ℝ) (pos : 0 < x) (nonzero : 0 < F x) (bound : ℝ) :
    ∃ n : ℕ, bound < F (2^n*x) := by
  obtain ⟨n, hn⟩ := pow_unbounded_of_one_lt (bound/F x) (show (1:ℝ) < 2 by norm_num)
  exact ⟨n, by rw [doubleCopies F twice n x pos]; exact (div_lt_iff₀ nonzero).mp hn⟩

theorem linearStep (F : ℝ → ℝ) (twice : ∀ x > 0, F (2*x) = 2*F x)
    (small : ∀ e > (0:ℝ), ∃ d > (0:ℝ), ∀ t, 0 < t → t < d → |F t / t - 1| < e)
    (x : ℝ) (pos : 0 < x) : F x = x := by
  by_contra h
  have ne : F x / x - 1 ≠ 0 := by
    intro he
    apply h
    simpa using (div_eq_iff pos.ne').mp (sub_eq_zero.mp he)
  obtain ⟨d, hd, hs⟩ := small _ (abs_pos.mpr ne)
  obtain ⟨n, hn⟩ := pow_unbounded_of_one_lt (x/d) (show (1:ℝ) < 2 by norm_num)
  have hp : 0 < (2:ℝ)^n := by positivity
  have ht := div_pos pos hp
  have lt : x / 2^n < d := (div_lt_iff₀ hp).mpr (by
    rw [mul_comm]; exact (div_lt_iff₀ hd).mp hn)
  have step := doubleCopies F twice n _ ht
  rw [mul_div_cancel₀ _ hp.ne'] at step
  have same : F x / x = F (x / 2^n) / (x / 2^n) := by
    rw [step]
    field_simp
  have contradiction := hs _ ht lt
  rw [← same] at contradiction
  exact lt_irrefl _ contradiction

/-- Applies to a circle of phases, provided all inverse phases are allowed. -/
theorem noPositivePhaseSource {P : Type*} [AddGroup P] (M : P → ℝ)
    (add : ∀ x y, M (x+y) = M x + M y) (pos : ∀ x, 0 ≤ M x)
    (x : P) : M x = 0 := by
  have zero := add 0 0
  rw [add_zero] at zero
  have inv := add x (-x)
  rw [add_neg_cancel] at inv
  linarith [pos x, pos (-x)]

/-- v is the velocity component along a photon and t is
the positive fraction of energy carried away. -/
theorem noPhoton (v t : ℝ) (slower : v < 1) (positive : 0 < t) :
    (1-t)^2 - (v-t)^2 < 1 - v^2 := by
  nlinarith [mul_pos positive (sub_pos.mpr slower)]

theorem internalStep (H p2 b2 : ℚ) (moving : H ≠ 0)
    (shell : H^2 - p2 = b2) : H - p2/H = b2/H := by
  rw [← shell]
  field_simp

theorem energyCentre (x y p q H K : ℚ) (h : H ≠ 0) (k : K ≠ 0) :
    H*(x+p/H)+K*(y+q/K) = H*x+K*y+(p+q) := by
  rw [mul_add, mul_add, mul_div_cancel₀ _ h, mul_div_cancel₀ _ k]
  ring

end GroupedSteps
