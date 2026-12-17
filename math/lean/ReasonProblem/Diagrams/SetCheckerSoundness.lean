import ReasonProblem.Diagrams.SetProofChecker

/-! The algorithm needs no classical inference to recognize an instance of
classical logic. To infer truth of a checked conclusion we need truth of the
cited premises. Here classical cases are explicit for the classical format. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

variable {F : Statement → Prop} {p : Statement} {w : Sign} {B : Candidate}

theorem combined (h : ∀ q, F q → B.Tests q) (k : Part F p) : B.Tests p := by
  induction k with
  | one g => exact h _ g
  | together _ _ l r => exact ⟨l,r⟩

theorem conditional (e : Deduction.Equality B) (h : ∀ q, F q → B.Tests q)
    (k : proofFrom F p) : B.Tests p := by
  obtain ⟨_,l,⟨d⟩⟩ := k
  exact d.sound B Empty.elim e (combined h l)

theorem constructive (e : Deduction.Equality B) (h : ∀ q, ZFC q → B.Tests q)
    (k : check axioms (closed p) w = true) : B.Tests p :=
  conditional e h ((withoutCases _).mp ⟨w,k⟩)

theorem classicalAt (em : Space.ClassicalCases) {V : Type} {q : Formula V}
    (k : Closure (@Middle) q) (ρ : V → B.D) : Holds B.eq B.mem q ρ := by
  induction k with
  | start g =>
    obtain ⟨t,rfl⟩ := g
    exact em (Holds B.eq B.mem t ρ)
  | bind _ a => exact fun x => a (place ρ x)

theorem soundZFC (em : Space.ClassicalCases) (e : Deduction.Equality B)
    (h : ∀ q, ZFC q → B.Tests q) (k : check classical (closed p) w = true) : B.Tests p :=
  conditional e (fun q g => Or.elim g (h q)
    (fun t => classicalAt em (B := B) t Empty.elim)) ((verifiesZFC _).mp ⟨w,k⟩)

def Consistent := ∀ w, check classical (closed .bot) w = false

theorem consistentIf (em : Space.ClassicalCases) (e : Deduction.Equality B)
    (h : ∀ q, ZFC q → B.Tests q) : Consistent := by
  intro t
  cases k : check classical (closed .bot) t with
  | false => rfl
  | true => exact False.elim (soundZFC em e h k)

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
