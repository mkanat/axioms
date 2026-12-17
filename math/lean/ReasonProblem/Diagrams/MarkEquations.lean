import ReasonProblem.Diagrams.ReadingMarks

/-! Disjoint tags isolate the test that applies to the whole mark. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

variable {x y : Obj U}

theorem checkGoal (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs) :
    K.two Ink.goal x y ∈ᵛ K.checked ↔ K.Output x y := by
  apply (checkedAt (twoIn _ l r)).trans
  apply omitRight
  · exact twoAt l r K.outputFormula
  apply denyBoth (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply denyBoth (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply denyBoth (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply denyBoth (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  exact wrongOne (joined l r) (by intro e; exact equalDepth e)

theorem checkLookupN (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs) :
    K.two Raw.InkTags.nlookup x y ∈ᵛ K.checked ↔ K.Split y (K.LookupN x) := by
  apply (checkedAt (twoIn _ l r)).trans
  apply omitLeft (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply omitRight
  · apply twoAt l r
    intro C a b u v
    apply K.splitFormula v
    exact K.lookupNFormula u.old.old (Term.here _).old (.here _)
  apply denyBoth (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply denyBoth (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply denyBoth (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  exact wrongOne (joined l r) (by intro e; exact equalDepth e)

theorem checkLookupP (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs) :
    K.two Raw.InkTags.plookup x y ∈ᵛ K.checked ↔ K.Split y (K.LookupP x) := by
  apply (checkedAt (twoIn _ l r)).trans
  apply omitLeft (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply omitRight
  · apply twoAt l r
    intro C a b u v
    apply K.splitFormula v
    exact K.lookupPFormula u.old.old (Term.here _).old (.here _)
  apply denyBoth (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply denyBoth (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  exact wrongOne (joined l r) (by intro e; exact equalDepth e)

theorem checkMapped (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs) :
    K.two Raw.InkTags.mapped x y ∈ᵛ K.checked ↔ K.Split y (K.Mapped x) := by
  apply (checkedAt (twoIn _ l r)).trans
  apply omitLeft (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply omitRight
  · apply twoAt l r
    intro C a b u v
    apply K.splitFormula v
    exact K.mappedFormula u.old.old (Term.here _).old (.here _)
  apply denyBoth (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  exact wrongOne (joined l r) (by intro e; exact equalDepth e)

theorem checkMoved (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs) :
    K.two Raw.InkTags.moved x y ∈ᵛ K.checked ↔ K.Split y (fun z t => K.Split t (K.Moved x z)) := by
  apply (checkedAt (twoIn _ l r)).trans
  apply omitLeft (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply omitRight
  · apply twoAt l r
    intro C a b u v
    apply K.splitFormula v
    apply K.splitFormula (Term.here C.more)
    exact K.movedFormula u.old.old.old.old (Term.here C).old.old.old (Term.here _).old (.here _)
  exact wrongOne (joined l r) (by intro e; exact equalDepth e)

theorem checkProved (l : x ∈ᵛ K.signs) :
    K.tag Raw.InkTags.proved x ∈ᵛ K.checked ↔ K.Valid x := by
  apply (checkedAt (tagged _ l)).trans
  apply omitLeft (wrongTwo l (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo l (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo l (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo l (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo l (by intro e; exact equalDepth e))
  exact oneAt l (Property.form K.validFormula)

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
