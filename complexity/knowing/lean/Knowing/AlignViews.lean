import Knowing.OverlapTest

/-! # Using rigidity to align the two reconstructions with one permutation -/

noncomputable section
namespace Knowing.GuardProfile
open Finset
open scoped Classical

namespace View
variable {X B I : Type} [Fintype I] {k d : ℕ}
    {a b : View (X ⊕ B) I}

theorem restrict_left [Fintype X] (σ : Equiv.Perm (X ⊕ B))
    (fix : ∀ t, σ (.inr t) = .inr t) :
    ∃ π : Equiv.Perm X, ∀ z, σ z = Sum.map π id z := by
  have left (x : X) : ∃ y, σ (.inl x) = .inl y := by
    cases eq : σ (.inl x) with
    | inl y => exact ⟨y,rfl⟩
    | inr t => exact False.elim (Sum.inl_ne_inr (σ.injective (eq.trans (fix t).symm)))
  choose f good using left
  have inj : Function.Injective f := by
    intro x y eq
    exact Sum.inl.inj (σ.injective ((good x).trans ((congrArg Sum.inl eq).trans (good y).symm)))
  refine ⟨Equiv.ofBijective f (Finite.injective_iff_bijective.mp inj),?_⟩
  rintro (x|t)
  · exact good x
  exact fix t

def renamed (a b : View (X ⊕ B) I) (π : Equiv.Perm X) :=
  (∀ z, a.tag z = b.tag (Sum.map π id z)) ∧
    ∀ x y, a.adjacent x y ↔ b.adjacent (Sum.map π id x) (Sum.map π id y)

variable [Fintype X]

theorem names (l : a.Clean k d) (r : b.Clean k d)
    (fixed : ∀ t, a.tag (.inr t) = b.tag (.inr t)) (unique : Function.Injective b.tag)
    (same : ∀ L, a.profile k L ↔ b.profile k L) :
    ∃ π : Equiv.Perm X, a.renamed b π := by
  obtain ⟨σ,tags,edges⟩ := reconstruct l r same
  have onB (t) : σ (.inr t) = .inr t := unique ((tags _).symm.trans (fixed t))
  obtain ⟨π,eq⟩ := restrict_left σ onB
  refine ⟨π,fun z => ?_,fun x y => ?_⟩
  · rw [← eq,tags]
  rw [← eq,← eq,edges]

def rigid (a : View (X ⊕ B) I) :=
  ∀ σ : Equiv.Perm X,
    (∀ x y, a.adjacent (.inl x) (.inl y) ↔ a.adjacent (.inl (σ x)) (.inl (σ y))) →
    ∀ x, σ x = x

def agreesOnLeft (a b : View (X ⊕ B) I) :=
  ∀ x y, a.adjacent (.inl x) (.inl y) ↔ b.adjacent (.inl x) (.inl y)

omit [Fintype I] [Fintype X] in
theorem synchronize {a' b' : View (X ⊕ B) I} {π τ : Equiv.Perm X} (h : rigid a)
    (l : agreesOnLeft a a') (r : agreesOnLeft b b') (one : renamed a b π)
    (two : renamed a' b' τ) : π = τ := by
  have fixed := h (π.trans τ.symm) (by
    intro x y
    simp only [Equiv.trans_apply]
    exact (one.2 _ _).trans ((r (π x) (π y)).trans (by
      rw [l,two.2]
      simp)))
  ext x
  have := congrArg τ (fixed x)
  simpa using this

theorem both {A B' : Bool → View (X ⊕ B) I} (ra : rigid (A false))
    (ca : agreesOnLeft (A false) (A true)) (cb : agreesOnLeft (B' false) (B' true))
    (l : ∀ m, (A m).Clean k d) (r : ∀ m, (B' m).Clean k d)
    (fix : ∀ m t, (A m).tag (.inr t) = (B' m).tag (.inr t))
    (inj : ∀ m, Function.Injective (B' m).tag)
    (eq : ∀ m L, (A m).profile k L ↔ (B' m).profile k L) :
    ∃ π : Equiv.Perm X, ∀ m, renamed (A m) (B' m) π := by
  choose f hf using fun m => names (l m) (r m) (fix m) (inj m) (eq m)
  have e := synchronize ra ca cb (hf false) (hf true)
  refine ⟨f false,?_⟩
  rintro (_|_)
  · exact hf false
  rw [e]
  exact hf true

end View

end Knowing.GuardProfile
