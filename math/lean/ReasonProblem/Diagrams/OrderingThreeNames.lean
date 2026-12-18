import ReasonProblem.Diagrams.WritingCreationAndPersistence

/-! Reserve the first three numbers for any specified triple of different
individuals. Every other name still has its own number. -/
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
open Space (point bracket)
open Grammar
namespace Labels

variable [Cases] {s i j x y z : Word} {f : Sign}

def Global (f : Sign) := ∀ s, Numbering s f

theorem reserve (e : Global f) (i : Word) :
    ∃ g, Global g ∧ Entry g i blank ∧
      ∀ j x, ¬Eqv i j → Entry f j x → Entry g j (tick x) := by
  obtain ⟨g,k⟩ := Link.table (newTable f i)
  refine ⟨g,?_,(k _ _).mpr (.inl ⟨.self _,.self _⟩),fun j x t v =>
    (k _ _).mpr (.inr ⟨t,x,v,.self _⟩)⟩
  intro s
  have h := numbered i (e s) k
  exact ⟨fun j l => h.1 j (l.next i),h.2⟩

theorem putFirst {k : Word} (d : Answers.Different i j k) :
    ∃ f, Global f ∧ Entry f i blank ∧ Entry f j (tick blank) ∧ Entry f k (tick (tick blank)) := by
  obtain ⟨f,u⟩ := Index.uniform
  obtain ⟨_,v,a,_⟩ := reserve (f := f) u k
  obtain ⟨_,w,b,l⟩ := reserve v j
  obtain ⟨_,z,c,m⟩ := reserve w i
  exact ⟨_,z,c,m _ _ d.1 b,m _ _ d.2.1 (l _ _ d.2.2 a)⟩

end Labels
end

/-! With the first three numbers as positions, the subject at the first strictly
favors the middle. The middle subject ties the other two. -/
section
open Space (point bracket)
open Grammar Labels Positions Fraction
namespace Answers

variable {s i j k p q x y z u v : Word} {f r : Sign}

open scoped Size
variable [Cases]

def startAt := whole (value blank)
def nextTo := whole (value (tick blank))
def third := whole (value (tick (tick blank)))

theorem wholeSum (a b : Size) : Equal (whole a + whole b) (whole (a+b)) :=
  renamed ((Size.timesOne _).plus (Size.timesOne _)) (Size.timesOne _)

theorem firstThree : Wins startAt nextTo third ∧ Pref nextTo startAt third ∧
    Pref nextTo third startAt := by
  have l := Size.sameOf (valid start) Size.namedZero
  have m := Size.sameOf (valid start.step) (Size.nextAt Size.namedZero)
  have n := Size.sameOf (valid start.step.step) (Size.nextAt (Size.nextAt Size.namedZero))
  have u : startAt < nextTo := (wholeLt _ _).mpr (l.next.trans m.symm).le
  have v : nextTo < third := (wholeLt _ _).mpr (m.next.trans n.symm).le
  have h : Size.Same (Size.one + Size.one) Size.one.next :=
    (Size.plusNext _ _).trans (Size.plusZero _).next
  have k := (m.plus m).trans (h.trans ((Size.zeroPlus _).symm.trans (l.plus n).symm))
  have t : Equal (nextTo+nextTo) (startAt+third) :=
    (wholeSum _ _).trans ((renamed (a := whole _) (b := whole _) k (.refl _)).trans
      (wholeSum _ _).symm)
  have d := t.trans (commute _ _)
  exact ⟨.inl ⟨v,plusLt u (chain (weak u) (weak v))⟩,
    ⟨fun _ => t.1,fun _ => t.2⟩,⟨fun _ => d.1,fun _ => d.2⟩⟩

end Answers
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
