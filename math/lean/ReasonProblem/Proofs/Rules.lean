import ReasonProblem.Proofs.Judgment

/-! Positive rules writing the scoped syntax, all initial lines
and both inferences of the classical arithmetic presentation. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Table
open Derivation Derivation.Rules

abbrev Field := Entry Typing.row
abbrev Page := Rules Typing.row

def n := Typing.a
def a := Typing.b
def b := Typing.c
def c := Typing.d
def origin : Field := fixed zero
def succ (x : Field) : Field := ⟨fun r => next (x.item r),Instructions.more x.code⟩
def add (x y : Field) : Field :=
  ⟨fun r => plus (x.item r) (y.item r),Instructions.add x.code y.code⟩
def tag (i : Count) (x : Field) := Derivation.paired (fixed i) x
def join (i : Count) (x y : Field) := tag i (Derivation.paired x y)
def statement (k : SortOf) (x y : Field) := join k.mark x y
def val := statement .expression
def fm := statement .formula
def ok := statement .proved
def z := tag Mark.base origin
def variableAt := tag Mark.ref
def up := tag Mark.step
def plus := join Mark.equal
def times := join Mark.both
def eq := join Mark.equal
def and := join Mark.both
def or := join Mark.either
def imp := join Mark.give
def not (x : Field) := imp x z
def every := tag Mark.all
def someValue := tag Mark.witness
def more := succ n

def put (x v : Field) : Field :=
  ⟨fun r => replace (x.item r) (v.item r),Build.instanceCode x.code v.code⟩
def shift (x : Field) : Field :=
  ⟨fun r => weaken (x.item r),Build.extendCode x.code⟩
def advanced (x : Field) : Field :=
  ⟨fun r => following (x.item r),Build.inductionCode x.code⟩

def terms : Page :=
  Rules.both (record (val (add (succ a) b) (variableAt a))) <|
  Rules.both (record (val n z)) <|
  require (val n a) <|
  Rules.both (record (val n (up a))) <|
  require (val n b) <|
  Rules.both (record (val n (plus a b))) (record (val n (times a b)))

def claims : Page :=
  Rules.both (record (fm n z)) <|
  Rules.both (require (val n a) <| require (val n b) <| record (fm n (eq a b))) <|
  Rules.both (require (fm n a) <| require (fm n b) <|
    Rules.both (record (fm n (and a b))) <|
    Rules.both (record (fm n (or a b))) (record (fm n (imp a b)))) <|
  require (fm more a) <|
    Rules.both (record (fm n (every a))) (record (fm n (someValue a)))

/-- All propositional initial lines, including double negation removal. -/
def logic : Page :=
  require (fm n a) <|
  Rules.both (record (ok n (imp z a))) <|
  Rules.both (record (ok n (imp (not (not a)) a))) <|
  require (fm n b) <|
  Rules.both (record (ok n (imp a (imp b a)))) <|
  Rules.both (record (ok n (imp a (imp b (and a b))))) <|
  Rules.both (record (ok n (imp (and a b) a))) <|
  Rules.both (record (ok n (imp (and a b) b))) <|
  Rules.both (record (ok n (imp a (or a b)))) <|
  Rules.both (record (ok n (imp b (or a b)))) <|
  require (fm n c) <|
  Rules.both (record (ok n (imp (imp a (imp b c)) (imp (imp a b) (imp a c))))) <|
  record (ok n (imp (imp a c) (imp (imp b c) (imp (or a b) c))))

def arithmetic : Page :=
  require (val n a) <|
  Rules.both (record (ok n (eq a a))) <|
  Rules.both (record (ok n (not (eq (up a) z)))) <|
  Rules.both (record (ok n (eq (plus z a) a))) <|
  Rules.both (record (ok n (eq (times z a) z))) <|
  require (val n b) <|
  Rules.both (record (ok n (imp (eq (up a) (up b)) (eq a b)))) <|
  Rules.both (record (ok n (eq (plus (up a) b) (up (plus a b))))) <|
  record (ok n (eq (times (up a) b) (plus b (times a b))))

def quantifiers : Page :=
  require (fm more a) <|
  Rules.both (record (ok n (imp (and (put a z) (every (imp a (advanced a)))) (every a)))) <|
  Rules.both (require (fm n b) <|
    Rules.both (record (ok n (imp (every (imp (shift b) a)) (imp b (every a))))) <|
    record (ok n (imp (every (imp a (shift b))) (imp (someValue a) b)))) <|
  require (val n b) <|
  Rules.both (record (ok n (imp (every a) (put a b)))) <|
  Rules.both (record (ok n (imp (put a b) (someValue a)))) <|
  require (val n c) <|
  record (ok n (imp (eq b c) (imp (put a b) (put a c))))

def infer : Page :=
  Rules.both (require (ok more a) (record (ok n (every a)))) <|
  require (fm n a) <| require (fm n b) <|
  require (ok n (imp a b)) <| require (ok n a) <| record (ok n b)

def book : Page :=
  Rules.both terms (Rules.both claims (Rules.both logic (Rules.both arithmetic (Rules.both quantifiers infer))))

def row (n a b c : Count) : Typing.Row := ⟨n,a,b,c,zero,zero,zero⟩

end Table
end ReasonProblem.Numbering
