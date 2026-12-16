import ReasonProblem.Foundations.Unwind
import ReasonProblem.Translation.Controller

/-! Verify the two fixed pieces of input and the varying block of
marks against the external index convention once. -/
namespace ReasonProblem.Implementation
open ReasonComputation Machine Turing PartrecToTM2 Current Simulate Marks

def digit : Γ' → Bool
  | .bit1 => true
  | _ => false

theorem pos_carry (n : PosNum) :
    carry ((trPosNum n).map digit) = (trPosNum n.succ).map digit := by
  induction n with
  | one => rfl
  | bit0 _ _ => rfl
  | bit1 _ h => exact congrArg (List.cons false) h

theorem cast_carry (n : Num) : carry ((trNum n).map digit) = (trNum n.succ).map digit := by
  cases n with
  | zero => rfl
  | pos n => exact pos_carry n

theorem same_digits : ∀ x : Count, digits x = (trNat (standard x)).map digit := by
  apply Attach.every (fun x => digits x = (trNat (standard x)).map digit)
  · rfl
  intro n h
  change carry (digits n) = _
  rw [h,standard_next]
  unfold trNat
  rw [Nat.cast_succ,Num.add_one,cast_carry]

theorem blocks_pos (n : PosNum) : blocks ((trPosNum n).map digit) =
    spell (word (trPosNum n ++ [.cons])) := by
  induction n with
  | one => rfl
  | bit0 _ h => exact congrArg (fun w => false :: false :: true :: false :: w) h
  | bit1 _ h => exact congrArg (fun w => false :: false :: true :: true :: w) h

theorem blocks_num (n : Num) : blocks ((trNum n).map digit) =
    spell (word (trNum n ++ [.cons])) := by
  cases n with
  | zero => rfl
  | pos n => exact blocks_pos n

theorem same_marks (x : Count) : Marks.print x = spell (word (trList [standard x])) := by
  rw [Marks.print,same_digits]
  exact blocks_num _

def blank := [false,true]
def prepare (first index : List Bool) (x : Count) : Table.Words Slot
  | .first => first
  | .third => index ++ Marks.print x
  | _ => blank

theorem same_input (t : Program) (i : ℕ) (x : Count) :
    prepare (spell (tag t (init t []).l)) (spell (raw (trNat i ++ [.cons]))) x =
      store (input t i (standard x)) := by
  funext k
  cases k <;> try rfl
  change _ ++ Marks.print x = spell (word (trNat i ++ .cons :: trList [standard x]))
  rw [same_marks,← splice,← word_append,List.append_assoc]
  rfl

theorem same_output (t : Program) (y : Count) :
    store (output t (standard y)) .third = Marks.print y := (same_marks y).symm

end ReasonProblem.Implementation
