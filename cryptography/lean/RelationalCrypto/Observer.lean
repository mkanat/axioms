import RelationalCrypto.Observer.AffineFrame
import RelationalCrypto.Observer.ThreeRoundProbe
import RelationalCrypto.Observer.Similarity
import RelationalCrypto.Observer.Translation
import RelationalCrypto.Observer.Fold
import RelationalCrypto.Observer.ChordSwing
import RelationalCrypto.Observer.SwingSelection
import RelationalCrypto.Observer.IntersectionScan
import RelationalCrypto.Observer.Transcript
import RelationalCrypto.Observer.Clock
import RelationalCrypto.Observer.PersistentWitness
import RelationalCrypto.Observer.PositionMessage
import RelationalCrypto.Observer.Communication
import RelationalCrypto.Observer.Creation
import RelationalCrypto.Observer.Marks
import RelationalCrypto.Observer.Bisection
import RelationalCrypto.Observer.PlaneRuler
import RelationalCrypto.Observer.Proportions
import RelationalCrypto.Observer.Compatibility

/-! Observer operations on named creations, ordinal comparisons, and finite records,
including the two observers’ views in Form 0 (§3). -/

-- Keep the finite indexing, measurement models, and ordered-field algorithms downstream.
assert_not_exists RelationalCrypto.Creation.ByCreation RelationalCrypto.Comparison.ofMeasure
  RelationalCrypto.Eudoxus.SameRatio RelationalCrypto.Bisection.localize
  RelationalCrypto.QuadraticTower.Interpretation RelationalCrypto.RatioPlane.Record.value
