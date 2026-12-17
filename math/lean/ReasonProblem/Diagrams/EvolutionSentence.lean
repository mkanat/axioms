import ReasonProblem.Diagrams.AllResponses

/-! An explicit scheme over pairs of formulas. Every finite input has a record,
and if answers are determined there is a single record for all inputs. The
conditions that make those claims true are part of the sentence. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Change
open Sign Space

open Henkin

structure Specification (N V : Type) where
  valid : Sentence N (Option V)
  step : Sentence (Option N) (MoreTwo V)

namespace Specification
variable {N V X U : Type} (S : Specification N V)

def read (i : Sign) (ρ : N → Word) (δ : V → Sign) : Policy :=
  Policy.read i S.valid S.step ρ δ

def accepts (f : N → X) (g : V → U) (i : U) :=
  reletter f (place g i) S.valid

def plays (f : N → X) (g : V → U) (a : X) (i j : U) :=
  reletter (place f a) (place (place g i) j) S.step

def agrees (i j : V) : Sentence N V :=
  .allN (agree (.bit i newVar) (.bit j newVar))

def slice (r : V) (x : Term N) (i : V) : Sentence N V :=
  .allN (agree (.bit i newVar) (.bit r (.pair (up x) newVar)))

def one (i : V) := some i
def two (i : V) := some (one i)
def threeMore (i : V) := some (two i)
def fourMore (i : V) := some (threeMore i)
def fiveMore (i : V) := some (fourMore i)

def live : Sentence N V :=
  .allN (.allP (.imp (S.accepts one one none)
    (someP (.and (S.accepts one two none) S.step))))

def determined : Sentence N V :=
  .allN (.allP (.allP (.allP
    (.imp (S.accepts one threeMore (two none))
    (.imp (S.accepts one threeMore (one none))
    (.imp (S.accepts one threeMore none)
    (.imp (S.plays one threeMore none (two none) (one none))
    (.imp (S.plays one threeMore none (two none) none) (agrees (one none) none)))))))))

/-- The new predicate slots in order of introduction are initial state, domain and data. -/
def record : Sentence N (MoreThree V) :=
  .and (.allN (.imp (.bit (one none) newVar)
    (someP (.and (slice (one none) newVar none) (S.accepts one fourMore none)))))
  (.and (.imp (.bit (one none) (.lit tip)) (slice none (.lit tip) (two none)))
    (.allN (.allN (.imp (.bit (one none) (.pair (up newVar) newVar))
      (.and (.bit (one none) newVar)
        (someP (someP (.and (slice (two none) newVar (one none))
          (.and (slice (two none) (.pair (up newVar) newVar) none)
            (S.plays two fiveMore (one none) (one none) none))))))))))

def finiteInputs : Sentence N (Option V) :=
  .allN (someP (someP (.and (reletter one id S.record) (.bit (one none) newVar))))

def allInputs : Sentence N (Option V) :=
  someP (someP (.and S.record (.allN (.bit (one none) newVar))))

def iterate : Sentence N V :=
  .imp S.live (.allP (.imp S.valid
    (.and S.finiteInputs (.imp (reletter id one S.determined) S.allInputs))))

def instanceAt (a : Block N) (b : Block V) : Sentence Empty Empty :=
  over a b (reletter Sum.inl Sum.inl S.iterate)

end Specification

end Change

end ReasonProblem.Diagrams.Reflection
