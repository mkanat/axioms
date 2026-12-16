import Knowing.Extract
import Knowing.Rate

/-!
# A trace bound with sharing

The distinct child pairs of the AND gates pay for the union over all
possible splits. The number of traces through each gate is unrestricted.
-/

noncomputable section
open scoped Classical
namespace Knowing.Split
open Matching Finset Real
variable {V : Type} [Fintype V] [DecidableEq V]

def lightInputs (a : Form V) (d w : ℕ) := univ.filter (Light false a d w)

theorem circuit_tradeoff {a : Form V} (correct : ∀ g, a.holds false g → perfect g)
    (hn : 2 ≤ Fintype.card V) (d w : ℕ) :
    let n := Fintype.card V
    ((lightInputs a d w).card : ℝ) * n.choose (n/2) ≤
      a.pairs.card * (n.factorial : ℝ) * volume n (3*d) * exp (2*sqrt (6*w)) := by
  intro n
  let F (p : a.pairs) := atGate false p.val
  have sub : lightInputs a d w ⊆ covered F d w := by
    intro σ h
    have ok : Light false a d w σ := (mem_filter.mp h).2
    exact mem_filter.mpr ⟨mem_univ _,ok.assigned hn correct⟩
  have h := tradeoff (F := F) (fun p => gate_sound false p.val) d w
  rw [Fintype.card_coe] at h
  exact le_trans (mul_le_mul_of_nonneg_right
    (Nat.cast_le.mpr (card_le_card sub)) (Nat.cast_nonneg _)) h

theorem few_light_inputs {a : Form V} (correct : ∀ g, a.holds false g → perfect g)
    (hn : 2 ≤ Fintype.card V) {d w : ℕ} (hd : 256*d ≤ Fintype.card V)
    (hw : 4096*w ≤ (Fintype.card V)^2) :
    let n := Fintype.card V
    (lightInputs a d w).card * exp (n/2) ≤
      (n+1:ℝ) * a.pairs.card * (n.factorial : ℝ) := by
  intro n
  let N := ((lightInputs a d w).card : ℝ)
  let C := (volume n (3*d) : ℝ) * exp (2*sqrt (6*w))
  have hc : 0 < C := by
    refine mul_pos (Nat.cast_pos.mpr (sum_pos ?_ nonempty_range_add_one)) (exp_pos _)
    intro i hi
    exact mul_pos (Nat.choose_pos (by have := mem_range.mp hi; unfold n; omega)) (by positivity)
  refine (mul_le_mul_iff_left₀ hc).mp ?_
  calc
    _ = N * (exp (n/2) * C) := mul_assoc _ _ _
    _ ≤ N * (2:ℝ)^n := mul_le_mul_of_nonneg_left (loss n d w hd hw) (Nat.cast_nonneg _)
    _ ≤ N * ((n+1:ℝ) * n.choose (n/2)) := mul_le_mul_of_nonneg_left (central n) (Nat.cast_nonneg _)
    _ = (n+1:ℝ) * (N * n.choose (n/2)) := mul_left_comm _ _ _
    _ ≤ _ := by
      refine le_trans (mul_le_mul_of_nonneg_left (circuit_tradeoff correct hn d w)
        (by positivity)) ?_
      unfold C n
      exact le_of_eq (by ring)

theorem many_gates {a : Form V} (correct : ∀ g, a.holds false g → perfect g)
    (hn : 2 ≤ Fintype.card V) {d w : ℕ} (hd : 256*d ≤ Fintype.card V)
    (hw : 4096*w ≤ (Fintype.card V)^2) (h : ∀ σ, Light false a d w σ) :
    exp ((Fintype.card V : ℝ)/2) ≤ (Fintype.card V+1:ℝ) * a.pairs.card := by
  have bound := exponential (F := fun p : a.pairs => atGate false p.val)
    (fun p => gate_sound _ _) hd hw (fun σ => (h σ).assigned hn correct)
  rw [Fintype.card_coe] at bound
  exact bound

end Knowing.Split
