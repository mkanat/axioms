import RelationalSpace.Finite.Ruler

/-! Bisection and outward bracketing on created ruler points. -/

open RelationalSpace

namespace RelationalCrypto.Bisection

open Ruler
universe u
variable {M : Type u}

structure Bracket (M : Type u) where
  grid : Grid M
  lo : grid.Point
  hi : grid.Point
  tolStart : grid.Point
  tolEnd : grid.Point

/-- Create both tolerance endpoints beyond all the current labels. Their separation
is the supplied nonempty record in the current grid unit. -/
def withFreshTolerance (g : Grid M) (lo hi : g.Point) (tail : List M) : Bracket M :=
  let start := g.mark :: collectAddresses g.steps g.address
  let first := g.fresh start
  let last := first.grid.fresh (start ++ (g.mark :: tail))
  ⟨last.grid, last.old (first.old lo), last.old (first.old hi), last.old first.point, last.point⟩

/-- The query is made on an available creation. True selects the left closed half. -/
abbrev Query (M : Type u) := (g : Grid M) → g.Point → Bool

/-- Both the queried image and the target image are handles on the output line. -/
structure Reading (M : Type u) where
  grid : Grid M
  image : grid.Point
  target : grid.Point

/-- An equality of the two image handles certifies an exact hit under an injective law. -/
def Reading.hit (r : Reading M) := decide (r.image = r.target)

def chosenQuery (increasing : Bool) (oracle : (g : Grid M) → g.Point → Reading M) : Query M :=
  fun g p =>
    let r := oracle g p
    if increasing then r.grid.atMost r.target r.image else r.grid.atMost r.image r.target

def Bracket.small (b : Bracket M) :=
  b.grid.less (b.lo, b.hi) (b.tolStart, b.tolEnd)

def Bracket.chooseHalf (b : Bracket M) (mid : Placement b.grid) (keepLeft : Bool) : Bracket M :=
  ⟨mid.grid, if keepLeft then mid.old b.lo else mid.point,
    if keepLeft then mid.point else mid.old b.hi, mid.old b.tolStart, mid.old b.tolEnd⟩

def Bracket.narrow (b : Bracket M) (ask : Query M) : Bracket M :=
  let mid := b.grid.midpoint b.lo b.hi
  b.chooseHalf mid (ask mid.grid mid.point)

def Bracket.growLeft (b : Bracket M) : Bracket M :=
  let p := b.grid.doubleFrom b.hi b.lo
  ⟨p.grid, p.point, p.old b.hi, p.old b.tolStart, p.old b.tolEnd⟩

def Bracket.growRight (b : Bracket M) : Bracket M :=
  let p := b.grid.doubleFrom b.lo b.hi
  ⟨p.grid, p.old b.lo, p.point, p.old b.tolStart, p.old b.tolEnd⟩

/-- Query the left endpoint first. If the target is farther left, double on that
side. Otherwise query the right endpoint and either finish or double on the right.
The log contains one mark per actual call. -/
inductive Search (ask : Query M) : Bracket M → Bracket M → List M → Prop where
  | found (b : Bracket M) (left : ask b.grid b.lo = false) (right : ask b.grid b.hi = true) :
      Search ask b b [b.grid.mark, b.grid.mark]
  | left {b out log} (answer : ask b.grid b.lo = true)
      (rest : Search ask b.growLeft out log) : Search ask b out (b.grid.mark :: log)
  | right {b out log} (left : ask b.grid b.lo = false) (right : ask b.grid b.hi = false)
      (rest : Search ask b.growRight out log) : Search ask b out (b.grid.mark :: b.grid.mark :: log)

/-- Execute the outward search without a preselected budget. -/
def seek (ask : Query M) (b : Bracket M) : Option (Bracket M × List M) := do
  if ask b.grid b.lo then
    let (out, log) ← seek ask b.growLeft
    return (out, b.grid.mark :: log)
  else if ask b.grid b.hi then
    return (b, [b.grid.mark, b.grid.mark])
  else
    let (out, log) ← seek ask b.growRight
    return (out, b.grid.mark :: b.grid.mark :: log)
partial_fixpoint

theorem Search.exec {ask : Query M} {b out log} (h : Search ask b out log) :
    seek ask b = some (out, log) := by
  induction h with
  | found b l r => rw [seek.eq_1]; simp [l, r]
  | left yes _ ih => rw [seek.eq_1]; simp [yes, ih]
  | right l r _ ih => rw [seek.eq_1]; simp [l, r, ih]

/-- Halve until the comparison with the chosen tolerance succeeds. Each mark in
the returned log records a midpoint query. -/
def bisectUntil (ask : Query M) (smaller : Bracket M → Bool) (b : Bracket M) :
    Option (Bracket M × List M) := do
  if smaller b then return (b, [])
  let (out, log) ← bisectUntil ask smaller (b.narrow ask)
  return (out, b.grid.mark :: log)
partial_fixpoint

def run (ask : Query M) := bisectUntil ask Bracket.small

end RelationalCrypto.Bisection
