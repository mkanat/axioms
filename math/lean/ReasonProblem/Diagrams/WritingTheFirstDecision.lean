import ReasonProblem.Diagrams.OrderingThreeNames

/-! Choose a common table and a lawful restriction giving a prescribed order on
three points. The whole table works no matter which other labels are present. -/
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
open Grammar Labels Positions Fraction
namespace Answers

variable {s i j k p q x y z u v : Word} {f r : Sign}

variable [Cases]

theorem threeQuestions (a : Listed s i) (b : Listed s j) (c : Listed s k) (d : Different i j k) :
    Ask s (point i) (point j) (point k) :=
  ⟨.single a,.single b,.single c,fun e => d.1 (atPoint ((e.preserves j).mpr (.one _))),
   fun e => d.2.1 (atPoint ((e.preserves k).mpr (.one _))),
   fun e => d.2.2 (atPoint ((e.preserves k).mpr (.one _))),i,j,k,.one _,.one _,.one _,d⟩

def Possible (s : Word) (r : Sign) :=
  Lawful s r ∧ ∃ g, Serves g ∧ Selects s g r

theorem prescribe (a : Listed s i) (b : Listed s j) (c : Listed s k) (d : Different i j k) :
    ∃ r, Possible s r ∧ Strict r (point i) (point j) (point k) ∧
      Weak r (point j) (point i) (point k) ∧ Weak r (point j) (point k) (point i) := by
  obtain ⟨f,e,l,m,n⟩ := putFirst d
  obtain ⟨g,u,t⟩ := drawn f e
  obtain ⟨r,h⟩ := reports s f
  have z : Selects s g r := by
    intro p x y
    refine (h _ _ _).trans ⟨fun v => ⟨v.1,(t _ _ _).mpr ⟨s,v⟩⟩,?_⟩
    rintro ⟨w,k⟩
    obtain ⟨_,_,v⟩ := (t _ _ _).mp k
    exact ⟨w,v⟩
  have x := Positions.initial (e s) start l
  have y := Positions.initial (e s) start.step m
  have v := Positions.initial (e s) start.step.step n
  have w := threeQuestions b a c ⟨fun h => d.1 h.symm,d.2.2,d.2.1⟩
  exact ⟨r,⟨Reading.laws (e s) h,g,u,z⟩,
    winning h (threeQuestions a b c d) x y v firstThree.1,
    (h.answer w y x v).mpr firstThree.2.1,
    (h.answer w.reverse y v x).mpr firstThree.2.2⟩

end Answers
end

/-! In every order of a current triple, allow a common table in which the first
favors the second and the second ties. Varying the order allows each of the three
answers to the initial question. -/
section
namespace Reading
open Space Answers
open FiniteProof (replace)
open Reflection.Change.Specification (upAt existsRow)
variable {N V : Type} (ρ : N → Word) (δ : V → Sign)

def initialAnswer (i j k : Pattern N) : Sentence N V :=
  let p := point i
  let x := point j
  let y := point k
  someP (.and (works none) (.and (strict none p x y)
    (.and (weak none x p y) (weak none x y p))))

def directions : Sentence Empty Empty :=
  .allN (three newVar fun s i j k =>
    .imp (now s i) (.imp (now s j) (.imp (now s k)
      (.imp (distinct i j k) (initialAnswer i j k)))))

theorem freedom [Cases] : Means directions Empty.elim Empty.elim := by
  intro s i j k a b c d
  have l : Grammar.Listed s i := (Grammar.tests _ _ _).mp a
  have m : Grammar.Listed s j := (Grammar.tests _ _ _).mp b
  have n : Grammar.Listed s k := (Grammar.tests _ _ _).mp c
  obtain ⟨r,⟨_,g,u,t⟩,v,w,y⟩ := prescribe l m n d
  have h : Answers.Strict g (point i) (point j) (point k) :=
    ⟨((t _ _ _).mp v.1).2,fun z => v.2 ((t _ _ _).mpr ⟨(threeQuestions l m n d).reverse,z⟩)⟩
  apply (existsRow _ _ Cases.em _).mpr
  refine ⟨g,?_,h,((t _ _ _).mp w).2,((t _ _ _).mp y).2⟩
  apply (worksAt _ _ _).mpr
  exact u

end Reading
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
