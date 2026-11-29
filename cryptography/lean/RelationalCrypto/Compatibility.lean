import RelationalCrypto.Mask
import Mathlib.GroupTheory.GroupAction.Defs
import Mathlib.Algebra.Group.Action.Pretransitive
import Mathlib.Algebra.Torsor.Defs

/-! Ciphertext-only compatibility with a full set of message–law pairs (Postulate E).
In a reused-law transcript, a single witness has to work for both messages. -/

namespace RelationalCrypto.Compatibility

variable {M K : Type*}

def Compatible (encrypt : K → M → M) (m c : M) := ∃ k, encrypt k m = c

def Reused (encrypt : K → M → M) (m n c d : M) :=
  ∃ k, encrypt k m = c ∧ encrypt k n = d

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
