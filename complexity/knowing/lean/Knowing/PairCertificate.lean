import Knowing.HalfNoise

/-! # A pair of shared variables gives a nonnegative mean correction -/

noncomputable section
namespace Knowing.ProofCode
open Finset
open scoped Classical

open scoped BigOperators
variable {X J : Type} [Fintype X] [Fintype J]

def four (f : X → X → X → X → ℝ) := 𝔼 a, 𝔼 b, 𝔼 c, 𝔼 d, f a b c d

omit [Fintype J] in
theorem swap_first (f : X → X → X → X → ℝ) :
    four (fun a b c d => f b a c d) = four f := by
  unfold four
  rw [expect_comm]

omit [Fintype J] in
theorem swap_middle (f : X → X → X → X → ℝ) :
    four (fun a b c d => f a c b d) = four f := by
  unfold four
  congr 1
  funext a
  rw [expect_comm]

omit [Fintype J] in
theorem swap_last (f : X → X → X → X → ℝ) :
    four (fun a b c d => f a b d c) = four f := by
  unfold four
  congr 1
  funext a
  congr 1
  funext b
  rw [expect_comm]

def score (h : X → X → X → J → ℝ) (a b c d : X) :=
  𝔼 j, h a b c j * h a b d j

theorem square_mean (h : X → X → X → J → ℝ) : 0 ≤ four (score h) := by
  unfold four score
  refine expect_nonneg fun a _ => expect_nonneg fun b _ => ?_
  have avg (c : X) : (𝔼 d, 𝔼 j, h a b c j * h a b d j) =
      𝔼 j, h a b c j * (𝔼 d, h a b d j) := by
    rw [expect_comm]
    simp_rw [mul_expect]
  simp_rw [avg]
  rw [expect_comm]
  refine expect_nonneg fun j _ => ?_
  rw [← expect_mul,← sq]
  exact sq_nonneg _

def correction (g : X → X → X → X → ℝ) (a b c d : X) :=
  g a b c d + g a c b d + g a d b c + g b c a d + g b d a c + g c d a b

omit [Fintype J] in
theorem corrected (g : X → X → X → X → ℝ) : four (correction g) = 6 * four g := by
  have h1 := swap_middle g
  have h2 := (swap_last (fun a b c d => g a c b d)).trans h1
  have h3 := (swap_first (fun a b c d => g a c b d)).trans h1
  have h4 := (swap_first (fun a b c d => g a d b c)).trans h2
  have h5 := (swap_middle (fun a b c d => g b d a c)).trans h4
  simp only [correction,four,expect_add_distrib] at *
  linarith

/-- X is the set of variables. The coordinate j includes the choice
of pair order, both sign changes and one of the two coordinates.
Equal draws are permitted. -/
theorem pair_bound [Nonempty X] (h : X → X → X → J → ℝ) (price : X → X → X → ℝ)
    (B : ℝ)
    (check : ∀ a b c d, 3*(price a b c + price a b d + price a c d + price b c d) +
      4*correction (score h) a b c d ≤ 12*B) :
    (𝔼 a, 𝔼 b, 𝔼 c, price a b c) ≤ B := by
  have total : four (fun a b c d => 3*(price a b c + price a b d +
      price a c d + price b c d) + 4*correction (score h) a b c d) ≤
      four (fun _ _ _ _ : X => 12*B) :=
    expect_le_expect fun a _ => expect_le_expect fun b _ =>
      expect_le_expect fun c _ => expect_le_expect fun d _ => check a b c d
  have ok := (corrected (score h)).symm ▸ mul_nonneg (by norm_num : (0:ℝ) ≤ 6) (square_mean h)
  simp only [four,expect_add_distrib,← mul_expect,Fintype.expect_const] at total ok
  linarith

end Knowing.ProofCode
