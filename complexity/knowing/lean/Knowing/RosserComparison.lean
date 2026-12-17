import Knowing.GatedPreorder

/-! # A simultaneous Rosser comparison over a family of consistent branches -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Rosser

/-- The comparison allows a negative proof on any branch to answer a
positive proof on any branch. The branch is encoded in the natural number. -/
def before (P N : ℕ → Prop) := ∀ p, P p → ∃ q < p, N q

/-- A linearly ordered domain in which the standard numerals form an
initial segment. Only the relative order and the two checks are used. -/
structure View (P N : ℕ → Prop) where
  A : Type
  order : LinearOrder A
  num : ℕ → A
  init : ∀ p y, y < num p → ∃ i < p, num i = y
  pos : A → Prop
  neg : A → Prop
  agreeP : ∀ p, pos (num p) ↔ P p
  agreeN : ∀ p, neg (num p) ↔ N p

attribute [local instance] View.order

variable {P N : ℕ → Prop}

def satisfies (v : View P N) := ∀ p, v.pos p → ∃ q < p, v.neg q

theorem smaller_neg (p : ℕ) (hp : P p) (v : View P N) (h : satisfies v) :
    ∃ q < p, N q := by
  obtain ⟨y,hy,n⟩ := h _ ((v.agreeP p).mpr hp)
  obtain ⟨q,hq,rfl⟩ := v.init p y hy
  exact ⟨q,hq,(v.agreeN q).mp n⟩

theorem smaller_pos (q : ℕ) (hn : N q) (v : View P N) (h : ¬satisfies v)
    (exclusive : ∀ i, P i → ¬N i) : ∃ p < q, P p := by
  unfold satisfies at h
  push Not at h
  obtain ⟨x,hx,no⟩ := h
  have le : x ≤ v.num q := le_of_not_gt fun lt => no _ lt ((v.agreeN q).mpr hn)
  rcases le.eq_or_lt with eq | lt
  · rw [eq] at hx
    exact (exclusive q ((v.agreeP q).mp hx) hn).elim
  obtain ⟨p,hp,rfl⟩ := v.init q x lt
  exact ⟨p,hp,(v.agreeP p).mp hx⟩

/-- Consistency supplies a view for *each* proof in its own branch.
The views need not share any nonstandard numbers or a common theory. -/
theorem no_decisions
    (exclusive : ∀ i, P i → ¬N i)
    (pos : ∀ p, P p → ∃ v : View P N, satisfies v)
    (neg : ∀ q, N q → ∃ v : View P N, ¬satisfies v) :
    (∀ p, ¬P p) ∧ (∀ q, ¬N q) ∧ before P N := by
  have none (x : ℕ) : ¬(P x ∨ N x) := by
    induction x using Nat.strong_induction_on with
    | ind x ih =>
      rintro (hp | hn)
      · obtain ⟨v,h⟩ := pos x hp
        obtain ⟨y,lt,k⟩ := smaller_neg x hp v h
        exact ih y lt (Or.inr k)
      obtain ⟨v,h⟩ := neg x hn
      obtain ⟨y,lt,k⟩ := smaller_pos x hn v h exclusive
      exact ih y lt (Or.inl k)
  exact ⟨fun p h => none p (Or.inl h),fun q h => none q (Or.inr h),
    fun p h => (none p (Or.inl h)).elim⟩

abbrev Check := ℕ → ℕ → Prop
def valid (R : Check) (p : ℕ) := ∀ t, R p t

theorem finite_refutations (R : Check) (p : ℕ) (bad : ∀ q < p, ¬valid R q) :
    ∃ u, ∀ q < p, ∃ v ≤ u, ¬R q v := by
  have witness (q : Fin p) : ∃ v, ¬R q v := not_forall.mp (bad q q.isLt)
  choose v hv using witness
  exact ⟨univ.sup v,fun q h => ⟨v ⟨q,h⟩,le_sup (f:=v) (mem_univ _),hv ⟨q,h⟩⟩⟩

/-- A check with a universal quantifier still leaves the comparison Π₂. -/
theorem pi_two (A B : Check) :
    before (valid A) (valid B) ↔
    ∀ p u, ∃ t, ¬A p t ∨ ∃ q < p, ∀ v ≤ u, B q v := by
  constructor
  · intro h p u
    by_cases ok : valid A p
    · obtain ⟨q,hq,n⟩ := h p ok
      exact ⟨0,Or.inr ⟨q,hq,fun v _ => n v⟩⟩
    obtain ⟨t,ht⟩ := not_forall.mp ok
    exact ⟨t,Or.inl ht⟩
  intro h p hp
  by_contra! bad
  obtain ⟨u,hu⟩ := finite_refutations B p bad
  obtain ⟨t,no | ⟨q,hq,yes⟩⟩ := h p u
  · exact no (hp t)
  obtain ⟨v,hv,n⟩ := hu q hq
  exact n (yes v hv)

end Rosser

end Knowing.MarkedOracle
