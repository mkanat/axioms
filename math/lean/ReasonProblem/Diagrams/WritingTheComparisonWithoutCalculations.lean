import ReasonProblem.Diagrams.TheTwoConditionsOnAnswers

/-! Write the particular mark with brackets
alone. In the first three updates the extra choice of a quarter always
favors the left one. -/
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

def turn (d : Window) := d.advance false true

def landmark (F : Axis s) := (turn (turn (turn (.start F)))).mid

theorem staysLeft {u : Sign} {v : Window} (h : Settles F u (turn v)) :
    after F v u = turn v := by
  have e := Calculated.computed F u.label v false
  rw [Calculated.atLabel] at e
  exact congrArg (v.advance false) (e.mpr h)

theorem zeroTest (F : Axis s) (d : Window) (g : d.Ready F) : Settles F earlierTwo d := by
  change Uniform (fun v => put F v tip) (fun _ => Ratio.none)
    (atSign F.positions d.lo) (atSign F.positions d.hi)
  unfold Uniform put
  dsimp only
  rcases signs_generated.decide tip F.c.val with h|t
  · rw [h,atAssigned,atAssigned]
    exact .inr (.inl ⟨lowAbove.then_le g.low.allowed.1,lowAbove.then_le g.high.allowed.1⟩)
  rw [atOther _ _ t,atOther _ _ t]
  rcases compare (base F tip) Ratio.none with k|k|k
  · exact .inl ⟨k,k⟩
  · exact .inr (.inl ⟨k,k⟩)
  exact .inr (.inr ⟨k,k⟩)

theorem brackets (F : Axis s) : mark F = landmark F := by
  have i : Settles F tip (turn (.start F)) :=
    .inr (.inr ⟨Ratio.same _,Ratio.same _⟩)
  have j : Settles F earlierOne (turn (turn (.start F))) :=
    .inr (.inr ⟨Ratio.same _,Ratio.same _⟩)
  have t := ((Window.beginAt F).advance false true).advance false true
  have k := zeroTest F _ (t.advance false true)
  unfold mark window
  rw [staysLeft i,staysLeft j,staysLeft (v := turn (turn (.start F))) k]
  rfl

open Check

theorem twoReadings (F : Axis s) :
    (∃ a, Lawful s a ∧ Strict a F.A F.C (landmark F)) ∧
    (∃ a, Lawful s a ∧ Strict a F.A (landmark F) F.C) := by
  have g := (((Window.beginAt F).advance false true).advance false true).advance false true
  exact ⟨⟨_,lawfulAt F g.low.allowed,g.reply (b := true) g.low.allowed g.less⟩,
    ⟨_,lawfulAt F g.high.allowed,g.reply (b := false) g.high.allowed g.more⟩⟩

theorem fixedQuestion (F : Axis s) :
    Ask s F.A F.C (landmark F) ∧ Built s (landmark F) ∧
    (Strict (forecast F) F.A F.C (landmark F) ↔ Consistent) ∧
    (Strict (forecast F) F.A (landmark F) F.C ↔ Confirms .bot) ∧
    (Realizes F (forecast F) ↔ Total s (forecast F) ∧ Weak (forecast F) F.A F.C (landmark F)) := by
  rw [← brackets]
  exact ⟨(permitted F).1,(permitted F).2.2.2,(conclusive F).1,(conclusive F).2,oneComparison F⟩

end Interval.Possibility.Approximate

end ReasonProblem.Diagrams.Reflection
