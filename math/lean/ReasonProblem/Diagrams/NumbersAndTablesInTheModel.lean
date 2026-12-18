import ReasonProblem.Diagrams.OnePlacementForTheWholeChallenge

/-! The model of the proof rules may have terms beyond all the literal signs. Count
inside it by the least predicate containing the blank and closed under one fixed
bracket. The case hypothesis is local to the argument about this model. -/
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
class Cases : Prop where
  em : Space.ClassicalCases

def blank : Word := .lit tip
def tick (x : Word) : Word := .pair blank x

def Number (x : Word) :=
  ∀ i, Has i blank → (∀ y, Has i y → Has i (tick y)) → Has i x

variable {C : Scope} {f : C.X → Word} {x y : Word}

theorem tickName (u : Named C f) : Named C (fun v => tick (f v)) :=
  (Named.given blank).pair u

theorem numberName (u : Named C f) : Definable C (fun v => Number (f v)) := by
  unfold Number
  apply Definable.allP
  have b := Letter.latest C
  apply (b.read (.given blank)).imp
  apply Definable.imp _ (b.read u.moreP)
  apply Definable.allN
  exact (b.moreN.read (.latest _)).imp (b.moreN.read (tickName (.latest _)))

theorem start : Number blank := fun _ a _ => a
theorem Number.step (h : Number x) : Number (tick x) := fun i a k => k x (h i a k)
theorem Number.move (h : Number x) (e : Eqv x y) : Number y :=
  fun i a k => (e.respects i).mp (h i a k)

variable [cases : Cases]

theorem everyNumber {P : Word → Prop} (p : FormulaOn P)
    (a : P blank) (k : ∀ x, Number x → P x → P (tick x)) :
    ∀ x, Number x → P x := by
  obtain ⟨i,t⟩ := FormulaOn.realizes (R := fun x => Number x ∧ P x)
    Cases.em ((numberName (.latest _)).and p)
  intro x l
  exact ((t x).mp (l i ((t _).mpr ⟨start,a⟩) fun y h => by
    obtain ⟨v,b⟩ := (t y).mp h
    exact (t _).mpr ⟨v.step,k y v b⟩)).2

theorem decomposition (h : Number x) :
    Eqv x blank ∨ ∃ y, Number y ∧ Eqv x (tick y) := by
  apply everyNumber (P := fun z => Eqv z blank ∨ ∃ y, Number y ∧ Eqv z (tick y)) ?_ ?_ ?_ x h
  · unfold FormulaOn
    apply Definable.or Cases.em ((Named.latest _).eq (.given _))
    apply Definable.someN Cases.em
    exact (numberName (.latest _)).and ((Named.latest _).moreN.eq (tickName (.latest _)))
  · exact .inl (.self _)
  exact fun y l _ => .inr ⟨y,l,.self _⟩
end

/-! Expressible relations on terms have tables in the predicate sort. Equality of
internal terms suffices for substitution. -/
section
def Test (p : Word → Prop) := ∀ {C : Scope} {x : C.X → Word}, Named C x →
  Definable C (fun u => p (x u))

def Link (r : Word → Word → Prop) := ∀ {C : Scope} {x y : C.X → Word},
  Named C x → Named C y → Definable C (fun u => r (x u) (y u))

def Triple (r : Word → Word → Word → Prop) := ∀ {C : Scope} {x y z : C.X → Word},
  Named C x → Named C y → Named C z → Definable C (fun u => r (x u) (y u) (z u))

def Entry (i : Sign) (x y : Word) := Has i (.pair x y)

variable [Cases] {x x' y y' : Word} {p : Word → Prop} {r : Word → Word → Prop}

theorem Test.row (h : Test p) : ∃ i, ∀ x, Has i x ↔ p x :=
  FormulaOn.realizes Cases.em (h (.latest _))

theorem Test.shift (h : Test p) (e : Eqv x y) : p x ↔ p y :=
  let ⟨i,k⟩ := h.row
  (k _).symm.trans ((e.respects i).trans (k _))

theorem Link.shift (h : Link r) (l : Eqv x x') (t : Eqv y y') : r x y ↔ r x' y' :=
  let a : Test (fun u => r u y) := fun n => h n (.given y)
  let b : Test (r x') := fun n => h (.given x') n
  (a.shift l).trans (b.shift t)

theorem Link.table (h : Link r) : ∃ i, ∀ x y, Entry i x y ↔ r x y := by
  let p : Word → Prop := fun z => ∃ x y, Eqv z (.pair x y) ∧ r x y
  have u : Test p := by
    intro C z n
    unfold p
    apply Definable.someN Cases.em
    apply Definable.someN Cases.em
    have x := (Named.latest C).moreN
    have y := Named.latest C.moreN
    exact (n.moreN.moreN.eq (x.pair y)).and (h x y)
  obtain ⟨i,k⟩ := u.row
  refine ⟨i,fun x y => (k _).trans ⟨?_,fun m => ⟨x,y,.self _,m⟩⟩⟩
  rintro ⟨a,b,e,g⟩
  exact (h.shift e.parts.1 e.parts.2).mpr g
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
