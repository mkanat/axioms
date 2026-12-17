import ReasonProblem.Diagrams.AChallengeAlongTheSequence

/-! One lawful finite placement agrees with
the entire specified range of trials on all the bounded records.
Neither consistency nor cases for proof existence enter the theorem. -/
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

variable {k m : Count} {p x y : Sign} {f : Count → Count}

def sample (F : Axis s) (k : Count) (f : Count → Count) :=
  system F (chosenFile k f) k

theorem boundedRecord (F : Axis s) (l : startStep k f ≤ₙ m)
    (t : m ≤ₙ plus (startStep k f) (f (startStep k f))) (h : Calculated.bound a ≤ₙ k) :
    recordedAt (trial F m) a ↔ recordedAt (sample F k f) a :=
  let g := range k f
  (Calculated.record F (follows _ _) (h.chain (g.1.chain l))).symm.trans (agrees F (g.2 m l t) h)

theorem boundedWeak (F : Axis s) (l : startStep k f ≤ₙ m)
    (t : m ≤ₙ plus (startStep k f) (f (startStep k f))) (h : Calculated.byThen p x y ≤ₙ k) :
    Weak (trial F m) p x y ↔ Weak (sample F k f) p x y :=
  let g := range k f
  let v := (follows _ k).share (g.2 m l t)
  (Calculated.agrees F (follows _ _) (h.chain (g.1.chain l))).2.1.symm.trans
    (Calculated.agrees F v h).2.1

theorem challenge (F : Axis s) (k : Count) (f : Count → Count) :
    let n := startStep k f
    k ≤ₙ n ∧ Lawful s (sample F k f) ∧
      ∀ m, n ≤ₙ m → m ≤ₙ plus n (f n) →
        (∀ a, Calculated.bound a ≤ₙ k →
          (recordedAt (trial F m) a ↔ recordedAt (sample F k f) a)) ∧
        (∀ p x y, Calculated.byThen p x y ≤ₙ k →
          (Weak (trial F m) p x y ↔ Weak (sample F k f) p x y)) :=
  ⟨(range k f).1,(lawful F _ _).2,fun _ l t =>
    ⟨fun _ => boundedRecord F l t,fun _ _ _ => boundedWeak F l t⟩⟩

end Interval.Possibility.Approximate

end ReasonProblem.Diagrams.Reflection
