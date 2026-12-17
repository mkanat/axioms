import ReasonProblem.Diagrams.BatchesInside

/-! Describe the least collection of batches using a formula. For inversion,
separate the empty batch and the immediate extensions of batches from the power
set of internal signs. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.SelfNames
open Sign Carrier

variable {U : Universe} [Fragment U] {K : Carrier U}

variable {d e f : Obj U}

def Family (K : Carrier U) (f : Obj U) :=
  empty ∈ᵛ f ∧ ∀ d, d ⊆ᵛ K.signs → d ∈ᵛ f → enlarge K d ∈ᵛ f

theorem familyFormula (K : Carrier U) : Property (Family K) := by
  intro C f k
  unfold Family
  apply Says.and ((Term.param _).mem k)
  apply Says.forallAll
  have d := Term.here C
  exact (d.subset (.param _)).imp ((d.mem k.old).imp ((enlargeTerm K d).mem k.old))

def Batch (K : Carrier U) (d : Obj U) :=
  d ⊆ᵛ K.signs ∧ ∀ f, Family K f → d ∈ᵛ f

theorem batchFormula (K : Carrier U) : Property (Batch K) := by
  intro C d k
  unfold Batch
  apply Says.and (k.subset (.param _))
  apply Says.forallAll
  exact (familyFormula K (Term.here _)).imp (k.old.mem (.here _))

theorem first (K : Carrier U) : Batch K empty :=
  ⟨fun _ h => (nothing h).elim,fun _ t => t.1⟩

theorem Batch.more (h : Batch K d) : Batch K (enlarge K d) :=
  ⟨batchSub _ _,fun f t => t.2 _ h.1 (h.2 f t)⟩

theorem Batch.change (h : Batch K d) (a : d ≈ᵛ e) : Batch K e :=
  ((Property.form (batchFormula K)).respects a).mp h

def Formed (K : Carrier U) (d : Obj U) :=
  d ≈ᵛ empty ∨ ∃ e, Batch K e ∧ d ≈ᵛ enlarge K e

theorem formedFormula (K : Carrier U) : Property (Formed K) := by
  intro C d k
  unfold Formed
  apply Says.or (k.eq (Term.param _))
  apply Says.existsOne
  exact (batchFormula K (Term.here _)).and (k.old.eq (enlargeTerm K (Term.here _)))

theorem Formed.batch (h : Formed K d) : Batch K d := by
  rcases h with t|⟨e,u,t⟩
  · exact (first K).change t.symm
  exact u.more.change t.symm

theorem Batch.view (h : Batch K d) : Formed K d := by
  let f := cut (power K.signs) (Formed K) (Property.form (formedFormula K))
  have l : Family K f := by
    refine ⟨cutAt.mpr ⟨powerAt.mpr (first K).1,.inl (.refl _)⟩,?_⟩
    intro e _ k
    have g := Formed.batch (cutAt.mp k).2
    exact cutAt.mpr ⟨powerAt.mpr g.more.1,.inr ⟨e,g,.refl _⟩⟩
  exact (cutAt.mp (h.2 f l)).2

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
