import ReasonProblem.Diagrams.APlacementFromFiniteBits

/-! The same finite selection works for every comparison in a given
record, including ties and negative answers. No tail bits are required. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

namespace Calculated
open Quantity CollectionOrderSyntax

variable {s : Sign} {F : Axis s} {r q : Row} {n k : Count} {a : Record}

def bound : Record → Count
  | .blank => zero
  | .decide p x y _ t => plus (byThen p x y) (bound t)

theorem record (F : Axis s) (h : Follows r n k) (m : bound a ≤ₙ n) :
    recordedAt (answers F r) a ↔ recordedAt (reading s (put F (assigned F n k))) a := by
  induction a with
  | blank => exact Iff.rfl
  | decide p x y b t ih =>
    have i := (le_sum (byThen p x y) (bound t)).chain m
    obtain ⟨_,u,v⟩ := agrees F h i
    refine and_congr ?_ (ih ((le_sum_right _ _).chain m))
    cases b with
    | left => exact and_congr u (not_congr v)
    | right => exact and_congr v (not_congr u)
    | tie => exact and_congr u v

theorem Follows.share (h : Follows r n k) (t : Before r q n) : Follows q n k :=
  fun i e => (show Selection.member i k = true ↔ r (writing i) from h i e).trans
    (t _ (by rw [atWriting]; exact e))

theorem sameRecord (F : Axis s) (g : Splits r) (h : Before r q (bound a)) :
    recordedAt (answers F r) a ↔ recordedAt (answers F q) a := by
  obtain ⟨_,e⟩ := finite g (bound a)
  exact (record F e (le_self _)).trans (record F (e.share h) (le_self _)).symm

theorem finiteVersion (g : Splits r) (h : recordedAt (answers F r) a) :
    ∃ k, Follows r (bound a) k ∧ Extends s (reading s (put F (assigned F (bound a) k))) a := by
  obtain ⟨k,e⟩ := finite g (bound a)
  exact ⟨k,e,lawfulAt _ (placement _ e),(record F e (le_self _)).mp h⟩

end Calculated

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
