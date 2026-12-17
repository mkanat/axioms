import ReasonProblem.Diagrams.FiniteInputs

/-! Compress the free signs to a finite stack with a retraction on every
occurrence. Closing a formula universally gives a single closed target for
asking whether it can be deduced with arbitrary free signs. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Check Coding
open FiniteProof hiding no

open Approximation

variable {V W : Type}

theorem findPlace (s : Slots V) (f : V → Sign) :
    ∃ g : Sign → Option V, ∀ i, ∃ j, g (f i) = some j ∧ f j = f i := by
  induction s with
  | none => exact ⟨fun _ => none,fun i => i.elim⟩
  | add _ k =>
    obtain ⟨g,a⟩ := k (fun i => f (some i))
    let h := fun x =>
      match Patterns.isEqual x (f none) with
      | .isTrue _ => some (none : Option _)
      | .isFalse _ => (g x).map some
    refine ⟨h,?_⟩
    intro i
    unfold h
    cases Patterns.isEqual (f i) (f none) with
    | isTrue e => exact ⟨none,rfl,e.symm⟩
    | isFalse n =>
      cases i with
      | none => exact (n rfl).elim
      | some i =>
        obtain ⟨j,t,e⟩ := a i
        exact ⟨some j,congrArg (Option.map some) t,e⟩

theorem onFree (p : Formula V) (f : V → V) (h : ∀ i, Occurs p i → f i = i) :
    rename p f = p := by
  induction p with
  | bot => rfl
  | equal i j => exact congrArg₂ Formula.equal (h i (.inl rfl)) (h j (.inr rfl))
  | member i j => exact congrArg₂ Formula.member (h i (.inl rfl)) (h j (.inr rfl))
  | and _ _ l r =>
    exact congrArg₂ Formula.and (l _ fun i t => h i (.inl t)) (r _ fun i t => h i (.inr t))
  | or _ _ l r =>
    exact congrArg₂ Formula.or (l _ fun i t => h i (.inl t)) (r _ fun i t => h i (.inr t))
  | imp _ _ l r =>
    exact congrArg₂ Formula.imp (l _ fun i t => h i (.inl t)) (r _ fun i t => h i (.inr t))
  | all _ k | ex _ k =>
    first | apply congrArg Formula.all | apply congrArg Formula.ex
    apply k
    rintro (_|i) t
    · rfl
    exact congrArg some (h i t)

theorem restrict (p : Line) :
    ∃ (V : Type) (_ : Slots V) (g : Sign → V) (f : V → Sign), rename (rename p g) f = p := by
  obtain ⟨W,s,f,u⟩ := positions tip p id
  obtain ⟨g,k⟩ := findPlace s f
  let r := place f tip
  refine ⟨Option W,.add s,g,r,?_⟩
  apply (sequential p g r (fun i => r (g i)) (fun _ => rfl)).trans
  apply onFree
  intro i h
  obtain ⟨j,e⟩ := u i h
  change i = f j at e
  obtain ⟨z,a,b⟩ := k j
  rw [e,a]
  exact b

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
