import ReasonProblem.Diagrams.CurrentStock

/-! Formulas written in the two-sorted calculus. A grammatical test expands to
the assertion that every predicate closed under the finite formation rules
accepts the mark. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Space
open Sign Raw.Build

variable {N V : Type}

abbrev Term (N : Type) := Pattern N
abbrev Saying := Sentence

def permitted (t : Term N) : Saying N V :=
  .allP (.imp ((grammar.change Empty.elim).say none) (.bit none t))

def neg (p : Saying N V) := Sentence.imp p .absurd
def either (p q : Saying N V) := Sentence.imp (neg p) q
def agree (p q : Saying N V) := Sentence.and (.imp p q) (.imp q p)
def someN (p : Saying (Option N) V) := neg (Sentence.allN (neg p))
def someP (p : Saying N (Option V)) := neg (Sentence.allP (neg p))

def newVar : Term (Option N) := .var none
def up (a : Term N) := a.change some
def up2 (a : Term N) := up (up a)
def up3 (a : Term N) := up (up2 a)
def up4 (a : Term N) := up (up3 a)
def up5 (a : Term N) := up (up4 a)
def up6 (a : Term N) := up (up5 a)

def now (s i : Term N) : Saying N V := permitted (listed s i)
def names (s x : Term N) : Saying N V := permitted (form s x)
def contributes (x i : Term N) : Saying N V := permitted (uses x i)
def identifies (s x y : Term N) : Saying N V := permitted (same s x y)
def iterates (p y t : Term N) : Saying N V := permitted (later p y t)

def forms (s x y : Term N) : Saying N V :=
  .and (names s x) (.and (names s y) (neg (identifies s x y)))

def weak (r : V) (p x y : Term N) : Saying N V := .bit r (.pair p (.pair x y))
def strict (r : V) (p x y : Term N) : Saying N V :=
  .and (weak r p x y) (neg (weak r p y x))

def distinct (i j k : Term N) : Saying N V :=
  .and (neg (.eq i j)) (.and (neg (.eq i k)) (neg (.eq j k)))

def representatives (p x y i j k : Term N) : Saying N V :=
  .and (contributes p i) (.and (contributes x j) (.and (contributes y k) (distinct i j k)))

def represented (p x y : Term N) : Saying N V :=
  someN (someN (someN (representatives (up3 p) (up3 x) (up3 y)
    (up2 newVar) (up newVar) newVar)))

def ask (s p x y : Term N) : Saying N V :=
  .and (names s p) (.and (names s x) (.and (names s y)
    (.and (neg (identifies s p x)) (.and (neg (identifies s p y))
      (.and (neg (identifies s x y)) (represented p x y))))))

def tellApart (s : Term N) (r : V) (p q : Term N) : Saying N V :=
  someN (someN (.and (ask (up2 s) (up2 p) (up newVar) newVar)
    (.and (ask (up2 s) (up2 q) (up newVar) newVar)
    (neg (agree (weak r (up2 p) (up newVar) newVar)
      (weak r (up2 q) (up newVar) newVar))))))

end Space

end ReasonProblem.Diagrams.Reflection
