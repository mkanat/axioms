import Knowing.ParityTable

/-! # Ten probes and 10,240 marks -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

set_option maxRecDepth 3000 in
set_option maxHeartbeats 800000 in
theorem ten_queries : Attain 10 10240 10902 ∧
    (∀ n, Printed 10 10240 n → n ≤ 1494) ∧ ¬Attain 10 10240 (2^100) := by
  have h : bits 10240 ≤ 14 := Nat.clog_le_of_le_pow (by decide)
  refine ⟨?_,?_,?_⟩
  · have count : costs gain 10 10240 = 10902 := by decide +kernel
    exact count ▸ actual 10 10240
  · intro n p
    have le := parallel_upper p
    rw [word_exact (by decide : 10 ≤ 10240)] at le
    omega
  rw [show 100 = 10*10 by decide,← (block_parity 10 10).1]
  exact too_many (by omega)

end Knowing.Capacity
