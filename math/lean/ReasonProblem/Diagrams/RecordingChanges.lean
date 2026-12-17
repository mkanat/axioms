import ReasonProblem.Diagrams.WrittenChanges

/-! The tests for a partial record, an attained state and equality of all
possible readings at a given input are formulas of the original two-sorted
language. -/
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

variable (P : Policy) (em : ClassicalCases) {C : Scope} {d r i : C.X → Sign} {x : C.X → Word}

include em

theorem goodDef (u : Letter C d) (v : Letter C r) :
    Definable C (fun w => P.Good (d w) (r w)) := by
  unfold Good
  apply Definable.and
  · apply Definable.allN
    apply Definable.imp (u.moreN.read (Named.latest _))
    apply Definable.someP em
    have j := Letter.latest C.moreN
    exact (v.moreN.moreP.slice (Named.latest C).moreP j).and (P.validDef j)
  apply Definable.and
  · exact (u.read (.given _)).imp (v.slice (.given _) (.given _))
  apply Definable.allN
  apply Definable.allN
  have a := (Named.latest C).moreN
  have b := Named.latest C.moreN
  apply Definable.imp (u.moreN.moreN.read (a.pair b))
  apply Definable.and (u.moreN.moreN.read b)
  apply Definable.someP em
  apply Definable.someP em
  have j := (Letter.latest C.moreN.moreN).moreP
  have k := Letter.latest C.moreN.moreN.moreP
  have z := v.moreN.moreN.moreP.moreP
  exact (z.slice b.moreP.moreP j).and
    ((z.slice (a.pair b).moreP.moreP k).and (P.stepDef a.moreP.moreP j k))

theorem reachedDef (a : Named C x) (b : Letter C i) :
    Definable C (fun w => P.Reached (x w) (i w)) := by
  unfold Reached
  apply Definable.someP em
  apply Definable.someP em
  have u := (Letter.latest C).moreP
  have v := Letter.latest C.moreP
  exact (P.goodDef em u v).and ((u.read a.moreP.moreP).and (v.slice a.moreP.moreP b.moreP.moreP))

theorem coversDef : FormulaOn P.Covers := by
  unfold FormulaOn Covers
  apply Definable.someP em
  exact P.reachedDef em (Named.latest _).moreP (.latest _)

def Unique (x : Word) := ∀ i j, P.Reached x i → P.Reached x j → Agree i j

theorem uniqueDef : FormulaOn P.Unique := by
  unfold FormulaOn Unique
  apply Definable.allP
  apply Definable.allP
  have l := (Named.latest plain).moreP.moreP
  have i := (Letter.latest plain.moreN).moreP
  have j := Letter.latest plain.moreN.moreP
  exact (P.reachedDef em l i).imp ((P.reachedDef em l j).imp (i.agrees j))

def Mark (x y : Word) := ∃ i, P.Reached x i ∧ Has i y

theorem markDef : BinaryFormula P.Mark := by
  intro C x y a b
  unfold Mark
  apply Definable.someP em
  exact (P.reachedDef em a.moreP (Letter.latest _)).and ((Letter.latest _).read b.moreP)

end Policy

end Change

end ReasonProblem.Diagrams.Reflection
