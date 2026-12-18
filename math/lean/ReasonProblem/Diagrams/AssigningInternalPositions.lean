import ReasonProblem.Diagrams.NumberingAnInternalStock

/-! A position is recorded using any names for the two numbers of its ratio. One
table represents each expressible relation between descriptions and ratios. -/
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
open Grammar Labels Fraction
namespace Positions

variable [Cases] {s i j x y z : Word} {f r : Sign} {a b c d : Fraction}

def Records (r : Sign) (x : Word) (a : Fraction) :=
  ∃ m n, a.num.atTerm m ∧ a.den.atTerm n ∧ Entry r x (.pair m n)

def Relation (P : Word → Fraction → Prop) :=
  ∀ ⦃C : Scope⦄ {w : C.X → Word} {p : C.X → Fraction}, Named C w → Measured C p →
    Definable C (fun u => P (w u) (p u))

theorem recorded {C : Scope} {i : C.X → Sign} {w : C.X → Word} {p : C.X → Fraction}
    (l : Letter C i) (v : Named C w) (m : Measured C p) :
    Definable C (fun u => Records (i u) (w u) (p u)) := by
  unfold Records
  apply Definable.someN Cases.em
  apply Definable.someN Cases.em
  have x := (Named.latest C).moreN
  have y := Named.latest C.moreN
  exact (m.top.moreN.moreN.atWord x).and ((m.base.moreN.moreN.atWord y).and
    (entryName l.moreN.moreN v.moreN.moreN (x.pair y)))

theorem table {P : Word → Fraction → Prop} (h : Relation P) :
    ∃ r, ∀ x a, Records r x a ↔ P x a := by
  let q := fun x m n => ∃ a : Fraction, a.num.atTerm m ∧ a.den.atTerm n ∧ P x a
  have t : Triple q := by
    intro C x m n l u v
    unfold q
    apply MeasureTest.some
    intro D f p g
    exact (g.top.atWord (f.term u)).and ((g.base.atWord (f.term v)).and (h (f.term l) g))
  obtain ⟨r,k⟩ := t.table
  refine ⟨r,fun x a => ⟨?_,?_⟩⟩
  · rintro ⟨m,n,u,v,w⟩
    obtain ⟨b,l,p,g⟩ := (k _ _ _).mp w
    have e : MeasureTest plain (fun _ => P x) := fun ⦃_⦄ _ _ j => h (.given x) j
    exact (e.sameNames () b a (Size.sameOf l u) (Size.sameOf p v)).mp g
  intro g
  obtain ⟨m,u⟩ := a.num.repr
  obtain ⟨n,v⟩ := a.den.repr
  exact ⟨m,n,u,v,(k _ _ _).mpr ⟨a,u,v,g⟩⟩

end Positions
end

/-! Use a number at a reference and a midpoint at a bracket. The graph is the least
internal relation closed under these two rules. -/
section
open Space (point bracket)
open Grammar Labels Fraction
namespace Positions

variable [Cases] {s i j x y z : Word} {f r : Sign} {a b c d : Fraction}

def Ready (f : Sign) (p : Word → Fraction → Prop) :=
  (∀ i n, Number n → Entry f i n → p (point i) (whole (value n))) ∧
  (∀ x y a b, p x a → p y b → p (bracket x y) (mid a b))

def At (f : Sign) (x : Word) (a : Fraction) :=
  ∀ r, Ready f (Records r) → Records r x a

theorem ready (f : Sign) : Ready f (At f) :=
  ⟨fun i n v h _ k => k.1 i n v h,fun x y a b l m r k => k.2 x y a b (l r k) (m r k)⟩

theorem minimal {p : Word → Fraction → Prop} (d : Relation p) (k : Ready f p)
    (h : At f x a) : p x a := by
  obtain ⟨r,t⟩ := table d
  apply (t _ _).mp
  exact h r ⟨fun i n v l => (t _ _).mpr (k.1 i n v l),fun x y a b l m =>
    (t _ _).mpr (k.2 x y a b ((t _ _).mp l) ((t _ _).mp m))⟩

theorem canPlace (f : Sign) : Relation (At f) := by
  intro C w p l v
  unfold At Ready
  apply Definable.allP
  have t := Letter.latest C
  apply Definable.imp _ (recorded t l.moreP v.moreP)
  have x := (Named.latest C.moreP).moreN
  have y := Named.latest C.moreP.moreN
  have r := t.moreN.moreN
  apply Definable.and
  · apply Definable.allN
    apply Definable.allN
    exact (numberName y).imp ((entryName (.given f) x y).imp
      (recorded r (pointName x) (.ofNumber (namedValue y))))
  apply Definable.allN
  apply Definable.allN
  apply MeasureTest.all
  intro D g a u
  apply MeasureTest.all
  intro E h b q
  let e := g.thenGo h
  exact (recorded (e.letter r) (e.term x) (u.shift h)).imp
    ((recorded (e.letter r) (e.term y) q).imp
      (recorded (e.letter r) (e.term (bracketName x y)) ((u.shift h).mid q)))

end Positions
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
