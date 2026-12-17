import ReasonProblem.Diagrams.PreservingAnInitialSegment

/-! At equality and membership addresses the initial bits already
agree with the modified model, so retaining them cannot change the new
model. No such assertion is made for arbitrary sentences. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility.Modification
open Sign Space Line Formation CollectionRatioSyntax
open Quantity CollectionOrderSyntax Target Target.Rearrangement Henkin SetProof

variable {s : Sign} {F : Axis s} {A B : OnSigns} {n : Count} {a : Record}

variable {r : Row}

theorem short {i j : Sign} (e : (Approximation.code (.member i j) id).label <ₙ n) :
    j.label <ₙ n := by
  have u := (Selection.key_right (fork i j).label (Ink.more tip).label).then_le e.le
  exact (Selection.key_right j.label i.label).then_le u.le

theorem joinBit {u : Sign} {T : Prop} (g : Splits r) (k : Splits B.bits)
    (l : u.label <ₙ n → (Consult F (answers F r) u ↔ T)) (t : B.bits u ↔ T) :
    Consult F (answers F (splice n r B.bits)) u ↔ T := by
  apply (reads F (spliceCases g k n) u).trans
  rcases split_order u.label n with h|h
  · exact (retained n r B.bits u h).symm.trans ((reads F g _).symm.trans (l h))
  exact (replaced h _ _).trans t

theorem joinModel (g : Splits r) (k : Splits B.bits)
    (v : Matches (decoded F (answers F r)) B n) :
    (decoded F (answers F (splice n r B.bits))).Agrees B :=
  ⟨fun i j => joinBit g k (fun _ => v.1 i j) (B.atCode (.equal i j)),
    fun i j => joinBit g k (fun e => v.2 j (short e) i) (B.atCode (.member i j))⟩

theorem agreed (v : A.Agrees B) (k : Fault B.view) : Fault A.view := by
  obtain ⟨d,s,u,j,l,w⟩ := k
  exact ⟨v.equality d,fun p t => (v.atFormula p Empty.elim).mpr (s p t),
    fun t => u ((v.atFormula _ Empty.elim).mp t),j,
    fun i => (v.2 _ _).trans ((l i).trans (v.1 _ _).symm),
    fun i => (v.2 _ _).trans ((w i).trans (v.1 _ _).symm)⟩

end Interval.Possibility.Modification

end ReasonProblem.Diagrams.Reflection
