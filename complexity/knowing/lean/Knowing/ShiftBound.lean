import Knowing.FlatMatch

/-! # A finite price bound for arbitrary partial shift verifiers -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

open Real
variable {I J N T X G : Type} [Fintype I] [Fintype T] [Fintype N]
  [Fintype J] [Fintype G] [Fintype X] [DecidableEq J] [Nonempty J]
  [Nonempty N] [Nonempty G] [Nonempty X]
  {V : T → Test N} {σ : T → Equiv.Perm N}
  {ρ : T → Equiv.Perm I} {τ : G → Equiv.Perm N}
  {C : Finset (I → Bool)} {E : (I → Bool) → N → Bool}
  {k u L R : ℕ} {D W : ℝ}

/-- A placement may depend on the schedule w. It has to work for
all settings and masks after w is fixed. W bounds the supply price. -/
def Budget (V : T → Test N) (σ : T → Equiv.Perm N) (ρ : T → Equiv.Perm I)
    (τ : G → Equiv.Perm N) (J : Type) [Fintype J] (u : ℕ)
    (C : Finset (I → Bool)) (E : (I → Bool) → N → Bool)
    (D W : ℝ) (R : ℕ) : Prop :=
  ∀ w : J → G, ∃ dist : I → I → ℝ, SmallBalls dist D R ∧
    ∀ t b h A, PartialMatch
      (checked (trials (V t) (σ t) (τ ∘ w) b u) (σ t) C E (ρ t) h) (ρ t) A →
        ∃ P : Price (fun i => dist i (ρ t i)), P.value A ≤ W

/-- Supply estimates for at least half the settings suffice. -/
theorem retained_bound {U : Finset T} {dist : I → I → ℝ}
    (hp : 0 < D) (different : Distinct (fun t i => ρ t i))
    (balls : SmallBalls dist D R) (hs : Fintype.card T ≤ 2*U.card)
    {A : U → Finset (I → Bool)} (hl : 0 < L) (large : ∀ t, L ≤ (A t).card)
    (cost : Supplied dist (fun (t : U) i => ρ t.val i) W A) :
    Fintype.card T * (D * log L - W) ≤
      2 * D * Fintype.card I * R * log 2 := by
  let d (t : U) i := ρ t.val i
  have di : Distinct d :=
    fun i _ _ h => Subtype.ext (different i h)
  have nonempty (t : U) : (A t).Nonempty := card_pos.mp (hl.trans_le (large t))
  have bound := destinations hp di balls nonempty cost
  have log_size : (Fintype.card U : ℝ) * log L ≤ ∑ t, log (A t).card := by
    have s := sum_le_sum (s:=univ) fun (t : U) _ =>
      log_le_log (Nat.cast_pos.mpr hl) (Nat.cast_le.mpr (large t))
    simpa using s
  have double : (Fintype.card T : ℝ) ≤ 2 * Fintype.card U := by
    rw [Fintype.card_coe]
    exact_mod_cast hs
  by_cases above : 0 ≤ D * log L - W
  · have bigger := mul_le_mul_of_nonneg_right double above
    have more := mul_le_mul_of_nonneg_left log_size hp.le
    linarith
  exact le_trans (mul_nonpos_of_nonneg_of_nonpos (by positivity) (le_of_not_ge above))
    (mul_nonneg (by positivity) (log_nonneg (by norm_num)))

/-- A quantitative finite bound. Prices and supply costs here use
natural logarithms. The hypotheses name the two uses of exterior theory
via the code conditions and the explicit budget for a fixed topology. -/
theorem shift_bound
    (fair : ∀ i, Function.Bijective (fun g => τ g i))
    (compat : ∀ t (w : J → G), Compatible (σ t) (τ ∘ w))
    (different : Distinct (fun t i => ρ t i))
    {x y : T → X → N → Bool}
    (inj : ∀ t, Function.Injective (x t)) (ok : ∀ t q, V t (x t q) (y t q))
    (sound : ∀ t, Sound (V t) (σ t) k) (half : 2*(k+u) < Fintype.card N)
    (room : 4 * (Fintype.card N)^2 ≤ Fintype.card J * u^2)
    (sep : Separates C E (k+u)) (stable : ∀ t, Preserves C (ρ t))
    (enough : 2 * (2^Fintype.card N)^Fintype.card J * L ≤ C.card * Fintype.card X^Fintype.card J)
    (hl : 0 < L) (hp : 0 < D) (supply : Budget V σ ρ τ J u C E D W R) :
    Fintype.card T * (D * log L - W) ≤
      2 * D * Fintype.card I * R * log 2 := by
  have hen : 2 * Fintype.card (J → N → Bool) * L ≤ C.card * Fintype.card (J → X) := by
    simpa only [Fintype.card_fun,Fintype.card_bool] using enough
  obtain ⟨w,U,hs,good⟩ := many_matchings τ fair compat inj ok sound half room sep stable hen
  obtain ⟨dist,balls,all⟩ := supply w
  choose b h A hits using fun t : U => good t.val t.property
  exact retained_bound hp different balls hs (A:=A) hl (fun t => (hits t).1)
    fun t => all _ (b t) (h t) _ (hits t).2

end Knowing.Routing
