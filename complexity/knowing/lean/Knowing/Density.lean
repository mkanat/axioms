import Knowing.Window

/-!
# A finite transfer from unrestricted traces to monotone circuits

The permutation used as the reference is averaged independently of the
internal permutation. Their product is uniform on the large side. This
avoids charging a reduction for finding the right retained subproblem.
-/

noncomputable section
open scoped Classical
namespace Knowing.Split
open Matching Finset Window

variable {V : Type} [DecidableEq V] [Fintype V]

def narrow (a : Form V) (w : ℕ) (σ : Equiv.Perm V) :=
  ∃ D Z S, Trace false σ D Z a S ∧ Z.card ≤ w ∧ ∀ i, (i,σ i) ∉ Z

def narrowSet (a : Form V) (w : ℕ) := univ.filter (narrow a w)

def hits (a : Form V) : ℝ :=
  ∑ σ : Equiv.Perm V, if a.holds false (matrix σ) then (1:ℝ) else 0

def Density (V : Type) [DecidableEq V] [Fintype V] (s : ℕ) (δ : ℝ) :=
  ∀ a : Form V, a.positive → Certified a → a.nodes.card ≤ s →
    hits a ≤ δ * Fintype.card (Equiv.Perm V)

omit [DecidableEq V] in
theorem rows_size (H : V → Bool) : Fintype.card (Rows H) = (chosen H).card :=
  Fintype.card_subtype _

private theorem average (H : V → Bool) (P : Equiv.Perm V → Prop)
    {δ : ℝ} (bound : ∀ ρ, (∑ π : Equiv.Perm (Rows H),
      if P (complete H ρ π) then (1:ℝ) else 0) ≤ δ * Fintype.card (Equiv.Perm (Rows H))) :
    (∑ σ : Equiv.Perm V, if P σ then (1:ℝ) else 0) ≤ δ * Fintype.card (Equiv.Perm V) := by
  let value (σ : Equiv.Perm V) := if P σ then (1:ℝ) else 0
  let small := Equiv.Perm (Rows H)
  have pos : (0:ℝ) < Fintype.card small := Nat.cast_pos.mpr Fintype.card_pos
  have eq (π : small) : ∑ ρ, value (complete H ρ π) = ∑ σ, value σ :=
    Fintype.sum_equiv (Equiv.mulRight (Equiv.Perm.ofSubtype π)) _ _ (fun _ => rfl)
  refine (mul_le_mul_iff_right₀ pos).mp ?_
  calc
    _ = ∑ π : small, ∑ ρ, value (complete H ρ π) := by
      simp_rw [eq]
      rw [sum_const,card_univ,nsmul_eq_mul]
    _ ≤ _ := by
      rw [sum_comm]
      refine le_trans (sum_le_sum (fun ρ _ => bound ρ)) ?_
      rw [sum_const,card_univ,nsmul_eq_mul]
      unfold small
      exact le_of_eq (by ring)

/-- Expected number of permutations surviving a random test, in two orders. -/
private theorem double_count {p : ℝ} (hp : 0 ≤ p) (hp' : p ≤ 1)
    (s : Finset (Equiv.Perm V)) (ok : Equiv.Perm V → (V → Bool) → Prop)
    {α β : ℝ} (lower : ∀ σ ∈ s, α ≤ prob p (ok σ))
    (upper : ∀ H, (∑ σ ∈ s, if ok σ H then (1:ℝ) else 0) ≤ β) : s.card * α ≤ β := by
  calc
    _ ≤ ∑ σ ∈ s, prob p (ok σ) := by
      rw [← nsmul_eq_mul,← sum_const]
      exact sum_le_sum lower
    _ = ∑ H, mass p H * (∑ σ ∈ s, if ok σ H then (1:ℝ) else 0) := by
      unfold prob
      rw [sum_comm]
      apply sum_congr rfl
      intro H _
      rw [mul_sum]
      apply sum_congr rfl
      intro σ _
      by_cases h : ok σ H <;> simp [h]
    _ ≤ ∑ H : V → Bool, mass p H * β :=
      sum_le_sum (fun H _ => mul_le_mul_of_nonneg_left (upper H) (mass_nonneg hp hp' H))
    _ = β := by rw [← sum_mul,mass_sum,one_mul]

theorem density_transfer {a : Form V} (ok : Certified a) (w k : ℕ)
    {p δ : ℝ} (hp : 0 ≤ p) (hp' : p ≤ 1) (hd : 0 ≤ δ)
    (hard : ∀ H : V → Bool, k ≤ (chosen H).card → Density (Rows H) a.nodes.card δ) :
    (narrowSet a w).card * hitRate (Fintype.card V) k w p ≤
      δ * Fintype.card (Equiv.Perm V) := by
  have pick (σ) : ∃ Z, narrow a w σ →
      (∃ D S, Trace false σ D Z a S) ∧ Z.card ≤ w ∧ ∀ i, (i,σ i) ∉ Z := by
    by_cases h : narrow a w σ
    · obtain ⟨D,Z,S,tr,le,legal⟩ := h
      exact ⟨Z,fun _ => ⟨⟨D,S,tr⟩,le,legal⟩⟩
    · exact ⟨∅,fun t => (h t).elim⟩
  choose Z hZ using pick
  let safe (σ : Equiv.Perm V) (H : V → Bool) := k ≤ (chosen H).card ∧ clean σ (Z σ) H
  refine double_count hp hp' _ safe ?_ ?_
  · intro σ hσ
    obtain ⟨_,hw,legal⟩ := hZ σ (mem_filter.mp hσ).2
    exact sampling hp hp' k σ (Z σ) legal hw
  intro H
  by_cases large : k ≤ (chosen H).card
  case neg => simpa [safe,large] using mul_nonneg hd (Nat.cast_nonneg (α := ℝ) (Fintype.card (Equiv.Perm V)))
  let P (σ) := narrow a w σ ∧ safe σ H
  refine le_trans (le_of_eq ?_) (average H P ?_)
  · rw [narrowSet,sum_filter]
    apply sum_congr rfl
    intro σ _
    by_cases h : narrow a w σ <;> simp [P,h]
  intro ρ
  have le := hard H large (reduce H ρ a) (a.sub_positive _ _) (sound H ρ ok) (a.sub_size _ _)
  refine le_trans ?_ le
  apply sum_le_sum
  intro π _
  by_cases h : P (complete H ρ π)
  · obtain ⟨⟨_,_,tr⟩,_,legal⟩ := hZ _ h.1
    have accepted := keeps H ρ π tr legal h.2.2
    simp [h,accepted]
  · rw [ite_eq_right h]
    split <;> norm_num

end Knowing.Split
