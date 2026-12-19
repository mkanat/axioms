import ReasonProblem.Approximation.Correct
import ReasonProblem.Approximation.Optimize

/-! Correct an entire family with a single instruction. The other
argument may itself be a written rule. No choice of a program or
a proof for each instance is needed. -/
namespace ReasonProblem.Measure.Repair
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {s : Kind} (p : Code (.both s .num) Report)

def replies (x : Value s) (i : Count) := band (eval p (x,i))

def acting (t : Corrector) :
    Sends (.both s .num) (fun x => answer (replies p x.1) x.2) :=
  ⟨.thenDo (.pair (.keep (.thenDo (.pair (.thenDo .left .left) .right) p)) .right)
    t.code,fun x => t.ok ((fun k => eval p (x.1,k)),x.2)⟩

def carrying := (acting p transform).code

theorem carried (x : Value s) (i : Count) :
    eval (carrying p) (x,i) = showBand (answer (replies p x) i) :=
  (acting p transform).ok (x,i)

theorem given (x : Value s) (h : Valid (replies p x)) (i : Count) :
    eval (carrying p) (x,i) = eval p (x,i) :=
  (carried p x i).trans (congrArg showBand (unchanged h i))

def sequence (q : Code Two Report) : Sequence :=
  ⟨fun j => answer (replies q j),⟨carrying q,fun x => carried q x.1 x.2⟩,
    fun _ => valid _⟩

theorem all_terms (q : Code Two Report) (j : Count) (h : Valid (replies q j)) (i : Count) :
    ((sequence q).term j).output i = band (eval q (j,i)) :=
  (Name.delivered _ _).trans (unchanged h i)

theorem every_sequence (u : Sequence) (j i : Count) :
    ((sequence u.program.code).term j).output i = u.reply j i := by
  have e (k : Count) : replies u.program.code j k = u.reply j k :=
    congrArg band (u.program.ok (j,k))
  have h : Valid (replies u.program.code j) := by
    apply (valid_iff _).mpr
    intro a b
    rw [e,e]
    exact (valid_iff _).mp (u.valid j) _ _
  exact (all_terms u.program.code j h i).trans (e i)

open Optimize BinaryRule

def turn (q : Code Request Report) : Code (.both Observe.Stream .num) Report :=
  .thenDo (.pair .right .left) q

def swapped (q : Code (.both Observe.Stream .num) Report) : Code Request Report :=
  .thenDo (.pair .right .left) q

theorem swapped_at (q : Code (.both Observe.Stream .num) Report) (i : Count)
    (f : Value Observe.Stream) : eval (swapped q) (i,f) = eval q (f,i) := rfl

theorem family_at (q : Code Request Report) (a : Argument) (i : Count) :
    band (eval (swapped (carrying (turn q))) (i,eval a.code)) =
      answer (replies (turn q) (eval a.code)) i :=
  congrArg band ((swapped_at _ _ _).trans (carried _ _ _))

def family (q : Code Request Report) : Family where
  code := swapped (carrying (turn q))
  works a := by
    apply (valid_iff _).mpr
    intro i j
    exact (congrArg₂ (fun x y => Measure.inspect x y i)
      (family_at q a i) (family_at q a j)).trans ((valid_iff _).mp (valid _) i j)

theorem all_rules (q : Code Request Report) (a : Argument)
    (h : Valid (fun i => band (eval q (i,eval a.code)))) (i : Count) :
    ((family q).atRule a).output i = band (eval q (i,eval a.code)) :=
  (Name.delivered _ _).trans ((family_at q a i).trans
    (unchanged (f := replies (turn q) (eval a.code)) h i))

theorem every_family (u : Family) (a : Argument) (i : Count) :
    ((family u.code).atRule a).output i = (u.atRule a).reply i :=
  all_rules _ _ (u.works a) _

end ReasonProblem.Measure.Repair
