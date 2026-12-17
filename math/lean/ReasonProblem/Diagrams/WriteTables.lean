import ReasonProblem.Diagrams.TableComparison

/-! Store a formula in a table of pairs. Combining two tables and putting the
same row everywhere are special cases. These constructions use only
comprehension for fixed formulas. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

def BinaryFormula (P : Word → Word → Prop) :=
  ∀ {C : Scope} {x y : C.X → Word}, Named C x → Named C y →
    Definable C (fun u => P (x u) (y u))

def writePairs (P : Word → Word → Prop) (z : Word) :=
  ∃ x y, Eqv z (.pair x y) ∧ P x y

variable (em : Space.ClassicalCases)
include em

theorem pairFormula {P : Word → Word → Prop} (h : BinaryFormula P) :
    FormulaOn (writePairs P) := by
  unfold FormulaOn writePairs
  apply Definable.someN em
  apply Definable.someN em
  have z := (Named.latest plain).moreN.moreN
  have x := (Named.latest plain.moreN).moreN
  have y := Named.latest plain.moreN.moreN
  exact (z.eq (x.pair y)).and (h x y)

theorem tableFor {P : Word → Word → Prop} (h : BinaryFormula P)
    (k : ∀ {x y a b}, Eqv x a → Eqv y b → P x y → P a b) :
    ∃ r, ∀ x y, Has r (.pair x y) ↔ P x y := by
  obtain ⟨r,t⟩ := (pairFormula em h).realizes em
  refine ⟨r,fun x y => (t _).trans ⟨?_,fun p => ⟨x,y,.self _,p⟩⟩⟩
  rintro ⟨a,b,e,p⟩
  exact k e.parts.1.symm e.parts.2.symm p

theorem constantRows (i : Sign) : ∃ r, ∀ x, Slice r x i := by
  obtain ⟨r,k⟩ := tableFor em (P := fun _ y => Has i y)
    (fun _ t => (Letter.given _).read t) (fun _ e g => (e.respects i).mp g)
  exact ⟨r,fun x y => (k x y).symm⟩

def Select (d r t : Sign) (x y : Word) :=
  (Has d x ∧ Has r (.pair x y)) ∨ (¬Has d x ∧ Has t (.pair x y))

theorem selector (d r t : Sign) : BinaryFormula (Select d r t) :=
  fun x y => Definable.or em
    (((Letter.given d).read x).and ((Letter.given r).read (x.pair y)))
    (((Letter.given d).read x).not.and ((Letter.given t).read (x.pair y)))

theorem switch (d r t : Sign) :
    ∃ v, (∀ x, Has d x → SameRow v x r x) ∧ (∀ x, ¬Has d x → SameRow v x t x) := by
  have e : ∀ {x y a b}, Eqv x a → Eqv y b → Select d r t x y → Select d r t a b := by
    rintro x y a b f g (⟨k,w⟩|⟨k,w⟩)
    · exact .inl ⟨(f.respects d).mp k,((f.pair g).respects r).mp w⟩
    exact .inr ⟨fun m => k ((f.respects d).mpr m),((f.pair g).respects t).mp w⟩
  obtain ⟨v,k⟩ := tableFor em (selector em d r t) e
  refine ⟨v,fun x h y => (k x y).trans ?_,fun x h y => (k x y).trans ?_⟩
  · exact ⟨fun u => u.elim And.right (fun w => (w.1 h).elim),fun w => .inl ⟨h,w⟩⟩
  exact ⟨fun u => u.elim (fun w => (h w.1).elim) And.right,fun w => .inr ⟨h,w⟩⟩

theorem singleton (x : Word) : ∃ d, ∀ y, Has d y ↔ Eqv y x :=
  FormulaOn.realizes (R := fun y => Eqv y x) em ((Named.latest _).eq (.given _))

theorem unionDomain (d e : Sign) : ∃ m, ∀ x, Has m x ↔ Has d x ∨ Has e x :=
  FormulaOn.realizes (R := fun x => Has d x ∨ Has e x) em
    (Definable.or em ((Letter.given d).read (Named.latest _))
      ((Letter.given e).read (Named.latest _)))

theorem insert (d r i : Sign) (x : Word) (h : ¬Has d x) :
    ∃ e t, (∀ y, Has e y ↔ Has d y ∨ Eqv y x) ∧ Slice t x i ∧
      ∀ y, Has d y → SameRow r y t y := by
  obtain ⟨u,k⟩ := singleton em x
  obtain ⟨v,w⟩ := constantRows em i
  obtain ⟨e,s⟩ := unionDomain em d u
  obtain ⟨t,l,f⟩ := switch em d r v
  exact ⟨e,t,fun y => (s y).trans (or_congr Iff.rfl (k y)),(f x h).symm.moves (w x),
    fun y g => (l y g).symm⟩

end Henkin

end ReasonProblem.Diagrams.Reflection
