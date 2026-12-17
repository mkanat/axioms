import ReasonProblem.Diagrams.CitedPremises

/-! Two different premise readers may license the very same writing. Both
certifications together cannot give the truth of incompatible premises in a
common interpretation. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

open FiniteProof

def alone (p : Statement) : Source
  | tip => some p
  | fork _ _ => none

def repeatGiven := node .given tip tip tip tip
def cited := fork (fork tip tip) repeatGiven

theorem asGiven (p : Statement) : check (alone p) (closed p) cited = true := by
  rw [reads]
  exact written .nil (Deduction.given (p := p))

theorem sameWriting (p : Statement) :
    check (alone p) (closed p) cited = true ∧
    check (alone (SetLanguage.deny p)) (closed (SetLanguage.deny p)) cited = true ∧
    ∀ B : Candidate, ¬(B.Tests p ∧ B.Tests (SetLanguage.deny p)) :=
  ⟨asGiven p,asGiven _,fun _ ⟨k,n⟩ => n k⟩

def basicLeaf (i : Sign) := fork tip (fork tip (fork tip i))
def issue {h p : Statement} (a : Sign) (d : Deduction h p) :=
  fork a (write d (notationAt .nil))

theorem checked {h p : Statement} {r : Source} {a : Sign} (k : premises r a = some h)
    (d : Deduction h p) : check r (closed p) (issue a d) = true := by
  rw [reads,issue,acceptsFrom,k]
  exact written .nil d

def byInfinity := issue (basicLeaf Ink.both) fromInfinity
def byPair := issue (fork (basicLeaf Ink.literal) (basicLeaf Ink.pair)) emptyPair
def byEmptyPower :=
  issue (fork (basicLeaf Ink.literal) (fork (basicLeaf Ink.name) (basicLeaf Ink.asks))) emptyPower

theorem threeProofs :
    check classical (closed firstTwo) byInfinity = true ∧
    check classical (closed firstTwo) byPair = true ∧
    check classical (closed firstTwo) byEmptyPower = true :=
  ⟨checked rfl fromInfinity,checked rfl emptyPair,checked rfl emptyPower⟩

theorem acceptsPart {r : Source} {F : Statement → Prop} {p : Statement}
    (s : Supplies r F) (k : Part F p) :
    ∃ a, premises r a = some p ∧ check r (closed p) (fork a repeatGiven) = true := by
  obtain ⟨i,e⟩ := (premisesExact s p).mpr k
  exact ⟨i,e,checked e .given⟩

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
