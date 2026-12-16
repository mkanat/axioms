import ReasonProblem.Derivation.Complete
import ReasonProblem.Foundations.Label

/-! A type-correct catalogue at any input and output types with a
supplied example. Use the earlier finite typing tables, leaving the
constructive proofs independent of any choice of representatives. -/
namespace ReasonProblem.Derivation.Catalogue
open Current Selection Arity Script Simulate Instructions Typing
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def kindCode : (k : Kind) → Makes .num (fun _ => code k)
  | .unit => Label.tag Tag.take (value _ zero)
  | .num => Label.tag Tag.base (value _ zero)
  | .both a b => Label.two Tag.step (kindCode a) (kindCode b)
  | .choice a b => Label.two Tag.skip (kindCode a) (kindCode b)
  | .give a b => Label.two Tag.thenDo (kindCode a) (kindCode b)

def listed (s t : Kind) (i : Count) :=
  member (triple (code s) (code t) (firstPart i)) (Ruleset.all.table (secondPart i))

variable {s t : Kind} (p : Code s t)

def entry (i : Count) := if listed s t i then firstPart i else write p

def program : Makes .num (entry p) :=
  let label := couple (kindCode s) (couple (kindCode t) firstProgram)
  conditional (inspect label (Ruleset.all.build.after secondProgram)) firstProgram (Label.emit p)

theorem typed (i : Count) : ∃ q : Code s t, entry p i = write q := by
  cases h : listed s t i with
  | false => exact ⟨p,ite_eq_right (fun e => Bool.false_ne_true (h.symm.trans e))⟩
  | true =>
    obtain ⟨q,e⟩ := (iff_code s t (firstPart i)).mp ⟨secondPart i,h⟩
    exact ⟨q,Eq.trans (ite_eq_left h) e⟩

theorem covers (q : Code s t) : ∃ i, entry p i = write q := by
  obtain ⟨n,e⟩ := complete q
  refine ⟨key (write q) n,?_⟩
  rw [entry,listed,firstPart_key,secondPart_key]
  exact ite_eq_left e

end ReasonProblem.Derivation.Catalogue
