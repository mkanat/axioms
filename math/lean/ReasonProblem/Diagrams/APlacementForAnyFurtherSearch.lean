import ReasonProblem.Diagrams.PreparingTheRequiredAddresses

/-! Compute one placement from a file and a label bound.
Further trials protected by the challenge theorem give exactly the same
placement. It realizes all recorded comparisons up to the bound. -/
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

def point (F : Axis s) (b : Sign) (n : Count) :=
  Calculated.assigned F n (bits b n)

def system (F : Axis s) (b : Sign) (n : Count) :=
  reading s (put F (point F b n))

theorem lawful (F : Axis s) (b : Sign) (n : Count) :
    Allowed (point F b n) ∧ Lawful s (system F b n) :=
  let p := Calculated.placement F (follows b n)
  ⟨p,lawfulAt F p⟩

theorem agrees (F : Axis s) {r : Row}
    (h : Before (provisional b) r n) (m : Calculated.bound a ≤ₙ n) :
    recordedAt (answers F r) a ↔ recordedAt (system F b n) a :=
  Calculated.record F ((follows b n).share h) m

theorem samePoint (F : Axis s) (h : Before (provisional b) (provisional c) n) :
    point F b n = point F c n := by
  apply congrArg (Calculated.assigned F n)
  apply Selection.exact_answers
  intro i
  apply same_answer
  apply (listedBits b n i).trans
  apply Iff.trans _ (listedBits c n i).symm
  have k (v : i <ₙ n) := h (Calculated.writing i) (by rw [Calculated.atWriting]; exact v)
  exact ⟨fun v => ⟨v.1,(k v.1).mp v.2⟩,fun v => ⟨v.1,(k v.1).mpr v.2⟩⟩

theorem protectedPoint (F : Axis s) (n : Count) {H : Sign → Sign}
    (g : ∀ b, Grows b (H b)) (b : Sign) :
    let d := prepare n H b
    Grows b d ∧ Allowed (point F d n) ∧ Lawful s (system F d n) ∧
      ∀ u, Grows d u → Grows u (H d) → point F d n = point F u n ∧
        ∀ a, Calculated.bound a ≤ₙ n →
          (recordedAt (answers F (provisional u)) a ↔ recordedAt (system F d n) a) :=
  let ⟨l,k⟩ := prepared n g b
  ⟨l,(lawful F _ n).1,(lawful F _ n).2,fun u v w =>
    ⟨samePoint F (k u v w),fun _ m => agrees F (k u v w) m⟩⟩

end Interval.Possibility.Approximate

end ReasonProblem.Diagrams.Reflection
