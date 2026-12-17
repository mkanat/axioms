import ReasonProblem.Diagrams.DefinableRows

/-! Rows can store a table with one predicate at each term position. Each slice
has a name in the model, without any simultaneous selection of names. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

variable {i j r t : Sign} {x y : Word}

def Agree (i j : Sign) := ∀ z, Has i z ↔ Has j z
def Slice (r : Sign) (x : Word) (i : Sign) := ∀ z, Has i z ↔ Has r (.pair x z)
def SameRow (r : Sign) (x : Word) (t : Sign) (y : Word) :=
  ∀ z, Has r (.pair x z) ↔ Has t (.pair y z)

theorem Agree.self (i : Sign) : Agree i i := fun _ => Iff.rfl
theorem Agree.symm (a : Agree i j) : Agree j i := fun _ => (a _).symm
theorem Agree.trans (a : Agree i j) (b : Agree j t) : Agree i t := fun _ => (a _).trans (b _)

theorem Slice.respects (a : Slice r x i) (e : Eqv x y) : Slice r y i :=
  fun _ => (a _).trans ((e.pairLeft _).respects _)
theorem Slice.same (a : Slice r x i) (b : Slice r x j) : Agree i j :=
  fun _ => (a _).trans (b _).symm
theorem SameRow.self (r : Sign) (x : Word) : SameRow r x r x := fun _ => Iff.rfl
theorem SameRow.symm (a : SameRow r x t y) : SameRow t y r x := fun _ => (a _).symm
theorem SameRow.moves (a : SameRow r x t y) (k : Slice r x i) : Slice t y i :=
  fun _ => (k _).trans (a _)

variable {C : Scope} {u v : C.X → Sign} {z : C.X → Word}

theorem Letter.agrees (h : Letter C u) (k : Letter C v) :
    Definable C (fun a => Agree (u a) (v a)) := by
  unfold Agree
  apply Definable.allN
  exact (h.moreN.read (Named.latest _)).iff (k.moreN.read (Named.latest _))

theorem Letter.slice (h : Letter C u) (t : Named C z) (k : Letter C v) :
    Definable C (fun a => Slice (u a) (z a) (v a)) := by
  unfold Slice
  apply Definable.allN
  exact (k.moreN.read (Named.latest _)).iff (h.moreN.read (t.moreN.pair (Named.latest _)))

theorem sliceExists (em : Space.ClassicalCases) (r : Sign) (x : Word) : ∃ i, Slice r x i := by
  apply FormulaOn.realizes (R := fun z => Has r (.pair x z)) em
  exact (Letter.given r).read ((Named.given x).pair (Named.latest _))

def Express1 (p : Sign → Prop) :=
  ∀ {C : Scope} {x : C.X → Sign}, Letter C x → Definable C (fun a => p (x a))

def Express2 (p : Sign → Sign → Prop) :=
  ∀ {C : Scope} {x y : C.X → Sign}, Letter C x → Letter C y →
    Definable C (fun a => p (x a) (y a))

def Express3 (p : Sign → Sign → Sign → Prop) :=
  ∀ {C : Scope} {x y z : C.X → Sign}, Letter C x → Letter C y → Letter C z →
    Definable C (fun a => p (x a) (y a) (z a))

end Henkin

end ReasonProblem.Diagrams.Reflection
