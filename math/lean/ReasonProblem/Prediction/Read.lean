import ReasonProblem.Prediction.Check

/-! Produce all four fields with one traversal. Only the first
component takes two possible values. The others are arbitrary pairs
of Collection numerals. -/
namespace ReasonProblem.Prediction
open Current Arithmetic Quantity CollectionOrderSyntax Selection Script Written Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open ReasonSpace Rewriting
open Measure (Two describe ratio Writes)

abbrev Record := Kind.both answerKind (.both Two (.both Two Two))

def record (r : Row) : Value Record := (reply r.ok,describe r.a,describe r.b,describe r.c)
def toBool (u : Value answerKind) := Sum.elim (fun _ => true) (fun _ => false) u
def fromRecord (v : Value Record) : Row :=
  ⟨toBool v.1,ratio v.2.1,ratio v.2.2.1,ratio v.2.2.2⟩

theorem recorded (r : Row) : fromRecord (record r) = r := by
  obtain ⟨(_|_),a,b,c⟩ := r <;> rfl

theorem stored (v : Value Record) : record (fromRecord v) = v := by
  obtain ⟨(⟨⟩|⟨⟩),a,b,c⟩ := v <;> rfl

abbrev GivesRow (s : Kind) (r : Value s → Row) := Gives s Record (fun x => record (r x))

namespace Write
variable {s : Kind} {p x y : Value s → Row} {u v : Value s → Ratio}

def read : GivesRow Record fromRecord := (use _).also fun x => (stored x).symm

def ok (a : GivesRow s x) : Asks s (fun i => (x i).ok) := (previous _ _).after a
def left (a : GivesRow s x) : Writes s (fun i => (x i).a) :=
  (previous _ _).after ((last _ _).after a)
def middle (a : GivesRow s x) : Writes s (fun i => (x i).b) :=
  (previous _ _).after ((last _ _).after ((last _ _).after a))
def right (a : GivesRow s x) : Writes s (fun i => (x i).c) :=
  (last _ _).after ((last _ _).after ((last _ _).after a))

def mean (a : Writes s u) (b : Writes s v) :
    Writes s (fun i => Formation.mean (u i) (v i)) :=
  Measure.times (Measure.literal _ Formation.halfUnit) (Measure.plus a b)

def same (a : Writes s u) (b : Writes s v) :
    Asks s (fun i => equalParts (u i) (v i)) :=
  and (Measure.test a b) (Measure.test b a)

def compare (a : GivesRow s x) (b : GivesRow s y) :
    Asks s (fun i => matchRow (x i) (y i)) :=
  and (same (left a) (left b)) (and (same (middle a) (middle b)) (same (right a) (right b)))

def pair (a : GivesRow s x) (b : GivesRow s y) : GivesRow s (fun i => merge (x i) (y i)) :=
  (and (and (ok a) (ok b)) (negate (compare a b))).withOther <|
    (mean (left a) (left b)).withOther <|
    (mean (middle a) (middle b)).withOther (mean (right a) (right b))

def constant (r : Row) : GivesRow s (fun _ => r) :=
  (givenAnswer _ r.ok).withOther <| (Measure.literal _ r.a).withOther <|
    (Measure.literal _ r.b).withOther (Measure.literal _ r.c)

def role (a : GivesRow s x) (i : Label) : Writes s (fun z => share (x z) i) :=
  match i with
  | some false => left a
  | some true => middle a
  | none => right a

def contributes (a : GivesRow s x) (i : Label) : Asks s (fun z => present (x z) i) :=
  negate (Measure.test (role a i) (Measure.literal _ Ratio.none))

def testEach {f : Value s → Label → Bool} (a : GivesRow s x)
    (g : ∀ i, Asks s (fun z => f z i)) : Asks s (fun z => contributing (x z) (f z)) :=
  let t := fun i => and (contributes a i) (g i)
  or (t (some false)) (or (t (some true)) (t none))

def threeRoles (a : GivesRow s p) (b : GivesRow s x) (c : GivesRow s y) :
    Asks s (fun z => participate (p z) (x z) (y z)) :=
  testEach (f := fun z i => contributing (x z) fun j => contributing (y z) fun k =>
    decide (i ≠ j ∧ i ≠ k ∧ j ≠ k)) a fun i =>
  testEach (f := fun z j => contributing (y z) fun k => decide (i ≠ j ∧ i ≠ k ∧ j ≠ k)) b fun j =>
  testEach (f := fun _ k => decide (i ≠ j ∧ i ≠ k ∧ j ≠ k)) c fun k =>
    givenAnswer _ (decide (i ≠ j ∧ i ≠ k ∧ j ≠ k))

def canAsk (a : GivesRow s p) (b : GivesRow s x) (c : GivesRow s y) :
    Asks s (fun i => permit (p i) (x i) (y i)) :=
  and (and (ok a) (and (ok b) (ok c)))
    (and (and (negate (compare a b)) (and (negate (compare a c)) (negate (compare b c))))
      (threeRoles a b c))

end Write

def traverse : Scheme Record where
  leaf i := record (info (.point i))
  combine x y := record (merge (fromRecord x) (fromRecord y))
  putLabel i := Write.constant (info (.point i))
  putJoint := Write.pair (Write.read.after (previous _ _)) (Write.read.after (last _ _))

theorem fold_info (w : Word) : traverse.fold w = record (info w) := by
  induction w with
  | point => rfl
  | joint x y a b =>
    rw [Scheme.fold,a,b]
    change record (merge (fromRecord (record _)) (fromRecord (record _))) = _
    rw [recorded,recorded,paired]

theorem calculated (w : Word) : traverse.readAt (number w) = record (info w) :=
  (traverse.enough _ _ (before _)).trans (fold_info w)

end ReasonProblem.Prediction
