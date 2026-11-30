import RelationalSpace.Constructible.QuadraticArithmetic

/-! Finite plane constructions. A locus is specified by creations present at the
current stage. Both intersection branches, when present, share the same radical. -/

namespace RelationalSpace.Intersections

open QuadraticTower
variable {C : Type} (A : Arithmetic C)

abbrev Pair (C : Type) := C × C

def delta (p q : Pair C) : Pair C := (sub A p.1 q.1, sub A p.2 q.2)

def atParameter (p d : Pair C) (t : C) : Pair C :=
  (A.add p.1 (A.mul t d.1), A.add p.2 (A.mul t d.2))

/-- The ranking rule in the equilateral frame. -/
def square (p : Pair C) : C :=
  A.add (A.add (A.mul p.1 p.1) (A.mul p.1 p.2)) (A.mul p.2 p.2)

def separation (p q : Pair C) := square A (delta A p q)
def pairSeparation (s : Catalog M (Pair C)) (p : s.Point × s.Point) : C :=
  separation A (s.address p.1) (s.address p.2)

def less (s : Catalog M (Pair C)) (p q : s.Point × s.Point) : Bool :=
  A.pos (sub A (pairSeparation A s q) (pairSeparation A s p))

def equal (s : Catalog M (Pair C)) (p q : s.Point × s.Point) : Bool :=
  !nonzero A (sub A (pairSeparation A s q) (pairSeparation A s p))

def same (p q : Pair C) := !nonzero A (separation A p q)
def wedge (p q : Pair C) := sub A (A.mul p.1 q.2) (A.mul p.2 q.1)

def lift (p : Pair C) : Pair (C × C) := ((p.1, A.zero), (p.2, A.zero))

structure Candidates (C : Type) where
  radicand : C
  points : List (Pair (C × C))

/-- Intersect the line through p in direction d with the circle of center o
and supplied squared radius. The cross term is read from the square of a sum. -/
def lineCircle (p d o : Pair C) (radius : C) : Candidates C :=
  let offset := delta A p o
  let a := square A d
  let c := sub A (square A offset) radius
  let b := sub A (sub A (square A (A.add offset.1 d.1, A.add offset.2 d.2)) (square A offset)) a
  let r := rootRadicand A a b c
  ⟨r, (roots A a b c).map (atParameter (adjoin A r) (lift A p) (lift A d))⟩

def miss : Candidates C := ⟨A.one, []⟩

/-- Parallel distinct lines miss. Coincident lines have no finite intersection list. -/
def lineLine (p d q e : Pair C) : Option (Candidates C) :=
  let det := wedge A d e
  let n := wedge A (delta A q p) e
  if nonzero A det then
    some ⟨A.one, [lift A (atParameter A p d (A.mul n (A.inv det)))]⟩
  else if nonzero A n then some (miss A) else none

/-- For unequal centers, the common chord lies on the perpendicular through
the projected point on the center line. Concentric equal circles coincide. -/
def circleCircle (p q : Pair C) (r s : C) : Option (Candidates C) :=
  let d := delta A q p
  let k := square A d
  if nonzero A k then
    let t := A.mul (A.add k (sub A r s)) (A.inv (A.add k k))
    let perpendicular := (A.neg (A.add d.1 (A.add d.2 d.2)), A.add (A.add d.1 d.1) d.2)
    some (lineCircle A (atParameter A p d t) perpendicular p r)
  else if nonzero A (sub A r s) then some (miss A) else none

inductive Locus (P : Type) where
  | line (a b : P)
  | circle (center u v : P)

def Locus.map (f : P → Q) : Locus P → Locus Q
  | .line a b => .line (f a) (f b)
  | .circle o u v => .circle (f o) (f u) (f v)

def valid : Locus (Pair C) → Bool
  | .line a b | .circle _ a b => !same A a b

def candidates (l k : Locus (Pair C)) : Option (Candidates C) :=
  if !(valid A l && valid A k) then none else
    match l, k with
    | .line a b, .line c d => lineLine A a (delta A b a) c (delta A d c)
    | .line a b, .circle o u v | .circle o u v, .line a b =>
      some (lineCircle A a (delta A b a) o (separation A u v))
    | .circle p a b, .circle q c d => circleCircle A p q (separation A a b) (separation A c d)

variable {M : Type}

structure Result (s : Catalog M (Pair C)) where
  radicand : C
  placed : (s.map (lift A)).Placements

/-- Each candidate is looked up or created; the stage exposes only the old and
returned creations. A failed instruction leaves its input stage available. -/
def construct (s : Catalog M (Pair C)) (l k : Locus s.Point) : Option (Result A s) := do
  let out ← candidates A (l.map s.address) (k.map s.address)
  return ⟨out.radicand, (s.map (lift A)).insertAll (same (adjoin A out.radicand)) out.points⟩

end RelationalSpace.Intersections
