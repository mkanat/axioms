import RelationalSpace.Constructible.Catalog

/-! Pair rankings built by copying and cancelling records of marks. -/

namespace RelationalSpace.RatioPlane

open Eudoxus (copies)
universe u
variable {M : Type u}

/-- Positive and negative marks share a nonempty denominator record. -/
structure Record (M : Type u) where
  positive : List M
  negative : List M
  firstDenominatorMark : M
  remainingDenominator : List M

namespace Record

def denominator (a : Record M) := a.firstDenominatorMark :: a.remainingDenominator
def blank (mark : M) : Record M := ⟨[], [], mark, []⟩
def unit (mark : M) : Record M := ⟨[mark], [], mark, []⟩
def neg (a : Record M) : Record M := { a with positive := a.negative, negative := a.positive }

/-- One copy of the right denominator for each left denominator mark; retain
the first mark separately so the result is again visibly nonempty. -/
def withProductDenominator (a b : Record M) (positive negative : List M) : Record M :=
  ⟨positive, negative, b.firstDenominatorMark,
    b.remainingDenominator ++ copies a.remainingDenominator b.denominator⟩

def add (a b : Record M) : Record M :=
  withProductDenominator a b (copies b.denominator a.positive ++ copies a.denominator b.positive)
    (copies b.denominator a.negative ++ copies a.denominator b.negative)

def sub (a b : Record M) := a.add b.neg

def mul (a b : Record M) : Record M :=
  withProductDenominator a b (copies a.positive b.positive ++ copies a.negative b.negative)
    (copies a.positive b.negative ++ copies a.negative b.positive)

def isPositive (a : Record M) := Ruler.shorter a.negative a.positive
def isZero (a : Record M) := Ruler.sameSize a.positive a.negative
def less (a b : Record M) := (b.sub a).isPositive
def equal (a b : Record M) := (b.sub a).isZero

/-- After cancelling opposite marks, exchange the magnitude record with the
nonempty denominator. The empty magnitude maps to the blank record. -/
def inv (a : Record M) : Record M :=
  match Ruler.gap a.positive a.negative with
  | [] => blank a.firstDenominatorMark
  | m :: tail =>
    if a.isPositive then ⟨a.denominator, [], m, tail⟩
    else ⟨[], a.denominator, m, tail⟩

/-- Read complete blocks of marks. Each completed block contributes one mark
to the quotient. A partial final block has no exact quotient. -/
def groups (mark : M) (blockTail : List M) : List M → List M → List M → Option (List M)
  | [], needed, done => if Ruler.sameSize needed blockTail then some done else none
  | _ :: xs, [], done => groups mark blockTail xs blockTail (mark :: done)
  | _ :: xs, _ :: needed, done => groups mark blockTail xs needed done

/-- Cancel a common block from both signed lists and the denominator. Trying
successively shorter blocks finds the longest exact common block. -/
def reduceBy (a : Record M) : List M → Record M
  | [] => a
  | f :: rest =>
    match groups f rest a.positive rest [], groups f rest a.negative rest [],
        groups f rest a.denominator rest [] with
    | some p, some n, some (d :: ds) => ⟨p,n,d,ds⟩
    | _, _, _ => reduceBy a rest

def reduced (a : Record M) : Record M :=
  let cancelled := a.inv.inv
  reduceBy cancelled cancelled.denominator

end Record

abbrev Address (M : Type u) := Record M × Record M

def sameAddress (a b : Address M) := a.1.equal b.1 && a.2.equal b.2

/-- A choice of ranking relative to the two sides of the seed. Append the
two square records and their mixed product, with signs retained by Record.add. -/
def separationRecord (a b : Address M) : Record M :=
  let u := b.1.sub a.1
  let v := b.2.sub a.2
  ((u.mul u).add (u.mul v)).add (v.mul v)

/-- An address belongs to each creation present at this finite stage. -/
abbrev Stage (M : Type u) := Catalog M (Address M)

def Stage.fromGrid (g : Ruler.Grid M) : Stage M :=
  ⟨g.steps, fun p => (⟨g.address p, g.originAddress, g.mark, g.scaleTail⟩, Record.blank g.mark), g.mark⟩

def Stage.less (s : Stage M) (p q : s.Point × s.Point) :=
  (separationRecord (s.address p.1) (s.address p.2)).less
    (separationRecord (s.address q.1) (s.address q.2))

def Stage.equal (s : Stage M) (p q : s.Point × s.Point) :=
  (separationRecord (s.address p.1) (s.address p.2)).equal
    (separationRecord (s.address q.1) (s.address q.2))

def Stage.place (s : Stage M) (r : Address M) := s.insert sameAddress r

/-- Choose the equilateral extension on the given base, including a base that
is itself off the initial ruler. -/
def Stage.third (s : Stage M) (a b : s.Point) : Catalog.Placement s :=
  let u := (s.address b).1.sub (s.address a).1
  let v := (s.address b).2.sub (s.address a).2
  s.place (((s.address a).1.sub v), (s.address a).2.add (u.add v))

/-- Start the ruler at its origin, create the other end of the first mark,
and place the equilateral tip on that base. -/
def seedBase : Stage Unit :=
  let mark := Ruler.origin ([] : List Unit)
  Stage.fromGrid (Ruler.uniform mark [mark])

def equilateralSeed : Stage Unit :=
  (seedBase.third (Ruler.origin seedBase.steps) (Ruler.tip seedBase.steps)).stage

end RelationalSpace.RatioPlane
