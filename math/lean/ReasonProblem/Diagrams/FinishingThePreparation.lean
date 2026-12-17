import ReasonProblem.Diagrams.WritingTheInputTape

/-! Every initial task is discharged after finitely many
steps. Existence of a successful trace before and after this preparation
is equivalent, regardless of the later behavior of the machine. -/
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

def Accept (M : Device) (x : Sign) := ∃ w, Trace (step M) x w

theorem proceed {M : Device} {x y : Sign} (e : step M x = again y) :
    Accept M x ↔ Accept M y := by
  constructor
  · rintro ⟨w,k⟩
    cases w with
    | tip => exact (Raw.apart _ _ ((Eq.symm k).trans e)).elim
    | fork q v =>
      have u := (Raw.parts (e.symm.trans k.1)).2
      exact ⟨v,u.symm ▸ k.2⟩
  rintro ⟨w,k⟩
  exact ⟨fork y w,e,k⟩

theorem prepared (M : Device) (x u v : Sign) :
    Accept M (prepare (fork (task x) u) v) ↔ Accept M (prepare u (put x v)) := by
  induction x generalizing u v with
  | tip => exact proceed (atBlank M u v)
  | fork a b l r =>
    apply (proceed (atBracket M a b u v)).trans
    apply (r _ _).trans
    apply (l _ _).trans
    exact proceed (atMark M u _)

theorem processing (M : Device) (i j : Sign) :
    M.program.accepts silent i j ↔ Accept M (state ⟨M.start,tip,put (fork i j) tip⟩) :=
  (prepared M (fork i j) tip tip).trans (proceed (atEmpty M _))

end Tape

end Machine

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
