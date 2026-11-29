import RelationalCrypto.Betweenness
import Mathlib.Logic.Embedding.Basic

/-! Axiom 5 and §2.1. In a single creation, `some a` names an old point and `none`
names the new point. The assignments below use comparisons between existing pairs. -/

namespace RelationalCrypto.Creation

variable {P : Type*}

/-- Compare pairs of already created labels according to the corresponding target entries. -/
def restrict {Q : Type*} (target : Comparison Q) (label : P ↪ Q) : Comparison P where
  lt p q := target.lt (label p.1, label p.2) (label q.1, label q.2)
  decidableLt _ _ := target.decidableLt _ _
  decidableCongruent p q := target.decidableCongruent (label p.1, label p.2) (label q.1, label q.2)
  order := {
    irrefl := fun _ => target.order.irrefl _
    trans := fun _ _ _ => target.order.trans _ _ _
    incomp_trans := fun _ _ _ => target.order.incomp_trans _ _ _ }
  reverse a b := target.reverse (label a) (label b)
  diagonal a b := target.diagonal (label a) (label b)
  positive h := target.positive (fun eq => h (label.injective eq))

/-- For every pair after creation, name the old pair supplying its comparison class. -/
private def representative (o : P) (assign : P → P × P) :
    Option P × Option P → P × P
  | (some a, some b) => (a,b)
  | (some a, none) | (none, some a) => assign a
  | (none, none) => (o,o)

def extend (C : Comparison P) (o : P) (assign : P → P × P)
    (positive : ∀ a, C.lt (o,o) (assign a)) : Comparison (Option P) where
  lt p q := C.lt (representative o assign p) (representative o assign q)
  decidableLt _ _ := C.decidableLt _ _
  decidableCongruent p q := C.decidableCongruent (representative o assign p) (representative o assign q)
  order := {
    irrefl := fun _ => C.order.irrefl _
    trans := fun _ _ _ => C.order.trans _ _ _
    incomp_trans := fun _ _ _ => C.order.incomp_trans _ _ _ }
  reverse a b := by
    cases a <;> cases b
    · exact C.congruent_equivalence.refl _
    · exact C.congruent_equivalence.refl _
    · exact C.congruent_equivalence.refl _
    · exact C.reverse _ _
  diagonal a b := by cases a <;> cases b <;> exact C.diagonal _ _
  positive := by
    intro a b h
    cases a with
    | none =>
      cases b with
      | none => exact (h rfl).elim
      | some b => exact positive b
    | some a =>
      cases b with
      | none => exact (C.lt_congr (C.diagonal o a) (C.congruent_equivalence.refl _)).mp (positive a)
      | some b => exact C.positive (fun eq => h (congrArg some eq))

theorem old_comparisons (C : Comparison P) (o : P) (assign : P → P × P)
    (positive : ∀ a, C.lt (o,o) (assign a)) (a b d e : P) :
    (extend C o assign positive).lt (some a, some b) (some d, some e) ↔ C.lt (a,b) (d,e) :=
  Iff.rfl

theorem assigned_difference (C : Comparison P) (o : P) (assign : P → P × P)
    (positive : ∀ a, C.lt (o,o) (assign a)) (a : P) :
    (extend C o assign positive).Congruent (some a, none)
      (some (assign a).1, some (assign a).2) :=
  C.congruent_equivalence.refl _

/-- On any distinct base, create an equilateral seed. No one of its vertices lies
between the other two in the extended domain (Proposition 2(4)). -/
theorem equilateral_seed (C : Comparison P) {a b : P} (base : a ≠ b) :
    ∃ D : Comparison (Option P),
      D.PreservesRanking C some ∧
      D.Congruent (some a, none) (some a, some b) ∧
      D.Congruent (some b, none) (some a, some b) ∧
      ¬ (D.Between (some a) (some b) none ∨ D.Between (some b) none (some a) ∨
         D.Between none (some a) (some b)) := by
  let assign (_ : P) := (a,b)
  have positive (p : P) : C.lt (a,a) (assign p) := C.positive base
  let D := extend C a assign positive
  refine ⟨D, old_comparisons C a assign positive, assigned_difference C a assign positive a,
    assigned_difference C a assign positive b, ?_⟩
  rintro (h | h | h)
  · exact C.order.irrefl (a,b) (D.lt_of_between h (by simp))
  · exact (C.reverse a b).1 (D.lt_of_between h (by simp))
  · exact C.order.irrefl (a,b) (D.lt_of_between h (by simpa using base))

/-- Keep the arm equal to the reference radius and place its tip at a prescribed positive
chord from the reference. Every earlier strict comparison (and thus every tie) survives. -/
theorem hinge_tip [DecidableEq P] (C : Comparison P) {o a u v : P} (radius : o ≠ a)
    (chord : u ≠ v) :
    ∃ D : Comparison (Option P),
      D.PreservesRanking C some ∧
      D.Congruent (some o, none) (some o, some a) ∧
      D.Congruent (some a, none) (some u, some v) := by
  let assign (p : P) := if p = a then (u,v) else (o,a)
  have pos (p : P) : C.lt (o,o) (assign p) := by
    dsimp only [assign]
    split
    · exact (C.lt_congr (C.diagonal u o) (C.congruent_equivalence.refl _)).mp (C.positive chord)
    · exact C.positive radius
  refine ⟨extend C o assign pos, old_comparisons C o assign pos, ?_, ?_⟩
  · simpa [assign, radius] using assigned_difference C o assign pos o
  · simpa [assign] using assigned_difference C o assign pos a

end RelationalCrypto.Creation

namespace RelationalCrypto.Bisection

/-- In two successive single-point extensions the older new point is `some none`
and the latest one is `none`. This works for every coherent ranking after creation. -/
theorem fresh_endpoints_positive {P : Type*} (C : Comparison (Option (Option P))) :
    C.lt (some none, some none) (some none, none) :=
  C.positive (by simp)

end RelationalCrypto.Bisection
