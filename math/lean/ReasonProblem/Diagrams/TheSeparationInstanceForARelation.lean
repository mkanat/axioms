import ReasonProblem.Diagrams.TheDomainOfAPartialRule

/-! Filtering asks for existence of an output and keeps the public parameter
order. The resulting premise is precisely one Separation instance. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.PartialImages
open Check Completion Coding FiniteProof SetLanguage

variable {V W X : Type} {p : Matrix V} {f : V → W} {g : W → X} {k : V → X}
  {x y a b : W} {h : Formula W}

theorem respecting {l r : V → W} (q : Formula V) (e : ∀ i, l i = r i) :
    rename q l = rename q r :=
  (straight (rename q l) id (fun _ => rfl)).symm.trans (sequential q l id r e)

theorem filterIsSeparation (p : Matrix V) :
    filtered p = SetLanguage.separation (.ex p) := by
  have l : atOne (.ex p) (none : Option (Option (Option V))) (fun i => some (some (some i))) =
      definedAt p none (up (up (some : V → Option V))) := by
    unfold atOne definedAt atTwo
    rw [rename]
    apply congrArg Formula.ex
    apply respecting
    rintro (_|(_|i)) <;> rfl
  unfold SetLanguage.separation
  rw [l]
  rfl

theorem through (e : ∀ i, g (f i) = k i) : ∀ i, liftVar g (up f i) = up k i :=
  fun i => congrArg some (e i)

theorem atTwoRename (p : Matrix V) (x y : W) (e : ∀ i, g (f i) = k i) :
    rename (atTwo p x y f) g = atTwo p (g x) (g y) k := by
  apply sequential
  rintro (_|(_|i))
  · rfl
  · rfl
  exact e i

theorem definedRename (p : Matrix V) (x : W) (e : ∀ i, g (f i) = k i) :
    rename (definedAt p x f) g = definedAt p (g x) k :=
  congrArg Formula.ex (atTwoRename p (some x) none (through e))

theorem atMostRename (p : Matrix V) (x : W) (e : ∀ i, g (f i) = k i) :
    rename (atMostOne p x f) g = atMostOne p (g x) k := by
  unfold atMostOne
  rw [rename,rename,rename,rename,atTwoRename _ _ _ (through (through e)),
    atTwoRename _ _ _ (through (through e))]
  rfl

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
