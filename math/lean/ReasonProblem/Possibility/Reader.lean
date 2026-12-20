import ReasonSpace.Language.Descriptions

/-! The finite instructions. A window holds two current expressions.
The supplied comparison returns true exactly when the subject strictly
prefers the midpoint over the other alternative. The list records the
questions for the proof and is never consulted by the loop. -/
namespace ReasonProblem.Possibility
open ReasonSpace
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Window (T : Type) where
  left : T
  right : T

namespace Window
variable {T : Type} (join : T → T → T) (w : Window T)

def middle := join w.left w.right

/-- The bit says which end to retain. -/
def side (b : Bool) : Window T :=
  if b then ⟨w.middle join,w.right⟩ else ⟨w.left,w.middle join⟩

def inner : Window T :=
  ⟨join w.left (w.middle join),join (w.middle join) w.right⟩

def step (b c : Bool) := ((w.side join b).side join c).inner join

def start (a b : T) := inner join ⟨a,b⟩

end Window

namespace Reader
variable {J K : Type}
abbrev PairOf (J : Type) := Window (Term J)

def beginAt (a b : J) : PairOf J := Window.start Term.joint (.point a) (.point b)

def middle (w : PairOf J) := w.middle Term.joint

def side (w : PairOf J) (b : Bool) := w.side Term.joint b

def step (w : PairOf J) (b c : Bool) := w.step Term.joint b c

/-- On a numeral input use one block per wrapper. The comparison
operation only needs to accept the third participant, since the
subject and first alternative stay fixed. -/
def walk (ask : Term J → Bool) : Term K → PairOf J → Bool × List (Term J)
  | .point _, w => (ask (middle w),[middle w])
  | .joint _ n, w =>
    let b := ask (middle w)
    let v := middle (side w b)
    let c := ask v
    let result := walk ask n (step w b c)
    (result.1,middle w :: v :: result.2)

def read (ask : Term J → Bool) (a b : J) (n : Term K) :=
  (walk ask n (beginAt a b)).1

end Reader
end ReasonProblem.Possibility
