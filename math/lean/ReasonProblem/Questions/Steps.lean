import ReasonProblem.Questions.Ink
import ReasonProblem.Questions.Lines

/-! A closed list of initial lines. The two new side conditions
are checked from the proposed formula and the selected calculus. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Ink
open Reading ReasonSpace Term

abbrev Received (m : Mode) (V W : Type) := (p : Form V W) × Argument m p

variable {m : Mode} {V W : Type} {a : Form V W}

def initial (i : Line m a) : Received m V W := ⟨a,.start i⟩

def acceptNumerical (m : Mode) (p : Form (Option V) W) : Option (Received m V W) :=
  if e : onlyNumbers p = true then some (initial (.comprehension p ((exact p).mp e)))
  else none

theorem acceptNumerical_ok (m : Mode) (p : Form (Option V) W) (e : p.numerical) :
    acceptNumerical m p = some (initial (.comprehension p e)) := by
  rw [acceptNumerical,dite_eq_left ((exact p).mpr e)]

def acceptClassical : (mode : Mode) → Form V W → Option (Received mode V W)
  | .direct,_ => none
  | .translated,p => some (initial (.classical p rfl))

def inscribe (s : Scope V) (t : Scope W) : Line m a → Tree
  | @Line.retain _ _ _ a b =>
    label false false false false false (joint (put s t a) (put s t b))
  | @Line.distribute _ _ _ a b c =>
    label false false false false true (joint (put s t a) (joint (put s t b) (put s t c)))
  | @Line.pair _ _ _ a b =>
    label false false false true false (joint (put s t a) (put s t b))
  | @Line.left _ _ _ a b =>
    label false false false true true (joint (put s t a) (put s t b))
  | @Line.right _ _ _ a b =>
    label false false true false false (joint (put s t a) (put s t b))
  | @Line.first _ _ _ a b =>
    label false false true false true (joint (put s t a) (put s t b))
  | @Line.second _ _ _ b a =>
    label false false true true false (joint (put s t b) (put s t a))
  | @Line.cases _ _ _ a c b =>
    label false false true true true (joint (put s t a) (joint (put s t c) (put s t b)))
  | @Line.falsehood _ _ _ a =>
    label false true false false false (put s t a)
  | .universal p x =>
    label false true false false true (joint (put s.more t p) (writeExpr s x))
  | .existential p x =>
    label false true false true false (joint (put s.more t p) (writeExpr s x))
  | .distributeAll a p =>
    label false true false true true (joint (put s t a) (put s.more t p))
  | .discharge p b =>
    label false true true false false (joint (put s.more t p) (put s t b))
  | .refl x =>
    label false true true false true (writeExpr s x)
  | .replace p x y =>
    label false true true true false (joint (put s.more t p) (joint (writeExpr s x) (writeExpr s y)))
  | @Line.separate _ _ _ x =>
    label false true true true true (writeExpr s x)
  | @Line.injective _ _ _ x y =>
    label true false false false false (joint (writeExpr s x) (writeExpr s y))
  | .induction p =>
    label true false false false true (put s.more t p)
  | .equation e => writeEqn s e
  | .each q j =>
    label true false true true false (joint (put s t.more q) (t.write j))
  | .proposed q j =>
    label true false true true true (joint (put s t.more q) (t.write j))
  | .distributeEvery a q =>
    label true true false false false (joint (put s t a) (put s t.more q))
  | .release q b =>
    label true true false false true (joint (put s t.more q) (put s t b))
  | .comprehension p _ =>
    label true true false true false (put s.more t p)
  | .classical a _ =>
    label true true false true true (put s t a)

