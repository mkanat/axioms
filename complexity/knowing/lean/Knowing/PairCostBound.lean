import Knowing.CutMessage
import Knowing.TaylorPrice

/-! # Linear exponent for a bilinear mixed difference -/

noncomputable section
namespace Knowing.Deform
open Finset Polynomial
open scoped Classical

/-- Only charge for the groups on the first side, the common message,
and the one layer of Taylor subsets. -/
def PairScheme (V F G : Type) [Fintype V] [DecidableEq V] [Field F]
    [DecidableEq G] (K : ℕ) :=
  let n := Fintype.card V
  ∃ (P : Family V F) (R : ℕ) (T : Finset F)
    (q r : F → ℕ) (u v : F → V → G) (site : F → V × V → G),
    StartsOr P ∧ (∀ x y e, (P x y e).natDegree ≤ R) ∧ 0 ∉ T ∧ Recovers T q (n*R) ∧
    (∀ t ∈ T, r t ≤ K ∧ n.choose (min (q t) (n/2)) ≤ 2^K) ∧
    (∀ t ∈ T, ∀ g, (fiber (u t) g).card ≤ K) ∧
    (∀ t ∈ T, BilinearAt P t) ∧
    (∀ t ∈ T, SharedRead P t (u t) (v t) (site t) (r t))

theorem linear {V F G : Type} [Fintype V] [DecidableEq V] [Field F] [Fintype G] [DecidableEq G]
    {K : ℕ} (h : PairScheme V F G K) : Fintype.card V ≤ 40*K+8 := by
  obtain ⟨P,R,T,q,r,u,v,site,anchor,deg,outside,recov,cost,cap,bil,loc⟩ := h
  by_cases large : 2*K+2 ≤ Fintype.card V
  · have a := quadratic P anchor deg T u v site r (by
      intro t ht g; have := cap t ht g; omega) bil loc
    have j := many outside recov
    have tp : 0 < T.card := by
      by_contra! z
      rw [card_eq_zero.mp (by omega : T.card = 0),sum_empty] at j
      omega
    have b := sum_le_sum fun t ht => (cost t ht).1
    have c := sum_le_sum fun t ht => Nat.add_le_add_right (layer large (cost t ht).2) 1
    rw [sum_const,smul_eq_mul] at b c
    apply Nat.le_of_mul_le_mul_left _ tp
    linarith
  · omega

end Knowing.Deform
