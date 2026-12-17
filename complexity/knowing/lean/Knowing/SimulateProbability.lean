import Knowing.SparseProbability

/-! # A single simulator for every mask, measured against the original circuit -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle MarkedOracle.Hybrid

variable {J R C : Type} [Fintype J] [Fintype R] [Fintype C] [Nonempty C]
    [DecidableEq R] [DecidableEq C]

/-- A simulator with no knowledge of which rows are active. The first
conjunct fixes the algorithm before the mask is chosen. -/
def Simulates {A : Type} (n : ℕ) (H M p : ℝ) (good : Word R C → A → Prop) :=
  ∃ (a : Word R C → Weights R C) (out : Word R C → A),
    Online a n H ∧
    (∀ x y, Same (seen (a x) n) x y → out x = out y) ∧
    (∀ x, (∑ i, ((seen (a x) n i).card:ℝ)) ≤ M) ∧
    ∀ z, ((restrict (choices z) (univ.filter fun x => ¬good x (out x))).card:ℝ) ≤
      p * ∏ i, (((choices z : Box R C) i).card:ℝ)

namespace Circuit

variable (q : Circuit J) (L : Locations J R C) (T k : ℕ) (ε : ℝ)

theorem simulate_probability (accept : J → Bool) (initial : mass q.start univ = 1)
    (ht : 1 ≤ T) (hk : 1 ≤ k) (he : 0 < ε) :
    Simulates (2*(2*T)) (3*T*k/ε) (24*k*(T:ℝ)^2/ε)
      ((66/((Fintype.card C:ℝ)*ε/(T:ℝ)^2))^k)
      (fun x y => |mass (q.forward (phases L x) T) (yes accept) - y| < ε) := by
  let f := q.folded T accept
  obtain ⟨run,out,cost,err⟩ := f.sparse L T k ε ht hk he
  refine ⟨_,f.predicted L (scale T k ε) (2*T),run,out,cost,fun z => ?_⟩
  simpa only [failures,f,q.probability T accept initial ht L,not_lt] using err z

end Circuit

end Knowing.SparseQueries
