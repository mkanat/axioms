import Knowing.ThinPairs
import Knowing.ShiftBound

/-! # A finite price inequality with unrestricted errors and sparse support -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

open Real
variable {I J N T X G : Type} [Fintype I] [Fintype T] [Fintype N]
  [Fintype J] [Fintype G] [Fintype X] [DecidableEq J] [Nonempty J]
  [Nonempty I] [Nonempty N] [Nonempty G] [Nonempty X]
  {V : T → Test N} {σ : T → Equiv.Perm N}
  {ρ : T → Equiv.Perm I} {τ : G → Equiv.Perm N}
  {C : Finset (I → Bool)} {E : (I → Bool) → N → Bool}
  {u L R d m H : ℕ} {D W γ : ℝ}

/-- The circuit argument must provide a single placement per schedule,
including every local pinning and every mask. -/
def SparseBudget (V : T → Test N) (σ : T → Equiv.Perm N) (ρ : T → Equiv.Perm I)
    (τ : G → Equiv.Perm N) (J : Type) [Fintype J] (γ : ℝ) (u : ℕ)
    (C : Finset (I → Bool)) (E : (I → Bool) → N → Bool)
    (D W : ℝ) (R : ℕ) : Prop :=
  ∀ w : J → G, ∃ dist : I → I → ℝ, SmallBalls dist D R ∧
    ∀ t b p q A, PartialMatch
      (pinned C (embedded (capped (V t) (σ t) (τ ∘ w) b γ u) (σ t) E) (ρ t) p q) (ρ t) A →
        ∃ P : Price (fun i => dist i (ρ t i)), P.value A ≤ W

/-- Outside the selected close pairs there is no correctness condition.
H is an absolute upper bound on support per setting, averaged over
neither settings nor witnesses. -/
theorem sparse_bound
    (fair : ∀ i, Function.Bijective (fun g => τ g i))
    (compat : ∀ t (w : J → G), Compatible (σ t) (τ ∘ w))
    (different : Distinct (fun t i => ρ t i))
    {x y : T → X → N → Bool}
    (inj : ∀ t, Function.Injective (x t)) (ok : ∀ t j, V t (x t j) (y t j))
    (close : ∀ t j, rate (move (σ t) (x t j)) (y t j) ≤ γ)
    (few : ∀ t, (pairs (V t)).card ≤ H)
    (room : 4 * (Fintype.card N)^2 ≤ Fintype.card J * u^2)
    (sep : UniquelySpaced C E γ u) (stable : ∀ t, Preserves C (ρ t))
    (apart : ∀ x ∈ C, ∀ y ∈ C, x ≠ y → d ≤ mismatch x y)
    (enough : sparse_room (Fintype.card I) d m L (2^Fintype.card N) (Fintype.card J)
      C.card (Fintype.card X) H) (hl : 0 < L) (hp : 0 < D)
    (supply : SparseBudget V σ ρ τ J γ u C E D W R) :
    Fintype.card T * (D * log L - W) ≤
      2 * D * Fintype.card I * R * log 2 := by
  let P (t : T) (r : J → X) (w : J → G) :=
    Balanced (σ t) (x t) (y t) (τ ∘ w) u r
  have dense t r : 3 * Fintype.card (J → G) ≤ 4 * (univ.filter (P t r)).card :=
    spread τ fair (move (σ t) ∘ x t ∘ r) (y t ∘ r) room
  obtain ⟨w,U,hs,per⟩ := common P dense
  obtain ⟨dist,balls,all⟩ := supply w
  have pick (t : U) : ∃ A : Finset (I → Bool), L ≤ A.card ∧
      ∃ P : Price (fun i => dist i (ρ t.val i)), P.value A ≤ W := by
    obtain ⟨b,p,q,A,hA,good⟩ := sparse_after (a:=τ ∘ w) (u:=u) (γ:=γ) (ρ:=ρ t.val) (C:=C) (E:=E)
      (x:=x t.val) (y:=y t.val) (m:=m) (d:=d) (L:=L) (compat t.val w) (inj t.val) (ok t.val)
      (close t.val) (few t.val) (per t.val t.property) sep (stable t.val) apart enough
    exact ⟨A,hA,all _ b p q _ good⟩
  choose A hits using pick
  exact retained_bound hp different balls hs (A:=A) hl (fun t => (hits t).1)
    fun t => (hits t).2

end Knowing.Routing
