import RelationalCrypto.Mask
import Mathlib.Data.Fintype.Card
import Mathlib.Data.Fintype.BigOperators

/-! Possibilistic key supply at a fixed transcript. The finite index set
counts public uses in the proof. The cipher chooses its output by identity. -/
namespace RelationalCrypto.Mask

/-- Distinct histories require distinct compatible keys, even when infinitely
many keys are available. The type K may already be restricted to compatible keys. -/
theorem history_embedding {K H : Type*} (decrypt : K → H) (all : Function.Surjective decrypt) :
    Nonempty (H ↪ K) :=
  ⟨⟨Function.surjInv all, (Function.rightInverse_surjInv all).injective⟩⟩

theorem binary_key_count {K : Type*} [Fintype K] {n : ℕ} (decrypt : K → Fin n → Bool)
    (all : Function.Surjective decrypt) : 2^n ≤ Fintype.card K := by
  simpa using Fintype.card_le_of_surjective decrypt all

/-- One finite private list of nonce identities can realize every proposed
history on distinct observed nonces. It is chosen once for the whole run. -/
theorem finite_nonce_mask {P N I : Type*} [DecidableEq P] [DecidableEq N] [Fintype I]
    {a b : P} (distinct : a ≠ b) (nonce : I → N) (fresh : Function.Injective nonce)
    (plain cipher : I → Message a b) :
    ∃ key : Finset N, ∀ i, selectOutput (if nonce i ∈ key then .swap else .keep) (plain i) = cipher i := by
  classical
  let law (i : I) := (compatible_law distinct (plain i) (cipher i)).choose
  let key := (Finset.univ.filter fun i => law i = .swap).image nonce
  refine ⟨key,fun i => ?_⟩
  have mem : nonce i ∈ key ↔ law i = .swap := by simp [key,Finset.mem_image,fresh.eq_iff]
  have choose : (if nonce i ∈ key then Law.swap else .keep) = law i := by
    cases h : law i <;> simp [mem,h]
  rw [choose,selectOutput_eq_encrypt]
  exact (compatible_law distinct (plain i) (cipher i)).choose_spec.1

end RelationalCrypto.Mask
