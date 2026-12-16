import ReasonProblem.Derivation.Types

/-! An enumeration of typed programs by rules. Four kind slots and
three program slots suffice for every constructor, including branch. -/
namespace ReasonProblem.Derivation.Typing
open Current Script Selection Simulate Arity Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Row where
  a : Count
  b : Count
  c : Count
  d : Count
  p : Count
  q : Count
  r : Count

def row (x : Count) : Row :=
  let left := firstPart x
  let right := secondPart x
  ⟨firstPart (firstPart left),secondPart (firstPart left),
   firstPart (secondPart left),secondPart (secondPart left),
   firstPart right,firstPart (secondPart right),secondPart (secondPart right)⟩

theorem all_rows (u : Row) : ∃ x, row x = u := by
  refine ⟨key (key (key u.a u.b) (key u.c u.d)) (triple u.p u.q u.r),?_⟩
  simp only [row,triple,firstPart_key,secondPart_key,-eq_self]
  rfl

abbrev Word := Entry row
abbrev Book := Rules row

def a : Word := ⟨Row.a,firstProgram.after (firstProgram.after firstProgram)⟩
def b : Word := ⟨Row.b,secondProgram.after (firstProgram.after firstProgram)⟩
def c : Word := ⟨Row.c,firstProgram.after (secondProgram.after firstProgram)⟩
def d : Word := ⟨Row.d,secondProgram.after (secondProgram.after firstProgram)⟩
def p : Word := ⟨Row.p,firstProgram.after secondProgram⟩
def q : Word := ⟨Row.q,firstProgram.after (secondProgram.after secondProgram)⟩
def r : Word := ⟨Row.r,secondProgram.after (secondProgram.after secondProgram)⟩

def tagged (i : Count) (x : Word) := Derivation.paired (fixed i) x
def form (i : Count) (x y : Word) := tagged i (Derivation.paired x y)
def leaf (i : Count) := tagged i (fixed zero)
def labelOf (s t f : Word) :=
  Derivation.paired s (Derivation.paired t f)
def identity (s : Word) := labelOf s s (leaf Tag.take)
def prod := form Tag.step
def alt := form Tag.skip
def arr := form Tag.thenDo
def U : Word := fixed (code .unit)
def N : Word := fixed (code .num)
def three (i : Count) := form i p (Derivation.paired q r)

namespace Ruleset
open Rules

def basic : Book :=
  both (record (identity (prod a b))) <|
  both (record (identity (alt a b))) <|
  both (record (identity (arr a b))) <|
  both (record (labelOf a U (leaf Tag.skip))) <|
  both (record (labelOf a N (leaf Tag.base))) <|
  both (record (labelOf (prod a b) a (leaf Tag.left))) <|
  record (labelOf (prod a b) b (leaf Tag.right))

def single : Book :=
  both (require (labelOf a N p) (record (labelOf a N (tagged Tag.step p)))) <|
  both (require (labelOf a b p) (record (labelOf a (alt b c) (tagged Tag.first p)))) <|
  both (require (labelOf a c p) (record (labelOf a (alt b c) (tagged Tag.second p)))) <|
  require (labelOf (prod a b) c p) (record (labelOf a (arr b c) (tagged Tag.keep p)))

def double : Book :=
  both (require (labelOf a b p) <| require (labelOf b c q) <|
    record (labelOf a c (form Tag.thenDo p q))) <|
  both (require (labelOf a b p) <| require (labelOf a c q) <|
    record (labelOf a (prod b c) (form Tag.pair p q))) <|
  require (labelOf a (arr b c) p) <| require (labelOf a b q) <|
    record (labelOf a c (form Tag.fill p q))

def tripleUse : Book :=
  both (require (labelOf a (alt b c) p) <| require (labelOf (prod a b) d q) <|
    require (labelOf (prod a c) d r) <| record (labelOf a d (three Tag.branch))) <|
  require (labelOf a N p) <| require (labelOf a b q) <|
    require (labelOf (prod a (prod N b)) b r) <| record (labelOf a b (three Tag.repeatOn))

def all : Book := both (record (identity U)) <| both (record (identity N)) <|
  require (identity a) <| require (identity b) <| require (identity c) <| require (identity d) <|
  both basic (both single (both double tripleUse))

end Ruleset
end ReasonProblem.Derivation.Typing
