import RelationalCrypto.Observer.Marks

/-! A straight ruler grown one endpoint at a time. Starting with the origin, each entry
in a finite list requests a fresh creation. A point carries the record of the steps
that had been taken when it was created. Comparing two intervals cancels marks. -/

namespace RelationalCrypto.Ruler

universe u
variable {M : Type u}

/-- Only endpoints created by this stage are available. -/
def Point : List M → Type
  | [] => Unit
  | _ :: steps => Option (Point steps)

/-- Axiom 3 on the created labels, inherited at each extension. -/
instance pointDecidableEq : (s : List M) → DecidableEq (Point s)
  | [] => inferInstanceAs (DecidableEq Unit)
  | _ :: s =>
    letI := pointDecidableEq s
    inferInstanceAs (DecidableEq (Option (Point s)))

def origin : (steps : List M) → Point steps
  | [] => ()
  | _ :: steps => some (origin steps)

def tip : (steps : List M) → Point steps
  | [] => ()
  | _ :: _ => none

def marks : (steps : List M) → Point steps → List M
  | [], _ => []
  | m :: steps, none => m :: steps
  | _ :: steps, some p => marks steps p

/-- Cancel one entry from each record until one is empty. -/
def gap : List M → List M → List M
  | [], ys => ys
  | x :: xs, [] => x :: xs
  | _ :: xs, _ :: ys => gap xs ys

/-- The first record runs out while an entry of the second still remains. -/
def shorter : List M → List M → Bool
  | [], [] => false
  | [], _ :: _ => true
  | _ :: _, [] => false
  | _ :: xs, _ :: ys => shorter xs ys

/-- The records have the same size exactly when cancellation leaves no marks. -/
def sameSize (xs ys : List M) := (gap xs ys).isEmpty

def interval (steps : List M) (p : Point steps × Point steps) : List M :=
  gap (marks steps p.1) (marks steps p.2)

def less (steps : List M) (p q : Point steps × Point steps) : Bool :=
  shorter (interval steps p) (interval steps q)

theorem old_answers (m : M) (steps : List M) (a b c d : Point steps) :
    less (m :: steps) (some a, some b) (some c, some d) = less steps (a,b) (c,d) :=
  rfl

/-- Search the existing labels, starting at the most recent creation. -/
def findPoint : (steps : List M) → (Point steps → Bool) → Option (Point steps)
  | [], test => if test () then some () else none
  | _ :: steps, test =>
    if test none then some none else (findPoint steps (fun p => test (some p))).map some

structure Grid (M : Type u) where
  steps : List M
  address : Point steps → List M
  mark : M
  scaleTail : List M
  originAddress : List M

abbrev Grid.Point (g : Grid M) := Ruler.Point g.steps

/-- The uniform ruler is the initial grid. Its unit is a single step. -/
def uniform (mark : M) (steps : List M) : Grid M :=
  ⟨steps, marks steps, mark, [], []⟩

def Grid.interval (g : Grid M) (p : g.Point × g.Point) := gap (g.address p.1) (g.address p.2)

def Grid.less (g : Grid M) (p q : g.Point × g.Point) := shorter (g.interval p) (g.interval q)

def Grid.scale (g : Grid M) := g.mark :: g.scaleTail

/-- Choose a finer unit with one copy for the distinguished mark and one for each
entry of the supplied record. The existing endpoint labels stay available. -/
def Grid.rescale (g : Grid M) (extra : List M) : Grid M :=
  let expand := fun word => word ++ Eudoxus.copies extra word
  { g with
    address := fun p => expand (g.address p)
    originAddress := expand g.originAddress
    scaleTail := g.scaleTail ++ Eudoxus.copies extra g.scale }

/-- Use two copies of each record for the midpoint calculation. -/
def Grid.refine (g : Grid M) := g.rescale [g.mark]

/-- The result of requesting a point, including the names of all previous creations. -/
structure Placement (g : Grid M) where
  grid : Grid M
  old : g.Point → grid.Point
  point : grid.Point

/-- Axiom 2 adds one label. Axiom 5 uses its supplied address to rank new pairs. -/
def Grid.fresh (g : Grid M) (r : List M) : Placement g :=
  let addr : Option g.Point → List M := fun p => p.elim r g.address
  ⟨{ g with steps := g.mark :: g.steps, address := addr }, some, none⟩

/-- Concatenating every current address supplies an upper bound for this stage. -/
def collectAddresses : (steps : List M) → (Point steps → List M) → List M
  | [], addr => addr ()
  | _ :: steps, addr => addr none ++ collectAddresses steps (fun p => addr (some p))

def Grid.place (g : Grid M) (r : List M) : Placement g :=
  match findPoint g.steps (fun p => sameSize (g.address p) r) with
  | some p => ⟨g, id, p⟩
  | none => g.fresh r

def Grid.midpoint (g : Grid M) (a b : g.Point) : Placement g :=
  let mid := g.refine.place (g.address a ++ g.address b)
  ⟨mid.grid, mid.old, mid.point⟩

/-- Split the base into the two nonempty runs of marks. A single requested
division point uses the right run to copy a's address and the left run to copy b's. -/
def Grid.divide (g : Grid M) (a b : g.Point) (leftTail rightTail : List M) : Placement g :=
  let left := g.mark :: leftTail
  let right := g.mark :: rightTail
  let fine := g.rescale (leftTail ++ right)
  let out := fine.place (Eudoxus.copies right (g.address a) ++ Eudoxus.copies left (g.address b))
  ⟨out.grid, out.old, out.point⟩

/-- Move the start of the address records left, keeping the old origin marked. -/
def Grid.shift (g : Grid M) (prefixMarks : List M) : Grid M :=
  { g with
    address := fun p => prefixMarks ++ g.address p
    originAddress := prefixMarks ++ g.originAddress }

/-- Continue from a through b by one more copy of the same displacement. -/
def Grid.doubleFrom (g : Grid M) (a b : g.Point) : Placement g :=
  let shifted := g.shift (g.address a)
  let out := shifted.place (g.address b ++ g.address b)
  ⟨out.grid, out.old, out.point⟩

def Grid.atMost (g : Grid M) (a b : g.Point) :=
  !shorter (g.address b) (g.address a)

end RelationalCrypto.Ruler
