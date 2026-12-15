import RelationalCrypto.Observer.ScheduledSwing
import RelationalCrypto.Observer.Translation

/-! Compose signed swings and Form IV's anchor construction. An instruction
can refer to its predecessor's output or any earlier creation. Each swing
inspects its own extended drawing and passes that same drawing to its successor. -/
open RelationalSpace RelationalTime

namespace RelationalCrypto.CompassProgram
open Intersections QuadraticTower EvaluationCost ChordSwing.Scheduled

structure Orientation (P : Type) where
  center : P
  base : P
  front : P
  back : P

def Orientation.map (g : P → Q) (c : Orientation P) : Orientation Q :=
  ⟨g c.center,g c.base,g c.front,g c.back⟩

/-- Answer the charged question on the ranking installed in this drawing. -/
def inspect (A : Arithmetic C) (s : Catalog M (Pair C)) : Question s.Point → Bool
  | (.less,p,q) => less A s p q
  | (.equal,p,q) => equal A s p q

/-- Use the two copies of the unit in the local record to split the segment.
The transport endpoint is held before the midpoint is placed. -/
def adjust (A : Arithmetic C) (s : Catalog M (Pair C)) (source dest key z : s.Point) :
    s.Placement :=
  let w := Translation.place A s source dest z
  let a := w.stage.address (w.old key)
  let b := w.stage.address w.point
  let m := w.stage.insert (same A) (atParameter A a (delta A b a) (A.inv (A.add A.one A.one)))
  ⟨m.stage,m.old ∘ w.old,m.point⟩

/-- `none` in a continuation names the returned creation. `some p` retains
the creation previously named by `p`, including when the output reuses it. -/
inductive Program : Type → Type 1 where
  | finish {P} (outputs : List P) : Program P
  | swing {P} (circle : Orientation P) (y p q : P) (forward : Bool) (rest : Program (Option P)) : Program P
  | modulate {P} (source dest key z : P) (rest : Program (Option P)) : Program P

structure Output (M : Type) where
  Coeff : Type
  ops : Arithmetic Coeff
  catalog : Catalog M (Pair Coeff)
  points : List catalog.Point
  questions : List DifferenceTest

def Program.run {P : Type} (program : Program P) {C M : Type} (A : Arithmetic C)
    (s : Catalog M (Pair C)) (held : P → s.Point) : Option (Output M) :=
  match program with
  | .finish outputs => some ⟨_,A,s,outputs.map held,[]⟩
  | .modulate src dst key z rest =>
    let out := adjust A s (held src) (held dst) (held key) (held z)
    rest.run A out.stage (fun v => v.elim out.point (out.old ∘ held))
  | .swing c y p q forward rest => do
    let scene ← prepareStock A s (held c.center) (held c.base) (held c.back) (held y) (held p) (held q)
    let g := scene.old ∘ held
    let plan := schedule (g c.center) (g c.base) (g c.front) (g c.back) (g y) (g p) (g q) forward
    let report := plan.runWith (inspect scene.ops scene.catalog) (heldPoints scene.catalog.steps)
    match report.point with
    | none => none
    | some w =>
      let later ← rest.run scene.ops scene.catalog (fun v => v.elim w g)
      return {later with questions := report.questions.map Prod.fst ++ later.questions}

/-- The second swing starts at the actual output of the first and uses the
same chord. Its continuation has access to both outputs and all earlier points. -/
def double (c : Orientation P) (y p q : P) (forward : Bool) (rest : Program (Option (Option P))) : Program P :=
  .swing c y p q forward (.swing (c.map some) none (some p) (some q) forward rest)

/-- A fixed round uses its held anchor. A nonce-modulated round also names
the component whose current value is transported to the driver's circle. -/
structure Round (Slot Key : Type) where
  driver : Slot
  target : Slot
  anchor : Key
  nonce : Option Slot

/-- Compile a given round order. On decryption the caller gives the reversed
round list and the backward sign. Components outside the target retain their
identities while both swings run. -/
def chain [DecidableEq Slot] {P Key : Type} (rounds : List (Round Slot Key))
    (frame : Slot → Orientation P) (state : Slot → P) (keys : Key → P)
    (outputs : List Slot) (forward : Bool) : Program P :=
  match rounds with
  | [] => .finish (outputs.map state)
  | r :: rs =>
    let move {Q : Type} (old : P → Q) (key : Q) : Program Q :=
      let retain (p : P) := some (some (old p))
      let next i := if i = r.target then none else retain (state i)
      double ((frame r.target).map old) (old (state r.target)) (old (state r.driver)) key forward
        (chain rs (fun i => (frame i).map retain) next (retain ∘ keys) outputs forward)
    match r.nonce with
    | none => move id (keys r.anchor)
    | some i => .modulate (frame i).center (frame r.driver).center (keys r.anchor) (state i) (move some none)

end RelationalCrypto.CompassProgram