def firstLine (m : Mode) (s : Scope V) (t : Scope W) : Tree → Option (Received m V W)
  | label false false false false false (joint a b) => do
    let a := ← take s t a
    let b := ← take s t b
    return initial (.retain (a := a) (b := b))
  | label false false false false true (joint a (joint b c)) => do
    let a := ← take s t a
    let b := ← take s t b
    let c := ← take s t c
    return initial (.distribute (a := a) (b := b) (c := c))
  | label false false false true false (joint a b) => do
    let a := ← take s t a
    let b := ← take s t b
    return initial (.pair (a := a) (b := b))
  | label false false false true true (joint a b) => do
    let a := ← take s t a
    let b := ← take s t b
    return initial (.left (a := a) (b := b))
  | label false false true false false (joint a b) => do
    let a := ← take s t a
    let b := ← take s t b
    return initial (.right (a := a) (b := b))
  | label false false true false true (joint a b) => do
    let a := ← take s t a
    let b := ← take s t b
    return initial (.first (a := a) (b := b))
  | label false false true true false (joint b a) => do
    let b := ← take s t b
    let a := ← take s t a
    return initial (.second (b := b) (a := a))
  | label false false true true true (joint a (joint c b)) => do
    let a := ← take s t a
    let c := ← take s t c
    let b := ← take s t b
    return initial (.cases (a := a) (c := c) (b := b))
  | label false true false false false a => do
    let a := ← take s t a
    return initial (.falsehood (a := a))
  | label false true false false true (joint p x) => do
    let p := ← take s.more t p
    let x := (← readSmall s x).down
    return initial (.universal p x)
  | label false true false true false (joint p x) => do
    let p := ← take s.more t p
    let x := (← readSmall s x).down
    return initial (.existential p x)
  | label false true false true true (joint a p) => do
    let a := ← take s t a
    let p := ← take s.more t p
    return initial (.distributeAll a p)
  | label false true true false false (joint p b) => do
    let p := ← take s.more t p
    let b := ← take s t b
    return initial (.discharge p b)
  | label false true true false true x => do
    let x := (← readSmall s x).down
    return initial (.refl x)
  | label false true true true false (joint p (joint x y)) => do
    let p := ← take s.more t p
    let x := (← readSmall s x).down
    let y := (← readSmall s y).down
    return initial (.replace p x y)
  | label false true true true true x => do
    let x := (← readSmall s x).down
    return initial (.separate (x := x))
  | label true false false false false (joint x y) => do
    let x := (← readSmall s x).down
    let y := (← readSmall s y).down
    return initial (.injective (x := x) (y := y))
  | label true false false false true p => do
    let p := ← take s.more t p
    return initial (.induction p)
  | label true false false true false y => do
    let y := (← readSmall s y).down
    return initial (.equation (.addBase y))
  | label true false false true true (joint x y) => do
    let x := (← readSmall s x).down
    let y := (← readSmall s y).down
    return initial (.equation (.addStep x y))
  | label true false true false false y => do
    let y := (← readSmall s y).down
    return initial (.equation (.mulBase y))
  | label true false true false true (joint x y) => do
    let x := (← readSmall s x).down
    let y := (← readSmall s y).down
    return initial (.equation (.mulStep x y))
  | label true false true true false (joint q j) => do
    let q := ← take s t.more q
    let j := (← role t j).down
    return initial (.each q j)
  | label true false true true true (joint q j) => do
    let q := ← take s t.more q
    let j := (← role t j).down
    return initial (.proposed q j)
  | label true true false false false (joint a q) => do
    let a := ← take s t a
    let q := ← take s t.more q
    return initial (.distributeEvery a q)
  | label true true false false true (joint q b) => do
    let q := ← take s t.more q
    let b := ← take s t b
    return initial (.release q b)
  | label true true false true false p => do
    let p := ← take s.more t p
    acceptNumerical m p
  | label true true false true true a => do
    let a := ← take s t a
    acceptClassical m a
  -- Reject a truncated or malformed header, a reserved tag, or
  -- the wrong number of arguments before considering their contents.
  | point _ | joint (joint _ _) _
  | field _ (point _) | field _ (joint (joint _ _) _)
  | field _ (field _ (point _)) | field _ (field _ (joint (joint _ _) _))
  | field _ (field _ (field _ (point _)))
  | field _ (field _ (field _ (joint (joint _ _) _)))
  | field _ (field _ (field _ (field _ (point _))))
  | field _ (field _ (field _ (field _ (joint (joint _ _) _))))
  | label true true true _ _ _
  | label false false false false false (point _)
  | label false false false false true (point _)
  | label false false false false true (joint _ (point _))
  | label false false false true false (point _)
  | label false false false true true (point _)
  | label false false true false false (point _)
  | label false false true false true (point _)
  | label false false true true false (point _)
  | label false false true true true (point _)
  | label false false true true true (joint _ (point _))
  | label false true false false true (point _)
  | label false true false true false (point _)
  | label false true false true true (point _)
  | label false true true false false (point _)
  | label false true true true false (point _)
  | label false true true true false (joint _ (point _))
  | label true false false false false (point _)
  | label true false false true true (point _)
  | label true false true false true (point _)
  | label true false true true false (point _)
  | label true false true true true (point _)
  | label true true false false false (point _)
  | label true true false false true (point _) => none

theorem inscribe_ok (s : Scope V) (t : Scope W) (i : Line m a) :
    firstLine m s t (inscribe s t i) = some (initial i) := by
  cases i with
  | retain => rw [inscribe,label,firstLine,restored,restored]; rfl
  | distribute => rw [inscribe,label,firstLine,restored,restored,restored]; rfl
  | pair => rw [inscribe,label,firstLine,restored,restored]; rfl
  | left => rw [inscribe,label,firstLine,restored,restored]; rfl
  | right => rw [inscribe,label,firstLine,restored,restored]; rfl
  | first => rw [inscribe,label,firstLine,restored,restored]; rfl
  | second => rw [inscribe,label,firstLine,restored,restored]; rfl
  | cases => rw [inscribe,label,firstLine,restored,restored,restored]; rfl
  | falsehood => rw [inscribe,label,firstLine,restored]; rfl
  | universal => rw [inscribe,label,firstLine,restored,small_ok]; rfl
  | existential => rw [inscribe,label,firstLine,restored,small_ok]; rfl
  | distributeAll => rw [inscribe,label,firstLine,restored,restored]; rfl
  | discharge => rw [inscribe,label,firstLine,restored,restored]; rfl
  | refl => rw [inscribe,label,firstLine,small_ok]; rfl
  | replace => rw [inscribe,label,firstLine,restored,small_ok,small_ok]; rfl
  | separate => rw [inscribe,label,firstLine,small_ok]; rfl
  | injective => rw [inscribe,label,firstLine,small_ok,small_ok]; rfl
  | induction => rw [inscribe,label,firstLine,restored]; rfl
  | equation e =>
    cases e with
    | addBase => rw [inscribe,writeEqn,label,firstLine,small_ok]; rfl
    | addStep => rw [inscribe,writeEqn,label,firstLine,small_ok,small_ok]; rfl
    | mulBase => rw [inscribe,writeEqn,label,firstLine,small_ok]; rfl
    | mulStep => rw [inscribe,writeEqn,label,firstLine,small_ok,small_ok]; rfl
  | each => rw [inscribe,label,firstLine,restored,role_ok]; rfl
  | proposed => rw [inscribe,label,firstLine,restored,role_ok]; rfl
  | distributeEvery => rw [inscribe,label,firstLine,restored,restored]; rfl
  | release => rw [inscribe,label,firstLine,restored,restored]; rfl
  | comprehension p e => rw [inscribe,label,firstLine,restored]; exact acceptNumerical_ok m p e
  | classical a e => subst m; rw [inscribe,label,firstLine,restored]; rfl

end Ink
end ReasonProblem.Questions
