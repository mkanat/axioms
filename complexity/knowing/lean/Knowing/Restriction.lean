import Knowing.Projection

/-!
# Pinning all but a scattered set of edges

Pad and relabel the matching gadget to use prescribed edges of any larger
bipartite graph. No off-diagonal input to the gadget depends on the small graph.
-/

namespace Knowing.Matching
variable {U V W : Type} {m : ℕ}

def padded (W : Type) (g : Graph U) : Graph (U ⊕ W)
  | .inl i, .inl j => g i j
  | .inr i, .inr j => i = j
  | _, _ => False

theorem padded_iff [Finite U] (g : Graph U) : perfect (padded W g) ↔ perfect g := by
  constructor
  · rintro ⟨π, h⟩
    have left (i : U) : ∃ j, π (.inl i) = .inl j ∧ g i j := by
      have edge := h (.inl i)
      cases e : π (.inl i) with
      | inl j => rw [e] at edge; exact ⟨j, rfl, edge⟩
      | inr j => rw [e] at edge; exact False.elim edge
    choose f fixed ok using left
    have inj : Function.Injective f := by
      intro i j e
      exact Sum.inl.inj (π.injective ((fixed i).trans (by rw [e, ← fixed j])))
    exact ⟨Equiv.ofBijective f ⟨inj, Finite.surjective_of_injective inj⟩, ok⟩
  · rintro ⟨π, h⟩
    exact ⟨Equiv.sumCongr π (Equiv.refl W), fun i => by
      rcases i with i | i
      · exact h i
      · rfl⟩

def relabel (a b : U ≃ V) (g : Graph U) : Graph V :=
  fun i j => g (a.symm i) (b.symm j)

theorem relabel_iff (a b : U ≃ V) (g : Graph U) :
    perfect (relabel a b g) ↔ perfect g := by
  constructor
  · rintro ⟨π, h⟩
    refine ⟨(a.trans π).trans b.symm, fun i => ?_⟩
    simpa [relabel] using h (a i)
  · rintro ⟨π, h⟩
    refine ⟨(a.symm.trans π).trans b, fun i => ?_⟩
    simpa [relabel] using h (a.symm i)

abbrev Cell (m : ℕ) := Fin (m+1) × Fin (m+1)

def place (W : Type) (a : Cell m) : Side m ⊕ W := .inl (.inl a)

private theorem extend [Fintype V] [Fintype W]
    (card : Fintype.card (Side m ⊕ W) = Fintype.card V)
    {p : Cell m → V} (hp : Function.Injective p) :
    ∃ a : (Side m ⊕ W) ≃ V, ∀ z, a (place W z) = p z := by
  classical
  let f : (Side m ⊕ W) → V
    | .inl (.inl z) => p z
    | _ => p (0,0)
  have into : Set.MapsTo f (Set.range (place W)) (Finset.univ : Finset V) := by
    intro i _
    simp
  have inj : Set.InjOn f (Set.range (place W)) := by
    rintro _ ⟨z, rfl⟩ _ ⟨w, rfl⟩ h
    exact congrArg (place W) (hp h)
  obtain ⟨a, ha⟩ := Set.MapsTo.exists_equiv_extend_of_card_eq (by simpa using card) into inj
  exact ⟨a.trans ⟨Subtype.val, fun v => ⟨v, Finset.mem_univ v⟩, fun _ => rfl, fun _ => rfl⟩, fun z => ha _ ⟨z, rfl⟩⟩

/-- A coordinate projection using k² prescribed disjoint edges. -/
structure Restriction (m : ℕ) (V : Type) (green : Graph V) where
  apply : Graph (Fin (m+1)) → Graph V
  correct : ∀ g, perfect (apply g) ↔ perfect g
  coordinate : ∀ i j, (∃ u v, ∀ g, apply g i j ↔ g u v) ∨ (∀ g h, apply g i j ↔ apply h i j)
  fixed : ∀ i j, ¬green i j → ∀ g h, apply g i j ↔ apply h i j

theorem restrict [Fintype V] (green : Graph V)
    (space : (m+1)*(m+1) + (m+1)*m ≤ Fintype.card V)
    (a b : Cell m → V) (ha : Function.Injective a) (hb : Function.Injective b)
    (pass : ∀ z, green (a z) (b z)) : Nonempty (Restriction m V green) := by
  let W := Fin (Fintype.card V - Fintype.card (Side m))
  have size : Fintype.card (Side m) ≤ Fintype.card V := by
    simpa only [Side, Fintype.card_sum, Fintype.card_prod, Fintype.card_fin] using space
  have card : Fintype.card (Side m ⊕ W) = Fintype.card V := by
    rw [Fintype.card_sum, Fintype.card_fin, Nat.add_sub_of_le size]
  obtain ⟨l, hl⟩ := extend card ha
  obtain ⟨r, hr⟩ := extend card hb
  let copy := fun g : Graph (Fin (m+1)) => relabel l r (padded W (stretch g))
  have classify (i j : V) :
      (green i j ∧ ∃ u v, ∀ g, copy g i j ↔ g u v) ∨
      (∀ g h, copy g i j ↔ copy h i j) := by
    obtain ⟨x, rfl⟩ := l.surjective i
    obtain ⟨y, rfl⟩ := r.surjective j
    simp only [copy, relabel, Equiv.symm_apply_apply]
    rcases x with ((x|x)|x) <;> rcases y with ((y|y)|y) <;>
      try exact .inr (fun _ _ => Iff.rfl)
    by_cases e : x = y
    · subst y
      exact .inl ⟨by simpa only [← hl, ← hr, place] using pass x,
        x.1, x.2, fun _ => and_iff_right rfl⟩
    · exact .inr (fun _ _ => by simp [padded, stretch, e])
  exact ⟨⟨copy, fun g => (relabel_iff ..).trans ((padded_iff ..).trans (stretch_iff g)),
    fun i j => (classify i j).imp_left And.right,
    fun i j h => (classify i j).resolve_left fun bad => h bad.1⟩⟩

end Knowing.Matching
