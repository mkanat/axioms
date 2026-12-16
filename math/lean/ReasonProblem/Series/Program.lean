import ReasonProblem.Series.Thirds

/-! Iterating the third-interval construction with a written test.
A later test may inspect the prefix already recovered. -/
namespace ReasonProblem.Thirds
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax
  Measure MeasureNotation Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {s : Kind} {i : Value s → Count} {x : Value s → Ratio} {b : Value s → Bool}

def sizeOfRow (n : Makes s i) : Makes s (fun u => length (i u)) :=
  iterateFor (t := .num) (step := fun _ => Ratio.third)
    n (value _ zero) (third (result s .num))

def small (n : Makes s i) : Writes s (fun u => width (i u)) :=
  eps (sizeOfRow n)

def fine (n : Makes s i) : Makes s (fun u => precision (i u)) := half (sizeOfRow (more n))

def lower (n : Makes s i) (a : Writes s x) : Writes s (fun u => left (i u) (x u)) :=
  Measure.plus a (small (more n))

def upper (n : Makes s i) (a : Writes s x) : Writes s (fun u => right (i u) (x u)) :=
  Measure.plus (lower n a) (small (more n))

def center (n : Makes s i) (a : Writes s x) : Writes s (fun u => middle (i u) (x u)) :=
  Measure.plus (lower n a) (eps (fine n))

def advance (n : Makes s i) (a : Writes s x) (c : Asks s b) :
    Writes s (fun u => step (i u) (x u) (b u)) :=
  Measure.select c (upper n a) a

abbrev Query (s : Kind) := Value s → Count → Ratio → Bool
abbrev Answers (s : Kind) (b : Query s) :=
  Asks (Loop s Two) (fun u => b u.1 u.2.1 (ratio u.2.2))

def follow (b : Count → Ratio → Bool) :=
  Attach.recOn Ratio.none (fun n a => step n a (b n a))

theorem follow_next (b : Count → Ratio → Bool) (n : Count) :
    follow b (next n) = step n (follow b n) (b n (follow b n)) :=
  Attach.continue_at (P := fun _ => Ratio) _ _ n

def make {b : Query s} (n : Makes s i) (a : Answers s b) :
    Writes s (fun u => follow (b u) (i u)) := by
  let act := fun u j (v : Value Two) => describe (step j (ratio v) (b u j (ratio v)))
  have r : Writes (Loop s Two) (fun u => ratio u.2.2) := result s Two
  refine (repeatFor (t := Two) (step := act) n (literal s Ratio.none)
    (advance (index _ _) r a)).also ?_
  intro u
  exact (Attach.unique_rec _ (act u) (fun j => describe (follow (b u) j)) rfl
    (fun j => congrArg describe (follow_next _ j)) (i u)).symm

def compile {b : Value s → Pattern} (n : Makes s i) (a : CheckedAt s b) :
    Writes s (fun u => start (b u) (i u)) :=
  make (s := s) (b := fun u j _ => b u j) n
    (a.after ((env s Two).withOther (index s Two)))

def names {b : Pattern} (p : Asks .num b) : Name :=
  let written := compile (s := .num) (b := fun _ => b) (use .num)
    (p.after (last .num .num))
  ⟨fun n => ⟨start b n,finish b n⟩,
    both written (Measure.plus written (small (use .num))),
    covered b,fun n => (Ratio.refl _).add (fits n)⟩

end ReasonProblem.Thirds
