import Knowing.Bound

/-!
# The optimized tradeoff between coverage, repetition and absent edges

For n rows, a dictionary of q triples can cover N permutation matrices
using d repeated rows and w zero tests only if

    N binom(n,⌊n/2⌋) ≤ q n! volume(n,3d) exp(2√(6w)).

Both sides make sense when n, d, w or q is zero.
-/

noncomputable section
namespace Knowing.Split

theorem optimize (w : ℕ) : ∃ z : ℝ, 0 ≤ z ∧
    Real.exp (3*z) ≤ penalty z w * Real.exp (2 * Real.sqrt (6*w)) := by
  by_cases h : w = 0
  · exact ⟨0,le_rfl,by simp [h,penalty]⟩
  have hw : 0 < (w : ℝ) := Nat.cast_pos.mpr (Nat.pos_of_ne_zero h)
  let u := Real.sqrt (6*w)
  let z := u / 3
  have hu : 0 < u := by unfold u; positivity
  have hz : 0 < z := by unfold z; positivity
  have zz : u^2 = 6*w := Real.sq_sqrt (by positivity)
  have split : 2 * u = 3*z + (↑(2*w) : ℝ)*z⁻¹ := by
    unfold z
    push_cast
    field_simp
    linarith
  have p : 0 ≤ 1 - (1+z)⁻¹ := sub_nonneg.mpr (inv_le_one_of_one_le₀ (by linarith))
  have step : 1 ≤ (1 - (1+z)⁻¹) * Real.exp z⁻¹ := by
    have hp : 0 < 1 + z := by positivity
    refine le_trans (le_of_eq ?_) (mul_le_mul_of_nonneg_left (Real.add_one_le_exp z⁻¹) p)
    field_simp
    ring
  refine ⟨z,hz.le,?_⟩
  change Real.exp _ ≤ _ * Real.exp (2 * u)
  rw [split, Real.exp_add, exp_times, mul_left_comm, penalty, ← mul_pow]
  exact le_mul_of_one_le_right (Real.exp_pos _).le (one_le_pow₀ step)

theorem middle (n : ℕ) : n.choose (n/2) * halves n = n.factorial := by
  rw [halves, show (n+1)/2 = n-n/2 by omega, Nat.mul_comm (n-n/2).factorial, ← mul_assoc]
  exact Nat.choose_mul_factorial_mul_factorial (by omega)

variable {V I : Type} [Fintype V] [DecidableEq V] [Fintype I]

/-- Count the inputs on which at least one triple admits the specified tests. -/
theorem tradeoff {F : I → Triple V} (hf : ∀ i, Sound (F i)) (d w : ℕ) :
    let n := Fintype.card V
    ((covered F d w).card : ℝ) * n.choose (n/2) ≤
      Fintype.card I * (n.factorial : ℝ) * volume n (3*d) * Real.exp (2*Real.sqrt (6*w)) := by
  intro n
  obtain ⟨z,hz,h⟩ := optimize w
  have hp : 0 < penalty z w := by
    by_contra! a
    exact (not_le.mpr (Real.exp_pos (3*z)))
      (le_trans h (mul_nonpos_of_nonpos_of_nonneg a (Real.exp_pos _).le))
  have h₁ := dictionary hf d w hz
  let B := (n.choose (n/2) : ℝ)
  let N := ((covered F d w).card : ℝ)
  let q := (Fintype.card I : ℝ)
  let C := (volume n (3*d) : ℝ)
  have h₂ : B * (halves n : ℝ) = n.factorial := by
    unfold B
    exact_mod_cast middle n
  refine (mul_le_mul_iff_right₀ hp).mp ?_
  calc
    _ = B * (N * penalty z w) := by unfold B N; ring
    _ ≤ B * (q * (C * (halves n * Real.exp (3*z)))) :=
      mul_le_mul_of_nonneg_left h₁ (Nat.cast_nonneg _)
    _ = q * n.factorial * C * Real.exp (3*z) := by rw [← h₂]; ring
    _ ≤ q * n.factorial * C * (penalty z w * Real.exp (2*Real.sqrt (6*w))) :=
      mul_le_mul_of_nonneg_left h (by unfold q C; positivity)
    _ = _ := by unfold q C; ring

theorem full_cover {F : I → Triple V} (hf : ∀ i, Sound (F i)) {d w : ℕ}
    (all : ∀ σ : Equiv.Perm V, ∃ i s, Explains (F i) d w σ s) :
    let n := Fintype.card V
    (n.choose (n/2) : ℝ) ≤
      (Fintype.card I : ℝ) * volume n (3*d) * Real.exp (2*Real.sqrt (6*w)) := by
  intro n
  classical
  have he : covered F d w = Finset.univ := Finset.filter_true_of_mem (fun σ _ => all σ)
  have h := tradeoff hf d w
  dsimp only at h
  rw [he, Finset.card_univ, Fintype.card_perm] at h
  have hpos : 0 < (n.factorial : ℝ) := Nat.cast_pos.mpr (Nat.factorial_pos _)
  refine (mul_le_mul_iff_right₀ hpos).mp (le_trans h (le_of_eq ?_))
  unfold n
  ring

theorem disjoint_cover {F : I → Triple V} (hf : ∀ i, Sound (F i))
    (all : ∀ σ : Equiv.Perm V, ∃ i s, Explains (F i) 0 0 σ s) :
    (Fintype.card V).choose (Fintype.card V / 2) ≤ Fintype.card I := by
  have h := full_cover hf all
  simp [volume] at h
  exact h

end Knowing.Split
