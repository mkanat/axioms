import RelationalCrypto.Observer.CompassProgram

/-! An optional fixed-cost implementation. Its public lists depend only on
the initial stock ceiling and the public round count. After executing the
chain, explicitly ask one equality question for each unused place. -/
open RelationalSpace RelationalTime
namespace RelationalCrypto.CompassProgram

def doubled (xs : List T) := xs ++ xs
def eightCopies (xs : List T) := doubled (doubled (doubled xs))

/-- Allow enough creations for two intersections' endpoints per scan, both
swings, and Form IV's two placements, even in a fixed-anchor round. -/
def allowance (mark : T) (initial : List T) (rounds : List R) : List T :=
  let swingBirths := eightCopies [mark]
  let perRound := [mark,mark] ++ swingBirths ++ swingBirths
  let stock := initial ++ rounds.flatMap (fun _ => perRound)
  let single := eightCopies stock ++ [mark]
  rounds.flatMap (fun _ => doubled single)

/-- The seed and one place for every position role in the input presentation. -/
def inputAllowance (mark : T) (roles : List R) := [mark,mark,mark] ++ roles.map (fun _ => mark)

def remaining : List T → List DifferenceTest → Option (List T)
  | places, [] => some places
  | [], _ :: _ => none
  | _ :: places, _ :: work => remaining places work

def spend (ask : Unit → Bool) : List T → Option (List DifferenceTest)
  | [] => some []
  | _ :: xs => if ask () then (spend ask xs).map (.equal :: ·) else none

/-- Each padding question inspects the origin's self-difference against itself.
Its answer must be a tie for the procedure to continue. -/
def pad (places : List T) (out : Output M) : Option (Output M) :=
  let o := Ruler.origin out.catalog.steps
  let ask := fun () => inspect out.ops out.catalog (.equal,(o,o),(o,o))
  match remaining places out.questions with
  | none => none
  | some rest =>
    match spend ask rest with
    | none => none
    | some extra => some {out with questions := out.questions ++ extra}

end RelationalCrypto.CompassProgram
