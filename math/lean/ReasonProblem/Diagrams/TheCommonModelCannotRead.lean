import ReasonProblem.Diagrams.AnInternalCombiningRule

/-! Apply the result to an arbitrary structure for the tested fragment, and
specifically to the one interpretation on finite writings. The latter
conclusion is conditional on consistency and cases about finite proofs. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.SelfNames
open Sign Carrier

variable {U : Universe} [Fragment U] {K : Carrier U}

open Henkin SetProof

theorem noCandidateReader {B : Candidate} (h : B.Sound) (t : ∀ p, Tested p → B.Tests p)
    (f : Sign → B.D) (c : ∀ x, ∃ i, B.eq (f i) x)
    (P : Spelling (B.universeOf h)) {r : Obj (B.universeOf h) → Obj (B.universeOf h) → Prop}
    (w : Relation r) : ¬∀ i j, r (P.code i) (P.code j) ↔ B.mem (f i) (f j) := by
  let _ : Fragment (B.universeOf h) :=
    fragment (fun p k => (Candidate.tested h _).mp (t p k))
  have s : Covers (fun i => Candidate.read h (f i)) := by
    intro x
    obtain ⟨a,e⟩ := Candidate.represents h x
    obtain ⟨i,u⟩ := c a
    exact ⟨i,((Candidate.equalAt h _ _).mp u).trans e⟩
  exact fun k => P.noTest _ s w (fun i j => (k i j).trans (Candidate.memberAt h _ _))

open Completion

theorem strong (h : Ordinary singleModel) : singleModel.Sound :=
  ⟨Completion.equality.subst,h _ (.tested .ext)⟩

def CanRead (h : Ordinary singleModel) :=
  ∃ (P : Spelling (singleModel.universeOf (strong h)))
    (r : Obj (singleModel.universeOf (strong h)) → Obj (singleModel.universeOf (strong h)) → Prop),
    Relation r ∧ ∀ i j, r (P.code i) (P.code j) ↔ singleModel.mem i j

theorem noInternalTest (h : Ordinary singleModel) : ¬CanRead h := by
  rintro ⟨P,r,w,k⟩
  exact noCandidateReader (strong h) (fun p g => h _ (.tested g)) id
    (fun x => ⟨x,Completion.equality.refl _⟩) P w k

theorem inaccessible (g : ProofCases) (c : Check.Consistent) :
    ¬CanRead (Specific.fromConsistency g c) :=
  noInternalTest _

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
