import ReasonProblem.Diagrams.LocalReadings

/-! The formulas for tables and their connected rows involve only quantifiers
on the two original sorts. An existential test on an interpreted value is
always carried out through a name. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

namespace Atlas
variable {H : Type} {B : Alphabet H} {W : H → Prop} {A : Atlas B W}

variable {C : Scope} {x y : C.X → Word} {d r t : C.X → Sign}
  (em : Space.ClassicalCases)

include em

theorem rowDef {P : Sign → Prop} (g : Express1 P) (u : Letter C r) (v : Named C x) :
    Definable C (fun a => RowTest P (r a) (x a)) := by
  unfold RowTest
  apply Definable.someP em
  exact (u.moreP.slice v.moreP (Letter.latest _)).and (g (Letter.latest _))

theorem linkDef (g : A.Visible) (u : Letter C r) (v : Named C x) (w : Named C y) :
    Definable C (fun a => A.Link (r a) (x a) (y a)) := by
  unfold Link
  apply Definable.someP em
  apply Definable.someP em
  apply Definable.someP em
  have i := (Letter.latest C).moreP.moreP
  have j := (Letter.latest C.moreP).moreP
  have k := Letter.latest C.moreP.moreP
  have s := u.moreP.moreP.moreP
  have f := v.moreP.moreP.moreP
  have l := w.moreP.moreP.moreP
  exact (s.slice f i).and ((s.slice l j).and
    ((s.slice (f.pair l) k).and (g.joined i j k)))

theorem goodDef (g : A.Visible) (u : Letter C d) (v : Letter C r) :
    Definable C (fun a => A.Good (d a) (r a)) := by
  unfold Good
  apply Definable.and
  · apply Definable.allN
    exact (u.moreN.read (Named.latest _)).imp
      (rowDef em g.valid v.moreN (Named.latest _))
  apply Definable.and
  · exact (u.read (.given _)).imp (rowDef em g.beginAt v (.given _))
  apply Definable.allN
  apply Definable.allN
  have l := (Named.latest C).moreN
  have k := Named.latest C.moreN
  have m := u.moreN.moreN
  exact (m.read (l.pair k)).imp ((m.read l).and ((m.read k).and
    (linkDef em g v.moreN.moreN l k)))

def AgreesAt (A : Atlas B W) (r t : Sign) (x : Word) :=
  ∃ i j, Slice r x i ∧ Slice t x j ∧ A.matchName i j

theorem agreeDef (g : A.Visible) (u : Letter C r) (v : Letter C t) (w : Named C x) :
    Definable C (fun a => A.AgreesAt (r a) (t a) (x a)) := by
  unfold AgreesAt
  apply Definable.someP em
  apply Definable.someP em
  have i := (Letter.latest C).moreP
  have j := Letter.latest C.moreP
  have l := w.moreP.moreP
  exact (u.moreP.moreP.slice l i).and
    ((v.moreP.moreP.slice l j).and (g.matchName i j))

def Covered (A : Atlas B W) (x : Word) := ∃ d r, A.Good d r ∧ Has d x

theorem coveredDef (g : A.Visible) : FormulaOn A.Covered := by
  unfold FormulaOn Covered
  apply Definable.someP em
  apply Definable.someP em
  have u := (Letter.latest plain.moreN).moreP
  exact (goodDef em g u (Letter.latest _)).and (u.read (Named.latest plain).moreP.moreP)

end Atlas

end Henkin

end ReasonProblem.Diagrams.Reflection
