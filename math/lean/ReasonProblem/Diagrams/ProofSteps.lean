import ReasonProblem.Diagrams.ProofInstructions

/-! Reconstruct the last inference from the demanded premise and conclusion.
Auxiliary formulas and witnesses come from the writing. Each recursive call
must produce the required deduction in the correct variable context. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

def liftStep (a : Reader) (i : Sign) : Reader
  | _,.nil,_,_ => none
  | _,.more s,h,p =>
    match i with
    | tip => none
    | fork u v =>
      (parse s u).bind fun g => (parse s v).bind fun q =>
        fit (.more s) h p ((a _ s g q).map Deduction.more)

def step (a b c : Reader) (i : Sign) : Step → Reader
  | .given => fun _ s h p => fit s h p (some (Deduction.given (p := h)))
  | .pass => fun _ s h p =>
    (parse s i).bind fun q => two Deduction.pass (a _ s h q) (b _ s q p)
  | .absurd => fun _ s h _ => (a _ s h .bot).map Deduction.absurd
  | .both => fun _ s h p =>
    match p with
    | .and q r => two Deduction.both (a _ s h q) (b _ s h r)
    | _ => none
  | .left => fun _ s h p =>
    (parse s i).bind fun q => (a _ s h (.and p q)).map Deduction.left
  | .right => fun _ s h p =>
    (parse s i).bind fun q => (a _ s h (.and q p)).map Deduction.right
  | .introL => fun _ s h p =>
    match p with
    | .or q _ => (a _ s h q).map Deduction.introL
    | _ => none
  | .introR => fun _ s h p =>
    match p with
    | .or _ q => (a _ s h q).map Deduction.introR
    | _ => none
  | .casesOf => fun _ s h p =>
    match i with
    | tip => none
    | fork x y =>
      (parse s x).bind fun q => (parse s y).bind fun r =>
        three Deduction.casesOf (a _ s h (.or q r)) (b _ s (.and h q) p) (c _ s (.and h r) p)
  | .assumeThat => fun _ s h p =>
    match p with
    | .imp q r => (a _ s (.and h q) r).map Deduction.assumeThat
    | _ => none
  | .applyTo => fun _ s h p =>
    (parse s i).bind fun q => two Deduction.applyTo (a _ s h (.imp q p)) (b _ s h q)
  | .more => liftStep a i
  | .general => fun _ s h p =>
    match p with
    | .all q => (a _ (.more s) (older h) q).map Deduction.general
    | _ => none
  | .specialize => fun _ s h p =>
    match i with
    | tip => none
    | fork u v =>
      (slot s u).bind fun x => (parse (.more s) v).bind fun q =>
        fit s h p ((a _ s h (.all q)).map (Deduction.specialize x))
  | .exhibit => fun _ s h p =>
    match p with
    | .ex q => (slot s i).bind fun x => (a _ s h (supply q x)).map (Deduction.exhibit x)
    | _ => none
  | .useOne => fun _ s h p =>
    (parse (.more s) i).bind fun q =>
      two Deduction.useOne (a _ s h (.ex q)) (b _ (.more s) (.and (older h) q) (older p))
  | .same => fun _ s h p =>
    (slot s i).bind fun x => fit s h p (some (Deduction.same (x := x) (h := h)))
  | .symm => fun _ s h p =>
    match p with
    | .equal x y => (a _ s h (.equal y x)).map Deduction.symm
    | _ => none
  | .trans => fun _ s h p =>
    match p with
    | .equal x z =>
      (slot s i).bind fun y => two Deduction.trans (a _ s h (.equal x y)) (b _ s h (.equal y z))
    | _ => none
  | .changeLeft => fun _ s h p =>
    match p with
    | .member y z =>
      (slot s i).bind fun x =>
        two Deduction.changeLeft (a _ s h (.equal x y)) (b _ s h (.member x z))
    | _ => none
  | .changeRight => fun _ s h p =>
    match p with
    | .member z y =>
      (slot s i).bind fun x =>
        two Deduction.changeRight (a _ s h (.equal x y)) (b _ s h (.member z x))
    | _ => none

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
