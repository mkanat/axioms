import ReasonProblem.Reading.Language

/-! Read the tag of an initial line and exactly the expressions in that
rule. There is no tag for a free assumption or an arbitrary theorem. -/
namespace ReasonProblem.Reading
open ReasonSpace Term Written Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

abbrev Checked (V : Type) := (p : Formula V) × Source p.2

variable {V : Type} {s : Kind} {p : Claim Closed V s}

def entry (i : Initial p) : Checked V := ⟨⟨_,p⟩,.start i⟩

@[match_pattern] def field (b : Bool) (t : Tree) := joint (point b) t

@[match_pattern] def label (a b c d e : Bool) (t : Tree) : Tree :=
  joint (point a) (joint (point b) (joint (point c) (joint (point d) (joint (point e) t))))

def writeEqn (σ : Scope V) {x y : Expr V} : Equation x y → Tree
  | .addBase y =>
    label true false false true false (writeExpr σ y)
  | .addStep x y =>
    label true false false true true (joint (writeExpr σ x) (writeExpr σ y))
  | .mulBase y =>
    label true false true false false (writeExpr σ y)
  | .mulStep x y =>
    label true false true false true (joint (writeExpr σ x) (writeExpr σ y))

def inscribe (σ : Scope V) : Initial p → Tree
  | @Initial.retain _ _ _ a _ b =>
    label false false false false false (joint (write σ a) (write σ b))
  | @Initial.distribute _ _ _ a _ b _ c =>
    label false false false false true (joint (write σ a) (joint (write σ b) (write σ c)))
  | @Initial.pair _ _ _ a _ b =>
    label false false false true false (joint (write σ a) (write σ b))
  | @Initial.left _ _ _ a _ b =>
    label false false false true true (joint (write σ a) (write σ b))
  | @Initial.right _ _ _ a _ b =>
    label false false true false false (joint (write σ a) (write σ b))
  | @Initial.first _ _ _ a _ b =>
    label false false true false true (joint (write σ a) (write σ b))
  | @Initial.second _ _ _ b _ a =>
    label false false true true false (joint (write σ a) (write σ b))
  | @Initial.cases _ _ _ a _ c _ b =>
    label false false true true true (joint (write σ a) (joint (write σ c) (write σ b)))
  | @Initial.falsehood _ _ _ a =>
    label false true false false false (write σ a)
  | .universal p x =>
    label false true false false true (joint (write σ.more p) (writeExpr σ x))
  | .existential p x =>
    label false true false true false (joint (write σ.more p) (writeExpr σ x))
  | @Initial.distributeAll _ _ _ a _ p =>
    label false true false true true (joint (write σ a) (write σ.more p))
  | @Initial.discharge _ _ _ p _ b =>
    label false true true false false (joint (write σ.more p) (write σ b))
  | .refl x =>
    label false true true false true (writeExpr σ x)
  | .replace p x y =>
    label false true true true false (joint (write σ.more p) (joint (writeExpr σ x) (writeExpr σ y)))
  | @Initial.separate _ _ x =>
    label false true true true true (writeExpr σ x)
  | @Initial.injective _ _ x y =>
    label true false false false false (joint (writeExpr σ x) (writeExpr σ y))
  | .induction p =>
    label true false false false true (write σ.more p)
  | .equation e => writeEqn σ e

