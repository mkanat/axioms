import ReasonProblem.Prediction.Spelling
import ReasonProblem.Proofs.Traversal

/-! Compile any three leaf instructions and one binary instruction
to a program on *numerals*. No function or tree traversal operation
is passed as input to the resulting program. -/
namespace ReasonProblem.Prediction
open Current Arithmetic Quantity CollectionOrderSyntax Selection Script Written Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open ReasonSpace Term Rewriting Numbering

structure Scheme (t : Kind) where
  leaf : Label → Value t
  combine : Value t → Value t → Value t
  putLabel : ∀ i, Gives .unit t (fun _ => leaf i)
  putJoint : Gives (.both t t) t (fun x => combine x.1 x.2)

namespace Scheme
variable {t : Kind} (s : Scheme t)

def fold : Word → Value t
  | point i => s.leaf i
  | joint x y => s.combine (fold x) (fold y)

abbrev Table (t : Kind) := Kind.give .num t

def entry (g : Count → Value t) (n : Count) :=
  if isFirst n then s.leaf (some false)
  else if isFirst (prior n) then s.leaf (some true)
  else if isFirst (prior (prior n)) then s.leaf none
  else
    let v := parts (prior (prior n))
    s.combine (g v.1) (g v.2)

def readPair : Gives (.both (Table t) Duo) t
    (fun u => s.combine (u.1 u.2.1) (u.1 u.2.2)) :=
  let g := previous (Table t) Duo
  let n := last (Table t) Duo
  s.putJoint.after ((Build.call g ((previous _ _).after n)).withOther
    (Build.call g ((last _ _).after n)))

def body : Gives (.both (Table t) .num) t (fun u => s.entry u.1 u.2) :=
  let n := last (Table t) .num
  let k := previousNumber n
  let l := previousNumber k
  let put := fun i => (s.putLabel i).after (written (.skip (s := .both (Table t) .num)))
  conditional (atStart n) (put (some false)) <|
  conditional (atStart k) (put (some true)) <|
  conditional (atStart l) (put none) <|
    s.readPair.after ((previous _ _).withOther (splitCode.after l))

def deeper : Code (Table t) (Table t) := .keep s.body.code
def init : Code .num (Table t) := .keep (.thenDo .skip (s.putLabel none).code)
def rows : Count → Count → Value t := Attach.iterate (X := Value (Table t)) (eval s.init zero) (eval s.deeper)

theorem additional (n w : Count) :
    s.rows (next n) w = s.entry (s.rows n) w := s.body.ok (s.rows n,w)

def build : Gives .num (Table t) s.rows :=
  iterateFor (s := .num) (t := Table t) (step := fun _ => eval s.deeper)
    (use .num) (written s.init) ((written s.deeper).after (result _ _))

def readAt (w : Count) := s.rows (next w) w
def program : Gives .num t s.readAt :=
  let p := Build.call (a := .num) (b := t) (s.build.after (more (use .num))) (use .num)
  p

theorem at_leaf (i : Label) (g : Count → Value t) :
    s.entry g (markName i) = s.leaf i := by
  rcases i with _|(_|_) <;> rfl

theorem at_joint (g : Count → Value t) (l r : Count) :
    s.entry g (join l r) = s.combine (g l) (g r) := by
  have z : isFirst (key l r) = false := by
    cases e : isFirst (key l r)
    · rfl
    exact (((first l).then_lt (key_left r l)).ne ((first_test _).mp e).symm).elim
  unfold entry join
  rw [prior_next, prior_next, z, separates]
  rfl

theorem enough (w : Word) (n : Count) (h : number w <ₙ n) :
    s.rows n (number w) = s.fold w := by
  induction w generalizing n with
  | point i =>
    rcases split n with rfl|⟨k,rfl⟩
    · exact (not_lt_zero _ h).elim
    exact (s.additional _ _).trans (s.at_leaf _ _)
  | joint x y a b =>
    rcases split n with rfl|⟨k,rfl⟩
    · exact (not_lt_zero _ h).elim
    have f : join (number x) (number y) ≤ₙ k := lt_next.mp h
    rw [additional,number,at_joint,a k ((left_lt _ _).then_le f),
      b k ((right_lt _ _).then_le f)]
    rfl

theorem computes (w : Word) : eval s.program.code (number w) = s.fold w :=
  (s.program.ok _).trans (s.enough _ _ (before _))

end Scheme
end ReasonProblem.Prediction
