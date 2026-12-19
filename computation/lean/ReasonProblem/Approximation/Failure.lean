import ReasonProblem.Foundations.Label
import ReasonProblem.Approximation.Names

/-! Search a numerical program for a zero return. Specialize it to
the precise two-request check of the analysis paper. The search reads
the spelling of the proposed program. -/
namespace ReasonProblem.Measure.Certification
open Current Arithmetic Quantity Script Selection Instructions Arity Thirds Simulate
  CollectionRatioSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def zeroTrial (p m : Count) :=
  agrees (trial (secondPart m) p (firstPart m)) (next zero)

def zeros : Search :=
  let v := last .num .num
  ⟨zeroTrial,eq (evaluate (Build.right v) (previous .num .num) (Build.left v))
    (value _ (next zero))⟩

theorem zeros_iff (p : Code .num .num) :
    zeros.Appears (Simulate.write p) ↔ ∃ k : Count, eval p k = zero := by
  constructor
  · rintro ⟨m,h⟩
    have e : trial (secondPart m) (Simulate.write p) (firstPart m) = next zero :=
      (agrees_iff _ _).mp h
    rcases Returns.safe (all_runs p (firstPart m)) (secondPart m) with t|t
    · exact (no_zero _ (e.symm.trans t)).elim
    exact ⟨_,cancel (t.symm.trans e)⟩
  rintro ⟨k,h⟩
  obtain ⟨n,e⟩ := Returns.ready (all_runs p k)
  refine ⟨key k n,?_⟩
  change zeroTrial _ _ = true
  rw [zeroTrial,firstPart_key,secondPart_key]
  exact (agrees_iff _ _).mpr ((e _ (le_self _)).trans (congrArg next h))

abbrev Query := Kind.both .num (.both Report Report)

def entry (a : Value Query) :=
  Measure.inspect (band a.2.1) (band a.2.2) a.1

def validPair : Asks Query entry :=
  let a : Sends Query (fun u => band u.2.1) :=
    (previous Report Report).after (last .num (.both Report Report))
  let b : Sends Query (fun u => band u.2.2) :=
    (last Report Report).after (last .num (.both Report Report))
  and (test (low a) (high b))
    (test (high a) (plus (low a) (eps (previous .num (.both Report Report)))))

def probe (p : Raw) : Code .num .num :=
  .thenDo (.pair firstProgram.code
    (.pair (.thenDo firstProgram.code p) (.thenDo secondProgram.code p)))
    (BinaryRule.numeral validPair).code

def label (u : Count) :=
  let a := Simulate.write firstProgram.code
  let b := Simulate.write secondProgram.code
  let c := Simulate.write (BinaryRule.numeral validPair).code
  let l := triple Tag.thenDo a u
  let r := triple Tag.thenDo b u
  triple Tag.thenDo (triple Tag.pair a (triple Tag.pair l r)) c

def make : Makes .num label :=
  let a := Label.emit firstProgram.code (s := .num)
  let b := Label.emit secondProgram.code (s := .num)
  let l := Label.two Tag.thenDo a (use .num)
  let r := Label.two Tag.thenDo b (use .num)
  Label.two Tag.thenDo (Label.two Tag.pair a (Label.two Tag.pair l r))
    (Label.emit (BinaryRule.numeral validPair).code)

theorem label_ok (p : Raw) : label (Simulate.write p) = Simulate.write (probe p) := rfl

theorem test_iff (p : Raw) (k : Count) : eval (probe p) k = zero ↔
    Measure.inspect (decode p (firstPart k)) (decode p (secondPart k)) (firstPart k) ≠ true := by
  let i := eval firstProgram.code k
  let j := eval secondProgram.code k
  have e : eval (probe p) k = BinaryRule.number (Measure.inspect (decode p i) (decode p j) i) :=
    (BinaryRule.numeral validPair).ok (i,eval p i,eval p j)
  have a : i = firstPart k := firstProgram.ok k
  have b : j = secondPart k := secondProgram.ok k
  rw [e,a,b]
  cases Measure.inspect _ _ _
  · exact ⟨fun _ => Bool.false_ne_true,fun _ => rfl⟩
  exact ⟨fun g => (no_zero _ g).elim,fun h => (h rfl).elim⟩

def failures := zeros.onInputs make

theorem failed (p : Raw) : failures.Appears (Simulate.write p) ↔
    ∃ i j, Measure.inspect (decode p i) (decode p j) i ≠ true := by
  apply (zeros.appears_on make _).trans
  rw [label_ok]
  apply (zeros_iff _).trans
  constructor
  · rintro ⟨k,h⟩
    exact ⟨_,_,(test_iff p k).mp h⟩
  rintro ⟨i,j,h⟩
  apply Exists.intro (key i j)
  apply (test_iff _ _).mpr
  rw [firstPart_key,secondPart_key]
  exact h

theorem no_failure (p : Raw) :
    Valid (decode p) ↔ ¬failures.Appears (Simulate.write p) := by
  apply (valid_iff _).trans
  constructor
  · intro h u
    obtain ⟨i,j,v⟩ := (failed p).mp u
    exact v (h i j)
  intro h i j
  cases e : Measure.inspect (decode p i) (decode p j) i
  · exact (h ((failed p).mpr ⟨i,j,fun k => Bool.false_ne_true (e.symm.trans k)⟩)).elim
  rfl

end ReasonProblem.Measure.Certification
