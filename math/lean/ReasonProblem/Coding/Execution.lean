import ReasonProblem.Coding.Table
import ReasonProblem.Derivation.Typing

/-! The sixteen clauses of Run as positive numerical rules. The
seven freely supplied fields have the same reading as in the type
checker. No symbols for programs are added to the arithmetic. -/
namespace ReasonProblem.Describe.Execution
open Current Arithmetic Quantity CollectionOrderSyntax Written Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Selection Simulate Derivation

abbrev Slot := Field Typing.row
abbrev Ruleset := System Typing.row

def x : Slot := ⟨Typing.a,fun u => u.left.left.left⟩
def y : Slot := ⟨Typing.b,fun u => u.left.left.right⟩
def z : Slot := ⟨Typing.c,fun u => u.left.right.left⟩
def i : Slot := ⟨Typing.d,fun u => u.left.right.right⟩
def p : Slot := ⟨Typing.p,fun u => u.right.left⟩
def q : Slot := ⟨Typing.q,fun u => u.right.right.left⟩
def f : Slot := ⟨Typing.r,fun u => u.right.right.right⟩

def fixedAt (n : Count) : Slot := ⟨fixed n,fun _ => Names.value n⟩
def empty := fixedAt zero
def join (a b : Slot) : Slot :=
  ⟨Derivation.paired a.entry b.entry,fun t => (a.named t).couple (b.named t)⟩
def step (a : Slot) : Slot :=
  ⟨⟨fun t => next (a.entry.item t),Instructions.more a.entry.code⟩,fun t => (a.named t).more⟩
def double (a : Slot) : Slot :=
  ⟨⟨fun t => twice (a.entry.item t),Instructions.double a.entry.code⟩,
    fun t => (a.named t).add (a.named t)⟩
def counter (a : Slot) : Slot :=
  ⟨⟨fun t => literal (a.entry.item t),Build.literalOf a.entry.code⟩,fun t => (a.named t).literal⟩

def line (a b c : Slot) := join a (join b c)
def tagged (t : Count) := join (fixedAt t)
def leaf (t : Count) := tagged t empty
def node (t : Count) := tagged t (join p q)
def branch := tagged Tag.branch (line p q f)
def loop (a : Slot) := tagged Tag.repeatOn (line a q f)

open ReasonProblem.Describe.System

def immediate : Ruleset :=
  both (record (line (leaf Tag.take) x x)) <|
  both (record (line (leaf Tag.base) x empty)) <|
  both (record (line (leaf Tag.skip) x empty)) <|
  both (record (line (leaf Tag.left) (join x y) x)) <|
  both (record (line (leaf Tag.right) (join x y) y)) <|
  record (line (tagged Tag.keep p) x (join p x))

def unary : Ruleset :=
  require (line p x y) <|
  both (record (line (tagged Tag.step p) x (step y))) <|
  both (record (line (tagged Tag.first p) x (double y))) <|
  record (line (tagged Tag.second p) x (step (double y)))

def compose : Ruleset :=
  both (require (line p x y) <| require (line q y z) <|
    record (line (node Tag.thenDo) x z)) <|
  both (require (line p x y) <| require (line q x z) <|
    record (line (node Tag.pair) x (join y z))) <|
  require (line p x (join f i)) <| require (line q x z) <| require (line f (join i z) y) <|
    record (line (node Tag.fill) x y)

def choose : Ruleset :=
  both (require (line p x (double z)) <| require (line q (join x z) y) <|
    record (line branch x y)) <|
  require (line p x (step (double z))) <| require (line f (join x z) y) <|
    record (line branch x y)

def repeatAt : Ruleset :=
  both (require (line p x empty) <| require (line q x y) <|
    record (line (loop p) x y)) <|
  require (line p x (step i)) <| require (line (loop (counter i)) x z) <|
    require (line f (line x i z) y) <| record (line (loop p) x y)

def book : Ruleset := both immediate (both unary (both compose (both choose repeatAt)))
structure Appears (p x y : Count) : Prop where
  stored : book.rules.Derived (triple p x y)

def description {V : Type} {m n k : Env V → Count} (a : Names m) (b : Names n) (c : Names k) :
    States (fun ρ => Appears (m ρ) (n ρ) (k ρ)) :=
  (book.derived (a.couple (b.couple c))).byIff fun _ => ⟨fun e => ⟨e⟩,Appears.stored⟩

end ReasonProblem.Describe.Execution
