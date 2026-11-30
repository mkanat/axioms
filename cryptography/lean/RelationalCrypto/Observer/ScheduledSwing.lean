import RelationalCrypto.Observer.IntersectionScan
import RelationalCrypto.Observer.IntersectionPlacement

/-! Identify the intersections of §5.3 in a finite presentation of creations.
The same stock may contain additional points. Each circle or bisector test is
one equality inspection. Identity checks on the returned creations are free. -/
namespace RelationalCrypto.ChordSwing.Scheduled
open RelationalTime EvaluationCost

inductive Plan (P : Type) where
  | pair (first second : TieLocus P) (use : P → P → Plan P)
  | select (a b marker : P) (forward : Bool)

structure Report (P : Type) where
  point : Option P
  questions : List (Question P)
  /-- The first locus of each completed scan, for inspection accounting. -/
  scans : List (TieLocus P)

def Plan.runWith [DecidableEq P] (answer : Question P → Bool) (stock : List P) :
    Plan P → Report P
  | .select a b marker forward =>
    let (first, questions) := (selectionTree a b marker forward).run answer
    ⟨some (if first then a else b), questions, []⟩
  | .pair l k use =>
    let (hits, questions) := scanWith answer l k stock
    match distinctPair hits with
    | none => ⟨none, questions, [l]⟩
    | some (a,b) =>
      let later := (use a b).runWith answer stock
      ⟨later.point, questions ++ later.questions, l :: later.scans⟩

abbrev Plan.run [DecidableEq P] (C : ObserverAxioms.Comparison P) (stock : List P) (plan : Plan P) :=
  plan.runWith (DifferenceTest.answer C) stock

/-- Test the tips' line by equality of distances from the endpoints whose
equilateral tips defined it. The auxiliary circle may use either diameter
endpoint as its center. -/
def schedule [DecidableEq P] (o base front back y p q : P) (forward : Bool) : Plan P :=
  let circle := TieLocus.circle o (o,base)
  .pair circle (.circle y (p,q)) fun a b =>
    if y = base then .select a b front forward
    else .pair (.circle base (base,y)) (.circle y (base,y)) fun _ _ =>
      .pair (.bisector base y) circle fun h k =>
        if back = h ∨ back = k then .select a b back forward
        else .pair (.circle h (h,back)) circle fun u v =>
          .select a b (if u = back then v else u) forward

open RelationalSpace Intersections QuadraticTower

/-- After an intersection, keep every initial identity and the two hits used
by the next instruction. The construction records belong to the local drawing. -/
structure Stock (M P : Type) where
  Coeff : Type
  ops : Arithmetic Coeff
  catalog : Catalog M (Pair Coeff)
  old : P → catalog.Point
  first : catalog.Point
  second : catalog.Point

def draw (A : Arithmetic C) (s : Catalog M (Pair C)) (old : P → s.Point)
    (l k : Locus s.Point) : Option (Stock M P) :=
  match construct A s l k with
  | none => none
  | some out =>
    match distinctPair out.placed.points with
    | none => none
    | some (a,b) => some ⟨_, adjoin A out.radicand, out.placed.stage, out.placed.old ∘ old, a, b⟩

/-- Construct the points needed on this branch. Each setting uses creations
already held, including the tips and diameter endpoints returned by drawing. -/
def prepareStock (A : Arithmetic C) (s : Catalog M (Pair C)) (o b back y p q : s.Point) :
    Option (Stock M s.Point) := do
  let hits ← draw A s id (.circle o o b) (.circle y p q)
  if y = b then return hits
  let base := hits.old b
  let start := hits.old y
  let tips ← draw hits.ops hits.catalog hits.old (.circle base base start) (.circle start base start)
  let axis ← draw tips.ops tips.catalog tips.old (.line tips.first tips.second)
    (.circle (tips.old o) (tips.old o) (tips.old b))
  let previous := axis.old back
  if previous = axis.first ∨ previous = axis.second then return axis
  draw axis.ops axis.catalog axis.old (.circle axis.first axis.first previous)
    (.circle (axis.old o) (axis.old o) (axis.old b))

/-- The construction and its two signed readings share the same stock. -/
structure Reading (M : Type) where
  steps : List M
  plan : Bool → Plan (Ruler.Point steps)

def Reading.run (r : Reading M) (C : ObserverAxioms.Comparison (Ruler.Point r.steps)) (forward : Bool) :=
  (r.plan forward).run C (heldPoints r.steps)

def prepare (A : Arithmetic C) (s : Catalog M (Pair C)) (o b front back y p q : s.Point) :
    Option (Reading M) :=
  match prepareStock A s o b back y p q with
  | none => none
  | some t => some ⟨t.catalog.steps, fun sign => schedule (t.old o) (t.old b) (t.old front)
      (t.old back) (t.old y) (t.old p) (t.old q) sign⟩

/-- Receive the seven inputs in §3's two-creation alphabet and build the
local drawing before asking the first locus question. -/
def receive [DecidableEq P] (mark separator : P) (words : List (List P)) : Option (Reading Unit) :=
  match IntersectionPlacement.Drawing.seed.load mark separator words with
  | some d =>
    match d.inputs with
    | q :: p :: y :: back :: f :: b :: o :: _ => prepare d.ops d.catalog o b f back y p q
    | _ => none
  | none => none

end RelationalCrypto.ChordSwing.Scheduled
