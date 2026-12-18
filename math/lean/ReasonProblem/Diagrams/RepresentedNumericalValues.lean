import ReasonProblem.Diagrams.InternalCountingByIteration

/-! In the graph of multiplication the repeated addend must be allowed to vary,
along with the input and output. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin.Drawing
open Sign
set_option linter.concreteInstances false

section
variable {r : Word → Word → Word → Prop}

theorem multiplyName : Triple Multiply := by
  intro C a b c l m n
  change Definable C (fun u => ∀ i, Closed (Add (a u)) blank i → Entry i (b u) (c u))
  apply Definable.allP
  have t := Letter.latest C
  apply Definable.imp _ (entryName t m.moreP n.moreP)
  unfold Closed
  apply (entryName t (.given _) (.given _)).and
  apply Definable.allN
  apply Definable.allN
  apply Definable.allN
  have f := t.moreN.moreN.moreN
  have x := (Named.latest C.moreP).moreN.moreN
  have v := (Named.latest C.moreP.moreN).moreN
  have w := Named.latest C.moreP.moreN.moreN
  exact (entryName f x v).imp
    ((addName l.moreP.moreN.moreN.moreN v w).imp (entryName f (tickName x) w))

theorem Triple.shift [Cases] {x x' y y' z z' : Word} (g : Triple r)
    (l : Eqv x x') (m : Eqv y y') (n : Eqv z z') : r x y z ↔ r x' y' z' :=
  let a : Test (fun u => r u y z) := fun i => g i (.given _) (.given _)
  let b : Link (r x') := fun i j => g (.given _) i j
  (a.shift l).trans (b.shift m n)

def Binary (r : Word → Word → Word → Prop) :=
  ∀ x, Number x → FunctionOn (r x)

theorem adds [Cases] : Binary Add := fun _ h => sum h
theorem multiplies [Cases] : Binary Multiply := fun _ h => product h
end

/-! Represent a value by its entire class of names. An operation can now return a
value without selecting a term from each class. Equality of values will always mean
agreement on names. -/
section
structure Size where
  atTerm : Word → Prop
  names : ∃ x, Number x ∧ ∀ y, atTerm y ↔ Eqv x y

namespace Size

def Same (a b : Size) := ∀ w, a.atTerm w ↔ b.atTerm w
def given (x : Word) (h : Number x) : Size := ⟨Eqv x,x,h,fun _ => Iff.rfl⟩
def zero := given blank start

variable {a b c : Size} {x y : Word}

theorem repr (a : Size) : ∃ w, a.atTerm w :=
  let ⟨w,_,k⟩ := a.names
  ⟨w,(k _).mpr (.self _)⟩

theorem counts (h : a.atTerm x) : Number x :=
  let ⟨_,n,k⟩ := a.names
  n.move ((k _).mp h)

theorem atName (h : a.atTerm x) : a.atTerm y ↔ Eqv x y :=
  let ⟨_,_,k⟩ := a.names
  (k _).trans ⟨fun l => ((k _).mp h).symm.trans l,fun l => ((k _).mp h).trans l⟩

theorem sameOf (h : a.atTerm x) (k : b.atTerm x) : Same a b :=
  fun _ => (atName h).trans (atName k).symm

theorem Same.refl (x : Size) : Same x x := fun _ => Iff.rfl
theorem Same.symm (e : Same a b) : Same b a := fun _ => (e _).symm
theorem Same.trans (e : Same a b) (f : Same b c) : Same a c :=
  fun _ => (e _).trans (f _)

theorem Same.names (e : Same a b) (h : a.atTerm x) (k : b.atTerm y) : Eqv x y :=
  (atName h).mp ((e _).mpr k)

theorem namedZero : zero.atTerm blank := Eqv.self _

def next (a : Size) : Size :=
  ⟨fun y => ∃ x, a.atTerm x ∧ Eqv (tick x) y,by
    obtain ⟨u,n,h⟩ := a.names
    refine ⟨tick u,n.step,fun y => ⟨?_,fun k => ⟨_,(h _).mpr (.self _),k⟩⟩⟩
    rintro ⟨x,k,l⟩
    exact (((h _).mp k).pairRight blank).trans l⟩

theorem nextAt (h : a.atTerm x) : (next a).atTerm (tick x) := ⟨x,h,.self _⟩

theorem Same.next (e : Same a b) : Same a.next b.next :=
  let ⟨_,h⟩ := a.repr
  sameOf (nextAt h) (nextAt ((e _).mp h))

theorem cancel (e : Same a.next b.next) : Same a b :=
  let ⟨_,h⟩ := a.repr
  let ⟨_,k⟩ := b.repr
  sameOf ((atName h).mpr (e.names (nextAt h) (nextAt k)).parts.2) k

theorem nonzero (a : Size) : ¬Same a.next zero :=
  let ⟨_,h⟩ := a.repr
  fun e => Eqv.separate _ _ (e.names (nextAt h) namedZero)

end Size
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
