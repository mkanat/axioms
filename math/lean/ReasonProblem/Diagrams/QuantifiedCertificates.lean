import ReasonProblem.Diagrams.LogicalCertificates

/-! For a binder, use the increased context only where needed. Reading a
witness checks its scope before using it. Weakening can also be checked
explicitly. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

variable {V : Type} {s : Block V} {h q : Formula V} {p : Formula (Option V)} {a b : Sign}

theorem more (l : Checked s h q a) :
    Checked (.more s) (older h) (older q) (node .more (fork (text s h) (text s q)) a tip tip) := by
  obtain ⟨_,d⟩ := returns l
  unfold Checked accepts
  rw [atNode]
  dsimp only [step,liftStep]
  rw [parsed,parsed]
  dsimp only [Option.bind]
  rw [d,fits]
  rfl

theorem general (l : Checked (.more s) (older h) p a) :
    Checked s h (.all p) (node .general tip a tip tip) := by
  obtain ⟨_,d⟩ := returns l
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [d]
  rfl

theorem specialize (x : V) (l : Checked s h (.all p) a) :
    Checked s h (supply p x) (node .specialize (fork (notationAt s x) (text (.more s) p)) a tip tip) := by
  obtain ⟨_,d⟩ := returns l
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [atVariable,parsed]
  dsimp only [Option.bind]
  rw [d,fits]
  rfl

theorem exhibit (x : V) (l : Checked s h (supply p x) a) :
    Checked s h (.ex p) (node .exhibit (notationAt s x) a tip tip) := by
  obtain ⟨_,d⟩ := returns l
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [atVariable]
  dsimp only [Option.bind]
  rw [d]
  rfl

theorem useOne (l : Checked s h (.ex p) a)
    (r : Checked (.more s) (.and (older h) p) (older q) b) :
    Checked s h q (node .useOne (text (.more s) p) a b tip) := by
  obtain ⟨_,d⟩ := returns l
  obtain ⟨_,e⟩ := returns r
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [parsed]
  dsimp only [Option.bind]
  rw [d,e]
  rfl

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
