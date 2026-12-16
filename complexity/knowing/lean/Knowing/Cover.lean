import Knowing.Gates
import Mathlib.Data.Finset.Max
import Mathlib.Data.Fintype.Powerset

/-!
# Where a falling signal is unavoidable

Green is semantic. Flipping one green bit from zero to one can never
turn any available signal from true to false. This permits all possible
shared Boolean circuits, taking their green sets *after* construction.
-/

namespace Knowing.Matching

variable {V : Type}

def green (A : Set (Signal (Graph V))) : Graph V :=
  fun i j => ∀ f ∈ A, ∀ g h : Graph V, (∀ u v, g u v → h u v) →
    (∀ u v, (u,v) ≠ (i,j) → (g u v ↔ h u v)) → f g → f h

theorem rises_green [Fintype V] {A : Set (Signal (Graph V))}
    {f : Signal (Graph V)} (hf : f ∈ A) : rises (green A) f := by
  classical
  intro g h agree grow start
  let mix := fun (s : Finset (V × V)) i j => g i j ∨ ((i,j) ∈ s ∧ h i j)
  have step (s : Finset (V × V)) : f (mix s) := by
    induction s using Finset.induction_on with
    | empty => simpa [mix] using start
    | @insert e s _ ih =>
      obtain ⟨a,b⟩ := e
      by_cases ok : green A a b
      · refine ok f hf _ _ ?_ ?_ ih
        · intro i j t
          exact t.imp_right fun ⟨he, h'⟩ => ⟨Finset.mem_insert_of_mem he, h'⟩
        · intro i j ne
          simp [mix, ne]
      · have eq : mix (insert (a,b) s) = mix s := by
          funext i j
          by_cases e : (i,j) = (a,b)
          · obtain ⟨rfl, rfl⟩ := Prod.mk.inj e
            simp [mix, ← agree _ _ ok]
          · simp [mix, e]
        rwa [eq]
  have full : mix Finset.univ = h := by
    funext i j
    exact propext ⟨fun z => z.elim (grow i j) And.right, fun z => .inr ⟨Finset.mem_univ _, z⟩⟩
  rw [← full]
  exact step _

/-- No deletion. The set contains each distinct signal ever computed. -/
inductive Run (V : Type) : ℕ → Set (Signal (Graph V)) → Prop
  | start : Run V 0 (inputs V)
  | join {n A a b} (conj : Bool) (h : Run V n A) (ha : a ∈ A) (hb : b ∈ A) :
      Run V (n+1) (insert (binaryGate conj a b) A)
  | invert {n A a} (h : Run V n A) (ha : a ∈ A) :
      Run V (n+1) (insert (fun g => ¬a g) A)

private theorem Run.simulate {u : Graph V} {s : ℕ} {A : Set (Signal (Graph V))}
    (h : Run V s A) (ok : ∀ a ∈ A, rises u a) :
    ∃ B, Gates (inputs V ∪ advice u) s B ∧ A ⊆ B ∧ advice u ⊆ B := by
  induction h with
  | start =>
    exact ⟨_, .start, Set.subset_union_left, Set.subset_union_right⟩
  | @join n A a b op _ ha hb ih =>
    have sub := Set.subset_insert (binaryGate op a b) A
    obtain ⟨B, built, ab, red⟩ := ih fun x hx => ok x (sub hx)
    exact ⟨_, .join op built (ab ha) (ab hb), Set.insert_subset_insert ab,
      Set.Subset.trans red (Set.subset_insert _ _)⟩
  | @invert n A a _ ha ih =>
    have sub := Set.subset_insert (fun g => ¬a g) A
    obtain ⟨B, built, ab, red⟩ := ih fun x hx => ok x (sub hx)
    have inv := stable_not (ok a (sub ha)) (ok _ (Set.mem_insert _ _))
    -- Pad by one AND to preserve the original count. The NOT value is free.
    exact ⟨_, .join true built (ab ha) (ab ha),
      Set.Subset.trans (Set.insert_subset (red inv) ab) (Set.subset_insert _ _),
      Set.Subset.trans red (Set.subset_insert _ _)⟩

private def disjointEdges (u : Graph V) (M : Finset (V × V)) : Prop :=
  (∀ e ∈ M, u e.1 e.2) ∧ Set.InjOn Prod.fst (M : Set (V × V)) ∧
    Set.InjOn Prod.snd (M : Set (V × V))

/-- A finite implication. Supply a size lower bound only for the *small*
monotone problem. The conclusion locates every green input of the large,
unrestricted circuit in fewer than k² rows and fewer than k² columns. -/
theorem cover [Fintype V] {m s : ℕ} {A : Set (Signal (Graph V))}
    (space : (m+1)*(m+1) + (m+1)*m ≤ Fintype.card V)
    (hard : ¬ Computes (inputs (Fin (m+1))) s perfect)
    (run : Run V s A) (output : perfect ∈ A) :
    ∃ rows cols : Finset V, rows.card < (m+1)*(m+1) ∧ cols.card < (m+1)*(m+1) ∧
      ∀ i j, green A i j → i ∈ rows ∨ j ∈ cols := by
  classical
  obtain ⟨B, built, ab, _⟩ := run.simulate (u := green A) fun _ h => rises_green h
  let u := green A
  let family := Finset.univ.filter (disjointEdges u)
  have nonempty : family.Nonempty := ⟨∅, by simp [family, disjointEdges]⟩
  obtain ⟨M, good, largest⟩ := Finset.exists_max_image family Finset.card nonempty
  obtain ⟨onGreen, left, right⟩ := (Finset.mem_filter.mp good).2
  have small : M.card < (m+1)*(m+1) := by
    by_contra! big
    have le : Fintype.card (Cell m) ≤ Fintype.card M := by
      simpa [Cell] using big
    obtain ⟨f⟩ := Function.Embedding.nonempty_of_card_le le
    apply hard
    apply switch_bound u space (fun z => (f z).val.1) (fun z => (f z).val.2)
    · exact fun _ _ e => f.injective (Subtype.ext (left (f _).property (f _).property e))
    · exact fun _ _ e => f.injective (Subtype.ext (right (f _).property (f _).property e))
    · exact fun z => onGreen _ (f z).property
    · exact ⟨B, built, ab output⟩
  refine ⟨M.image Prod.fst, M.image Prod.snd, lt_of_le_of_lt Finset.card_image_le small,
    lt_of_le_of_lt Finset.card_image_le small, ?_⟩
  intro i j available
  by_contra! missing
  have fresh : (i,j) ∉ M := fun he => missing.1 (Finset.mem_image_of_mem _ he)
  have bigger : insert (i,j) M ∈ family := by
    apply Finset.mem_filter.mpr
    refine ⟨Finset.mem_univ _, ?_⟩
    unfold disjointEdges
    rw [Finset.coe_insert, Set.injOn_insert fresh, Set.injOn_insert fresh]
    refine ⟨?_, ⟨left, ?_⟩, ⟨right, ?_⟩⟩
    · intro e he
      rcases Finset.mem_insert.mp he with rfl | he
      · exact available
      · exact onGreen e he
    · exact fun ⟨e, he, eq⟩ => missing.1 (Finset.mem_image.mpr ⟨e, he, eq⟩)
    · exact fun ⟨e, he, eq⟩ => missing.2 (Finset.mem_image.mpr ⟨e, he, eq⟩)
  have no := largest _ bigger
  rw [Finset.card_insert_of_notMem fresh] at no
  omega

end Knowing.Matching
