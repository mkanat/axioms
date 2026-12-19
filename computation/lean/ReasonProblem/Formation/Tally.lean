import ReasonProblem.Formation.Inscription

/-! The numeral B, or one with A attached several times, becomes
a writing with only the first mark when we attach A once more. -/
namespace ReasonProblem.Formation
open ReasonSpace Current Inscription
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def row (x : Count) : List Bool := Attach.iterate [] (List.cons false) x

theorem extra {I : Type} (a b : I) : ∀ x,
    Term.joint (.point a) (useAt a b x) = spell a b (row x) :=
  Attach.every (fun x => Term.joint (.point a) (useAt a b x) = spell a b (row x)) rfl
    (fun _ h => congrArg (Term.joint (.point a)) h)

def tally : List Bool → Option Count
  | [] => some zero
  | false::w => (tally w).map next
  | true::_ => none

theorem tally_row : ∀ x, tally (row x) = some x :=
  Attach.every (fun x => tally (row x) = some x) rfl
    (fun _ h => congrArg (Option.map next) h)

theorem tally_iff (w : List Bool) (x : Count) : tally w = some x ↔ w = row x := by
  refine ⟨?_,fun h => h.symm ▸ tally_row x⟩
  induction w generalizing x with
  | nil =>
    intro e
    have t := Option.some.inj (show some zero = some x from e)
    cases t
    rfl
  | cons i w ih =>
    cases i
    · intro e
      change (tally w).map next = some x at e
      cases h : tally w with
      | none =>
        rw [h] at e
        exact (Bool.false_ne_true (congrArg Option.isSome e)).elim
      | some n =>
        rw [h] at e
        have g := Option.some.inj (show some (next n) = some x from e)
        cases g
        exact congrArg (List.cons false) (ih n h)
    intro e
    exact (Bool.false_ne_true (congrArg Option.isSome e)).elim

end ReasonProblem.Formation
