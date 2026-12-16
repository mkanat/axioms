import Knowing.ListCompose
import Knowing.ThinPairs

/-! # Charging exact permutation answers in the presence of arbitrary false positives -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {I A : Type} [Fintype I] [Fintype A]
    {C : Finset (I → Bool)} {ρ : Equiv.Perm I}
    {P : (I → Bool) → A → Finset (I → Bool)} {d m G F L : ℕ}

def matchedList (P : (I → Bool) → A → Finset (I → Bool)) (ρ : Equiv.Perm I) (a : A) : Test I :=
  fun x y => move ρ y ∈ P x a

omit [Fintype I] in
theorem good_sum (C : Finset (I → Bool)) (perf : Performance P (move ρ) G F) :
    C.card*G ≤ ∑ a, (good C (matchedList P ρ a)).card := by
  have each (x) : G ≤ (univ.filter fun a => matchedList P ρ a x x).card := by
    refine (perf.hits x).trans (card_le_card ?_)
    intro a ha
    exact mem_filter.mpr ⟨mem_univ _,mem_answers.mp ha⟩
  have t := sum_le_sum (s:=C) fun x _ => each x
  rw [sum_const,smul_eq_mul] at t
  simp only [good,card_filter] at t ⊢
  rw [sum_comm]
  exact t

omit [Fintype I] in
theorem bad_sum (C : Finset (I → Bool)) (perf : Performance P (move ρ) G F) :
    ∑ a, (errors C (matchedList P ρ a)).card ≤ C.card*F := by
  have per a : (errors C (matchedList P ρ a)).card ≤ ∑ x ∈ C, (P x a).card := by
    rw [← card_sigma]
    apply card_le_card_of_injOn (fun e => (⟨e.1,move ρ e.2⟩ : (_ : I → Bool) × (I → Bool)))
    · intro e he
      obtain ⟨h,k,g⟩ := mem_errors.mp he
      exact mem_sigma.mpr ⟨h.1,g⟩
    · intro x hx y hy eq
      have fst : x.1 = y.1 := congrArg Sigma.fst eq
      have snd : move ρ x.2 = move ρ y.2 := congrArg
        (fun z : (_ : I → Bool) × (I → Bool) => z.2) eq
      exact Prod.ext fst (by rw [← undo ρ x.2,snd,undo])
  refine (sum_le_sum (s:=univ) (fun a _ => per a)).trans ?_
  rw [sum_comm]
  simpa using sum_le_sum (s:=C) fun x _ => perf.total x

def list_room (r d m L K S G F : ℕ) :=
  K*((2*r)^m*L) + (r*L+2)*(r-d)^m*(S*F) ≤ r^m*(S*G)

theorem clean_matching [Nonempty I] [Nonempty A] (perf : Performance P (move ρ) G F)
    (stable : Preserves C ρ)
    (apart : ∀ x ∈ C, ∀ y ∈ C, x ≠ y → d ≤ mismatch x y)
    (enough : list_room (Fintype.card I) d m L (Fintype.card A) C.card G F) :
    ∃ a p q U, L ≤ U.card ∧ PartialMatch (pinned C (matchedList P ρ a) ρ p q) ρ U := by
  let r := Fintype.card I
  have choose_a : ∃ a, savings r d m L (good C (matchedList P ρ a)).card
      (errors C (matchedList P ρ a)).card := by
    apply one_setting
      (fun a => (2*r)^m*L+(r*L+2)*(r-d)^m*(errors C (matchedList P ρ a)).card)
      (fun a => r^m*(good C (matchedList P ρ a)).card)
    rw [sum_add_distrib,sum_const,card_univ,smul_eq_mul,← mul_sum,← mul_sum]
    exact (Nat.add_le_add_left (Nat.mul_le_mul_left _ (bad_sum C perf)) _).trans
      (le_trans enough (Nat.mul_le_mul_left _ (good_sum C perf)))
  obtain ⟨a,ok⟩ := choose_a
  exact ⟨a,trim_relation _ stable apart ok⟩

end Knowing.Routing
