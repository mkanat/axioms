import ReasonProblem.Diagrams.ExtendingRecords

/-! For a determinate policy, the union of the justified answers gives one
table for every instruction list. This records the entire evolution in one
predicate without selecting any witnesses simultaneously. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Change
open Sign Space

open Henkin

namespace Policy

variable {P : Policy} {i j d r t : Sign} {x y : Word}

theorem unique (em : ClassicalCases) (f : P.Determined) : ∀ x, P.Unique x := by
  apply (P.uniqueDef em).induction em
  · rintro i j ⟨_,_,g,m,l⟩ ⟨_,_,h,n,k⟩
    exact (l.same (g.2.1 m)).trans ((h.2.1 n).same k)
  intro a x _ h i j u v
  obtain ⟨l,b,k⟩ := u.preceded
  obtain ⟨r,c,g⟩ := v.preceded
  exact f a l i j b.valid u.valid v.valid k
    (P.transport (.self _) (h r l c b) (.self _) g)

theorem Reached.recorded (m : P.Reached x i) (u : P.Unique x)
    (k : ∀ x y, Has r (.pair x y) ↔ P.Mark x y) : Slice r x i := by
  intro z
  refine Iff.trans ?_ (k _ _).symm
  exact ⟨fun h => ⟨_,m,h⟩,fun ⟨_,b,h⟩ => (u _ _ b m _).mp h⟩

theorem history (em : ClassicalCases) (h : P.CanContinue) (f : P.Determined) :
    ∃ r, P.Run r ∧ ∀ x i, P.Reached x i → Slice r x i := by
  obtain ⟨r,k⟩ := tableFor em (P.markDef em) (by
    rintro _ _ _ _ g e ⟨i,a,t⟩
    exact ⟨i,a.moves g,(e.respects _).mp t⟩)
  have m : ∀ x i, P.Reached x i → Slice r x i :=
    fun x _ u => u.recorded (unique em f x) k
  refine ⟨r,⟨?_,m _ _ (start em h.1),?_⟩,m⟩
  · intro x
    obtain ⟨i,a⟩ := covers em h x
    exact ⟨i,m _ _ a,a.valid⟩
  intro a x
  obtain ⟨j,b⟩ := covers em h (.pair a x)
  obtain ⟨i,c,l⟩ := b.preceded
  exact ⟨i,j,m _ _ c,m _ _ b,l⟩

theorem Run.entire (em : ClassicalCases) (k : P.Run r) :
    ∃ d, P.Good d r ∧ ∀ x, Has d x := by
  obtain ⟨d,h⟩ := FormulaOn.realizes (R := fun x => Eqv x x) em
    ((Named.latest plain).eq (Named.latest plain))
  have g := fun x => (h x).mpr (.self _)
  exact ⟨d,⟨fun x _ => k.1 x,fun _ => k.2.1,fun a x _ => ⟨g x,k.2.2 a x⟩⟩,g⟩

theorem Run.recovers (em : ClassicalCases) (k : P.Run r) (s : Slice r x i) :
    P.Reached x i :=
  let ⟨d,g,m⟩ := k.entire em
  ⟨d,r,g,m x,s⟩

theorem Run.uniqueAt (em : ClassicalCases) (f : P.Determined) (p : P.Run r) (q : P.Run t)
    (x : Word) : SameRow r x t x := by
  obtain ⟨i,h,_⟩ := p.1 x
  obtain ⟨j,k,_⟩ := q.1 x
  have a := unique em f x i j (p.recovers em h) (q.recovers em k)
  exact fun z => (h z).symm.trans ((a z).trans (k z))

end Policy

end Change

end ReasonProblem.Diagrams.Reflection
