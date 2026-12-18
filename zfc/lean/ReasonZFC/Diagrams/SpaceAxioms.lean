import ReasonZFC.Diagrams.SpaceLanguage

/-! Each comparison law is a finite formula with just a stock and a predicate
as inputs. The quantifiers here write syntax. They take no arguments from a
Lean model of the laws. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Space
open Sign Raw.Build

variable {N V : Type}

abbrev MoreTwo (N : Type) := Option (Option N)
abbrev MoreThree (N : Type) := Option (MoreTwo N)
abbrev MoreFour (N : Type) := Option (MoreThree N)
abbrev MoreSix (N : Type) := MoreTwo (MoreFour N)

def three (s : Term N) (f : Term (MoreThree N) → Term (MoreThree N) →
    Term (MoreThree N) → Term (MoreThree N) → Saying (MoreThree N) V) : Saying N V :=
  .allN (.allN (.allN (f (up3 s) (up2 newVar) (up newVar) newVar)))

def four (s : Term N) (f : Term (MoreFour N) → Term (MoreFour N) → Term (MoreFour N) →
    Term (MoreFour N) → Term (MoreFour N) → Saying (MoreFour N) V) : Saying N V :=
  .allN (.allN (.allN (.allN (f (up4 s) (up3 newVar) (up2 newVar) (up newVar) newVar))))

def six (s : Term N) (f : Term (MoreSix N) → Term (MoreSix N) → Term (MoreSix N) →
    Term (MoreSix N) → Term (MoreSix N) → Term (MoreSix N) → Term (MoreSix N) →
    Saying (MoreSix N) V) : Saying N V :=
  .allN (.allN (.allN (.allN (.allN (.allN
    (f (up6 s) (up5 newVar) (up4 newVar) (up3 newVar) (up2 newVar) (up newVar) newVar))))))

/-- Either orientation expresses one weak preference. Both together express a tie. -/
def domain (s : Term N) (r : V) : Saying N V :=
  three s fun u p x y => .imp (weak r p x y) (ask u p x y)

def total (s : Term N) (r : V) : Saying N V :=
  three s fun u p x y => .imp (ask u p x y) (either (weak r p x y) (weak r p y x))

def congruent (s : Term N) (r : V) : Saying N V :=
  six s fun u p x y q a b => .imp (identifies u p q) (.imp (identifies u x a)
    (.imp (identifies u y b) (agree (weak r p x y) (weak r q a b))))

def transitivity (s : Term N) (r : V) : Saying N V :=
  four s fun u p x y z => .imp (weak r p x y) (.imp (weak r p y z)
    (.imp (ask u p x z) (weak r p x z)))

def agreement (s : Term N) (r : V) : Saying N V :=
  four s fun u p q x y =>
    .imp (neg (identifies u p q)) (.imp (weak r p x y) (.imp (weak r q x y)
      (.imp (ask u (bracket p q) x y) (.and (weak r (bracket p q) x y)
        (.imp (neg (weak r p y x)) (neg (weak r (bracket p q) y x)))))))

/-- For a given distinct pair of individuals it suffices to have a third. -/
def separation (s : Term N) (r : V) : Saying N V :=
  three s fun u i j k => .imp (now u i) (.imp (now u j) (.imp (now u k)
    (.imp (distinct i j k) (tellApart u r (point i) (point j)))))

/-- Balance and Affinity share the quantifiers over the two members. -/
def balance (s : Term N) (r : V) : Saying N V :=
  .allN (.allN
    (let x := up newVar
     let y := newVar
     .and (.imp (ask (up2 s) (bracket x y) x y) (weak r (bracket x y) x y))
       (.imp (ask (up2 s) x (bracket x y) y)
         (.imp (tellApart (up2 s) r x y) (neg (weak r x y (bracket x y)))))))

def stability (s : Term N) (r : V) : Saying N V :=
  three s fun u p x y => .imp (strict r p x y)
    (someN (.and (iterates (up p) (up y) newVar)
      (.and (ask (up u) (up p) (up x) newVar) (strict r (up p) (up x) newVar))))

def laws (s : Term N) (r : V) : Saying N V :=
  .and (domain s r) (.and (total s r) (.and (congruent s r)
    (.and (transitivity s r) (.and (agreement s r) (.and (separation s r)
      (.and (balance s r) (stability s r)))))))

def completion (s : Term N) : Saying N V := someP (laws s none)

def necessary (s : Term N) (p : Saying N (Option V)) : Saying N V :=
  .allP (.imp (laws s none) p)

end Space

end ReasonProblem.Diagrams.Reflection
