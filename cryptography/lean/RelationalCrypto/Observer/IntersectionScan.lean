import RelationalCrypto.Observer.InspectionWork
import RelationalSpace.Comparison.Loci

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
def scan (C : ObserverAxioms.Comparison P) (first second : TieLocus P) :
    List P → List P × List (Question P)
  | [] => ([], [])
  | x :: xs =>
    let (hit, questions) := (checkBoth first second x).run (DifferenceTest.answer C)
    let (hits, rest) := scan C first second xs
    (if hit then x :: hits else hits, questions ++ rest)

end RelationalCrypto.EvaluationCost
