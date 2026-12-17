import ReasonProblem.Diagrams.APlacementForAnyFurtherSearch

/-! Under the two precise conditions, the finitely computed
placements eventually reproduce all records from the joint system for
truth and proof existence. A single file suffices for every record up to
any prescribed bound. -/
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

open Check

def finalBits := together fixedModel.bits

theorem settleAll (p : ProofCases) (l : Sign) :
    ∃ d, ∀ b, Grows d b → ∀ u, Listed l u → (provisional b u ↔ answerKey u) := by
  induction l with
  | tip => exact ⟨tip,fun _ _ u k => (initially u k).elim⟩
  | fork i s _ ih =>
    obtain ⟨d,h⟩ := ih
    obtain ⟨v,w⟩ := proofIff.mp p i
    obtain ⟨t,k⟩ := w
    have y : (plan i).Settles v := ⟨t,k⟩
    obtain ⟨l,r⟩ := Grows.both d t
    refine ⟨Patterns.join d t,fun b e u m => ?_⟩
    rcases Patterns.listed.mp m with rfl|f
    · unfold answerKey
      have a := k b (r.trans e)
      exact ⟨fun x => (a.symm.trans x) ▸ y,fun x => a.trans (y.unique x)⟩
    exact h b (l.trans e) _ f

theorem answerPrefix (p : ProofCases) (n : Count) :
    ∃ d, ∀ b, Grows d b → Before (provisional b) answerKey n :=
  let ⟨d,h⟩ := settleAll p (requests n)
  ⟨d,fun b l u v => h b l u (((addresses n).2 u).mpr v)⟩

theorem settledPrefix (p : ProofCases) (g : Consistent) (n : Count) :
    ∃ d, ∀ b, Grows d b → Before (provisional b) finalBits n :=
  let ⟨d,h⟩ := answerPrefix p n
  ⟨d,fun b l u v => (h b l u v).trans (atEveryBit p g u)⟩

theorem settledRecords (F : Axis s) (p : ProofCases) (g : Consistent) (n : Count) :
    ∃ d, ∀ b, Grows d b →
      point F d n = point F b n ∧ Lawful s (system F b n) ∧
        ∀ a, Calculated.bound a ≤ₙ n →
          (recordedAt (combinedSystem F) a ↔ recordedAt (system F b n) a) := by
  obtain ⟨d,h⟩ := settledPrefix p g n
  exact ⟨d,fun b k => ⟨samePoint F (fun i t =>
    (h d (.refl d) i t).trans (h b k i t).symm),
    (lawful F b n).2,fun _ l => agrees F (h b k) l⟩⟩

theorem eventualRecord (p : ProofCases) (g : Consistent)
    (h : recordedAt (combinedSystem F) a) :
    ∃ d, ∀ b, Grows d b → Extends s (system F b (Calculated.bound a)) a :=
  let ⟨d,w⟩ := settledRecords F p g (Calculated.bound a)
  ⟨d,fun b v => ⟨(w b v).2.1,((w b v).2.2 _ (le_self _)).mp h⟩⟩

end Interval.Possibility.Approximate

end ReasonProblem.Diagrams.Reflection
