import ReasonProblem.Logic.Arithmetic

/-! Substituting two current individuals for the two roles needs
no comparison with the conventional natural numbers. -/
namespace ReasonProblem.Spelling
open ReasonSpace Current Numerals
variable {I : Type} {a b : I}

theorem names (a b : I) : ∀ x, Numeral a b (useAt a b x) :=
  Attach.every (fun x => Numeral a b (useAt a b x)) .base (fun _ h => .more h)

def erase : Term I → Count
  | .point _ => zero
  | .joint _ y => next (erase y)

theorem recover {t : Term I} (h : Numeral a b t) : useAt a b (erase t) = t := by
  induction h with
  | base => rfl
  | more _ ih => exact congrArg (wrap a) ih

theorem roundtrip (a b : I) : ∀ x, erase (useAt a b x) = x :=
  Attach.every (fun x => erase (useAt a b x) = x) rfl fun _ h => congrArg next h

theorem distinct (a b : I) {x y : Count} (e : useAt a b x = useAt a b y) : x = y :=
  (roundtrip a b x).symm.trans ((congrArg erase e).trans (roundtrip a b y))

end ReasonProblem.Spelling
