import ReasonProblem.Coding.Certificates

/-! One fixed unary formula. Every individual positive claim accepts
a finite witness. Against any proposed sound check of negative claims
we exhibit a specific missing instance. -/
namespace ReasonProblem.Describe
open Current Arithmetic Quantity CollectionOrderSyntax Written Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Question
open Simulate Selection Execution Thirds Instructions Arity

def occurs (i : Count) := ∃ k, Execution.Appears i (key i k) zero

def formula : States (fun ρ : Env (Option Empty) => occurs (here ρ)) := by
  unfold occurs
  apply States.someValue
  exact description Names.last.up (Names.last.up.couple Names.last) Names.base

theorem meaning_iff (i : Count) : meaning formula.text i ↔ occurs i :=
  formula.exactAt (bind absent i)

def attempt (i m : Count) :=
  member (triple i (key i (firstPart m)) zero) (book.rules.table (secondPart m))

def test : CheckedAt .num attempt :=
  let a := previous .num .num
  let b := last .num .num
  Instructions.inspect (couple a (couple (couple a (firstProgram.after b)) (value _ zero)))
    (book.rules.build.after (secondProgram.after b))

def search : Search := ⟨attempt,test⟩

theorem found (i : Count) : search.Appears i ↔ occurs i := by
  constructor
  · rintro ⟨m,e⟩
    exact ⟨firstPart m,⟨secondPart m,e⟩⟩
  rintro ⟨k,⟨n,e⟩⟩
  refine ⟨key k n,?_⟩
  change attempt i (key k n) = true
  rw [attempt,firstPart_key,secondPart_key]
  exact e

theorem self (p : Code .num .num) :
    occurs (write p) ↔ ∃ k, eval p (key (write p) k) = zero :=
  exists_congr fun k => outputs p (key (write p) k) zero

/-- The index is calculated from the proposed checker. This needs
neither a decision of occurrence nor a simultaneous choice of evidence. -/
def index (s : Search) := write (negateResult s.test).code

theorem diagonal (s : Search) :
    occurs (index s) ↔ s.Appears (index s) := by
  let p := negateResult s.test
  apply (self p.code).trans
  apply exists_congr
  intro k
  rw [p.ok (key _ k),firstPart_key,secondPart_key]
  change (if s.check (index s) k then zero else next zero) = zero ↔ _
  cases s.check (index s) k
  · exact ⟨fun h => (no_zero _ h).elim,fun h => (Bool.false_ne_true h).elim⟩
  exact ⟨fun _ => rfl,fun _ => rfl⟩

theorem omission (s : Search)
    (safe : ∀ i, s.Appears i → ¬ meaning formula.text i) :
    ¬ meaning formula.text (index s) ∧ ¬ s.Appears (index s) := by
  have t := (meaning_iff (index s)).trans (diagonal s)
  have e : ¬ meaning formula.text (index s) := fun h => safe _ (t.mp h) h
  exact ⟨e,fun h => e (t.mpr h)⟩

theorem no_negative (s : Search) (h : ∀ i, s.Appears i ↔ ¬ meaning formula.text i) : False :=
  let k := omission s fun _ => (h _).mp
  k.2 ((h _).mpr k.1)

theorem missing : ¬Nonempty search.Replies := by
  rintro ⟨d⟩
  apply no_negative ⟨d.reject,d.rejects⟩
  intro i
  exact (d.negative i).trans (not_congr ((found i).trans (meaning_iff i).symm))

end Question
end ReasonProblem.Describe
