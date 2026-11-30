import RelationalCrypto.Observer.AffineFrame
import RelationalCrypto.Observer.ThreeRoundProbe
import RelationalCrypto.Observer.Similarity
import RelationalCrypto.Observer.Translation
import RelationalCrypto.Observer.Fold
import RelationalCrypto.Observer.ChordSwing
import RelationalCrypto.Observer.SwingSelection
import RelationalCrypto.Observer.IntersectionScan
import RelationalCrypto.Observer.IntersectionPlacement
import RelationalCrypto.Observer.PreparedSwing
import RelationalCrypto.Observer.ScheduledSwing
import RelationalCrypto.Observer.CompassProgram
import RelationalCrypto.Observer.CompassAllowance
import RelationalCrypto.Observer.SeedIntersection
import RelationalCrypto.Observer.Transcript
import RelationalCrypto.Observer.PositionMessage
import RelationalCrypto.Observer.Communication
import RelationalCrypto.Observer.Bisection
import RelationalCrypto.Observer.PlaneRuler
import RelationalCrypto.Observer.SearchWork
import RelationalCrypto.Observer.Compatibility

/-! Observer operations on named creations, ordinal comparisons, and finite records,
including the two observers’ views in Form 0 (§3). -/

-- These interpretations must stay downstream of the cryptographic procedures.
assert_not_exists RelationalSpace.Creation.ByCreation RelationalSpace.Comparison.ofMeasure
  RelationalSpace.Eudoxus.SameRatio RelationalCrypto.Bisection.localize
  RelationalSpace.QuadraticTower.Interpretation RelationalSpace.RatioPlane.Record.value
