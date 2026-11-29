import RelationalCrypto.Mask

/-! Possible message–law pairings in a ciphertext-only view. Reuse requires the same
law to explain both ciphertexts. For Form 0, equality is the complete invariant. -/

namespace RelationalCrypto.Compatibility

variable {M K : Type*}

def Compatible (encrypt : K → M → M) (m c : M) := ∃ k, encrypt k m = c

def Reused (encrypt : K → M → M) (m n c d : M) :=
  ∃ k, encrypt k m = c ∧ encrypt k n = d

open Mask
variable {P : Type*} [DecidableEq P] {a b : P}

/-- Equality is the *complete* two-message invariant of keep/swap. -/
theorem formZero_reuse (distinct : a ≠ b) (m n c d : Message a b) :
    Reused (fun k x => encrypt k x) m n c d ↔ (m = n ↔ c = d) := by
  constructor
  · rintro ⟨k,rfl,rfl⟩
    exact (reused_equality k m n).symm
  · intro eqs
    obtain ⟨k, hc, _⟩ := compatible_law distinct m c
    refine ⟨k,hc,?_⟩
    have same : encrypt k n = c ↔ d = c := by
      calc
        encrypt k n = c ↔ encrypt k m = encrypt k n := by rw [hc, eq_comm]
        _ ↔ m = n := reused_equality k m n
        _ ↔ c = d := eqs
        _ ↔ d = c := eq_comm
    rcases cases_message (encrypt k n) with hn | hn <;>
      rcases cases_message d with hd | hd <;>
      rcases cases_message c with hc' | hc' <;> simp_all

end RelationalCrypto.Compatibility
