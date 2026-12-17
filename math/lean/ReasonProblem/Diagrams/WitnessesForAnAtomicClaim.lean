import ReasonProblem.Diagrams.ThreeIndependentSpellings

/-! In the pure written language the three inputs can be
followed by arbitrary parameters. The prohibition applies to the literal
sentences of the tested theory and any presentation on writings. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

variable {V : Type} (p : Formula (Option (Option (Option V)))) (ρ : V → Obj U)

def proofAt (x y z : Obj U) := Holds Equal Mem p (place (place (place ρ x) y) z)

omit [Fragment U] in
theorem written : Ternary (proofAt p ρ) := by
  intro C x y z a b c
  apply SelfNames.interprets
  rintro (_|(_|(_|i)))
  · exact c
  · exact b
  · exact a
  exact .param _

theorem noFormula (P Q T : Spelling U) {f : Sign → Obj U} (c : SelfNames.Covers f) :
    ¬∀ i j, f i ∈ᵛ f j ↔ ∃ w, proofAt p ρ (P.code i) (Q.code j) (T.code w) :=
  noVerification P Q T c (written p ρ)

open Henkin SetProof

theorem noCandidate {B : Candidate} (h : B.Sound) (t : ∀ p, Tested p → B.Tests p)
    (f : Sign → B.D) (c : ∀ x, ∃ i, B.eq (f i) x)
    (P Q T : Spelling (B.universeOf h))
    {r : Obj (B.universeOf h) → Obj (B.universeOf h) → Obj (B.universeOf h) → Prop}
    (u : Ternary r) :
    ¬∀ i j, B.mem (f i) (f j) ↔ ∃ w, r (P.code i) (Q.code j) (T.code w) := by
  let _ : Fragment (B.universeOf h) :=
    fragment (fun p k => (Candidate.tested h _).mp (t p k))
  have s : SelfNames.Covers (fun i => Candidate.read h (f i)) := by
    intro x
    obtain ⟨a,e⟩ := Candidate.represents h x
    obtain ⟨i,v⟩ := c a
    exact ⟨i,((Candidate.equalAt h _ _).mp v).trans e⟩
  exact fun k => noVerification P Q T s u
    (fun i j => (Candidate.memberAt h _ _).symm.trans (k i j))

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
