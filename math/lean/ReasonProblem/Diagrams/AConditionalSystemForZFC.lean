import ReasonProblem.Diagrams.AllFormulasOnOneSystem

/-! Under cases about finite proofs, consistency is both necessary and
sufficient for a particular comparison system to give a model and all its
truth values. Necessity alone needs no case assumption. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

open Henkin SetProof SetProof.Completion

open Check

variable {s : Sign} {F : Axis s} {a : Row}

def fixedModel : OnSigns := ⟨singleModel.eq,singleModel.mem⟩

def proposed (F : Axis s) := answers F fixedModel.bits

theorem required (m : (decoded F a).Model) : Consistent :=
  SetProof.Splits.allConsistent m.1 m.2

theorem bitsSplit (g : ProofCases) (c : Consistent) : Splits fixedModel.bits :=
  fun u => Specific.truthCases g (safe.mp c) (uncode id u) id

theorem byConsistency (F : Axis s) (g : ProofCases) (c : Consistent) : Realizes F (proposed F) :=
  realizes F (bitsSplit g c) ⟨Completion.equality,Specific.fromConsistency g c⟩

theorem fixed (F : Axis s) (g : ProofCases) :
    Consistent ↔ Realizes F (proposed F) :=
  ⟨byConsistency F g,fun h => required h.2.2.1⟩

theorem exactCondition (F : Axis s) (g : ProofCases) :
    Consistent ↔ ∃ a, Realizes F a :=
  ⟨fun h => ⟨_,byConsistency F g h⟩,fun ⟨_,h⟩ => required h.2.2.1⟩

theorem exactAtoms (F : Axis s) (g : ProofCases) :
    Consistent ↔ ∃ a, Lawful s a ∧ (decoded F a).Model :=
  ⟨fun h => ⟨_,(byConsistency F g h).1,(byConsistency F g h).2.2.1⟩,fun ⟨_,_,m⟩ => required m⟩

theorem eachLaw {p : Formula Empty} (F : Axis s) (g : ProofCases) (c : Consistent) (k : ZFC p) :
    Tree.Gives (proposed F) true (Reader F (address p Empty.elim)) :=
  have h := byConsistency F g c
  (h.2.2.2 p Empty.elim).mpr (h.2.2.1.2 p k)

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
