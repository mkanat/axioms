import Reverse.Basic

/-!
# Restricting a shortest reconstruction to its support

If the targets connect D, a reconstruction of size |D| - 1 cannot afford
to visit a difference outside D. This keeps small examples valid in larger
universes, even when a competing explanation uses a different ranking.
-/

namespace Reverse
open Finset Inference

variable {D : Finset V} {T K L : Finset Q} {s : V → ℝ} {n : ℕ}

/-- A cut respected by all the edges of a chain cannot split its ends. -/
theorem chain_cut {S : Finset V} (closed : Closed (fun _ => 0) L S)
    {a b : V} {m : ℕ} (path : Chain s L a b m) : a ∈ S ↔ b ∈ S := by
  induction path with
  | start => rfl
  | @step y z l e _ he j _ ih =>
    exact ih.trans ⟨fun h => closed e he _ _ j h le_rfl,
      fun h => closed e he _ _ (Or.symm j) h le_rfl⟩

theorem forced_cut {S : Finset V} (closed : Closed (fun _ => 0) L S)
    {a b : V} (f : Forces s L a b) : a ∈ S ↔ b ∈ S := by
  rcases le_total (s a) (s b) with h | h
  · obtain ⟨_,_,p⟩ := (shortest_chain h L L.card).mp ⟨_,Subset.rfl,le_rfl,f⟩
    exact chain_cut closed p
  · obtain ⟨_,_,p⟩ := (shortest_chain h L L.card).mp ⟨_,Subset.rfl,le_rfl,f.symm⟩
    exact (chain_cut closed p).symm

theorem connected_of_describes (con : Connected D T) (desc : Describes s L T) :
    Connected D L := by
  intro S closed
  apply con S
  intro e he a b j ha _
  exact (forced_cut closed (j.forces (desc _ he))).mp ha

theorem connected_lower (con : Connected D L) : D.card - 1 ≤ L.card :=
  minimum_lower (r := fun _ => 0) con (fun _ he _ h => h _ he)

theorem restrict_support (con : Connected D L) (ne : D.Nonempty)
    (legal : L ⊆ questions (diffs n)) (size : L.card + 1 ≤ D.card) :
    L ⊆ questions D := by
  obtain ⟨x,hx⟩ := ne
  obtain ⟨S,M,sub,root,closed,card,_⟩ := grow (fun _ => 0) L x
  have eq : D = S := eq_of_subset_of_card_le (con S closed x hx root)
    (by rw [card]; exact (Nat.succ_le_succ (card_le_card sub)).trans size)
  subst S
  have rest : Connected D (L ∩ questions D) := by
    intro R hR y hy h
    have cut : Closed (fun _ => 0) L (R ∩ D) := by
      intro e he a b j ha hle
      obtain ⟨haR,haD⟩ := mem_inter.mp ha
      have hbD := closed e he a b j haD hle
      have eD : e ∈ questions D := by
        apply mem_filter.mpr
        refine ⟨mem_product.mpr ?_,(mem_filter.mp (legal he)).2⟩
        rcases j with rfl | rfl <;> exact ⟨by assumption, by assumption⟩
      exact mem_inter.mpr ⟨hR e (mem_inter.mpr ⟨he,eD⟩) _ _ j haR hle,hbD⟩
    exact (con _ cut y hy (mem_inter.mpr ⟨h,hy⟩)).trans inter_subset_left
  have eql := eq_of_subset_of_card_le (inter_subset_left (s₁ := L) (s₂ := questions D))
    (show L.card ≤ (L ∩ questions D).card from by have := connected_lower rest; omega)
  exact eql ▸ inter_subset_right (s₁ := L) (s₂ := questions D)

end Reverse
