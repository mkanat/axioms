import ReasonProblem.Coding.Universal
import ReasonProblem.Series.Certificates

/-! Specialize the formula to arbitrary certificate descriptions and
to the positive rules of the earlier computation paper. -/
namespace ReasonProblem.Describe
open Current Arithmetic Quantity CollectionOrderSyntax Written Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Simulate Selection Instructions Arity
variable {V : Type} {x y : Env V → Count}

def Names.pairProgram {f : Count → Count → Count}
    (p : Makes Test (fun v => f v.1 v.2)) (a : Names x) (b : Names y) :
    Names (fun ρ => f (x ρ) (y ρ)) := by
  have t := compiled (p.after (firstProgram.withOther secondProgram)) (a.couple b)
  constructor
  apply t.graph.byIff
  intro ρ
  rw [firstPart_key,secondPart_key]

def described (d : Certificate) (a : Names x) (b : Names y) :
    States (fun ρ => d.Reports (x ρ) (y ρ)) := by
  unfold Certificate.Reports
  apply States.someValue
  exact (Names.pairProgram (f := d.tryAt) d.program a.up Names.last).same b.up.more

def positive (s : Thirds.Search) (a : Names x) :
    States (fun ρ => s.Appears (x ρ)) := by
  let d := Thirds.negateResult s.test
  have e := (Names.compiled d (a.up.couple Names.last)).same Names.base
  unfold Thirds.Search.Appears
  apply States.someValue
  apply e.byIff
  intro ρ
  rw [firstPart_key,secondPart_key]
  cases s.check (x (outer ρ)) (here ρ)
  · exact ⟨fun h => (no_zero _ h).elim,fun h => (Bool.false_ne_true h).elim⟩
  exact ⟨fun _ => rfl,fun _ => rfl⟩

def query (s : Thirds.Search) :
    States (fun ρ : Env (Option Empty) => s.Appears (here ρ)) :=
  positive s Names.last

theorem query_iff (s : Thirds.Search) (i : Count) :
    meaning (query s).text i ↔ ∃ k, s.check i k = true :=
  (query s).exactAt (bind absent i)

def derivable {Row : Type} {read : Count → Row} (r : Derivation.Rules read) (a : Names x) :
    States (fun ρ => r.Derived (x ρ)) := by
  unfold Derivation.Rules.Derived
  apply States.someValue
  exact a.up.present (Names.compiled r.build Names.last)

end ReasonProblem.Describe
