import RelationalCrypto.Observer.InspectionWork
import RelationalCrypto.Observer.SwingSelection
import RelationalSpace.Comparison.Loci
import RelationalSpace.Constructible.Catalog

/-! Locate common points among the creations presented to the observer. Both
locus tests in the signed-swing schedule are comparisons of differences. -/

namespace RelationalCrypto.EvaluationCost
open RelationalTime

inductive TieLocus (P : Type*) where
  | circle (center : P) (radius : P × P)
  | bisector (a b : P)

def TieLocus.differences (l : TieLocus P) (x : P) : (P × P) × (P × P) :=
  match l with
  | .circle center radius => ((x, center), radius)
  | .bisector a b => ((x, a), (x, b))

abbrev Question (P : Type*) := DifferenceTest × (P × P) × (P × P)

def TieLocus.question (l : TieLocus P) (x : P) : Question P := (.equal, l.differences x)

def TieLocus.Holds (l : TieLocus P) (C : ObserverAxioms.Comparison P) (x : P) : Prop :=
  match l with
  | .circle center radius => x ∈ C.sphereAt center radius
  | .bisector a b => x ∈ C.bisector a b

/-- Stop testing this candidate as soon as a locus excludes it. -/
def checkBoth (first second : TieLocus P) (x : P) : InspectionTree (Question P) :=
  .inspect (first.question x) fun onFirst =>
    if onFirst then .inspect (second.question x) .verdict else .verdict false

/-- Each input is a held creation. Return all hits and every question asked,
in presentation order. The caller chooses which creations to present. -/
def scanWith (answer : Question P → Bool) (first second : TieLocus P) :
    List P → List P × List (Question P)
  | [] => ([], [])
  | x :: xs =>
    let (hit, questions) := (checkBoth first second x).run answer
    let (hits, rest) := scanWith answer first second xs
    (if hit then x :: hits else hits, questions ++ rest)

abbrev scan (C : ObserverAxioms.Comparison P) := scanWith (DifferenceTest.answer C)

/-- List the creations in this catalog, newest first. Only their identities are read. -/
def heldPoints : (steps : List M) → List (RelationalSpace.Ruler.Point steps)
  | [] => [()]
  | _ :: steps => none :: (heldPoints steps).map some

def scanHeld (s : RelationalSpace.Catalog M A) (C : ObserverAxioms.Comparison s.Point)
    (first second : TieLocus s.Point) :=
  scan C first second (heldPoints s.steps)

/-- Use the scan's two distinct hits and keep its complete question trace. -/
def selectScanned [DecidableEq P] (C : ObserverAxioms.Comparison P)
    (scanned : List P × List (Question P)) (marker : P) (forward : Bool) :=
  let (hits, questions) := scanned
  match ChordSwing.distinctPair hits with
  | none => (none, questions)
  | some (a, b) =>
    let (first, selection) := (ChordSwing.selectionTree a b marker forward).run (DifferenceTest.answer C)
    (some (if first then a else b), questions ++ selection)

/-- Try the signed swing using only points already present. An absent pair
signals that the construction must supply a missing endpoint. -/
def selectHeld (s : RelationalSpace.Catalog M A) (C : ObserverAxioms.Comparison s.Point)
    (l k : TieLocus s.Point) (marker : s.Point) (forward : Bool) :=
  selectScanned C (scanHeld s C l k) marker forward

/-- Start at the public base with the opening from the base to its forward
quarter. Test both circles on the four public creations, then select by the
forward quarter. Either circle may be tested first. -/
def publicBaseSwing [DecidableEq P] (C : ObserverAxioms.Comparison P) (o base front back : P)
    (baseCircleFirst forward : Bool) :=
  let l := TieLocus.circle o (o, base)
  let k := TieLocus.circle base (base, front)
  let points := [o, base, front, back]
  let scanned := if baseCircleFirst then scan C l k points else scan C k l points
  selectScanned C scanned front forward

end RelationalCrypto.EvaluationCost
