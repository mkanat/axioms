import RelationalCrypto.Observer.Compatibility
import Mathlib.GroupTheory.GroupAction.Defs
import Mathlib.Algebra.Group.Action.Pretransitive
import Mathlib.Algebra.Torsor.Defs

/-! Ciphertext-only compatibility with a full set of message–law pairs (Postulate E).
In a reused-law transcript, a single witness has to work for both messages. -/

namespace RelationalCrypto.Compatibility

variable {M K : Type*}

theorem single_iff_pretransitive [SMul K M] :
    (∀ m c : M, Compatible (fun k : K => (k • ·)) m c) ↔ MulAction.IsPretransitive K M :=
  ⟨fun h => ⟨h⟩, fun h => h.exists_smul_eq⟩

theorem reuse_iff_pair_orbit [Group K] [MulAction K M] (m n c d : M) :
    Reused (fun k : K => (k • ·)) m n c d ↔ (c,d) ∈ MulAction.orbit K (m,n) := by
  rw [MulAction.mem_orbit_iff]
  exact ⟨fun ⟨k,h₁,h₂⟩ => ⟨k, Prod.ext h₁ h₂⟩,
    fun ⟨k,h⟩ => ⟨k, congrArg Prod.fst h, congrArg Prod.snd h⟩⟩

section FormZero
open Mask
variable {P : Type*} [DecidableEq P] {a b : P}

instance : SMul Law (Message a b) := ⟨fun k m => encrypt k m⟩

theorem formZero_transitive (distinct : a ≠ b) : MulAction.IsPretransitive Law (Message a b) :=
  single_iff_pretransitive.mp fun m c => (compatible_law distinct m c).exists

end FormZero

section FormOne
variable {V P : Type*} [AddCommGroup V] [AddTorsor V P]

theorem unique_translation (m c : P) : ∃! v : V, v +ᵥ m = c := by
  refine ⟨c -ᵥ m, vsub_vadd .., ?_⟩
  rintro v rfl
  simp

theorem translation_reuse (m n c d : P) :
    Reused (fun v : V => (v +ᵥ ·)) m n c d ↔ (n -ᵥ m : V) = d -ᵥ c := by
  constructor
  · rintro ⟨v,rfl,rfl⟩
    rw [vsub_vadd_eq_vsub_sub, vadd_vsub_assoc, add_comm, add_sub_cancel_right]
  · intro same
    refine ⟨c -ᵥ m, vsub_vadd .., ?_⟩
    calc
      (c -ᵥ m) +ᵥ n = (c -ᵥ m) +ᵥ ((n -ᵥ m) +ᵥ m) := by rw [vsub_vadd]
      _ = (n -ᵥ m) +ᵥ ((c -ᵥ m) +ᵥ m) := by rw [← add_vadd, add_comm, add_vadd]
      _ = d := by rw [vsub_vadd, same, vsub_vadd]

end FormOne
end RelationalCrypto.Compatibility
