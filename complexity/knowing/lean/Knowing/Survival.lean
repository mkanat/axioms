import Knowing.Coins
import Knowing.Mixing

/-!
# Probabilities of passing one or two lists of tests

For two lists to pass on the same random graph, all edges of the two
permutations must be present. Coincidences save one required bit each.
The weighted count already includes exactly this factor.
-/

noncomputable section
namespace Knowing.Split
open Finset
variable {V : Type} [Fintype V] [DecidableEq V]

def edges (σ : Equiv.Perm V) := univ.image (fun i => (i,σ i))

theorem edges_size (σ : Equiv.Perm V) : (edges σ).card = Fintype.card V := by
  have hinj : Function.Injective (fun i => (i,σ i)) := fun _ _ h => congrArg Prod.fst h
  rw [edges, card_image_of_injective _ hinj, card_univ]

theorem mem_edges (σ : Equiv.Perm V) (e : V × V) : e ∈ edges σ ↔ σ e.1 = e.2 := by
  cases e
  simp [edges]

theorem edges_inter (σ τ : Equiv.Perm V) : (edges σ ∩ edges τ).card = common σ τ := by
  have eq : edges σ ∩ edges τ =
      (univ.filter (fun i => σ i = τ i)).image (fun i => (i,σ i)) := by
    ext ⟨i,j⟩
    simp [mem_edges]
    grind
  have hinj : Function.Injective (fun i => (i,σ i)) := fun _ _ h => congrArg Prod.fst h
  rw [eq, card_image_of_injective _ hinj]
  rfl

theorem pass_one {p : ℝ} (hp : 0 < p) (hp' : p ≤ 1)
    {d w : ℕ} {f : Triple V} {σ : Equiv.Perm V} {s : Tests V} (hs : Explains f d w σ s) :
    p ^ Fintype.card V * (1-p)^w ≤ prob p (survives s σ) := by
  have dis : Disjoint (edges σ) s.zeros := by
    apply disjoint_left.mpr
    intro e he
    obtain ⟨i,_,rfl⟩ := mem_image.mp he
    exact hs.legal i
  have eq : survives s σ = requires (edges σ) s.zeros := by
    funext G
    simp [survives,requires,edges]
  rw [eq, cylinder p _ _ dis, edges_size]
  exact mul_le_mul_of_nonneg_left
    (pow_le_pow_of_le_one (sub_nonneg.mpr hp') (by linarith) hs.misses) (by positivity)

theorem pass_two {p z : ℝ} (hp : 0 < p) (hp' : p ≤ 1) (hz : p⁻¹ = 1+z)
    (σ τ : Equiv.Perm V) (s u : Tests V) :
    prob p (fun G => survives s σ G ∧ survives u τ G) ≤
      (p ^ Fintype.card V)^2 * (1+z)^common σ τ := by
  have sub (G) (h : survives s σ G ∧ survives u τ G) :
      requires (edges σ ∪ edges τ) ∅ G := by
    refine ⟨?_, by simp⟩
    intro e he
    rcases mem_union.mp he with he | he
    · obtain ⟨i,_,rfl⟩ := mem_image.mp he
      exact h.1.1 i
    · obtain ⟨i,_,rfl⟩ := mem_image.mp he
      exact h.2.1 i
  refine le_trans (prob_mono hp.le hp' sub) (le_of_eq ?_)
  have size := card_union_add_card_inter (edges σ) (edges τ)
  rw [edges_size, edges_size, edges_inter] at size
  rw [cylinder p _ _ (disjoint_empty_right _), card_empty, pow_zero, mul_one, sq,
    ← pow_add, ← size, pow_add, ← hz, inv_pow, mul_assoc,
    mul_inv_cancel₀ (pow_ne_zero _ hp.ne'), mul_one]

/-- A counting estimate for one row of the second moment. -/
def RowBound (V : Type) [Fintype V] [DecidableEq V] (d w : ℕ) (z B : ℝ) :=
  ∀ (f : Triple V), Sound f → ∀ σ a, Explains f d w σ a →
    ∀ s : Finset (Equiv.Perm V),
    (∀ τ ∈ s, ∃ b G, Explains f d w τ b ∧ survives a σ G ∧ survives b τ G) →
      (∑ τ ∈ s, (1+z)^common σ τ) ≤ B

theorem hamming_bound {d w : ℕ} {z : ℝ} (hz : 0 ≤ z) :
    RowBound V d w z (cost (Fintype.card V) d z) := by
  intro f hf σ a hσ s hs
  refine nearby z hz σ _ hσ.balanced s d ?_
  intro τ hτ
  obtain ⟨_,_,hu,ss,su⟩ := hs τ hτ
  exact mixing hf hσ hu ss su

theorem pass_row {p z : ℝ} (hp : 0 < p) (hp' : p ≤ 1) (eq : p⁻¹ = 1+z)
    {d w : ℕ} {f : Triple V} (hf : Sound f) {B : ℝ} (bound : RowBound V d w z B)
    (s : Finset (Equiv.Perm V)) (a : Equiv.Perm V → Tests V)
    (ha : ∀ σ ∈ s, Explains f d w σ (a σ)) (σ : Equiv.Perm V) (hσ : σ ∈ s) :
    (∑ τ ∈ s, prob p (fun G => survives (a σ) σ G ∧ survives (a τ) τ G)) ≤
      (p ^ Fintype.card V)^2 * B := by
  classical
  let near (τ : Equiv.Perm V) := ∃ G, survives (a σ) σ G ∧ survives (a τ) τ G
  let t := s.filter near
  calc
    _ = ∑ τ ∈ t, prob p (fun G => survives (a σ) σ G ∧ survives (a τ) τ G) := by
      symm
      apply sum_subset (filter_subset _ _)
      intro τ hτ he
      have clash (G) : ¬ (survives (a σ) σ G ∧ survives (a τ) τ G) := by
        intro h
        exact he (mem_filter.mpr ⟨hτ, G,h⟩)
      simp [prob,clash]
    _ ≤ ∑ τ ∈ t, (p ^ Fintype.card V)^2 * (1+z)^common σ τ :=
      sum_le_sum (fun τ _ => pass_two hp hp' eq σ τ _ _)
    _ ≤ _ := by
      rw [← mul_sum]
      refine mul_le_mul_of_nonneg_left (bound f hf σ _ (ha σ hσ) t ?_) (sq_nonneg _)
      intro τ hτ
      obtain ⟨ht,G,h₁,h₂⟩ := mem_filter.mp hτ
      exact ⟨_,G,ha τ ht,h₁,h₂⟩

end Knowing.Split
