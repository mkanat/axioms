import Knowing.Density

/-! # Column permutations of a monotone circuit -/

noncomputable section
open scoped Classical
namespace Knowing.Split
open Matching Finset

variable {V : Type} [DecidableEq V] [Fintype V]

def move (a : Form V) (ρ : Equiv.Perm V) :=
  a.sub (fun i j => Port.input i (ρ.symm j)) (fun _ _ => .value false)

omit [DecidableEq V] [Fintype V] in
theorem move_eval {a : Form V} (ha : a.positive) (ρ : Equiv.Perm V) (g : Graph V) :
    (move a ρ).holds false g ↔ a.holds false (fun i j => g i (ρ.symm j)) := by
  induction a with
  | const | pos => rfl
  | neg => exact ha.elim
  | both _ _ l r => exact and_congr (l ha.1) (r ha.2)
  | either _ _ l r => exact or_congr (l ha.1) (r ha.2)

omit [DecidableEq V] [Fintype V] in
theorem move_sound {a : Form V} (ha : a.positive) (h : Certified a) (ρ : Equiv.Perm V) :
    Certified (move a ρ) := by
  intro g ok
  obtain ⟨π,hπ⟩ := h _ ((move_eval ha ρ g).mp ok)
  exact ⟨π.trans ρ.symm,hπ⟩

omit [DecidableEq V] [Fintype V] in
theorem move_matrix {a : Form V} (ha : a.positive) (ρ σ : Equiv.Perm V) :
    (move a ρ).holds false (matrix σ) ↔ a.holds false (matrix (ρ * σ)) := by
  rw [move_eval ha]
  have eq : (fun i j => matrix σ i (ρ.symm j)) = matrix (ρ * σ) := by
    funext i j
    exact propext ρ.eq_symm_apply
  rw [eq]

def missed (a : Form V) :=
  univ.filter (fun σ : Equiv.Perm V => ¬ a.holds false (matrix σ))

theorem misses_hits (a : Form V) :
    ((missed a).card : ℝ) + hits a = Fintype.card (Equiv.Perm V) := by
  have h : (missed a).card + (univ.filter (fun σ => a.holds false (matrix σ))).card =
      Fintype.card (Equiv.Perm V) := by
    rw [add_comm,missed,card_filter_add_card_filter_not,card_univ]
  simpa [hits] using congrArg (Nat.cast : ℕ → ℝ) h

theorem moved_count (a b : Form V) (ha : a.positive) :
    (∑ ρ, ((missed (.either b (move a ρ))).card : ℝ)) =
      (missed b).card * ((missed a).card : ℝ) := by
  let fail (σ : Equiv.Perm V) (ρ : Equiv.Perm V) :=
    if ρ*σ ∈ missed a then (1:ℝ) else 0
  have first (ρ : Equiv.Perm V) :
      ((missed (.either b (move a ρ))).card : ℝ) = ∑ σ ∈ missed b, fail σ ρ := by
    have eq : missed (.either b (move a ρ)) =
        (missed b).filter (fun σ => ρ*σ ∈ missed a) := by
      ext σ
      simp [missed,Form.holds,move_matrix ha,not_or]
    rw [eq]
    exact (sum_boole _ _).symm
  have second (σ : Equiv.Perm V) : ∑ ρ, fail σ ρ = ((missed a).card : ℝ) := by
    calc
      _ = ∑ τ, if τ ∈ missed a then (1:ℝ) else 0 :=
        Fintype.sum_equiv (Equiv.mulRight σ) _ _ (fun _ => rfl)
      _ = _ := by simp
  simp_rw [first]
  rw [sum_comm]
  simp_rw [second]
  rw [sum_const, nsmul_eq_mul]

theorem greedy_move {a : Form V} (b : Form V) (ha : a.positive)
    {δ : ℝ} (many : δ * Fintype.card (Equiv.Perm V) ≤ hits a) :
    ∃ ρ, ((missed (.either b (move a ρ))).card : ℝ) ≤ (missed b).card * (1-δ) := by
  by_contra! h
  have bad := sum_lt_sum_of_nonempty (univ_nonempty (α := Equiv.Perm V)) (fun ρ _ => h ρ)
  rw [moved_count a b ha,sum_const,card_univ,nsmul_eq_mul] at bad
  have bound : ((missed a).card : ℝ) ≤ (1-δ) * Fintype.card (Equiv.Perm V) := by
    linarith [misses_hits a]
  have le := mul_le_mul_of_nonneg_left bound (Nat.cast_nonneg (α := ℝ) (missed b).card)
  linarith

end Knowing.Split
