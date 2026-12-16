import Knowing.FlatSelect

/-! # From approximate answers to weighted matchings -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {J N X G T I : Type} [Fintype J] [DecidableEq J] [Nonempty J]
  [Fintype N] [Nonempty N] [Fintype X] [Nonempty X]
  [Fintype G] [Nonempty G] [Fintype T]
  {k u L : ℕ} {C : Finset (I → Bool)} {E : (I → Bool) → N → Bool}
  {σ : Equiv.Perm N} {V : Test N} {ρ : Equiv.Perm I}
  {a : J → Equiv.Perm N} {x y : X → N → Bool}

def Balanced (σ : Equiv.Perm N) (x y : X → N → Bool)
    (a : J → Equiv.Perm N) (u : ℕ) (r : J → X) :=
  ∑ i, |(∑ j, miss (move σ (x (r j))) (y (r j)) (a j i)) -
    ∑ j, rate (move σ (x (r j))) (y (r j))| ≤ (Fintype.card J : ℝ) * u

omit [Fintype J] [DecidableEq J] [Nonempty J] [Fintype N] [Nonempty N]
     [Fintype X] [Nonempty X] in
theorem settings_inj (inj : Function.Injective x) (a : J → Equiv.Perm N) (z : N → Bool) :
    Function.Injective (fun r : J → X => setting a (x ∘ r) z) := by
  intro r r' eq
  funext j
  apply inj
  simpa only [recover,Function.comp_apply] using
    congrArg (fun f : J → N → Bool => run (a j) (f j) z) eq

omit [Nonempty X] in
/-- A schedule that balances at least half the active tuples can be
pinned to yield a large partial matching, even with missing inputs. -/
theorem after_schedule (compat : Compatible σ a)
    (inj : Function.Injective x) (ok : ∀ q, V (x q) (y q))
    (sound : Sound V σ k) (half : 2*(k+u) < Fintype.card N)
    (bal : Fintype.card (J → X) ≤ 2 * (univ.filter (Balanced σ x y a u)).card)
    (sep : Separates C E (k+u)) (stable : Preserves C ρ)
    (enough : 2 * Fintype.card (J → N → Bool) * L ≤ C.card * Fintype.card (J → X)) :
    ∃ b h A, L ≤ A.card ∧
      PartialMatch (checked (trials V σ a b u) σ C E ρ h) ρ A := by
  let U := univ.filter (Balanced σ x y a u)
  let P (z : N → Bool) (b : J → N → Bool) :=
    trials V σ a b u z (move σ z)
  let m z r := setting a (x ∘ r) z
  have yes z r (hr : r ∈ U) : P z (m z r) := by
    have good := trials_yes (x ∘ r) (y ∘ r) z compat (fun j => ok (r j)) sound half
      (mem_filter.mp hr).2
    exact (mem_filter.mp good).2
  obtain ⟨b,g⟩ := pin_mask P U m (settings_inj inj a) yes
  let Y := diagonal (trials V σ a b u) σ
  have n := Fintype.card_pos (α := J → N → Bool)
  have p : 0 < 2 * Fintype.card (J → N → Bool) := Nat.mul_pos (by decide) n
  have den : Fintype.card (N → Bool) * L ≤ C.card * Y.card := by
    apply Nat.le_of_mul_le_mul_left _ p
    change Fintype.card (N → Bool) * U.card ≤ Fintype.card (J → N → Bool) * Y.card at g
    calc
      _ = Fintype.card (N → Bool) * (2 * Fintype.card (J → N → Bool) * L) := by ring
      _ ≤ Fintype.card (N → Bool) * (C.card * (2 * U.card)) :=
        Nat.mul_le_mul_left _ (enough.trans (Nat.mul_le_mul_left _ bal))
      _ = 2*C.card*(Fintype.card (N → Bool) * U.card) := by ring
      _ ≤ _ := (Nat.mul_le_mul_left (2*C.card) g).trans_eq (by ring)
  exact ⟨b,large_match (trials_sound compat sound half b) sep stable den⟩


/-- One family of trials serves many different settings.
The two masks may vary with the setting. -/
theorem many_matchings {V : T → Test N} {σ : T → Equiv.Perm N}
    {ρ : T → Equiv.Perm I} (τ : G → Equiv.Perm N)
    (fair : ∀ i, Function.Bijective (fun g => τ g i))
    (compat : ∀ t (w : J → G), Compatible (σ t) (τ ∘ w))
    {x y : T → X → N → Bool}
    (inj : ∀ t, Function.Injective (x t)) (ok : ∀ t q, V t (x t q) (y t q))
    (sound : ∀ t, Sound (V t) (σ t) k) (half : 2*(k+u) < Fintype.card N)
    (room : 4 * (Fintype.card N)^2 ≤ Fintype.card J * u^2)
    (sep : Separates C E (k+u)) (stable : ∀ t, Preserves C (ρ t))
    (enough : 2 * Fintype.card (J → N → Bool) * L ≤ C.card * Fintype.card (J → X)) :
    ∃ w : J → G, ∃ U : Finset T, Fintype.card T ≤ 2*U.card ∧
      ∀ t ∈ U, ∃ b h A, L ≤ A.card ∧
        PartialMatch (checked (trials (V t) (σ t) (τ ∘ w) b u) (σ t) C E (ρ t) h) (ρ t) A := by
  let P (t : T) (r : J → X) (w : J → G) :=
    Balanced (σ t) (x t) (y t) (τ ∘ w) u r
  have dense t r : 3 * Fintype.card (J → G) ≤ 4 * (univ.filter (P t r)).card :=
    spread τ fair (move (σ t) ∘ x t ∘ r) (y t ∘ r) room
  obtain ⟨w,U,big,per⟩ := common P dense
  exact ⟨w,U,big,fun t ht => after_schedule (compat t w) (inj t) (ok t) (sound t)
    half (per t ht) sep (stable t) enough⟩

end Knowing.Routing
