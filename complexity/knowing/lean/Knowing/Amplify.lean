import Knowing.Translate

/-!
# From partial coverage of permutations to a full monotone decider

Greedily OR in translated copies. If a fraction δ is covered, each step
can shrink the remaining set by a factor at most 1-δ. Once every
permutation is covered, upward closure gives all positive inputs.
-/

noncomputable section
namespace Knowing.Split
open Matching Finset Window
variable {V : Type} [Fintype V] [DecidableEq V]

private theorem grow {a : Form V} (ha : a.positive) (ok : Certified a)
    {δ : ℝ} (hd : δ ≤ 1) (many : δ * Fintype.card (Equiv.Perm V) ≤ hits a) (r : ℕ) :
    ∃ b : Form V, b.positive ∧ Certified b ∧ b.nodes.card ≤ r*(a.nodes.card+1) ∧
      ((missed b).card : ℝ) ≤ Fintype.card (Equiv.Perm V) * (1-δ)^r := by
  induction r with
  | zero =>
    refine ⟨.const false,trivial,fun _ h => (Bool.false_ne_true h).elim,
      by simp [Form.nodes],?_⟩
    simp [missed,Form.holds]
  | succ r ih =>
    obtain ⟨b,hb,bok,size,left⟩ := ih
    obtain ⟨ρ,next⟩ := greedy_move b ha many
    refine ⟨.either b (move a ρ),⟨hb,a.sub_positive _ _⟩,
      fun g h => Or.elim h (bok g) (move_sound ha ok ρ g),?_,?_⟩
    · have sub : (move a ρ).nodes.card ≤ a.nodes.card := a.sub_size _ _
      rw [Form.nodes,Nat.succ_mul]
      refine le_trans (card_insert_le _ _) ?_
      have := card_union_le b.nodes (move a ρ).nodes
      omega
    · rw [pow_succ,← mul_assoc]
      exact le_trans next (mul_le_mul_of_nonneg_right left (sub_nonneg.mpr hd))

/-- Finite monotone hardness hypothesis. The analytic lower bound on
these ordinary fan-in-two monotone circuits is used only in the paper. -/
def Hard (V : Type) [DecidableEq V] (s : ℕ) :=
  ¬∃ a : Form V, a.positive ∧ a.nodes.card ≤ s ∧ ∀ g, a.holds false g ↔ perfect g

theorem amplify {s r : ℕ} (hard : Hard V (r*(s+1))) {δ : ℝ} (hd : δ ≤ 1)
    (small : (Fintype.card (Equiv.Perm V) : ℝ)*(1-δ)^r < 1) : Density V s δ := by
  classical
  intro a ha ok size
  by_contra! big
  obtain ⟨b,hb,bok,cost,tiny⟩ := grow ha ok hd big.le r
  have near : (missed b).card < 1 := by exact_mod_cast lt_of_le_of_lt tiny small
  have done : missed b = ∅ := card_eq_zero.mp (by omega)
  apply hard
  refine ⟨b,hb,cost.trans (Nat.mul_le_mul_left _ (by omega)),fun g => ⟨bok g,?_⟩⟩
  rintro ⟨σ,hσ⟩
  have yes : b.holds false (matrix σ) := by
    by_contra ne
    have e : σ ∈ missed b := mem_filter.mpr ⟨mem_univ _,ne⟩
    rw [done] at e
    exact notMem_empty _ e
  exact Form.mono hb (fun i j h => (show σ i = j from h) ▸ hσ i) yes

theorem from_hardness {a : Form V} (ok : Certified a) (w k : ℕ)
    {p δ : ℝ} (hp : 0 ≤ p) (hp' : p ≤ 1) (hd : 0 ≤ δ) (hd' : δ ≤ 1)
    (hard : ∀ H : V → Bool, k ≤ (chosen H).card →
      ∃ r : ℕ, Hard (Rows H) (r*(a.nodes.card+1)) ∧
        ((chosen H).card.factorial : ℝ) * (1-δ)^r < 1) :
    (narrowSet a w).card * hitRate (Fintype.card V) k w p ≤
      δ * Fintype.card (Equiv.Perm V) := by
  refine density_transfer ok w k hp hp' hd ?_
  intro H hH
  obtain ⟨r,h₁,h₂⟩ := hard H hH
  refine amplify h₁ hd' ?_
  rwa [Fintype.card_perm, rows_size]

end Knowing.Split
