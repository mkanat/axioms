import ReasonComputer.Reader

/-! A complete example with no numerical machine or source compiler.
Natural numbers draw the test fixture. The reader sees only the
comparison answers on labels in either order. -/
namespace ReasonComputer.Example
open ReasonComputation Letter

def pair (a b : Word) : Row
  | .first => a
  | .second => b
  | _ => []

def pages : Book := [A,B,C,D].map fun a => (pair [a] [],pair [] [a])

def bad := pair [B,A,D] []
def dab := pair [] [D,A,B]
def second := pair [A,D] [B]
def third := pair [D] [A,B]
def initial := startTape pages bad
def partialRow := draft [some A,some D,none] initial
def finalTape := save dab (save third (save second initial))

def offset : Sign → Nat
  | some (some .A) => 0
  | some (some .B) => 1
  | some (some .C) => 2
  | some (some .D) => 3
  | some none => 4
  | none => 5

def points : Tape → List Nat
  | [] => [20,10,5,4,3,2,1,0]
  | a :: w => let t := points w; (2 * t.headD 0 - offset a) :: t

def query (x a b : Nat) := decide (x - a + (a - x) ≤ x - b + (b - x))

#guard next pages bad == some second
#guard tick partialRow == some (some (some B))
#guard move query (points partialRow) == some (1,(points partialRow).headD 0)
#guard move query (points partialRow).reverse == some (1,(points partialRow).headD 0)
#guard move query (points finalTape) == none
#guard (read finalTape) .second == [D,A,B]
#guard next pages dab == none

/-- Only the test harness uses the drawing to carry out a placement. -/
def run : Nat → List Nat → List Nat
  | 0, xs => xs
  | n+1, xs =>
    match move query xs with
    | none => xs
    | some (i,j) => run n ((2*j-i) :: xs)

#guard run 31 (points initial) == points finalTape

end ReasonComputer.Example
