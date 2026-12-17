import ReasonProblem.Diagrams.FinishingThePreparation

/-! A completed run of the tape machine produces a successful
trace and conversely. The argument imposes no common step bound and requires
no answer at all when membership is false. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Machine

namespace Tape

variable {M : Device} {c : Config}

theorem forward (h : Success M.plan c) : Accept M (state c) := by
  induction h with
  | @stop c e => exact ⟨tip,(inState M c).trans (congrArg output e)⟩
  | @next c d e _ ih =>
    exact (proceed (y := state d) ((inState M c).trans (congrArg output e))).mpr ih

theorem backward (h : Accept M (state c)) : Success M.plan c := by
  obtain ⟨w,k⟩ := h
  induction w generalizing c with
  | tip =>
    have g := (inState M c).symm.trans k
    cases t : event M.plan c with
    | yes => exact .stop t
    | no => rw [t] at g; exact (Raw.apart _ _ g.symm).elim
    | advance => rw [t] at g; exact (Raw.apart _ _ g.symm).elim
  | fork y v _ ih =>
    have g := (inState M c).symm.trans k.1
    cases t : event M.plan c with
    | yes => rw [t] at g; exact (Raw.apart _ _ g).elim
    | no => rw [t] at g; exact (Raw.apart _ _ (Raw.parts g).1.symm).elim
    | advance d =>
      rw [t] at g
      have e : state d = y := (Raw.parts g).2
      exact .next t (ih (c := d) (e.symm ▸ k.2))

theorem simulation (M : Device) (i j : Sign) :
    M.program.accepts silent i j ↔ M.accepts i j :=
  (processing M i j).trans ⟨backward,forward⟩

theorem noTapeMachine {f : Sign → Obj U} (c : SelfNames.Covers f) (M : Device) :
    ¬∀ i j, f i ∈ᵛ f j ↔ M.accepts i j :=
  fun h => noProgram c M.program (fun i j => (h i j).trans (simulation M i j).symm)

end Tape

end Machine

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
