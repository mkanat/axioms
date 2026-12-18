import ReasonProblem.Diagrams.RepresentedNumericalValues

/-! Use the ternary tables without choosing outputs. The defining equations of both
operations follow from single steps in the corresponding tables. -/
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
namespace Size
variable [Cases] {r : Word → Word → Word → Prop} {a b c d : Size} {x y z : Word}

def apply (f : Triple r) (k : Binary r) (a b : Size) : Size :=
  ⟨fun w => ∃ x y, a.atTerm x ∧ b.atTerm y ∧ r x y w,by
    obtain ⟨i,t⟩ := a.repr
    obtain ⟨j,u⟩ := b.repr
    obtain ⟨v,h,l,m⟩ := k i (counts t) j (counts u)
    refine ⟨v,h,fun w => ⟨?_,fun e => ⟨i,j,t,u,(f.shift (.self _) (.self _) e).mp l⟩⟩⟩
    rintro ⟨p,q,g,s,e⟩
    exact m w ((f.shift ((atName t).mp g) ((atName u).mp s) (.self _)).mpr e)⟩

theorem result (f : Triple r) (k : Binary r) (l : a.atTerm x) (m : b.atTerm y)
    (t : r x y z) : (apply f k a b).atTerm z := ⟨_,_,l,m,t⟩

theorem replace (f : Triple r) (k : Binary r) (l : Same a b) (m : Same c d) :
    Same (apply f k a c) (apply f k b d) := by
  obtain ⟨i,t⟩ := a.repr
  obtain ⟨j,u⟩ := c.repr
  obtain ⟨_,_,v,_⟩ := k i (counts t) j (counts u)
  exact sameOf (result f k t u v) (result f k ((l _).mp t) ((m _).mp u) v)

def plus := apply addName adds
def times := apply multiplyName multiplies

theorem Same.plus (l : Same a b) (m : Same c d) :
    Same (plus a c) (plus b d) := replace addName adds l m

theorem Same.times (l : Same a b) (m : Same c d) :
    Same (times a c) (times b d) := replace multiplyName multiplies l m

theorem plusZero (a : Size) : Same (plus a zero) a :=
  let ⟨_,t⟩ := a.repr
  sameOf (result addName adds t namedZero (.here _ _)) t

theorem timesZero (a : Size) : Same (times a zero) zero :=
  let ⟨_,t⟩ := a.repr
  sameOf (result multiplyName multiplies t namedZero (.here _ _)) namedZero

theorem plusNext (a b : Size) : Same (plus a b.next) (plus a b).next := by
  obtain ⟨i,t⟩ := a.repr
  obtain ⟨j,u⟩ := b.repr
  obtain ⟨_,_,v,_⟩ := adds i (counts t) j (counts u)
  exact sameOf (result addName adds t (nextAt u) (v.more (Eqv.self _)))
    (nextAt (result addName adds t u v))

theorem timesNext (a b : Size) : Same (times a b.next) (plus a (times a b)) := by
  obtain ⟨i,t⟩ := a.repr
  obtain ⟨j,u⟩ := b.repr
  obtain ⟨w,l,v,_⟩ := multiplies i (counts t) j (counts u)
  obtain ⟨_,_,k,_⟩ := adds i (counts t) w l
  exact sameOf (result multiplyName multiplies t (nextAt u) (v.more k))
    (result addName adds t (result multiplyName multiplies t u v) k)

end Size
end

/-! Keep track of formulas for names when a context gains variables. A value in a
context is described by a formula testing all its names, even after extending that
context. -/
section
structure Change (C D : Scope) where
  back : D.X → C.X
  term : ∀ {p}, Named C p → Named D (fun u => p (back u))
  letter : ∀ {i}, Letter C i → Letter D (fun u => i (back u))

variable {C D E : Scope}

def Change.refl (C : Scope) : Change C C := ⟨id,fun t => t,fun t => t⟩
def Change.thenGo (f : Change C D) (g : Change D E) : Change C E :=
  ⟨fun u => f.back (g.back u),fun t => g.term (f.term t),fun t => g.letter (f.letter t)⟩
def Change.moreN (C : Scope) : Change C C.moreN :=
  ⟨Prod.fst,fun t => t.moreN,fun t => t.moreN⟩
def Change.moreP (C : Scope) : Change C C.moreP :=
  ⟨Prod.fst,fun t => t.moreP,fun t => t.moreP⟩

def Numeric (C : Scope) (a : C.X → Size) :=
  ∀ ⦃D : Scope⦄ (f : Change C D) {w}, Named D w →
    Definable D (fun u => (a (f.back u)).atTerm (w u))

namespace Numeric

variable {a b : C.X → Size} {w : C.X → Word}

theorem atWord (t : Numeric C a) (u : Named C w) :
    Definable C (fun i => (a i).atTerm (w i)) := t (.refl _) u

theorem shift (t : Numeric C a) (f : Change C D) : Numeric D (fun u => a (f.back u)) :=
  fun ⦃_⦄ g => t (f.thenGo g)

theorem moreN (t : Numeric C a) : Numeric C.moreN (fun u => a u.1) := t.shift (.moreN _)
theorem moreP (t : Numeric C a) : Numeric C.moreP (fun u => a u.1) := t.shift (.moreP _)

theorem given (n : Size) : Numeric C (fun _ => n) := by
  obtain ⟨x,_,k⟩ := n.names
  intro D f w v
  exact ((Named.given x).eq v).change (fun _ => (k _).symm)

theorem same (t : Numeric C a) (v : Numeric C b) :
    Definable C (fun u => (a u).Same (b u)) := by
  unfold Size.Same
  apply Definable.allN
  exact (t.moreN.atWord (.latest _)).iff (v.moreN.atWord (.latest _))

end Numeric
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
