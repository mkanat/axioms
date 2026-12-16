import ReasonProblem.Questions.Deduction

/-! A second finite alphabet is unnecessary. Use the same two
marks for the formulas, with distinct tags for each sort of binder. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Ink
open Reading ReasonSpace Term

@[match_pattern] def field2 (b c : Bool) (x : Tree) := joint (joint (point b) (point c)) x
@[match_pattern] def field3 (b c d : Bool) (x y : Tree) :=
  joint (joint (joint (point b) (point c)) (point d)) (joint x y)

def put : {V W : Type} → Scope V → Scope W → Form V W → Tree
  | _,_,_,_,.empty => .point false
  | _,_,s,_,.eq x y => field3 false false false (writeExpr s x) (writeExpr s y)
  | _,_,s,t,.test j x => field3 false false true (t.write j) (writeExpr s x)
  | _,_,s,t,.both a b => field3 false true false (put s t a) (put s t b)
  | _,_,s,t,.either a b => field3 false true true (put s t a) (put s t b)
  | _,_,s,t,.give a b => field3 true false false (put s t a) (put s t b)
  | _,_,s,t,.all a => field2 false false (put s.more t a)
  | _,_,s,t,.witness a => field2 false true (put s.more t a)
  | _,_,s,t,.every a => field2 true false (put s t.more a)
  | _,_,s,t,.someQ a => field2 true true (put s t.more a)

def role {W : Type} (t : Scope W) (x : Tree) : Option (ULift.{1} W) :=
  (t.read x).map ULift.up

theorem role_ok {W : Type} (t : Scope W) (i : W) :
    role t (t.write i) = some ⟨i⟩ := by
  rw [role,t.ok]
  rfl

def take : {V W : Type} → Scope V → Scope W → Tree → Option (Form V W)
  | _,_,_,_,.point false => some .empty
  | _,_,s,_,field3 false false false x y => do
    return .eq (← readSmall s x).down (← readSmall s y).down
  | _,_,s,t,field3 false false true x y => do
    return .test (← role t x).down (← readSmall s y).down
  | _,_,s,t,field3 false true false x y => do return .both (← take s t x) (← take s t y)
  | _,_,s,t,field3 false true true x y => do return .either (← take s t x) (← take s t y)
  | _,_,s,t,field3 true false false x y => do return .give (← take s t x) (← take s t y)
  | _,_,s,t,field2 false false x => do return .all (← take s.more t x)
  | _,_,s,t,field2 false true x => do return .witness (← take s.more t x)
  | _,_,s,t,field2 true false x => do return .every (← take s t.more x)
  | _,_,s,t,field2 true true x => do return .someQ (← take s t.more x)
  | _,_,_,_,.point true
  | _,_,_,_,.joint (.point _) _
  | _,_,_,_,.joint (.joint (.point _) (.joint _ _)) _
  | _,_,_,_,.joint (.joint (.joint (.joint _ _) _) _) _
  | _,_,_,_,.joint (.joint (.joint (.point _) (.joint _ _)) _) _
  | _,_,_,_,.joint (.joint (.joint (.point _) (.point _)) (.joint _ _)) _
  | _,_,_,_,.joint (.joint (.joint (.point _) (.point _)) (.point _)) (.point _)
  | _,_,_,_,field3 true false true _ _
  | _,_,_,_,field3 true true _ _ _ => none

variable {V W : Type}

theorem restored (s : Scope V) (t : Scope W) (a : Form V W) :
    take s t (put s t a) = some a := by
  induction a with
  | empty => rfl
  | eq => rw [put,field3,take,small_ok,small_ok]; rfl
  | test => rw [put,field3,take,role_ok,small_ok]; rfl
  | both _ _ h k | either _ _ h k | give _ _ h k => rw [put,field3,take,h,k]; rfl
  | all _ h | witness _ h | every _ h | someQ _ h => rw [put,field2,take,h]; rfl

theorem faithful (s : Scope V) (t : Scope W) {a b : Form V W} (e : put s t a = put s t b) :
    a = b := Option.some.inj ((restored s t _).symm.trans
      ((congrArg (take s t) e).trans (restored s t _)))

def onlyNumbers : {V W : Type} → Form V W → Bool
  | _,_,.empty | _,_,.eq _ _ | _,_,.test _ _ => true
  | _,_,.both a b | _,_,.either a b | _,_,.give a b => onlyNumbers a && onlyNumbers b
  | _,_,.all a | _,_,.witness a => onlyNumbers a
  | _,_,.every _ | _,_,.someQ _ => false

theorem exact (a : Form V W) : onlyNumbers a = true ↔ a.numerical := by
  induction a with
  | empty | eq | test => exact ⟨fun _ => trivial,fun _ => rfl⟩
  | both _ _ h k | either _ _ h k | give _ _ h k =>
    exact (Quantity.both_iff _ _).trans (and_congr h k)
  | all _ h | witness _ h => exact h
  | every | someQ => exact ⟨fun h => Bool.false_ne_true h,fun h => False.elim h⟩

end Ink
end ReasonProblem.Questions
