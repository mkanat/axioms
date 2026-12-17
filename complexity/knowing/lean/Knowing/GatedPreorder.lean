import Knowing.OracleLabels

/-! # A single closed gate isolates a prescribed finite preorder -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Cuts

/-- All positive vertices can have optional arrows. To affect a vertex
above m, any such arrow must get past gate m. -/
def gated (G : ℕ → Prop) (X : ℕ → ℕ → Prop) (i j : ℕ) :=
  i = 0 ∨ (X i j ∧ ∀ s < max i j, G s)

structure Prefix (D : ℕ → ℕ → Prop) (m : ℕ) : Prop where
  refl : ∀ i ≤ m, D i i
  trans : ∀ i j k, i ≤ m → j ≤ m → k ≤ m → D i j → D j k → D i k
  least : ∀ i ≤ m, D 0 i

variable {G : ℕ → Prop} {X D : ℕ → ℕ → Prop} {i j m : ℕ}

/-- Backwards propagation rules out even a long detour through arbitrarily
large vertices. The actual edge switches outside the prefix are immaterial. -/
theorem no_return (gate : ¬G m) (agrees : ∀ i j, i ≤ m → j ≤ m → X i j → D i j)
    (ord : Prefix D m) (path : Relation.ReflTransGen (gated G X) i j) (small : j ≤ m) :
    i ≤ m ∧ D i j := by
  induction path with
  | refl => exact ⟨small,ord.refl i small⟩
  | @tail a b _ h ih =>
    have one : a ≤ m ∧ D a b := by
      rcases h with z | ⟨e,gs⟩
      · subst a
        exact ⟨Nat.zero_le _,ord.least b small⟩
      have le : a ≤ m := by
        by_contra! gt
        exact gate (gs m (gt.trans_le (le_max_left _ _)))
      exact ⟨le,agrees a b le small e⟩
    obtain ⟨hi,d⟩ := ih one.1
    exact ⟨hi,ord.trans i a b hi one.1 small d one.2⟩

theorem prescribe (on : ∀ s < m, G s) (off : ¬G m)
    (agrees : ∀ i j, i ≤ m → j ≤ m → (X i j ↔ D i j)) (ord : Prefix D m)
    (hi : i ≤ m) (hj : j ≤ m) :
    Relation.ReflTransGen (gated G X) i j ↔ D i j := by
  constructor
  · intro path
    exact (no_return off (fun i j a b => (agrees i j a b).mp) ord path hj).2
  intro d
  exact .single (Or.inr ⟨(agrees i j hi hj).mpr d,
    fun s hs => on s (hs.trans_le (max_le hi hj))⟩)

theorem standard_world (off : ∀ i j, ¬X i j) (G : ℕ → Prop) (i j : ℕ) :
    Relation.ReflTransGen (gated G X) i j ↔ i = 0 ∨ i = j := by
  constructor
  · intro h
    induction h with
    | refl => exact Or.inr rfl
    | @tail a b _ h ih =>
      have eq : a = 0 := h.resolve_right (fun p => off a b p.1)
      exact Or.inl (ih.elim id (fun hi => hi.trans eq))
  rintro (z | rfl)
  · exact .single (Or.inl z)
  exact .refl

end Cuts

end Knowing.MarkedOracle
