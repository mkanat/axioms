import RelationalTime.Models.PersistentWitness

/-! The finite-set observability counterexample of §3.3. -/

namespace RelationalTime.Clock.Persistent
open RelationalSpace.RatioPlane

private theorem cycle_reach_succ (n : ℕ) :
    (cycles (n+1)).reach.value = (cycles n).reach.value + 2/3 := by
  change (followHand (followHand (cycles n) _) _).reach.value = _
  rw [reach_after, reach_after]
  change _ + |(handRecord .nearRight).value - (cycles n).hand.value| +
    |(handRecord .nearLeft).value - (handRecord .nearRight).value| = _
  rw [returning_hand, hand_values.1, hand_values.2]
  norm_num
  ring

set_option maxHeartbeats 4000000 in
/-- At the third and fourth returns, the witness occupies different modeled
positions while every strict comparison and every tie on the eight creations
has the same answer. The cycle indices and coordinates are proof data. -/
theorem indistinguishable_returns :
    position (cycles 3) .witness ≠ position (cycles 4) .witness ∧
    (comparison (cycles 4) (repeated_cycles 4).1).PreservesRanking
      (comparison (cycles 3) (repeated_cycles 3).1) id := by
  refine ⟨never_returns (repeated_cycles 3).2, ?_⟩
  have base : (cycles 0).reach.value = 1 := by simp [cycles, initial]
  have three : (cycles 3).reach.value = 3 := by
    linarith [cycle_reach_succ 0, cycle_reach_succ 1, cycle_reach_succ 2]
  have four : (cycles 4).reach.value = 11/3 := by linarith [cycle_reach_succ 3]
  intro a b c d
  change (difference (cycles 4) (a,b)).less (difference (cycles 4) (c,d)) = true ↔
    (difference (cycles 3) (a,b)).less (difference (cycles 3) (c,d)) = true
  simp only [Record.less_iff, difference, separationRecord_value]
  change separation (position (cycles 4) a, position (cycles 4) b) <
      separation (position (cycles 4) c, position (cycles 4) d) ↔
    separation (position (cycles 3) a, position (cycles 3) b) <
      separation (position (cycles 3) c, position (cycles 3) d)
  simp only [positions, three, four, returning_hand, hand_values.1]
  cases a <;> cases b <;> cases c <;> cases d <;> decide +kernel

/-- An adaptive static reading of the clock's existing creations follows the
same branch and gives the same verdict at these two returns. -/
theorem same_static_reading (reader : InspectionTree
    (DifferenceTest × (Point × Point) × (Point × Point))) :
    reader.evaluate (DifferenceTest.answer (comparison (cycles 4) (repeated_cycles 4).1)) =
      reader.evaluate (DifferenceTest.answer (comparison (cycles 3) (repeated_cycles 3).1)) := by
  apply congrArg (fun read => reader.evaluate read)
  funext ⟨test, ⟨a,b⟩, c,d⟩
  have ranks := indistinguishable_returns.2
  cases test
  · exact decide_eq_decide.mpr (ranks a b c d)
  · exact decide_eq_decide.mpr (ranks.congruent a b c d)

end RelationalTime.Clock.Persistent
