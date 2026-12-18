import ReasonProblem.Diagrams.AllStocksTogether

/-! State the empty start, availability of a fresh label and exact effect of putting
any label at the head. The old stock can itself supply the fresh label. -/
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
namespace Reading
open Space Answers
open FiniteProof (replace)
open Reflection.Change.Specification (upAt existsRow)
variable {N V : Type} (ρ : N → Word) (δ : V → Sign)

def noLabels : Sentence Empty Empty :=
  .allN (Space.neg (now (.lit tip) newVar))

def canCreate : Sentence Empty Empty :=
  .allN (someN (Space.neg (now (up newVar) newVar)))

def headAndTail : Sentence Empty Empty :=
  .allN (.allN (.allN
    (let s := up2 newVar
     let i := up newVar
     agree (now (.pair i s) newVar) (either (.eq i newVar) (now s newVar)))))

theorem emptyStart [Cases] : Means noLabels Empty.elim Empty.elim := by
  intro i h
  exact Grammar.initially i ((Grammar.tests _ _ _).mp h)

theorem canAdd [Cases] : Means canCreate Empty.elim Empty.elim := by
  intro s
  apply (someAt _ _ _).mpr
  exact ⟨s,fun h => Index.fresh s ((Grammar.tests _ _ _).mp h)⟩

theorem headAndTailAt [Cases] : Means headAndTail Empty.elim Empty.elim := by
  intro s i j
  apply (agreeAt _ _ _ _).mpr
  constructor
  · intro h k
    have t : Grammar.Listed (.pair i s) j := (Grammar.tests _ _ _).mp h
    apply (Grammar.tests _ _ _).mpr
    exact (Grammar.tailOfList t).resolve_left k
  intro h
  apply (Grammar.tests _ _ _).mpr
  rcases Cases.em (Eqv i j) with l|l
  · exact (Grammar.listName.shift (.self _) l).mp (.here _ _)
  have t : Grammar.Listed s j := (Grammar.tests _ _ _).mp (h l)
  exact t.next i

end Reading
end

/-! Write the universal statement that extending a stock retains every old question.
The common table will then retain its entire answer, including a tie. -/
section
namespace Reading
open Space Answers
open FiniteProof (replace)
open Reflection.Change.Specification (upAt existsRow)
variable {N V : Type} (ρ : N → Word) (δ : V → Sign)

def includes (t s : Pattern N) : Sentence N V :=
  .allN (.imp (now (up s) newVar) (now (up t) newVar))

def persistence : Sentence Empty Empty :=
  .allN (.allN (.imp (includes newVar (up newVar))
    (three newVar fun t p x y => .imp (ask (up4 newVar) p x y) (ask t p x y))))

theorem retains [Cases] : Means persistence Empty.elim Empty.elim := by
  intro s t k p x y w
  have a : Contains t s :=
    fun i l => (Grammar.tests _ _ _).mp (k i ((Grammar.tests _ _ _).mpr l))
  have b : Answers.Ask s p x y := (asked _ _ _ _ _ _).mp w
  apply (asked _ _ _ _ _ _).mpr
  exact b.travel a

theorem preserved [Cases] {s t p x y : Word} {g r v : Sign}
    (k : Contains t s) (l : Selects s g r) (m : Selects t g v) (a : Answers.Ask s p x y) :
    Weak r p x y ↔ Weak v p x y :=
  (l _ _ _).trans (Iff.trans ⟨fun j => ⟨a.travel k,j.2⟩,fun j => ⟨a,j.2⟩⟩ (m _ _ _).symm)

theorem uniform [Cases] : Means common Empty.elim Empty.elim := by
  obtain ⟨g,h⟩ := shared
  apply (existsRow _ _ Cases.em _).mpr
  exact ⟨g,(worksAt _ _ _).mpr h⟩

end Reading
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
