import Knowing.Balance
import Knowing.Weight

/-!
# Permutations respecting a partition up to a bounded number of errors

Fix a coloured matching σ. Pull its column colours back along τ.
For each resulting word, split the bijections into three independent
blocks. The bound on each block includes the extra weight for common
edges of σ and τ.
-/

noncomputable section
namespace Knowing.Split
open Finset
variable {V : Type} [Fintype V] [DecidableEq V]

def word (σ : Equiv.Perm V) (c : V → Fin 3) (τ : Equiv.Perm V) (i : V) :=
  c (σ.symm (τ i))

def common (σ τ : Equiv.Perm V) := #{i | σ i = τ i}

private abbrev block (a c : V → Fin 3) (t : Fin 3) :=
  {i // a i = t} ≃ {i // c i = t}

private def hit (a c : V → Fin 3) (t : Fin 3) (i : {i // a i = t}) (j : {i // c i = t}) :=
  i.val = j.val

private instance (a c : V → Fin 3) (t : Fin 3)
    (i : {i // a i = t}) (j : {i // c i = t}) : Decidable (hit a c t i j) :=
  inferInstanceAs (Decidable (i.val = j.val))

private def points (z : ℝ) (a c : V → Fin 3) (t : Fin 3) (π : block a c t) :=
  reward z (hit a c t) π

private theorem points_nonneg (z : ℝ) (hz : 0 ≤ z) (a c : V → Fin 3) (t : Fin 3)
    (π : block a c t) : 0 ≤ points z a c t π := by
  apply prod_nonneg
  intro i _
  split <;> positivity

private theorem parts (z : ℝ) (σ : Equiv.Perm V) (a c : V → Fin 3)
    (τ : Equiv.Perm V) (π : ∀ t, block a c t)
    (h : ∀ t (i : {i // a i = t}), (π t i).val = σ.symm (τ i)) :
    (1+z)^common σ τ = ∏ t, points z a c t (π t) := by
  have h₀ : (1+z)^common σ τ =
      ∏ i, (1 + if σ i = τ i then z else 0) := by
    rw [common, ← prod_const, prod_filter]
    apply prod_congr rfl
    intro i _
    split <;> simp
  rw [h₀, ← Fintype.prod_fiberwise a]
  apply prod_congr rfl
  intro t _
  apply prod_congr rfl
  intro i _
  have e : hit a c t i (π t i) ↔ σ i = τ i := by
    rw [hit, h]
    exact σ.eq_symm_apply
  simp only [e]

def halves (n : ℕ) : ℕ := ((n+1)/2).factorial * (n/2).factorial

theorem blocks (z : ℝ) (hz : 0 ≤ z) (σ : Equiv.Perm V) (a c : V → Fin 3)
    (s : Finset (Equiv.Perm V)) (hs : ∀ τ ∈ s, word σ c τ = a) :
    (∑ τ ∈ s, (1+z)^common σ τ) ≤ (↑(∏ t, (count c t).factorial) : ℝ) * Real.exp (3*z) := by
  classical
  by_cases hem : s.Nonempty
  case neg => rw [not_nonempty_iff_eq_empty.mp hem, sum_empty]; positivity
  let restrict (τ : s) (t : Fin 3) : block a c t :=
    (τ.val.trans σ.symm).subtypeEquiv (fun i => by
      change a i = t ↔ word σ c τ i = t
      rw [hs τ τ.property])
  have inj : Function.Injective restrict := by
    intro τ υ h
    apply Subtype.ext
    apply Equiv.ext
    intro i
    apply σ.symm.injective
    exact congrArg Subtype.val (DFunLike.congr_fun (congrFun h (a i)) ⟨i,rfl⟩)
  have sizes (t : Fin 3) : count a t = count c t :=
    Fintype.card_congr (restrict ⟨hem.choose,hem.choose_spec⟩ t)
  calc
    _ ≤ ∑ π : ∀ t, block a c t, ∏ t, points z a c t (π t) := by
      rw [← sum_attach]
      refine sum_le_sum_of_injOn restrict inj.injOn (subset_univ _) ?_ ?_
      · intro τ _
        exact le_of_eq (parts z σ a c τ (restrict τ) (fun _ _ => rfl))
      · intro π _ _
        exact prod_nonneg (fun t _ => points_nonneg z hz a c t (π t))
    _ = ∏ t, ∑ π : block a c t, points z a c t π := (Fintype.prod_sum (points z a c)).symm
    _ ≤ ∏ t, ((count c t).factorial : ℝ) * Real.exp z := by
      apply prod_le_prod₀
      · exact fun t _ => sum_nonneg (fun π _ => points_nonneg z hz a c t π)
      intro t _
      rw [← sizes t]
      exact weight z hz (hit a c t) (fun i v w he he' => Subtype.ext (he.symm.trans he'))
    _ = _ := by
      rw [prod_mul_distrib, prod_const, card_univ, Fintype.card_fin,
        ← exp_times, ← Nat.cast_prod]
      norm_num only [Nat.cast_ofNat]

theorem one_word (z : ℝ) (hz : 0 ≤ z) (σ : Equiv.Perm V) (a c : V → Fin 3)
    (hc : Balanced c) (s : Finset (Equiv.Perm V)) (hs : ∀ τ ∈ s, word σ c τ = a) :
    (∑ τ ∈ s, (1+z)^common σ τ) ≤ halves (Fintype.card V) * Real.exp (3*z) := by
  exact le_trans (blocks z hz σ a c s hs)
    (mul_le_mul_of_nonneg_right (Nat.cast_le.mpr (balanced_cost _ hc)) (Real.exp_pos _).le)

def cost (n d : ℕ) (z : ℝ) := (volume n (3*d) : ℝ) * (halves n * Real.exp (3*z))

theorem nearby (z : ℝ) (hz : 0 ≤ z) (σ : Equiv.Perm V) (c : V → Fin 3)
    (hc : Balanced c) (s : Finset (Equiv.Perm V)) (d : ℕ)
    (hs : ∀ τ ∈ s, distance c (word σ c τ) ≤ 3*d) :
    (∑ τ ∈ s, (1+z)^common σ τ) ≤ cost (Fintype.card V) d z := by
  have h : ∀ τ ∈ s, word σ c τ ∈ ball c (3*d) :=
    fun τ hτ => mem_filter.mpr ⟨mem_univ _, hs τ hτ⟩
  rw [← sum_fiberwise_of_maps_to h]
  refine le_trans (sum_le_sum (fun a _ => one_word z hz σ a c hc _
    (fun τ hτ => (mem_filter.mp hτ).2))) ?_
  rw [cost, sum_const, nsmul_eq_mul]
  exact mul_le_mul_of_nonneg_right (Nat.cast_le.mpr (ball_card _ _)) (by positivity)

end Knowing.Split
