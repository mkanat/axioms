import Knowing.Votes

/-! # A greedy construction separates every positive-negative pair -/

noncomputable section
namespace Knowing.Inversions.Votes
open Finset
open scoped Classical

variable {X I J : Type} {K q : ℕ}

private theorem twice (a : ℕ) : 2 * a^(a+1) ≤ (a+1)^(a+1) := by
  have lower (t : ℕ) : a^(t+1)+(t+1)*a^t ≤ (a+1)^(t+1) := by
    induction t with
    | zero => simp
    | succ t ih =>
      calc
        _ ≤ (a^(t+1)+(t+1)*a^t)*(a+1) := by
          simp only [pow_succ]
          have h := Nat.le_add_right (a^t * a * a + (t+1+1) * (a^t*a)) ((t+1)*a^t)
          convert h using 1
          ring
        _ ≤ _ := by
          rw [pow_succ _ (t+1)]
          exact Nat.mul_le_mul_right _ ih
  calc
    _ ≤ a^(a+1)+(a+1)*a^a := by
      rw [pow_succ, two_mul]
      exact Nat.add_le_add_left (by rw [mul_comm]; exact Nat.mul_le_mul_right _ (by omega)) _
    _ ≤ _ := lower a

theorem shrink (pos : 0 < q) {m d : ℕ} (h : m < 2^d) :
    (q-1)^(q*d)*m < q^(q*d) := by
  obtain ⟨a,rfl⟩ := Nat.exists_eq_succ_of_ne_zero pos.ne'
  rw [Nat.succ_eq_add_one,Nat.add_sub_cancel,pow_mul,pow_mul]
  by_cases e : a = 0
  · subst a
    by_cases d0 : d = 0
    · simpa [d0] using h
    simp [zero_pow d0]
  calc
    _ < (a^(a+1))^d * 2^d := Nat.mul_lt_mul_of_pos_left h
      (Nat.pow_pos (Nat.pow_pos (Nat.pos_of_ne_zero e)))
    _ = (2*a^(a+1))^d := by rw [mul_pow,mul_comm]
    _ ≤ _ := Nat.pow_le_pow_left (twice a) _

variable [Fintype I] [Fintype J] [Nonempty I]
variable {f : I → Signal X} {x y : J → X}

private theorem choose (W : J → ℕ)
    (gap : ∀ j, K * score f (y j) + Fintype.card I < K * score f (x j)) :
    ∃ i, ∑ j, factor (2*K) (f i (x j)) (f i (y j)) * W j ≤
      (scale (2*K)-1) * ∑ j, W j := by
  let M := scale (2*K)-1
  let F := fun i j => factor (2*K) (f i (x j)) (f i (y j)) * W j
  have le (j : J) : ∑ i, F i j ≤ M * Fintype.card I * W j := by
    unfold F
    rw [← sum_mul]
    exact Nat.mul_le_mul_right _ (average (gap j))
  by_contra! more
  have lt : ∑ _i : I, M * ∑ j, W j < ∑ i, ∑ j, F i j :=
    sum_lt_sum_of_nonempty univ_nonempty (fun i _ => more i)
  rw [sum_const, card_univ, nsmul_eq_mul, Nat.cast_id, sum_comm] at lt
  have test := lt.trans_le (sum_le_sum fun j _ => le j)
  rw [← mul_sum,mul_assoc,mul_left_comm M] at test
  exact test.false

theorem list (steps : ℕ)
    (h : ∀ j, K * score f (y j) + Fintype.card I < K * score f (x j)) :
    ∃ l : List (Signal X), l.length = steps ∧ (∀ g ∈ l, ∃ i, f i = g) ∧
      ∑ j, cost (2*K) (x j) (y j) l ≤ (scale (2*K)-1)^steps * Fintype.card J := by
  induction steps with
  | zero => exact ⟨[],rfl,by simp,by simp [cost]⟩
  | succ n ih =>
    obtain ⟨l,el,all,le⟩ := ih
    obtain ⟨i,hi⟩ := choose (fun j => cost (2*K) (x j) (y j) l) h
    refine ⟨f i :: l,by simp [el],?_,?_⟩
    · intro g hg
      rcases List.mem_cons.mp hg with rfl|old
      · exact ⟨_,rfl⟩
      exact all _ old
    rw [pow_succ',mul_assoc]
    exact hi.trans (Nat.mul_le_mul_left _ le)

def steps (K d : ℕ) := scale (2*K)*d

theorem amplify {d : ℕ} (size : Fintype.card J < 2^d) (pos : 0 < K)
    (h : ∀ j, K * score f (y j) + Fintype.card I < K * score f (x j)) :
    ∃ l : List (Signal X), l.length = steps K d ∧ (∀ g ∈ l, ∃ i, f i = g) ∧
      ∀ j, votes l (y j) < votes l (x j) := by
  obtain ⟨l,el,all,le⟩ := list (steps K d) h
  have p : 0 < 2*K := by omega
  have a := shrink (Nat.mul_pos p (Nat.succ_pos (2*K))) size
  refine ⟨l,el,all,fun j => win (q:=2*K) p ?_⟩
  rw [el]
  exact lt_of_le_of_lt (single_le_sum (f:=fun i => cost (2*K) (x i) (y i) l)
    (fun _ _ => Nat.zero_le _) (mem_univ j)) (lt_of_le_of_lt le a)

end Knowing.Inversions.Votes
