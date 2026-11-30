import RelationalTime.Observer.Inspection

/-! The hand travels from one stop to the other (§3.1). -/

namespace RelationalTime.Clock

inductive Phase where
  | nearLeft | nearRight
  deriving DecidableEq

inductive Motion : Phase → Phase → Type where
  | outward : Motion .nearLeft .nearRight
  | returning : Motion .nearRight .nearLeft

end RelationalTime.Clock
