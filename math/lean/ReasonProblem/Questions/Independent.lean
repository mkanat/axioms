import ReasonProblem.Questions.Extension

/-! One particular formula, two finite ranges. Neither its
comprehension instance nor its denial follows in either calculus.
In the second interpretation the added letter denotes exactly the
already constructed question about finite writings. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Satisfaction
open Quantity CollectionOrderSyntax Numbering Arity

open Extension

def letter : Letter :=
  ⟨asked,fun m n => m.stable truth (bind absent n) (noneGiven Writing)⟩

abbrev Extended := Page letter
def extension (m : Mode) := m.holds truth.comprehension absent (noneGiven Extended)
variable (m : Mode)

theorem described : m.represents absent (noneGiven Extended) truth (literal letter) :=
  fun i => (names letter m i).trans (uniform (adequate m letter) i).symm

theorem admitted : extension m :=
  (m.means_comprehension absent (noneGiven Extended) truth).mpr (m.includeProof ⟨_,described m⟩)

theorem universal_description : m.holds allTables.comprehension absent (noneGiven Extended) :=
  (m.means_comprehension absent (noneGiven Extended) allTables).mpr (m.includeProof
    ⟨literal letter,fun i => (names letter m i).trans (universal_iff (adequate m letter) i).symm⟩)

theorem larger : ¬∃ w : Writing, ∀ i, m.asks w i ↔ m.atWord (literal letter) i :=
  fun ⟨w,h⟩ => omitted m w (fun i => (h i).trans (names letter m i))

theorem cannot_deny {a : Form Empty Empty} (h : m.holds a absent (noneGiven Extended)) :
    ¬Nonempty (Proof m .yes a.deny) :=
  fun ⟨p⟩ => (m.denial _ _ _).mp (p.holds_in (adequate m letter) absent (noneGiven Extended)) h

def Independent (a : Form Empty Empty) :=
  ¬Nonempty (Proof m .yes a) ∧ ¬Nonempty (Proof m .yes a.deny)

theorem independent : Independent m truth.comprehension :=
  ⟨no_proof m,cannot_deny m (admitted m)⟩

theorem independent_universal : Independent m allTables.comprehension :=
  ⟨no_universal m,cannot_deny m (universal_description m)⟩

theorem independent_conditional : Independent m conditional :=
  ⟨no_conditional m,cannot_deny m (fun _ => admitted m)⟩

theorem both : Independent .direct conditional ∧ Independent .translated conditional :=
  ⟨independent_conditional _,independent_conditional _⟩

end Satisfaction
end ReasonProblem.Questions