def checkInitial (σ : Scope V) : Tree → Option (Checked V)
  | label false false false false false (joint a b) => do
    let a := (← read σ a).2
    let b := (← read σ b).2
    return entry (.retain (a := a) (b := b))
  | label false false false false true (joint a (joint b c)) => do
    let a := (← read σ a).2
    let b := (← read σ b).2
    let c := (← read σ c).2
    return entry (.distribute (a := a) (b := b) (c := c))
  | label false false false true false (joint a b) => do
    let a := (← read σ a).2
    let b := (← read σ b).2
    return entry (.pair (a := a) (b := b))
  | label false false false true true (joint a b) => do
    let a := (← read σ a).2
    let b := (← read σ b).2
    return entry (.left (a := a) (b := b))
  | label false false true false false (joint a b) => do
    let a := (← read σ a).2
    let b := (← read σ b).2
    return entry (.right (a := a) (b := b))
  | label false false true false true (joint a b) => do
    let a := (← read σ a).2
    let b := (← read σ b).2
    return entry (.first (a := a) (b := b))
  | label false false true true false (joint a b) => do
    let a := (← read σ a).2
    let b := (← read σ b).2
    return entry (.second (a := a) (b := b))
  | label false false true true true (joint a (joint c b)) => do
    let a := (← read σ a).2
    let c := (← read σ c).2
    let b := (← read σ b).2
    return entry (.cases (a := a) (c := c) (b := b))
  | label false true false false false a => do
    let a := (← read σ a).2
    return entry (.falsehood (a := a))
  | label false true false false true (joint p x) => do
    let p := (← read σ.more p).2
    let x := (← readSmall σ x).down
    return entry (.universal p x)
  | label false true false true false (joint p x) => do
    let p := (← read σ.more p).2
    let x := (← readSmall σ x).down
    return entry (.existential p x)
  | label false true false true true (joint a p) => do
    let a := (← read σ a).2
    let p := (← read σ.more p).2
    return entry (.distributeAll (a := a) (p := p))
  | label false true true false false (joint p b) => do
    let p := (← read σ.more p).2
    let b := (← read σ b).2
    return entry (.discharge (p := p) (b := b))
  | label false true true false true x => do
    let x := (← readSmall σ x).down
    return entry (.refl x)
  | label false true true true false (joint p (joint x y)) => do
    let p := (← read σ.more p).2
    let x := (← readSmall σ x).down
    let y := (← readSmall σ y).down
    return entry (.replace p x y)
  | label false true true true true x => do
    let x := (← readSmall σ x).down
    return entry (.separate (x := x))
  | label true false false false false (joint x y) => do
    let x := (← readSmall σ x).down
    let y := (← readSmall σ y).down
    return entry (.injective (x := x) (y := y))
  | label true false false false true p => do
    let p := (← read σ.more p).2
    return entry (.induction p)
  | label true false false true false y => do
    let y := (← readSmall σ y).down
    return entry (.equation (.addBase y))
  | label true false false true true (joint x y) => do
    let x := (← readSmall σ x).down
    let y := (← readSmall σ y).down
    return entry (.equation (.addStep x y))
  | label true false true false false y => do
    let y := (← readSmall σ y).down
    return entry (.equation (.mulBase y))
  | label true false true false true (joint x y) => do
    let x := (← readSmall σ x).down
    let y := (← readSmall σ y).down
    return entry (.equation (.mulStep x y))
  -- Reject a truncated or malformed header, a reserved tag, or
  -- the wrong number of arguments before considering their contents.
  | point _ | joint (joint _ _) _
  | field _ (point _) | field _ (joint (joint _ _) _)
  | field _ (field _ (point _)) | field _ (field _ (joint (joint _ _) _))
  | field _ (field _ (field _ (point _)))
  | field _ (field _ (field _ (joint (joint _ _) _)))
  | field _ (field _ (field _ (field _ (point _))))
  | field _ (field _ (field _ (field _ (joint (joint _ _) _))))
  | label true true _ _ _ _
  | label true false true true _ _
  | label false false _ _ _ (point _)
  | label false false false false true (joint _ (point _))
  | label false false true true true (joint _ (point _))
  | label false true false false true (point _)
  | label false true false true false (point _)
  | label false true false true true (point _)
  | label false true true false false (point _)
  | label false true true true false (point _)
  | label false true true true false (joint _ (point _))
  | label true false false false false (point _)
  | label true false false true true (point _)
  | label true false true false true (point _) => none

theorem check_initial (σ : Scope V) (i : Initial p) :
    checkInitial σ (inscribe σ i) = some (entry i) := by
  cases i with
  | retain => rw [inscribe,label,checkInitial,read_ok,read_ok]; rfl
  | distribute => rw [inscribe,label,checkInitial,read_ok,read_ok,read_ok]; rfl
  | pair => rw [inscribe,label,checkInitial,read_ok,read_ok]; rfl
  | left => rw [inscribe,label,checkInitial,read_ok,read_ok]; rfl
  | right => rw [inscribe,label,checkInitial,read_ok,read_ok]; rfl
  | first => rw [inscribe,label,checkInitial,read_ok,read_ok]; rfl
  | second => rw [inscribe,label,checkInitial,read_ok,read_ok]; rfl
  | cases => rw [inscribe,label,checkInitial,read_ok,read_ok,read_ok]; rfl
  | falsehood => rw [inscribe,label,checkInitial,read_ok]; rfl
  | universal => rw [inscribe,label,checkInitial,read_ok,small_ok]; rfl
  | existential => rw [inscribe,label,checkInitial,read_ok,small_ok]; rfl
  | distributeAll => rw [inscribe,label,checkInitial,read_ok,read_ok]; rfl
  | discharge => rw [inscribe,label,checkInitial,read_ok,read_ok]; rfl
  | refl => rw [inscribe,label,checkInitial,small_ok]; rfl
  | replace => rw [inscribe,label,checkInitial,read_ok,small_ok,small_ok]; rfl
  | separate => rw [inscribe,label,checkInitial,small_ok]; rfl
  | injective => rw [inscribe,label,checkInitial,small_ok,small_ok]; rfl
  | induction => rw [inscribe,label,checkInitial,read_ok]; rfl
  | equation e =>
    cases e with
    | addBase => rw [inscribe,writeEqn,label,checkInitial,small_ok]; rfl
    | addStep => rw [inscribe,writeEqn,label,checkInitial,small_ok,small_ok]; rfl
    | mulBase => rw [inscribe,writeEqn,label,checkInitial,small_ok]; rfl
    | mulStep => rw [inscribe,writeEqn,label,checkInitial,small_ok,small_ok]; rfl

end ReasonProblem.Reading
