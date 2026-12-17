import ReasonProblem.Diagrams.WhenTwoSystemsAlwaysAgree

/-! Each individual question uses a prescribed
initial part of the bits. Once that part settles, the answers given by
all sufficiently late placements agree with those of the full pattern. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility.Approximate
open Sign Space Line Formation CollectionRatioSyntax
open Quantity CollectionOrderSyntax SetProof Completion Revision

variable {s : Sign} {F : Axis s} {n : Count} {b c d : Sign} {a : Record}

variable {r : Row}

def Converges (r : Row) := ∀ k, Eventually (fun n => Before (provisional (requests n)) r k)

theorem keyConverges (g : ProofCases) : Converges answerKey :=
  fun k => let ⟨d,h⟩ := answerPrefix g k
           (covers d).map fun _ v => h _ v

theorem splitKey (g : ProofCases) : Splits answerKey := by
  intro u
  obtain ⟨v,t⟩ := proofIff.mp g u
  cases v
  · exact .inr fun h => Bool.false_ne_true (t.unique h)
  exact .inl t

theorem settledWeak (F : Axis s) (h : Converges r) (p x y : Sign) :
    Eventually (fun n => Weak (trial F n) p x y ↔ Weak (answers F r) p x y) := by
  let k := Calculated.byThen p x y
  apply ((late F p x y).both (h k)).map
  rintro n ⟨t,l⟩
  have f := follows (requests n) k
  have m := (Calculated.agrees F (p := p) (x := x) (y := y) f (le_self k)).2.1
  have g := (Calculated.agrees F (p := p) (x := x) (y := y) (f.share l) (le_self k)).2.1
  exact t.symm.trans (m.trans g.symm)

theorem matchLimit (F : Axis s) (h : Converges r) : Match (forecast F) (answers F r) :=
  fun p x y => (settledWeak F h p x y).constant

theorem lawfulForecast (F : Axis s) (g : ProofCases) : Lawful s (forecast F) :=
  (matchLimit F (keyConverges g)).swap.laws (allLaws F (splitKey g))

theorem lawfulIff (F : Axis s) : Lawful s (forecast F) ↔ ProofCases :=
  ⟨fun h => fromTotal h.2.1,lawfulForecast F⟩

theorem totalIff (F : Axis s) : Total s (forecast F) ↔ ProofCases :=
  ⟨fromTotal,fun g => (lawfulForecast F g).2.1⟩

end Interval.Possibility.Approximate

end ReasonProblem.Diagrams.Reflection
