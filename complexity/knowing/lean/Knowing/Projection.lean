import Mathlib.Data.Fintype.EquivFin
import Mathlib.Data.Fintype.Sum
import Mathlib.Data.Fintype.Prod
import Mathlib.Logic.Equiv.Fin.Basic

/-!
# Put a smaller matching problem on vertex-disjoint switches

Both sides of the larger graph have k² real vertices and k(k-1) dummy
vertices. The only edges whose presence can depend on the small graph
are the k² disjoint real-to-real edges. Here k = m + 1.
-/

namespace Knowing.Matching

abbrev Graph (V : Type) := V → V → Prop

def perfect {V : Type} (g : Graph V) : Prop :=
  ∃ σ : Equiv.Perm V, ∀ i, g i (σ i)

abbrev Side (m : ℕ) :=
  (Fin (m+1) × Fin (m+1)) ⊕ (Fin (m+1) × Fin m)

variable {m : ℕ}

def stretch (g : Graph (Fin (m+1))) : Graph (Side m)
  | .inl a, .inl b => a = b ∧ g a.1 a.2
  | .inl a, .inr b => a.1 = b.1
  | .inr a, .inl b => a.1 = b.2
  | .inr _, .inr _ => False

/-- Every group of m+1 left real vertices must use a real-to-real edge. -/
private theorem selected {g : Graph (Fin (m+1))} (σ : Equiv.Perm (Side m))
    (h : ∀ a, stretch g a (σ a)) (i : Fin (m+1)) :
    ∃ j, σ (.inl (i,j)) = .inl (i,j) ∧ g i j := by
  by_contra! bad
  have dummy (j : Fin (m+1)) : ∃ t, σ (.inl (i,j)) = .inr (i,t) := by
    have edge := h (.inl (i,j))
    cases e : σ (.inl (i,j)) with
    | inl b =>
      rw [e] at edge
      obtain ⟨rfl, allowed⟩ := (show (i,j) = b ∧ g i j from edge)
      exact (bad j e allowed).elim
    | inr b =>
      rw [e] at edge
      exact ⟨b.2, by rw [show i = b.1 from edge]⟩
  choose f eq using dummy
  have inj : Function.Injective f := by
    intro j k he
    have a := σ.injective ((eq j).trans (by rw [he, ← eq k]))
    exact (Prod.mk.inj (Sum.inl.inj a)).2
  have := Fintype.card_le_of_injective f inj
  simp at this
  omega

private theorem one_missing (f : Fin m → Fin (m+1)) (h : Function.Injective f)
    {a b : Fin (m+1)} (ha : ∀ t, f t ≠ a) (hb : ∀ t, f t ≠ b) : a = b := by
  let code (t) := (finSuccAboveEquiv a).symm ⟨f t, ha t⟩
  have inj : Function.Injective code := by
    intro x y e
    exact h (congrArg Subtype.val ((finSuccAboveEquiv a).symm.injective e))
  by_contra ne
  obtain ⟨t, ht⟩ := Finite.surjective_of_injective inj ((finSuccAboveEquiv a).symm ⟨b, Ne.symm ne⟩)
  exact hb t (congrArg Subtype.val ((finSuccAboveEquiv a).symm.injective ht))

/-- All but one real vertex in each column group receive a dummy edge. -/
private theorem unique {g : Graph (Fin (m+1))} (σ : Equiv.Perm (Side m))
    (h : ∀ a, stretch g a (σ a)) (j i k : Fin (m+1))
    (a : σ (.inl (i,j)) = .inl (i,j)) (b : σ (.inl (k,j)) = .inl (k,j)) : i = k := by
  have dummy (t : Fin m) : ∃ u, σ (.inr (j,t)) = .inl (u,j) := by
    have edge := h (.inr (j,t))
    cases e : σ (.inr (j,t)) with
    | inl v =>
      rw [e] at edge
      exact ⟨v.1, by rw [show j = v.2 from edge]⟩
    | inr v =>
      rw [e] at edge
      exact False.elim edge
  choose f eq using dummy
  have inj : Function.Injective f := by
    intro t u he
    have w := σ.injective ((eq t).trans (by rw [he, ← eq u]))
    exact (Prod.mk.inj (Sum.inr.inj w)).2
  have miss (x) (e : σ (.inl (x,j)) = .inl (x,j)) (t) : f t ≠ x := by
    intro he
    have w := σ.injective ((eq t).trans (by rw [he, ← e]))
    contradiction
  exact one_missing f inj (miss i a) (miss k b)

private def route (π : Equiv.Perm (Fin (m+1))) : Side m → Side m
  | .inl (i,j) =>
    if h : j = π i then .inl (i,j) else .inr (i, (finSuccAboveEquiv (π i)).symm ⟨j,h⟩)
  | .inr (j,t) => .inl ((π.symm j).succAbove t, j)

private theorem route_injective (π : Equiv.Perm (Fin (m+1))) :
    Function.Injective (route π) := by
  have different (i j k t) : route π (.inl (i,j)) ≠ route π (.inr (k,t)) := by
    simp only [route]
    split
    next he =>
      rintro h
      obtain ⟨hi, rfl⟩ := Prod.mk.inj (Sum.inl.inj h)
      rw [he, π.symm_apply_apply] at hi
      exact (Fin.succAbove_ne _ _) hi.symm
    · simp
  rintro (⟨i,j⟩|⟨j,t⟩) (⟨k,l⟩|⟨l,u⟩) e
  · simp only [route] at e
    split at e <;> split at e
    · exact e
    · contradiction
    · contradiction
    · have h := Sum.inr.inj e
      obtain rfl := congrArg Prod.fst h
      have s := (finSuccAboveEquiv (π i)).symm.injective (congrArg Prod.snd h)
      exact congrArg Sum.inl (Prod.ext rfl (congrArg Subtype.val s))
  · exact (different i j l u e).elim
  · exact (different k l j t e.symm).elim
  · obtain ⟨h, rfl⟩ := Prod.mk.inj (Sum.inl.inj e)
    rw [Fin.succAbove_right_injective h]

theorem stretch_iff (g : Graph (Fin (m+1))) : perfect (stretch g) ↔ perfect g := by
  constructor
  · rintro ⟨σ, h⟩
    choose f fixed edge using selected σ h
    have inj : Function.Injective f := by
      intro i k e
      apply unique σ h (f i) i k (fixed i)
      rw [e]
      exact fixed k
    exact ⟨Equiv.ofBijective f ⟨inj, Finite.surjective_of_injective inj⟩, edge⟩
  · rintro ⟨π, h⟩
    have inj := route_injective π
    refine ⟨Equiv.ofBijective (route π) ⟨inj, Finite.surjective_of_injective inj⟩, ?_⟩
    rintro (⟨i,j⟩|⟨j,t⟩)
    · change stretch g (.inl (i,j)) (route π (.inl (i,j)))
      simp only [route]
      split
      next he => exact ⟨rfl, he.symm ▸ h i⟩
      · rfl
    · rfl

end Knowing.Matching
