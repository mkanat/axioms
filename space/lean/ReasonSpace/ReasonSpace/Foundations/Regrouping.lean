import ReasonSpace.Foundations.Shares

/-! Paper §31. A term is a written description. Two references to the
same participant can occupy slots in a description, but they never form a
Collection together. The rules on descriptions use no numerical weights. -/
namespace ReasonSpace.Paper
open Term
variable {I : Type*}

inductive Regroup : Term I → Term I → Prop where
  | refl (x) : Regroup x x
  | symm {x y} : Regroup x y → Regroup y x
  | trans {x y z} : Regroup x y → Regroup y z → Regroup x z
  | inside {x y u v} : Regroup x u → Regroup y v → Regroup (joint x y) (joint u v)
  | keep (x) : Regroup (joint x x) x
  | swap (x y) : Regroup (joint x y) (joint y x)
  | exchange (x y u v) :
      Regroup (joint (joint x y) (joint u v)) (joint (joint x u) (joint y v))

/-- Only distinct participants can actually be grouped. -/
inductive Legal : Term I → Prop where
  | single (i) : Legal (point i)
  | group {x y} : Legal x → Legal y → ¬ Regroup x y → Legal (joint x y)

theorem legal_description (t : Term I) : ∃ u, Legal u ∧ Regroup t u := by
  induction t with
  | point i => exact ⟨_, .single i, .refl _⟩
  | joint _ _ l r =>
    obtain ⟨x, hx, ex⟩ := l
    obtain ⟨y, hy, ey⟩ := r
    by_cases same : Regroup x y
    · exact ⟨x, hx, .trans (.inside ex (.trans ey same.symm)) (.keep x)⟩
    exact ⟨_, .group hx hy same, .inside ex ey⟩

namespace Regroup

private def descriptions (I : Type*) : Setoid (Term I) where
  r := Regroup
  iseqv := ⟨refl, symm, trans⟩

private def algebra (I : Type*) : Grouping (Quotient (descriptions I)) where
  j := Quotient.lift₂ (fun x y => ⟦joint x y⟧)
    (fun _ _ _ _ h k => Quotient.sound (inside h k))
  idem := by
    rintro ⟨x⟩
    exact Quotient.sound (keep x)
  comm := by
    rintro ⟨x⟩ ⟨y⟩
    exact Quotient.sound (swap x y)
  medial := by
    rintro ⟨x⟩ ⟨y⟩ ⟨u⟩ ⟨v⟩
    exact Quotient.sound (exchange x y u v)

private theorem evaluate (t : Term I) :
    t.eval (algebra I).j (fun i => ⟦point i⟧) = ⟦t⟧ := by
  induction t with
  | point => rfl
  | joint _ _ l r => rw [Term.eval, l, r]; rfl

/-- Finite rewrites give exactly equality of the lists used by Paper.Laws. -/
theorem iff_weights (x y : Term I) : Regroup x y ↔ weights x = weights y := by
  constructor
  · intro h
    induction h with
    | refl => rfl
    | symm _ ih => exact ih.symm
    | trans _ _ a b => exact a.trans b
    | inside _ _ a b => rw [fork, fork, a, b]
    | keep => exact pair_self _
    | swap => exact pair_comm _ _
    | exchange => simp only [fork]; module
  · intro h
    have e := (algebra I).lists (fun i => ⟦point i⟧) x y h
    rw [evaluate, evaluate] at e
    exact Quotient.exact e

end Regroup

theorem valid_iff_legal [Fintype I] (w : W I) :
    Valid w ↔ ∃ t : Term I, Legal t ∧ weights t = w := by
  constructor
  · intro h
    obtain ⟨t, rfl⟩ := h.finite
    obtain ⟨u, hu, e⟩ := legal_description t
    exact ⟨u, hu, ((Regroup.iff_weights _ _).mp e).symm⟩
  · rintro ⟨t, _, rfl⟩
    exact valid_weights t

end ReasonSpace.Paper
