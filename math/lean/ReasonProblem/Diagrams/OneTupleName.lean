import ReasonProblem.Diagrams.TaggingTuples

/-! Comprehension supplies a predicate letter for a given finite tuple.
Agreement at its tags recovers the components up to equality of writings and
agreement of predicates. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

variable {I J : Type} {s : Block I} {t : Block J} {r u : Sign} {x y : Values I J}

theorem Bits.sign (s : Block I) (t : Block J) (x : Values I J) (i : I) (z : Word) :
    Bits s t x (.pair (.lit (s.nTag i)) z) ↔ Eqv (x.n i) z := by
  refine ⟨?_,fun e => .inl ⟨i,(Eqv.self _).pair e.symm⟩⟩
  rintro (⟨j,k⟩|⟨j,_,k,_⟩)
  · cases s.nTagInj (literalExact.mp k.parts.1)
    exact k.parts.2.symm
  exact (s.disjoint t i j (literalExact.mp k.parts.1)).elim

theorem Bits.row (s : Block I) (t : Block J) (x : Values I J) (j : J) (z : Word) :
    Bits s t x (.pair (.lit (t.pTag j)) z) ↔ Has (x.p j) z := by
  refine ⟨?_,fun h => .inr ⟨j,z,.self _,h⟩⟩
  rintro (⟨i,k⟩|⟨i,w,k,h⟩)
  · exact (s.disjoint t i j (literalExact.mp k.parts.1).symm).elim
  cases t.pTagInj (literalExact.mp k.parts.1)
  exact (k.parts.2.respects _).mpr h

theorem Bits.formula (em : Space.ClassicalCases) (s : Block I) (t : Block J)
    (x : Values I J) : FormulaOn (Bits s t x) := by
  unfold FormulaOn Bits
  apply Definable.or em
  · apply s.someAt em
    intro i
    exact (Named.latest _).eq (.given _)
  apply t.someAt em
  intro j
  apply Definable.someN em
  have f := (Named.latest plain).moreN
  have g := Named.latest plain.moreN
  exact (f.eq ((Named.given _).pair g)).and ((Letter.given _).read g)

theorem Codes.exists (em : Space.ClassicalCases) (s : Block I) (t : Block J)
    (x : Values I J) : ∃ i, Codes s t i x := by
  obtain ⟨i,h⟩ := (Bits.formula em s t x).realizes em
  exact ⟨i,fun k z => (h _).trans (Bits.sign s t x k z),
    fun k z => (h _).trans (Bits.row s t x k z)⟩

theorem Codes.change (k : Codes s t r x) (e : Agree r u) : Codes s t u x :=
  ⟨fun i z => (e _).symm.trans (k.1 i z),fun i z => (e _).symm.trans (k.2 i z)⟩

theorem Codes.respects (k : Codes s t r x) (f : Fits x y) : Codes s t r y :=
  ⟨fun i z => (k.1 i z).trans ⟨(f.1 i).symm.trans,(f.1 i).trans⟩,
    fun i z => (k.2 i z).trans (f.2 i z)⟩

theorem Codes.same (h : Codes s t r x) (k : Codes s t r y) : Fits x y :=
  ⟨fun i => (h.1 i _).mp ((k.1 i _).mpr (.self _)),
    fun i z => (h.2 i z).symm.trans (k.2 i z)⟩

end Henkin

end ReasonProblem.Diagrams.Reflection
