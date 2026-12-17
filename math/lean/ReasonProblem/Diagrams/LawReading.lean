import ReasonProblem.Diagrams.DomainReading

/-! An exact reading of the comparison axioms. The classical case parameter
here is for unfolding the definitions of existential quantification and
disjunction in the object calculus. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Space
open Sign Raw.Build

variable {N V : Type} (ρ : N → Sign) (δ : Assign V) (em : ClassicalCases)
  (s : Term N) (r : V)

include em

theorem agreesAt : sat ρ δ (agreement s r) ↔ Agrees (givenAt ρ s) (δ r) := by
  unfold agreement four Agrees
  refine forall_congr' fun p => forall_congr' fun q => forall_congr' fun x =>
    forall_congr' fun y => imp_congr (not_congr ?_) (imp_congr Iff.rfl (imp_congr Iff.rfl
      (imp_congr ?_ Iff.rfl)))
  · apply (identifiesAt _ _ _ _ _).trans
    unfold up4
    rw [shifted,movedStock]
    exact Iff.rfl
  apply (askAt _ _ em _ _ _ _).trans
  unfold up4
  rw [shifted,movedStock]
  exact Iff.rfl

theorem separatesAt : sat ρ δ (separation s r) ↔ Separates (givenAt ρ s) (δ r) := by
  unfold separation three Separates
  refine forall_congr' fun i => forall_congr' fun j => forall_congr' fun k => ?_
  apply (imp_congr (nowAt _ _ _ _) (imp_congr (nowAt _ _ _ _) (imp_congr (nowAt _ _ _ _)
    (imp_congr Iff.rfl (apartAt _ _ em _ _ _ _))))).trans
  rw [movedStock]
  exact Iff.rfl

theorem balancedAt : sat ρ δ (balance s r) ↔ Balanced (givenAt ρ s) (δ r) := by
  unfold balance Balanced
  refine forall_congr' fun x => forall_congr' fun y =>
    and_congr (imp_congr ?_ Iff.rfl) (imp_congr ?_ (imp_congr ?_ Iff.rfl))
  · apply (askAt _ _ em _ _ _ _).trans
    unfold up2
    rw [shifted,shifted]
    exact Iff.rfl
  · apply (askAt _ _ em _ _ _ _).trans
    unfold up2
    rw [shifted,shifted]
    exact Iff.rfl
  apply (apartAt _ _ em _ _ _ _).trans
  unfold up2
  rw [shifted,shifted]
  exact Iff.rfl

theorem stableAt : sat ρ δ (stability s r) ↔ Stable (givenAt ρ s) (δ r) := by
  unfold stability three Stable
  refine forall_congr' fun p => forall_congr' fun x => forall_congr' fun y => imp_congr Iff.rfl ?_
  apply (someAt _ _ em _).trans
  apply exists_congr
  intro t
  refine and_congr (iteratesAt _ _ _ _ _) (and_congr ?_ Iff.rfl)
  apply (askAt _ _ em _ _ _ _).trans
  rw [shifted,movedStock]
  exact Iff.rfl

theorem lawsAt : sat ρ δ (laws s r) ↔ Lawful (givenAt ρ s) (δ r) :=
  and_congr (domainAt ρ δ em s r) (and_congr (totalAt ρ δ em s r)
    (and_congr (congruentAt ρ δ s r) (and_congr (transitiveAt ρ δ em s r)
    (and_congr (agreesAt ρ δ em s r) (and_congr (separatesAt ρ δ em s r)
    (and_congr (balancedAt ρ δ em s r) (stableAt ρ δ em s r)))))))

theorem completionAt : sat ρ δ (completion s) ↔ ∃ u, Lawful (givenAt ρ s) u :=
  (predicateAt ρ δ em _).trans (exists_congr fun u => lawsAt ρ (place δ u) em s none)

theorem necessaryAt (p : Saying N (Option V)) :
    sat ρ δ (necessary s p) ↔ ∀ u, Lawful (givenAt ρ s) u → sat ρ (place δ u) p :=
  ⟨fun h u l => h u trivial ((lawsAt ρ (place δ u) em s none).mpr l),
    fun h u _ l => h u ((lawsAt ρ (place δ u) em s none).mp l)⟩

end Space

end ReasonProblem.Diagrams.Reflection
