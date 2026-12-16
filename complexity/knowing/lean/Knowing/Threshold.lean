import Knowing.StableCount
import Knowing.CircuitCost

/-!
# A bound for every repetition rate below one half

The rate is positive for d/n bounded away from one half and w/n²
sufficiently small. This estimate is useful where the Hamming ball
bound has already become vacuous.
-/

noncomputable section
namespace Knowing.Split
open Finset Real Matching

def gap (n d : ℕ) : ℝ := (n-2*d-1 : ℕ)

def rate (n d : ℕ) := (gap n d)^2 / (6*n)

theorem shrink_rate (n d : ℕ) (hn : 0 < n) (hd : 2*d ≤ n) :
    shrink n d ≤ exp (-rate n d) := by
  let a := (((n+1)/2:ℕ):ℝ)
  let b := ((n-d:ℕ):ℝ)
  have bn : 0 < b := Nat.cast_pos.mpr (by omega)
  have np : 0 < (n:ℝ) := Nat.cast_pos.mpr hn
  have b₁ : b ≤ n := Nat.cast_le.mpr (by omega)
  have h₀ : 0 ≤ gap n d := Nat.cast_nonneg _
  have gh : gap n d + 2*a ≤ 2*b := by
    unfold a b gap
    exact_mod_cast (show n-2*d-1 + 2*((n+1)/2) ≤ 2*(n-d) by omega)
  have kh : gap n d ≤ 3*(minimum n d:ℝ) := by
    unfold gap minimum
    exact_mod_cast (show n-2*d-1 ≤ 3*((n-2*d+2)/3) by omega)
  have frac : gap n d / (2*n) ≤ 1-a/b := by
    refine le_trans (div_le_div_of_nonneg_left h₀ (by positivity)
      (mul_le_mul_of_nonneg_left b₁ (by norm_num : (0:ℝ) ≤ 2))) ?_
    field_simp
    linarith
  have decay : rate n d ≤ (minimum n d:ℝ) * (1-a/b) := by
    have hmin : gap n d/3 ≤ (minimum n d:ℝ) := by linarith
    rw [rate,show (gap n d)^2 / (6*n) = gap n d/3 * (gap n d / (2*n)) by field_simp; ring]
    exact mul_le_mul hmin frac (by positivity) (Nat.cast_nonneg _)
  have cnt : a/b ≤ exp (a/b-1) := by linarith [add_one_le_exp (a/b-1)]
  refine le_trans (pow_le_pow_left₀ (by unfold a; positivity) cnt (minimum n d)) ?_
  rw [← exp_times]
  exact exp_le_exp.mpr (by linarith)

def overhead (n w : ℕ) := 3*(n+1:ℝ)^2 * exp (2*sqrt (6*w))

variable {V I : Type} [Fintype V] [DecidableEq V] [Fintype I]

theorem threshold {F : I → Triple V} (hf : ∀ i, Sound (F i))
    (hn : 0 < Fintype.card V) {d : ℕ} (hd : 2*d ≤ Fintype.card V) (w : ℕ) :
    let n := Fintype.card V
    (covered F d w).card * exp (rate n d) ≤
      Fintype.card I * (n.factorial : ℝ) * overhead n w := by
  intro n
  obtain ⟨z,hz,h⟩ := optimize w
  have hp : 0 < penalty z w := by
    by_contra! a
    exact (not_le.mpr (exp_pos (3*z)))
      (le_trans h (mul_nonpos_of_nonpos_of_nonneg a (exp_pos _).le))
  let C := (Fintype.card I : ℝ) * n.factorial * (3*(n+1:ℝ)^2)
  have cpos : 0 ≤ C := by unfold C; positivity
  have hp' : 0 ≤ large_cost n d * exp (3*z) := by unfold large_cost shrink; positivity
  have bound := counted hf d w hz hp' (stable_bound hz hn hd)
  have shr : shrink n d * exp (3*z) ≤ exp (-(rate n d)) *
      (penalty z w * exp (2*sqrt (6*w))) :=
    mul_le_mul (shrink_rate n d hn hd) h (exp_pos _).le (exp_pos _).le
  refine (mul_le_mul_iff_left₀ (mul_pos hp (exp_pos (-rate n d)))).mp ?_
  calc
    _ = (covered F d w).card * penalty z w := by
      rw [exp_neg]
      have := (exp_pos (rate n d)).ne'
      field_simp
    _ ≤ _ := by
      refine le_trans bound ?_
      calc
        _ = C * (shrink n d * exp (3*z)) := by unfold large_cost C; ring
        _ ≤ _ := by
          refine le_trans (mul_le_mul_of_nonneg_left shr cpos) ?_
          exact le_of_eq (by unfold C overhead; ring)

theorem circuit_threshold {a : Form V} (correct : ∀ g, a.holds false g → perfect g)
    (hn : 2 ≤ Fintype.card V) {d : ℕ} (hd : 2*d ≤ Fintype.card V) (w : ℕ) :
    let n := Fintype.card V
    (lightInputs a d w).card * exp (rate n d) ≤
      a.pairs.card * (n.factorial : ℝ) * overhead n w := by
  intro n
  classical
  let F (p : a.pairs) := atGate false p.val
  have sub : lightInputs a d w ⊆ covered F d w := by
    intro σ h
    have ok : Light false a d w σ := (mem_filter.mp h).2
    exact mem_filter.mpr ⟨mem_univ _,ok.assigned hn correct⟩
  have h := threshold (F := F) (fun p => gate_sound false p.val) (by omega) hd w
  rw [Fintype.card_coe] at h
  exact le_trans (mul_le_mul_of_nonneg_right
    (Nat.cast_le.mpr (card_le_card sub)) (exp_pos _).le) h

end Knowing.Split
