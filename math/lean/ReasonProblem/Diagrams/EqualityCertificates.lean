import ReasonProblem.Diagrams.QuantifiedCertificates

/-! Read equality and substitution instructions. Their operands are letters in
the current context, including letters introduced by quantifiers. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

variable {V : Type} {s : Block V} {h : Formula V} {x y z : V} {a b : Sign}

theorem same (s : Block V) (h : Formula V) (x : V) :
    Checked s h (.equal x x) (node .same (notationAt s x) tip tip tip) := by
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [atVariable]
  dsimp only [Option.bind]
  rw [fits]
  rfl

theorem symm (l : Checked s h (.equal x y) a) :
    Checked s h (.equal y x) (node .symm tip a tip tip) := by
  obtain ⟨_,d⟩ := returns l
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [d]
  rfl

theorem trans (l : Checked s h (.equal x y) a) (r : Checked s h (.equal y z) b) :
    Checked s h (.equal x z) (node .trans (notationAt s y) a b tip) := by
  obtain ⟨_,d⟩ := returns l
  obtain ⟨_,e⟩ := returns r
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [atVariable]
  dsimp only [Option.bind]
  rw [d,e]
  rfl

theorem changeLeft (l : Checked s h (.equal x y) a) (r : Checked s h (.member x z) b) :
    Checked s h (.member y z) (node .changeLeft (notationAt s x) a b tip) := by
  obtain ⟨_,d⟩ := returns l
  obtain ⟨_,e⟩ := returns r
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [atVariable]
  dsimp only [Option.bind]
  rw [d,e]
  rfl

theorem changeRight (l : Checked s h (.equal x y) a) (r : Checked s h (.member z x) b) :
    Checked s h (.member z y) (node .changeRight (notationAt s x) a b tip) := by
  obtain ⟨_,d⟩ := returns l
  obtain ⟨_,e⟩ := returns r
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [atVariable]
  dsimp only [Option.bind]
  rw [d,e]
  rfl

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
