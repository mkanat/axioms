import ReasonProblem.Diagrams.ProofSteps

/-! Interpret the writing as a finite instruction tree with at most three
children. A successful result contains the actual deduction requested by the
reader. This gives rejection of every claim lacking a deduction from the
supplied premise. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

def run : Sign → Reader
  | fork (fork t i) (fork x (fork y z)) =>
    match decode t with
    | none => fail
    | some j => step (run x) (run y) (run z) i j
  | _ => fail

def node (j : Step) (i x y z : Sign) := fork (fork (tag j) i) (fork x (fork y z))

theorem atNode (j : Step) (i x y z : Sign) :
    run (node j i x y z) = step (run x) (run y) (run z) i j := by
  cases j <;> rfl

def accepts {V : Type} (s : Block V) (h p : Formula V) (t : Sign) :=
  (run t V s h p).isSome

variable {V : Type} {s : Block V} {h p : Formula V} {t : Sign}

theorem returns (e : accepts s h p t = true) : ∃ d, run t V s h p = some d := by
  unfold accepts at e
  cases k : run t V s h p with
  | none =>
    rw [k] at e
    exact (Bool.false_ne_true e).elim
  | some d => exact ⟨d,rfl⟩

theorem correct (e : accepts s h p t = true) (B : Candidate) (k : Deduction.Equality B)
    (v : V → B.D) : Holds B.eq B.mem h v → Holds B.eq B.mem p v := by
  obtain ⟨d,_⟩ := returns e
  exact d.sound B v k

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
