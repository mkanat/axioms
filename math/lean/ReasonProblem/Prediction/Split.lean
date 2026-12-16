import ReasonProblem.Finite.Key

/-! Split a positive pair name. An initial no means move past
one digit. At the first yes leave the answer unchanged. The input
numeral itself bounds the number of moves. -/
namespace ReasonProblem.Prediction
open Current Arithmetic Quantity CollectionOrderSyntax Selection Script Written Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

abbrev Duo := Kind.both .num .num

def advance (u : Count × Count) : Count × Count :=
  if head u.2 then u else (next u.1,rest u.2)

def walk (u : Count × Count) := Attach.iterate u advance

theorem shift (u : Count × Count) : ∀ n, walk u (next n) = walk (advance u) n :=
  Attach.every _ rfl fun _ h => congrArg advance h

theorem stay (i y : Count) : ∀ n, walk (i,front true y) n = (i,front true y) := by
  apply Attach.every (fun n => walk (i,front true y) n = (i,front true y))
  · rfl
  intro n ih
  rw [shift]
  have h : advance (i,front true y) = (i,front true y) := by
    unfold advance
    dsimp only
    rw [head_front]
    rfl
  rw [h]
  exact ih

theorem arrived (y : Count) : ∀ x i n, x ≤ₙ n →
    walk (i,key x y) n = (plus x i,front true y) := by
  apply Attach.every (fun x => ∀ i n, x ≤ₙ n →
    walk (i,key x y) n = (plus x i,front true y))
  · exact fun i n _ => stay i y n
  intro x ih i n h
  rcases split n with rfl|⟨z,rfl⟩
  · exact (not_lt_zero x h).elim
  have a : advance (i,key (next x) y) = (next i,key x y) := by
    change advance (i,front false (key x y)) = _
    unfold advance
    dsimp only
    rw [head_front,rest_front]
    rfl
  rw [shift,a,ih _ _ h.lower,move]
  rfl

def parts (n : Count) : Count × Count :=
  let u := walk (zero,n) n
  (u.1,rest u.2)

theorem separates (x y : Count) : parts (key x y) = (x,y) := by
  unfold parts
  rw [arrived y x zero _ (key_left y x).le,end_plus]
  exact congrArg (fun q => (x,q)) (rest_front true y)

def advanceCode : Gives Duo Duo advance :=
  conditional (firstAnswer.after (last _ _)) (use _)
    ((more (previous _ _)).withOther ((written Examples.halve).after (last _ _)))

def splitCode : Gives .num Duo parts :=
  let loop := iterateFor (s := .num) (t := Duo) (step := fun _ => advance)
    (use .num) ((value _ zero).withOther (use _)) (advanceCode.after (result _ _))
  ((previous .num .num).withOther ((written Examples.halve).after (last _ _))).after loop

end ReasonProblem.Prediction
