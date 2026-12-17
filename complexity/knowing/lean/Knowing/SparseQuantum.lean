import Knowing.ObservedEstimate

/-! # The sparse quantum query theorem for reflected amplitudes -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle MarkedOracle.Hybrid

variable {J R C : Type} [Fintype J] [Fintype R] [Fintype C]
    [DecidableEq R] [DecidableEq C]


namespace Circuit

variable (q : Circuit J) (L : Locations J R C) (T k : ℕ) (ε : ℝ)

def asks (x : Word R C) := seen (q.schedule L (scale T k ε) (2*T) x) (2*(2*T))

def failures :=
  univ.filter fun x => ε ≤ |q.reflected L (2*T) x - q.predicted L (scale T k ε) (2*T) x|

/-- A single simulator for every mask. The cost is pointwise, and
failure is counted separately in each fixed mask. -/
theorem sparse [Nonempty C] (ht : 1 ≤ T) (hk : 1 ≤ k) (he : 0 < ε) :
    Online (q.schedule L (scale T k ε) (2*T)) (2*(2*T)) (scale T k ε) ∧
    (∀ x y, Same (q.asks L T k ε x) x y →
      q.predicted L (scale T k ε) (2*T) x = q.predicted L (scale T k ε) (2*T) y) ∧
    (∀ x, (∑ i, ((q.asks L T k ε x i).card:ℝ)) ≤ 24*k*(T:ℝ)^2/ε) ∧
    ∀ z, ((restrict (choices z) (q.failures L T k ε)).card:ℝ) ≤
      (66/((Fintype.card C:ℝ)*ε/(T:ℝ)^2))^k *
        ∏ i, (((choices z : Box R C) i).card:ℝ) := by
  have hn : 0 < 2*T := by omega
  have hp : 0 ≤ scale T k ε := by unfold scale; positivity
  have run := q.lawful L (scale T k ε) (2*T) hn hp
  refine ⟨run,q.visible_output L _ _ hn hp,fun x => ?_,fun z => ?_⟩
  · refine (run.price x).trans_eq ?_
    unfold scale
    push_cast
    ring
  refine run.error z k _ (by positivity) he ?_ ?_
  · unfold scale
    push_cast
    field_simp
    exact le_of_eq (by ring)
  intro x badx
  by_contra! small
  exact (not_lt.mpr (mem_filter.mp badx).2) (q.accurate L ht hk he x small.le)

end Circuit

end Knowing.SparseQueries
