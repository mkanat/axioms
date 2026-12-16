import Knowing.OneLength

/-! # Combining all the finite counts into one assignment -/

noncomputable section
namespace Knowing.Layers
open Finset Real
open scoped Classical

private theorem summable_cost (s : Finset ℕ) :
    (∑ j ∈ s, exp (-(j+1:ℝ))) < 1 := by
  have le (n : ℕ) : ∑ j ∈ range n, exp (-(j+1:ℝ)) ≤ 1-exp (-(n:ℝ)) := by
    induction n with
    | zero => simp
    | succ n ih =>
      rw [sum_range_succ,Nat.cast_succ]
      have h := mul_le_mul_of_nonneg_left (add_one_le_exp 1) (exp_pos (-(n+1:ℝ))).le
      rw [← exp_add,show -(n+1:ℝ)+1 = -(n:ℝ) by ring] at h
      linarith
  let n := s.sup id + 1
  have sub : s ⊆ range n := fun j hj => mem_range.mpr (Nat.lt_succ_of_le (le_sup (f:=id) hj))
  refine (sum_le_sum_of_subset_of_nonneg sub (fun _ _ _ => (exp_pos _).le)).trans_lt ?_
  exact (le n).trans_lt (sub_lt_self _ (exp_pos _))

/-- For each tested length, expose the irrelevant choices first. Among the rest
are a uniform truth table and a seed per cell. With that decomposition, each
advised prediction is computed by its own adaptive decision tree. -/
def Experiment {W : Type} (j : ℕ) (bad : W → Prop) :=
  ∃ (A I X Z J : Type) (S : I → Type)
    (_ : Fintype A) (_ : Nonempty A) (_ : Fintype I) (_ : Fintype Z) (_ : Fintype J)
    (_ : ∀ i, Fintype (S i))
    (e : Z × World (A → Bool) S ≃ W) (T : Z → Table (A → Bool) I X S)
    (f : J → W → A → Bool) (q : J → ℕ) (ε : J → ℝ) (δ m : ℝ),
    (j:ℝ)+1 ≤ m ∧ Fintype.card J ≤ exp m ∧
    (∀ z l, Computes (T z) (1+δ) (q l) (fun v => f l (e (z,v)))) ∧
    0 ≤ δ ∧ (∀ l, 0 ≤ ε l) ∧
    (∀ l, (q l:ℝ)*δ+2*m ≤ (ε l)^2*Fintype.card A/2) ∧
    ∀ z v, bad (e (z,v)) → ∃ l, v.1 ∈ near (ε l) (f l (e (z,v)))

theorem simultaneous {Y : Type} {D : Y → Type} [∀ i, Finite (D i)]
    (bad : ℕ → (∀ i, D i) → Prop) (uses : ∀ j, LocalEvent (bad j))
    (finite : ∀ s : Finset ℕ, ∃ (W : Type) (_ : Fintype W) (_ : Nonempty W)
      (draw : W → ∀ i, D i), ∀ j ∈ s, Experiment j (fun w => bad j (draw w))) :
    ∃ a, ∀ j, ¬bad j a := by
  refine shared bad uses _ summable_cost ?_
  intro s
  obtain ⟨W,inst,nz,draw,tests⟩ := finite s
  refine ⟨W,inst,nz,draw,fun j hj => ?_⟩
  obtain ⟨A,I,X,Z,J,S,iA,aA,iI,iZ,iJ,iS,e,T,f,q,ε,δ,m,big,few,run,d,a,rates,hit⟩ := tests j hj
  exact (one_length e T _ f few run d a rates hit).trans
    (mul_le_mul_of_nonneg_right (exp_le_exp.mpr (neg_le_neg big)) (by positivity))

end Knowing.Layers
