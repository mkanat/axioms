import ReasonProblem.Diagrams.EveryInput

/-! One closed predicate missing the specified mark in any definable
interpretation would give a closed predicate missing the same mark in the term
model. This rules out such interpretations, including ones with nonunique
names. -/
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

def Pulled (A : Atlas B W) (x : Word) :=
  ∃ d r, A.Good d r ∧ Has d x ∧ RowTest A.marked r x

variable (em : Space.ClassicalCases) (g : A.Visible)
include em g

theorem pulledDef : FormulaOn A.Pulled := by
  unfold FormulaOn Pulled
  apply Definable.someP em
  apply Definable.someP em
  have p := (Letter.latest plain.moreN).moreP
  have q := Letter.latest plain.moreN.moreP
  have u := (Named.latest plain).moreP.moreP
  exact (goodDef em g p q).and ((p.read u).and (rowDef em g.marked q u))

theorem pulled_iff {x : Word} {a : H} (k : A.Rel x a) : A.Pulled x ↔ W a := by
  constructor
  · rintro ⟨d,r,l,h,i,s,b,n,w⟩
    have t : A.Rel x b := ⟨d,r,l,h,i,s,n⟩
    exact (A.hit (t.unique em g k)).mp w
  intro w
  obtain ⟨d,r,l,h,i,s,n⟩ := k
  exact ⟨d,r,l,h,i,s,a,n,w⟩

theorem trace : ∃ i, (copy em g).Trace (Has i) W := by
  obtain ⟨i,f⟩ := (pulledDef em g).realizes em
  exact ⟨i,fun x _ p => (f x).trans (pulled_iff em g p)⟩

theorem force (k : Closed B Raw.calculus W) : W (B.read (atSelf Raw.calculus)) := by
  obtain ⟨i,t⟩ := trace em g
  have h : Closed alphabet Raw.calculus (Has i) := (copy em g).pulls t _ _ _ (fun i => i.elim) k
  exact (t _ _ ((copy em g).literal _)).mp (modelMark em i h)

theorem obstruction (k : Closed B Raw.calculus W) (m : ¬W (B.read (atSelf Raw.calculus))) :
    False := m (force em g k)

end Atlas

end Henkin

end ReasonProblem.Diagrams.Reflection
