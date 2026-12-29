import Inference.Four

/-! Each of the five starts in the best-case table extends to a five-answer
description. The general lower bound excludes any shorter extension.
The last two ties add AC and BD to the component containing AB. -/

namespace Inference.Four

def finish (a : Nat) : Prior :=
  [(abc,a),(adc,1),(bad,1),(bac,1),(abd,1)]

set_option maxRecDepth 100000 in
theorem five_suffice :
    count (finish 1) = 1 ∧ count (finish 0) = 1 := by
  decide +kernel

end Inference.Four
