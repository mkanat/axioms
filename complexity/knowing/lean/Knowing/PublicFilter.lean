import Knowing.HashImage
import Mathlib.Tactic.Ring

/-! # Finite public filters with pairwise independent acceptance -/

noncomputable section
namespace Knowing.PublicFilter
open Finset
open scoped Classical

/-- Every item survives with probability 1/k and any two distinct items
survive together with probability at most 1/k². We use exact counts. -/
structure Screen (X Ω : Type) [Fintype Ω] (k : ℕ) where
  pass : X → Finset Ω
  pos : 0 < k
  one : ∀ x, k * (pass x).card = Fintype.card Ω
  two : ∀ x y, x ≠ y → k^2 * (pass x ∩ pass y).card ≤ Fintype.card Ω

variable {X Ω : Type} [Fintype Ω] {k : ℕ}
variable (F : Screen X Ω k) (S : Finset X)

def hits := S.biUnion F.pass

theorem hit_iff (w : Ω) : w ∈ hits F S ↔ ∃ x ∈ S, w ∈ F.pass x := mem_biUnion

theorem union_bound : k * (hits F S).card ≤ S.card * Fintype.card Ω := by
  refine (Nat.mul_le_mul_left k card_biUnion_le).trans ?_
  simp [mul_sum,F.one]

theorem first_two_terms :
    2*k*S.card*Fintype.card Ω ≤
      2*k^2*(hits F S).card + S.card^2*Fintype.card Ω := by
  induction S using Finset.induction_on with
  | empty => simp
  | @insert x S hx ih =>
    have h : k^2 * #(F.pass x ∩ hits F S) ≤ S.card * Fintype.card Ω := by
      rw [hits,inter_biUnion]
      refine (Nat.mul_le_mul_left _ card_biUnion_le).trans ?_
      rw [mul_sum]
      exact (sum_le_sum fun i hi => F.two x i (fun eq => hx (eq.symm ▸ hi))).trans_eq
        (by simp)
    have h₁ := F.one x
    have e : hits F (insert x S) = F.pass x ∪ hits F S := by simp [hits]
    rw [e,card_insert_of_notMem hx]
    have t := card_union_add_card_inter (F.pass x) (hits F S)
    linarith only [h,ih,congrArg (fun z => k^2 * z) t,
      congrArg (fun z => k*z) h₁,Nat.zero_le (Fintype.card Ω)]

theorem hit_lower (small : S.card ≤ k) :
    S.card * Fintype.card Ω ≤ 2*k*(hits F S).card := by
  apply Nat.le_of_mul_le_mul_left _ F.pos
  linarith only [first_two_terms F S,
    Nat.mul_le_mul_right (S.card * Fintype.card Ω) small]

end Knowing.PublicFilter
