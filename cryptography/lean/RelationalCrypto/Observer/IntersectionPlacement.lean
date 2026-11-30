import RelationalCrypto.Observer.IntersectionScan
import RelationalCrypto.Observer.PositionMessage
import RelationalSpace.Constructible.IntersectionSteps

/-! Compile the space paper's finite construction records into placement
instructions. Executing the instructions requires only creation identities and
the specified Axiom 5 choices. A position record must belong to the local
drawing or have been reproduced from a presentation as in §3. -/

namespace RelationalCrypto.IntersectionPlacement
open RelationalSpace Intersections QuadraticTower EvaluationCost

abbrev Difference (P : Type) := P × P

/-- All strict comparisons of the extended drawing, expressed in creation
identities. Two differences tie if neither ordering is listed. -/
abbrev Ranking (P : Type) := List (Difference P × Difference P)

def read {s : List M} (ranks : Ranking (Ruler.Point s)) (p q : Difference (Ruler.Point s)) :=
  ranks.contains (p,q)

def tabulate (s : Catalog M (Pair C)) (A : Arithmetic C) : Ranking s.Point :=
  let ps := heldPoints s.steps
  let ds := ps.flatMap fun a => ps.map fun b => (a,b)
  ds.flatMap fun p => (ds.filter fun q => less A s p q).map fun q => (p,q)

inductive Instructions {M : Type} (mark : M) : List M → Type where
  | done {s} : Instructions mark s
  | reuse {s} (point : Ruler.Point s) (rest : Instructions mark s) : Instructions mark s
  | create {s} (ranks : Ranking (Ruler.Point (mark :: s))) (rest : Instructions mark (mark :: s)) :
      Instructions mark s

/-- A single new label. All old labels retain their construction records. -/
def extend (s : Catalog M (Pair C)) (record : Pair C) : Catalog M (Pair C) :=
  ⟨s.mark :: s.steps, fun p => p.elim record s.address, s.mark⟩

/-- The compiler checks equality of supplied records before issuing a creation.
It never requests a comparison with a point that has yet to be created. -/
def compile (A : Arithmetic C) (s : Catalog M (Pair C)) :
    List (Pair C) → Instructions s.mark s.steps
  | [] => .done
  | x :: xs =>
    match Ruler.findPoint s.steps (fun p => same A (s.address p) x) with
    | some p => .reuse p (compile A s xs)
    | none =>
      let next := extend s x
      .create (tabulate next A) (compile A next xs)

def intersection (A : Arithmetic C) (s : Catalog M (Pair C)) (l k : Locus s.Point) :
    Option (Instructions s.mark s.steps) := do
  let cs ← candidates A (l.map s.address) (k.map s.address)
  return compile (adjoin A cs.radicand) (s.map (lift A)) cs.points

/-- Run the prepared instructions. At a birth, install the specified ranking.
Lookups in a table compare creation identities. -/
structure Output (initial : List M) where
  steps : List M
  ranks : Difference (Ruler.Point steps) → Difference (Ruler.Point steps) → Bool
  old : Ruler.Point initial → Ruler.Point steps
  points : List (Ruler.Point steps)

def Instructions.run {mark : M} {s : List M} (code : Instructions mark s)
    (oldRanks : Difference (Ruler.Point s) → Difference (Ruler.Point s) → Bool) : Output s :=
  match code with
  | .done => ⟨s, oldRanks, id, []⟩
  | .reuse p rest =>
    let out := rest.run oldRanks
    {out with points := out.old p :: out.points}
  | .create ranks rest =>
    let out := rest.run (read ranks)
    ⟨out.steps, out.ranks, out.old ∘ some, out.old none :: out.points⟩

/-- A local drawing that keeps the records for its own preparations. The two
public creations used for incoming words retain their identities at each birth. -/
structure Drawing where
  Coeff : Type
  ops : Arithmetic Coeff
  catalog : Catalog Unit (Pair Coeff)
  inputs : List catalog.Point

def Drawing.seed : Drawing :=
  ⟨_, marks (), RatioPlane.equilateralSeed, []⟩

open Communication

/-- The only outside data are ordered presentations of two recognizable
creations. Parsing a new word extends this local drawing; it does not give
access to a sender's catalog. Input labels are retained newest first. -/
def Drawing.accept [DecidableEq P] (d : Drawing) (mark separator : P) (word : List P) : Option Drawing :=
  match PositionMessage.observe mark separator word with
  | none => none
  | some ts => do
    let description ← PositionMessage.decode ts
    let out ← replay description d.ops d.catalog (readMarks d.ops)
    return ⟨out.Coeff, out.ops, out.catalog, out.point :: d.inputs.map out.old⟩

def Drawing.load [DecidableEq P] (d : Drawing) (mark separator : P) (words : List (List P)) :=
  words.foldlM (fun drawing word => drawing.accept mark separator word) d

/-- Present each center followed by its two opening endpoints. The resulting
program names creations in the evaluator's own reconstructed drawing. -/
def Drawing.circleInstructions (d : Drawing) : Option (Instructions d.catalog.mark d.catalog.steps) :=
  match d.inputs with
  | v :: u :: center' :: q :: p :: center :: _ =>
    intersection d.ops d.catalog (.circle center p q) (.circle center' u v)
  | _ => none

end RelationalCrypto.IntersectionPlacement
