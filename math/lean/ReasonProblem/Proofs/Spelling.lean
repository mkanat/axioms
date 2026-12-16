import ReasonProblem.Derivation.Typing
import ReasonProblem.Classical.Choice

/-! Number a finite context by its references, nearest first.
The coding is for the syntax of a claim, including all binders. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Scope (V : Type) where
  length : Count
  slot : V → Count
  small : ∀ i, slot i <ₙ length
  present : ∀ j, j <ₙ length → ∃ i, slot i = j
  unique : ∀ i j, slot i = slot j → i = j

def empty : Scope Empty :=
  ⟨zero,Empty.elim,fun i => Empty.elim i,fun j h => (not_lt_zero j h).elim,
    fun i => Empty.elim i⟩

variable {V W : Type} {s t : Kind}
def Scope.more (a : Scope V) : Scope (Option V) where
  length := next a.length
  slot := bind (fun i => next (a.slot i)) zero
  small := by
    intro i
    cases i with
    | none => exact (first _).raise
    | some i => exact (a.small i).keep
  present := by
    intro j h
    rcases split j with rfl|⟨k,rfl⟩
    · exact ⟨none,rfl⟩
    obtain ⟨i,e⟩ := a.present k h.drop
    exact ⟨some i,congrArg next e⟩
  unique := by
    intro i j h
    cases i <;> cases j
    · rfl
    · exact (no_zero _ h.symm).elim
    · exact (no_zero _ h).elim
    exact congrArg some (a.unique _ _ (cancel h))

/- Term and formula codes are read in their own syntactic positions.
Tags for a binder are kept separate from those for binary operations. -/
namespace Mark
def ref := zero
def base := next ref
def step := next base
def all := next step
def witness := next all
def equal := next witness
def both := next equal
def either := next both
def give := next either
end Mark

def var (x : Count) := key Mark.ref x
def start := key Mark.base zero
def step (a : Count) := key Mark.step a
def binary (op a b : Count) := key op (key a b)
def sum := binary Mark.equal
def product := binary Mark.both
def equal := binary Mark.equal
def both := binary Mark.both
def either := binary Mark.either
def give := binary Mark.give
def all (p : Count) := key Mark.all p
def witness (p : Count) := key Mark.witness p
def deny (p : Count) := give p start

def term (a : Scope V) : Expr V → Count
  | .var i => var (a.slot i)
  | .base => start
  | .step x => step (term a x)
  | .add x y => sum (term a x) (term a y)
  | .mul x y => product (term a x) (term a y)

def claim : {V : Type} → Scope V → {s : Kind} → Claim Closed V s → Count
  | _,_,_,.empty => start
  | _,a,_,.eq x y => equal (term a x) (term a y)
  | _,_,_,.test i _ => Empty.elim i
  | _,a,_,.both p q => both (claim a p) (claim a q)
  | _,a,_,.either p q => either (claim a p) (claim a q)
  | _,a,_,.give p q => give (claim a p) (claim a q)
  | _,a,_,.all p => all (claim a.more p)
  | _,a,_,.witness p => witness (claim a.more p)

end ReasonProblem.Numbering
