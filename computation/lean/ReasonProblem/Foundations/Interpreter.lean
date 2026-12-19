import ReasonProblem.Coding.Universal
import ReasonProblem.Interpreter.Certificates

/-! A single program tests a proposed result and a finite table depth.
Both the source and its argument are data for that same test. -/
namespace ReasonProblem.Simulate
open Current Arithmetic Script Selection Instructions Arity Describe
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def attempt (i u : Count) : Count :=
  if member (triple (firstPart i) (secondPart i) (firstPart u))
      (Execution.book.rules.table (secondPart u)) then next (firstPart u)
  else zero

def interpreter : Certificate :=
  let i := previous .num .num
  let u := last .num .num
  let y := firstProgram.after u
  ⟨attempt,conditional
    (inspect (couple (firstProgram.after i) (couple (secondProgram.after i) y))
      (Execution.book.rules.build.after (secondProgram.after u)))
    (Instructions.more y) (value _ zero)⟩

theorem report_iff (i y : Count) :
    interpreter.Reports i y ↔ Execution.Appears (firstPart i) (secondPart i) y := by
  constructor
  · rintro ⟨u,e⟩
    change attempt i u = next y at e
    unfold attempt at e
    split at e
    · rename_i h
      exact (cancel e) ▸ (show Execution.Appears (firstPart i) (secondPart i) (firstPart u)
        from ⟨_,h⟩)
    exact False.elim (no_zero _ e.symm)
  intro a
  obtain ⟨d,h⟩ := a.stored
  refine ⟨key y d,?_⟩
  change attempt i (key y d) = next y
  unfold attempt
  rw [firstPart_key,secondPart_key,ite_eq_left h]

theorem deterministic (i y z : Count) (a : interpreter.Reports i y)
    (b : interpreter.Reports i z) : y = z :=
  Execution.unique ((report_iff i y).mp a) ((report_iff i z).mp b)

def source {s t : Kind} (p : Code s t) (x : Data s) := key (write p) (data x)

theorem with_run {s t : Kind} {p : Code s t} {x : Data s} {y : Data t}
    (h : Run p x y) (z : Count) : interpreter.Reports (source p x) z ↔ z = data y := by
  apply (report_iff _ _).trans
  rw [source,firstPart_key,secondPart_key]
  exact ⟨fun a => Execution.unique a (Execution.complete h),fun e => e.symm ▸ Execution.complete h⟩

theorem all_kinds {s t : Kind} (p : Code s t) (x : Data s) (z : Count) :
    interpreter.Reports (source p x) z ↔ z = data (run p x).1 :=
  with_run (run p x).2 z

theorem numerical (p : Code .num .num) (x z : Count) :
    interpreter.Reports (source p (.num x)) z ↔ z = eval p x := by
  apply (report_iff _ _).trans
  rw [source,firstPart_key,secondPart_key]
  exact (Execution.outputs p x z).trans ⟨Eq.symm,Eq.symm⟩

end ReasonProblem.Simulate
