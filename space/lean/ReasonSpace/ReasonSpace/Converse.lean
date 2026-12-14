import ReasonSpace.Representation
import ReasonSpace.Continuation

noncomputable section
namespace ReasonSpace
open scoped NNReal
variable {P V E D : Type*} [Fintype P] [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    [LinearOrder D] [OrderBot D]

theorem weighted (p : P → V) (t : Term P) :
    t.eval (midpoint ℝ) p = ∑ i, weights t i • p i := by
  classical
  induction t with
  | point a => simp [weights,Term.eval]
  | joint a b ha hb =>
    rw [Term.eval,ha,hb,midpoint_eq_smul_add,invOf_eq_inv,fork]
    simp only [Pi.smul_apply,Pi.add_apply,smul_eq_mul,mul_smul,add_smul,
      Finset.sum_add_distrib,Finset.smul_sum,smul_add]

abbrev Effects (p : P → V) := Set.range (Term.eval (midpoint ℝ) p)

def label (p : P → V) (a : P) : Effects p := ⟨p a, .point a,rfl⟩

omit [Fintype P] in
theorem underlying (p : P → V) (t : Term P) :
    (t.eval ((euclidean V).generated p).j (label p)).val = t.eval (midpoint ℝ) p := by
  induction t with
  | point => rfl
  | joint a b ha hb =>
    exact congrArg₂ (midpoint ℝ) ha hb

/-- The converse supplies a complete stage, with exactly the generated effects. -/
def ofPoints (p : P → V) (hp : Function.Injective p) : Stage P (Effects p) ℝ≥0 where
  toSystem := (euclidean V).generated p
  p := label p
  distinct := fun {_ _} h => hp (congrArg Subtype.val h)
  generated_by := by
    rintro ⟨x,t,rfl⟩
    exact ⟨t,Subtype.ext (underlying p t)⟩

def ofPointsRealization (p : P → V) (hp : Function.Injective p) :
    Realization (ofPoints p hp).toSystem V where
  f := Subtype.val
  mean := fun _ _ => rfl
  order _ _ _ _ := Iff.rfl

namespace Stage
variable (s : Stage P E D)

/-- No change in any old comparison and no change of the universe of
effects is needed to promote a fresh joint effect to a new point. -/
theorem continue_stage [Nontrivial P] :
    ∃ t : Stage (Option P) E D, t.toSystem = s.toSystem ∧
      (∃ a b, a ≠ b ∧ t.p none = s.j (s.p a) (s.p b)) ∧
      ∀ u : Term P, t.val (u.rename some) = s.val u := by
  obtain ⟨q,hq,req,old⟩ := s.toSystem.continue_stage s.p s.distinct
  refine ⟨⟨s.toSystem,q,hq,?_⟩,rfl,req,old⟩
  intro e
  obtain ⟨t,ht⟩ := s.generated_by e
  exact ⟨_,(old t).trans ht⟩

end Stage
end ReasonSpace
